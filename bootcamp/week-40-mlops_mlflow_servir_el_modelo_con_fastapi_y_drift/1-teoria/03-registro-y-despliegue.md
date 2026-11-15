# 03 · Registro y despliegue: versiones, alias y una API

⏱️ 50 min

## 🎯 Objetivos

- Saber qué guarda MLflow de un modelo: los archivos, el sabor, la firma y las dependencias.
- Entender por qué un modelo guardado con pickle es código, y qué hace skops.
- Registrar versiones de un modelo y desplegar moviendo un alias.
- Escribir una puerta: la regla que decide qué versión pasa a producción.
- Servir el modelo de producción con FastAPI.

## 1. Un modelo guardado

```python
info = mlflow.sklearn.log_model(
    pipeline,
    name="modelo",
    signature=infer_signature(x, pipeline.predict(x)),
    input_example=x.head(3),
    pip_requirements=["scikit-learn==1.9.1", "skops==0.16.0"],
)
```

`log_model` guarda una carpeta con todo lo necesario para usar el modelo en otro sitio:

| Archivo | Qué es |
|---|---|
| `MLmodel` | La descripción: sabores, firma, versión de MLflow |
| `model.skops` | El pipeline entero, preprocesado incluido |
| `requirements.txt`, `python_env.yaml`, `conda.yaml` | Las dependencias, para reconstruir el entorno |
| `input_example.json` | Unas filas de ejemplo |

Un **sabor** (*flavor*) es una forma de cargar el modelo. Uno de scikit-learn tiene dos:

- `sklearn`: `mlflow.sklearn.load_model(uri)` da tu `Pipeline`, tal cual;
- `python_function`: `mlflow.pyfunc.load_model(uri)` da un objeto con `predict`, igual para cualquier biblioteca, que **comprueba la firma** antes de predecir.

**`pip_requirements`**: sin él, MLflow deduce las dependencias del entorno entero. Tarda segundos y apunta paquetes que el modelo no usa. Con la lista, quien cargue el modelo sabe exactamente qué versiones instalar.

En MLflow 3, cada modelo guardado es una entidad propia con su identificador (`models:/m-743a...`), unida al run que lo creó. El run dice cómo se entrenó; el modelo, qué salió.

## 2. La firma

La **firma** (*signature*) es el esquema de las entradas y de la salida: qué columnas, de qué tipo. `infer_signature` la saca de unos datos de ejemplo. Con el sabor `python_function`, una entrada que no la cumple da un error antes de llegar al modelo:

```
Model is missing inputs ['hora'].
Incompatible input types for column hora. Can not safely convert int64 to float64.
```

El segundo error sorprende: un entero no se convierte a decimal porque un entero no admite huecos (`NaN`), y MLflow no adivina. Por eso tu Observatorio registra la posición como decimal: así, la firma acepta cualquier número.

## 3. pickle es código

Durante años, la forma de guardar un modelo de scikit-learn fue `pickle`. Un archivo pickle no guarda datos: guarda **instrucciones** para reconstruir los objetos, y una de ellas puede ser «llama a esta función». Cargar un pickle de alguien es ejecutar su código:

```python
class Trap:
    def __reduce__(self):
        return print, ("¡pickle ha ejecutado código al cargar!",)

pickle.loads(pickle.dumps(Trap()))      # escribe el mensaje: podría borrar tu disco
```

**skops** guarda los modelos de scikit-learn en un formato que solo reconstruye **tipos de confianza**: los de scikit-learn, NumPy y SciPy. Si el archivo pide otro tipo, `skops.io.load` se niega y dice cuál:

```
Untrusted types found in the file: ['builtins.print'].
```

MLflow 3 guarda los modelos de scikit-learn con skops por defecto: por eso tu proyecto depende de `skops`. Si un modelo tuyo usa un tipo que skops no conoce, lo apruebas a mano (`skops_trusted_types`), después de mirar qué es. Es la regla de la semana 41: lo que viene de fuera, no se ejecuta.

## 4. El registro de modelos

El **registro** (*Model Registry*) da nombre a los modelos y numera sus versiones:

```python
mlflow.sklearn.log_model(..., registered_model_name="observatorio-nivel")
# Registered model 'observatorio-nivel' already exists. Creating a new version of this model...
```

| Concepto | Qué es | En tu Observatorio |
|---|---|---|
| Modelo registrado | Un nombre | `observatorio-nivel` |
| Versión | Un modelo guardado, con número: 1, 2, 3... | Una por cada `entrenar` |
| Etiqueta de versión | Texto sobre una versión | `puerta`: por qué pasó o no |
| Alias | Un nombre que apunta a una versión, y se puede mover | `produccion` |

