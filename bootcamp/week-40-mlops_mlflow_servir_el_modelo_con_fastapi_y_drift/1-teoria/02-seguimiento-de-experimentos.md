# 02 · Seguimiento de experimentos con MLflow

⏱️ 45 min

## 🎯 Objetivos

- Saber qué es un experimento, un run y qué se registra en cada uno.
- Registrar parámetros, métricas, etiquetas, datos y artefactos con MLflow.
- Buscar y comparar runs, en código y en la interfaz web.
- Entender dónde guarda MLflow cada cosa: el almacén de runs y el de artefactos.
- Saber cuándo usar autolog y cuándo registrar a mano.

## 1. MLflow

**MLflow** es una plataforma de código abierto para el ciclo de vida de los modelos. Esta semana usas tres de sus partes: el **seguimiento** (esta teoría), el **formato de modelo** y el **registro** (teoría 03). Hay dos paquetes, con la misma versión, **3.17.2** (`docs/stack-versions.md`):

| Paquete | Qué trae | Quién lo usa |
|---|---|---|
| `mlflow-skinny` | El cliente: registrar, buscar, guardar y cargar modelos | Tu Observatorio |
| `mlflow` | El cliente, el servidor y la interfaz web | La imagen del servidor de `compose.yaml`, y el ejercicio 01 |

El paquete completo trae Flask, pyarrow, gunicorn y docenas más. Tu proyecto solo habla con el servidor, y no los necesita.

## 2. Experimentos y runs

Un **run** es una ejecución de tu código de entrenamiento: lo que entró y lo que salió. Un **experimento** agrupa runs que se comparan entre sí, como todos los entrenamientos del modelo del nivel.

```python
mlflow.set_tracking_uri("http://127.0.0.1:5010")
mlflow.set_experiment("observatorio")      # lo crea si no existe

with mlflow.start_run(run_name="C=0.1"):
    mlflow.log_param("C", 0.1)
    mlflow.log_metric("exactitud_equilibrada", 0.893)
```

Al salir del `with`, el run queda en estado `FINISHED`; si sale con una excepción, en `FAILED`. Lo que registra un run:

| Qué | Función | Tipo | Para qué |
|---|---|---|---|
| Parámetros | `log_param`, `log_params` | Texto, una vez | Lo que elegiste: `C`, los pliegues, las filas |
| Métricas | `log_metric`, `log_metrics` | Número, con `step` opcional | Lo que mediste; con `step`, una curva |
| Etiquetas | `set_tag`, `set_tags` | Texto, se puede cambiar | Lo que describe el run: la huella de los datos, el autor |
| Datos | `log_input` | Un dataset con su huella | Con qué datos entrenó |
| Artefactos | `log_dict`, `log_text`, `log_artifact` | Archivos | Lo que no es un número: el perfil de los datos, una figura, el modelo |

Un parámetro no se puede cambiar una vez registrado: es lo que pasó. Las métricas sí aceptan varios valores, cada uno con su `step`, y el run guarda la historia entera y el último.

## 3. Buscar y comparar

```python
runs = mlflow.search_runs(
    filter_string="metrics.exactitud_equilibrada > 0.85 and params.C = '0.1'",
    order_by=["metrics.exactitud_equilibrada DESC"],
)
```

`search_runs` devuelve un `DataFrame` de pandas con una fila por run y columnas como `params.C` o `metrics.exactitud_equilibrada`. El filtro parece SQL: los parámetros y las etiquetas se comparan como texto (`'0.1'`), las métricas como números.

La **interfaz web** enseña lo mismo con tablas y gráficos: abre `http://127.0.0.1:5010`, elige el experimento, marca varios runs y pulsa *Compare*. Es la forma rápida de ver qué parámetro mueve la métrica. Al terminar un run, MLflow escribe en la salida el enlace para verlo:

```
🏃 View run legendary-cub-533 at: http://127.0.0.1:5010/#/experiments/1/runs/a80016f5...
```

## 4. Dónde se guarda cada cosa

MLflow separa dos almacenes:

