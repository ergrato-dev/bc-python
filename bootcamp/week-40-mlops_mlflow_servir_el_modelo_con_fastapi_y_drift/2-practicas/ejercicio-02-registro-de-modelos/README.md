# Ejercicio 02 — El registro de modelos

⏱️ 1 h 30 min · Teoría previa: [03](../../1-teoria/03-registro-y-despliegue.md)

## Objetivo

Guardar un modelo con MLflow y gestionarlo en el registro:

- qué archivos guarda MLflow de un modelo, y para qué sirve cada uno;
- la firma, que comprueba las entradas antes de predecir;
- versiones de un modelo registrado;
- un alias para desplegar y para volver atrás;
- por qué un modelo en pickle es código, y qué hace skops.

Es un ejercicio **guiado**: descomentas cada paso de `main.py`, lo ejecutas y comparas la salida con la de este README. No se entrega.

## Antes de empezar

```bash
cd bootcamp/week-40-mlops_mlflow_servir_el_modelo_con_fastapi_y_drift/2-practicas/ejercicio-02-registro-de-modelos/starter
uv run python main.py
```

```
Ejercicio 02 · El registro de modelos
```

Este ejercicio usa `mlflow-skinny`, el cliente sin servidor ni interfaz web, como tu proyecto. Guarda los runs en `mlflow.db` y los artefactos en `mlruns/`, y los borra al empezar cada ejecución.

`fit` entrena el pipeline de la semana 32: la etiqueta en *one-hot* y la hora escalada, dentro de un `ColumnTransformer`, con una regresión logística. Todo el preprocesado va dentro: lo que se guarda es lo que se usa.

MLflow avisa en la salida de errores (`Failed to resolve installed pip version`, `Created version '1'`). Si te molestan, ejecuta con `2> mlflow.log`.

## Pasos

### 1. Guardar un modelo

Descomenta el **PASO 1** y ejecuta:

```
archivos: ['MLmodel', 'conda.yaml', 'input_example.json', 'model.skops', 'python_env.yaml', 'registered_model_meta', 'requirements.txt', 'serving_input_example.json']
sabores: ['python_function', 'sklearn']
entradas: [{'type': 'string', 'name': 'etiqueta', 'required': True}, {'type': 'double', 'name': 'hora', 'required': True}]
salida: [{'type': 'tensor', 'tensor-spec': {'dtype': 'object', 'shape': (-1,)}}]
requisitos: ['mlflow==3.17.2', 'scikit-learn==1.9.1', 'skops==0.16.0']
```

`log_model` guarda una carpeta, y `download_artifacts` la baja para verla:

- `MLmodel` describe el modelo: sus **sabores** y su firma. Con el sabor `sklearn`, lo cargas como tu `Pipeline`; con `python_function`, como un objeto genérico con `predict`.
- `model.skops` es el pipeline, en el formato de skops (paso 5).
- `requirements.txt` son las dependencias que pasaste en `pip_requirements`, más el propio MLflow. Sin esa lista, MLflow las deduciría del entorno entero.
- La **firma** sale de `infer_signature(x, pipeline.predict(x))`: una columna de texto y una decimal; la salida, un vector de textos.

### 2. La firma, al predecir

Descomenta el **PASO 2** y ejecuta:

```
predice: ['bajo', 'alto']
con la hora entera: Incompatible input types for column hora. Can not safely convert int64 to float64.
sin la hora: Model is missing inputs ['hora'].
el modelo de scikit-learn, sin firma: ['bajo', 'alto']
```

Cargado con `mlflow.pyfunc`, el modelo comprueba la firma **antes** de predecir. Sin la hora, el error es obvio. Con la hora como entero, sorprende: un entero no admite huecos (`NaN`), así que MLflow no lo convierte a decimal por su cuenta. Es la razón por la que tu Observatorio registra la posición como `float64`.

El pipeline de scikit-learn, sin MLflow, acepta el entero sin protestar. La firma es una comprobación que tu API, o quien cargue el modelo, puede hacer o no: `mlflow.sklearn.load_model` no la comprueba.

