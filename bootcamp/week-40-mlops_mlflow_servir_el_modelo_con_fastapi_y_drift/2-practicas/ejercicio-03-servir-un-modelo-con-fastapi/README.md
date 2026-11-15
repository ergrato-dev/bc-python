# Ejercicio 03 — Servir un modelo con FastAPI

⏱️ 1 h 30 min · Teoría previa: [03](../../1-teoria/03-registro-y-despliegue.md)

## Objetivo

Poner el modelo de producción del registro detrás de una API, como hace tu Observatorio con `POST /predict`:

- cargar el modelo una vez, al arrancar, en el `lifespan`;
- validar las entradas con Pydantic, con límites;
- contestar 503, y no caerse, si no hay modelo en producción;
- ver qué pasa al desplegar una versión nueva con la API en marcha;
- medir por qué conviene predecir por lotes.

Es un ejercicio **guiado**: descomentas cada paso de `main.py`, lo ejecutas y comparas la salida con la de este README. No se entrega.

## Antes de empezar

```bash
cd bootcamp/week-40-mlops_mlflow_servir_el_modelo_con_fastapi_y_drift/2-practicas/ejercicio-03-servir-un-modelo-con-fastapi/starter
uv run python main.py
```

```
Ejercicio 03 · Servir un modelo con FastAPI
versión 1 registrada
```

El principio del archivo ya registra la versión 1 (`register(1.0)`, el pipeline del ejercicio 02) y le pone el alias `produccion`. Todo pasa en un MLflow local, `mlflow.db`, que se borra en cada ejecución.

La API no se arranca con uvicorn: `TestClient` (semana 20) la ejecuta dentro del mismo proceso, con su `lifespan`, y le hace peticiones de verdad. Cada `with TestClient(create_app())` es una API que arranca y para.

## Pasos

### 1. La API

Descomenta el **PASO 1** y ejecuta:

```
GET /health → {'status': 'ok', 'version': '1'}
POST /predict → 200 {'version': '1', 'niveles': ['bajo', 'alto']}
```

Las piezas:

- **`load()`** mira a qué versión apunta el alias y carga **ese número**: `models:/estaciones-nivel/1`. Si el alias se moviera mientras carga, el modelo seguiría siendo el de la versión que dijo.
- **El `lifespan`** llama a `load()` una vez, al arrancar, y guarda el modelo en `app.state`. Cargar en cada petición costaría lo mismo que arrancar: cientos de milisegundos.
- **`/predict`** convierte las medidas en un `DataFrame` con las columnas de la firma y llama a `predict`. Responde la versión junto a los niveles: quien recibe la predicción sabe qué modelo la hizo.
- **`/health`** también dice la versión: es lo primero que miras después de desplegar.

### 2. Lo que no se acepta

Descomenta el **PASO 2** y ejecuta:

```
hora 25: 422 · less_than en ['medidas', 0, 'hora']
sin etiqueta: 422 · string_too_short en ['medidas', 0, 'etiqueta']
campo de más: 422 · extra_forbidden en ['medidas', 0, 'valor']
1001 medidas: 422 · too_long en ['medidas']
sin medidas: 422 · too_short en ['medidas']
```

Pydantic rechaza cada cuerpo antes de que llegue al modelo, con un 422 que dice dónde está el problema:

- `Field(ge=0, lt=24)`: una hora que no existe no llega al modelo. Sin el límite, el modelo predeciría algo para la hora 25, sin avisar.
- `str_strip_whitespace` y `min_length=1`: `" "` no es una etiqueta.
- `extra="forbid"`: un campo que el modelo no usa es probablemente un error de quien llama. Mejor decírselo.
- `max_length=1000`: cada medida es trabajo del servidor. Sin límite, un cuerpo con un millón de medidas lo ocupa durante segundos.

### 3. Sin modelo en producción

Descomenta el **PASO 3** y ejecuta:

```
GET /health → {'status': 'ok', 'version': None}
POST /predict → 503 {'detail': 'no hay modelo en producción'}
```

Sin alias, `load()` devuelve `(None, None)` y la API **arranca igual**. `/health` dice que no hay versión, y `/predict` contesta 503, *Service Unavailable*: el servicio existe, pero ahora no puede dar esa respuesta. En tu Observatorio, el resto de rutas (`/loads`, `/stats`) siguen funcionando aunque MLflow no esté.

Al terminar el paso, el alias vuelve a la versión 1.

### 4. Desplegar una versión nueva

Descomenta el **PASO 4** y ejecuta:

```
versión 2 registrada
la API que ya corría: {'version': '1', 'niveles': ['bajo', 'alto']}
la API reiniciada:    {'version': '2', 'niveles': ['medio', 'medio']}
vuelta atrás:         {'version': '1', 'niveles': ['bajo', 'alto']}
```

Con la API en marcha, se registra la versión 2 y el alias se mueve. La API que ya corría **sigue sirviendo la 1**: cargó su modelo al arrancar. Solo una API que arranca después carga la 2.

Es a propósito: todas las respuestas de un proceso son de la misma versión, y desplegar es un paso explícito, **mover el alias y reiniciar**. Con `docker compose`, `docker compose restart api`. Volver atrás es lo mismo, con el alias en la versión anterior.

### 5. Una a una o por lotes

Descomenta el **PASO 5** y ejecuta:

```
200 medidas · las mismas predicciones: True
una a una: 1.27 s · en un lote: 0.008 s
el lote es 159 veces más rápido
```

Tus tiempos serán otros; la proporción, parecida. Cada petición paga lo mismo antes de llegar al modelo: HTTP, validar el cuerpo, crear un `DataFrame`, preparar las entradas. Con 200 peticiones lo pagas 200 veces; con un lote, una. Por eso `/predict` acepta una lista, y por eso tiene un límite.

Para terminar, añade a `/health` el número de medidas que ha predicho la API desde que arrancó (un contador en `app.state`), y comprueba que vuelve a 0 al reiniciar.

## 🧯 Si algo sale mal

| Síntoma | Qué hacer |
|---|---|
| `RuntimeError: ... lifespan` o `app.state` no tiene `model` | Usas la API fuera del `with TestClient(...)`: el `lifespan` solo corre dentro |
| Todas las peticiones dan 503 | El alias no existe al arrancar la API: mira que el principio del archivo lo crea, y que el paso 3 lo vuelve a poner |
| `MlflowException: Failed to enforce schema` | Llamas a un modelo de `mlflow.pyfunc` con otras columnas: el `DataFrame` tiene que tener `etiqueta` y `hora`, con la hora decimal |
| 422 con un cuerpo que parece bueno | Lee `detail[0]['loc']`: dice qué campo falla. Los nombres son `medidas`, `etiqueta` y `hora` |
| El paso 5 tarda mucho más | Normal en máquinas lentas: cambia `* 40` por `* 10` |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Ejercicio 02 · El registro de modelos](../ejercicio-02-registro-de-modelos/README.md) | **Ejercicio 03 · Servir un modelo con FastAPI** | [Ejercicio 04 · Detectar la deriva](../ejercicio-04-detectar-la-deriva/README.md) |