Para cargar un modelo, la URI puede nombrar una versión o un alias:

| URI | Carga |
|---|---|
| `models:/observatorio-nivel/3` | La versión 3, siempre |
| `models:/observatorio-nivel@produccion` | La versión a la que apunte el alias **ahora** |

Versiones anteriores de MLflow usaban *stages* (`Staging`, `Production`); están en desuso, y los alias los sustituyen.

## 5. Desplegar es mover un alias

![El registro de observatorio-nivel con cuatro versiones: el alias produccion apunta a la 1, se mueve a la 4 cuando pasa la puerta, y vuelve a la 1 para deshacer el despliegue](../0-assets/03-registro-y-alias.svg)

Con un alias, desplegar y deshacer son la misma operación:

```python
client.set_registered_model_alias("observatorio-nivel", "produccion", "4")   # desplegar
client.set_registered_model_alias("observatorio-nivel", "produccion", "1")   # deshacer
```

Nada se borra: la versión 4 sigue en el registro con su run, por si hay que estudiarla.

**La puerta** es la regla que decide si una versión nueva mueve el alias. Escrita en código, se aplica igual siempre, y la razón queda registrada. La de tu Observatorio:

1. el modelo gana a la referencia en **todos** los pliegues (la regla de la semana 32);
2. y su métrica no es peor que la de la versión en producción.

Cada entrenamiento crea una versión, pase o no la puerta: el registro guarda también los modelos descartados y por qué.

Comparar con la versión en producción tiene un límite: si las dos se entrenaron con datos distintos, sus métricas no miden exactamente lo mismo. Para una comparación justa, se miden las dos con los mismos datos nuevos. La regla de tu Observatorio es la sencilla, y lo dice.

## 6. Servir el modelo

Dos formas de usar un modelo:

| Forma | Cómo | Cuándo |
|---|---|---|
| Por lotes | Un trabajo carga el modelo, predice miles de filas y guarda el resultado | Las predicciones se necesitan cada noche, no al momento |
| En línea | Una API carga el modelo y contesta cada petición | Alguien espera la respuesta |

Tu Observatorio hace las dos: `deriva` lee el modelo desde un comando, y `POST /predict` lo sirve en línea. Lo que importa en la API:

- **Cargar una vez, al arrancar**, en el `lifespan`. Cargar en cada petición tardaría segundos.
- **Fijar la versión.** La API resuelve el alias al arrancar y carga ese número: si el alias se mueve, sigue sirviendo la misma versión hasta que se reinicia. Desplegar es mover el alias y reiniciar la API. Así, todas las respuestas de un proceso son de la misma versión.
- **Decir la versión en cada respuesta**, para saber qué modelo dio cada predicción.
- **Validar con Pydantic y poner límites**: un lote de un millón de filas es trabajo del servidor.
- **Seguir funcionando sin modelo**: `503` en `/predict`, y las demás rutas, como siempre.
- **Por lotes, mejor**: cada petición HTTP tiene su coste fijo. En el ejercicio 03, 200 medidas en una petición van más de cien veces más rápido que en 200.

MLflow también sirve modelos solo (`mlflow models serve`), con una API genérica. Tu propia API te deja validar las entradas con los nombres de tu dominio y ponerla junto a tus otras rutas.

## ⚠️ Errores comunes

| Error | Por qué falla | Qué hacer |
|---|---|---|
| Cargar un `.pkl` que te han pasado | Ejecuta su código | skops, o no lo cargues |
| Guardar el modelo sin firma | Nada comprueba las entradas | `infer_signature` |
| Una columna entera en la firma | No acepta un decimal, ni un hueco | Regístrala como `float64` |
| Desplegar sobrescribiendo el archivo del modelo | No hay vuelta atrás ni historia | Versiones y un alias |
| Cargar `@produccion` en cada petición | Lento, y dos peticiones seguidas pueden usar versiones distintas | Resuelve el alias una vez, al arrancar |
| La API no arranca si MLflow no contesta | Un fallo de MLflow tumba todo | Arranca sin modelo y contesta 503 en `/predict` |

## ✅ Qué debes saber al terminar

- Un modelo de MLflow lleva su sabor, su firma, sus dependencias y un ejemplo.
- pickle ejecuta código al cargar; skops solo reconstruye tipos de confianza.
- El registro numera versiones; un alias apunta a una, y moverlo es desplegar o deshacer.
- La puerta es una regla escrita que decide qué versión pasa a producción.
- La API carga una versión fija al arrancar y la dice en cada respuesta.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
|---|---|---|
| [02 · Seguimiento de experimentos](02-seguimiento-de-experimentos.md) | **03 · Registro y despliegue** | [04 · Deriva](04-deriva.md) |