### 3. Registrar versiones

Descomenta el **PASO 3** y ejecuta:

```
versión 1 · run v1 · -
versión 2 · run v2 · C=0.01: más regularizado
la versión 1 es el modelo del paso 1: True
```

Dos formas de registrar:

- `mlflow.register_model(info.model_uri, NAME)`: un modelo ya guardado pasa a ser una versión;
- `log_model(..., registered_model_name=NAME)`: guarda y registra a la vez, como tu Observatorio.

Cada versión apunta a su modelo guardado y a su run: de cualquier versión llegas a sus parámetros y métricas. `update_model_version` le pone una descripción; tu Observatorio usa una **etiqueta** de versión, `puerta`.

### 4. Alias: desplegar y deshacer

Descomenta el **PASO 4** y ejecuta:

```
produccion → versión 1: ['bajo', 'alto']
produccion → versión 2: ['medio', 'medio']
vuelta atrás: produccion → versión 1: ['bajo', 'alto']
alias: {'produccion': 1}
```

`models:/estaciones-nivel@produccion` carga la versión a la que apunte el alias **en ese momento**. Desplegar la versión 2 es mover el alias; deshacerlo, moverlo otra vez. Nada se borra.

La versión 2, muy regularizada, predice «medio» para todo: es la que no pasaría la puerta de tu Observatorio. Con un alias, deshacer un mal despliegue es una línea.

### 5. pickle o skops

Descomenta el **PASO 5** y ejecuta:

```
¡pickle ha ejecutado código al cargar!
el pipeline · tipos sin aprobar: []
se carga: ['bajo', 'alto']
la trampa · tipos sin aprobar: ['builtins.print']
skops no la carga: Untrusted types found in the file: ['builtins.print'].
```

`Trap.__reduce__` dice a pickle: «para reconstruirme, llama a `print` con este texto». pickle obedece al **cargar**: con otra función, quien te pasó el archivo ejecutaría lo que quisiera en tu máquina. Por eso un `.pkl` de alguien que no conoces no se carga.

skops guarda los modelos de scikit-learn en un formato que solo reconstruye **tipos de confianza**:

- el pipeline solo tiene tipos de scikit-learn y NumPy: ninguno sin aprobar, y se carga;
- la trampa, un `FunctionTransformer` con `print` dentro, pide `builtins.print`, y skops se niega. Si de verdad lo necesitas, lo apruebas a mano con `trusted=[...]`, después de mirar qué es.

MLflow 3 guarda los modelos de scikit-learn con skops por defecto: por eso este ejercicio, y tu proyecto, dependen de `skops`.

Para terminar, registra una versión 3 con `C=0.1`, muévele el alias y comprueba con `production()` qué predice.

## 🧯 Si algo sale mal

| Síntoma | Qué hacer |
|---|---|
| `ModuleNotFoundError: No module named 'skops'` | MLflow 3 guarda los modelos de scikit-learn con skops: tiene que estar en las dependencias. Ejecuta desde `starter/`, con su `pyproject.toml` |
| `MlflowException: Registered model alias produccion not found` | Pides el alias antes de crearlo: `set_registered_model_alias` primero |
| `RESOURCE_DOES_NOT_EXIST` al registrar | El nombre del modelo o el número de versión no existen: revisa `NAME` y que el paso 3 se ejecutó |
| Salen más versiones de las esperadas | Has quitado el borrado de `mlflow.db` del principio |
| `UntrustedTypesFoundException` con tu propio modelo | Tiene un tipo que skops no conoce: mira cuál es con `get_untrusted_types` antes de aprobarlo |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Ejercicio 01 · Experimentos con MLflow](../ejercicio-01-experimentos-con-mlflow/README.md) | **Ejercicio 02 · El registro de modelos** | [Ejercicio 03 · Servir un modelo con FastAPI](../ejercicio-03-servir-un-modelo-con-fastapi/README.md) |