| Almacén | Qué guarda | Esta semana |
|---|---|---|
| De runs (*backend store*) | Experimentos, runs, parámetros, métricas, etiquetas y el registro de modelos | PostgreSQL, con el servidor; SQLite, en los ejercicios y los tests |
| De artefactos | Los archivos: modelos, perfiles, figuras | Un volumen de Docker, con el servidor; la carpeta `mlruns/`, en los ejercicios |

La **URI de seguimiento** dice a qué almacén habla el cliente:

| URI | Qué es | Para qué |
|---|---|---|
| `sqlite:///mlflow.db` | Un archivo SQLite en la carpeta actual | Probar solo, en los ejercicios y en los tests |
| `http://127.0.0.1:5010` | Un servidor de MLflow | Compartir runs y modelos entre programas y personas |

![El servidor de MLflow de compose.yaml: la CLI y la API hablan por HTTP con el servidor, que guarda los runs y el registro en su PostgreSQL y los artefactos en un volumen](../0-assets/02-servidor-mlflow.svg)

Con un servidor, los clientes **no** escriben en el volumen de artefactos: los suben al servidor por HTTP, y el servidor los guarda (`--artifacts-destination`). Así tu máquina y el contenedor de la API no necesitan acceso a ninguna carpeta compartida, ni credenciales de un almacén en la nube.

El servidor de tu `compose.yaml` tiene su propio PostgreSQL, `mlflow-db`. MLflow crea y migra sus propias tablas; si compartiera la base de tu Observatorio, sus migraciones y las de Alembic se pisarían.

## 5. Autolog

```python
mlflow.sklearn.autolog()
search.fit(x, y)      # registra parámetros, métricas, el modelo y un run por candidato
```

Autolog engancha MLflow a scikit-learn (y a PyTorch, XGBoost, Transformers...): cada `fit` crea un run con todos los parámetros del estimador, métricas de entrenamiento y el modelo. Es útil para explorar. Para tu proyecto, registra a mano:

- Las métricas de autolog son **de entrenamiento** (`training_score`): las del modelo sobre los datos que ya vio. La métrica que decide es la de validación por pliegues, y esa la calculas tú.
- Registra decenas de parámetros que no cambias nunca, y que esconden los dos que sí.
- Lo que registras a mano es una decisión que se lee en el código.

## 6. Qué registrar

Pregúntate qué necesitaría otra persona para repetir el run y para decidir si es mejor que otro:

- **los datos**: la huella de la instantánea, y cuántas filas;
- **lo que elegiste**: los hiperparámetros y la forma de validar (cuántos pliegues);
- **lo que mediste**: la métrica que decide, y la de la referencia en los mismos pliegues;
- **lo necesario para usarlo después**: el modelo y el perfil de sus datos.

Nunca registres secretos: un parámetro o una etiqueta los ve cualquiera con acceso al servidor.

## ⚠️ Errores comunes

| Error | Por qué falla | Qué hacer |
|---|---|---|
| No llamar a `set_tracking_uri` | MLflow escribe en un `mlflow.db` de la carpeta actual | Configura la URI (en tu Observatorio, `OBSERVATORIO_MLFLOW_URI`) |
| `filter_string="params.C = 0.1"` | Los parámetros son texto | `params.C = '0.1'` |
| Registrar la métrica de entrenamiento como la que decide | Premia memorizar | La media de los pliegues de validación |
| Compartir la base de tu proyecto con MLflow | Dos sistemas de migraciones en las mismas tablas | Una base para MLflow |
| Subir `mlflow.db` o `mlruns/` a Git | Son datos que cambian en cada ejecución | Déjalos fuera, o usa el servidor |

## ✅ Qué debes saber al terminar

- Un run registra parámetros, métricas, etiquetas, datos y artefactos; un experimento agrupa runs comparables.
- `search_runs` y la interfaz web comparan runs.
- MLflow separa el almacén de runs (PostgreSQL o SQLite) del de artefactos (un volumen o una carpeta).
- Con un servidor, los artefactos pasan por el servidor; los clientes solo necesitan su URL.
- Autolog sirve para explorar; en tu proyecto, registras a mano lo que decide.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
|---|---|---|
| [01 · MLOps](01-mlops.md) | **02 · Seguimiento de experimentos** | [03 · Registro y despliegue](03-registro-y-despliegue.md) |
