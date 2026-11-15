# Ejercicio 01 — Experimentos con MLflow

⏱️ 1 h 30 min · Teoría previa: [01](../../1-teoria/01-mlops.md) y [02](../../1-teoria/02-seguimiento-de-experimentos.md)

## Objetivo

Registrar con MLflow lo que haces al entrenar, y encontrarlo después:

- un run con un parámetro y una métrica;
- varios runs, comparados y filtrados con `search_runs`;
- una métrica con pasos;
- la huella de los datos, un dataset, etiquetas y artefactos;
- lo que registra autolog sin que se lo pidas;
- todo lo anterior, en la interfaz web.

Es un ejercicio **guiado**: descomentas cada paso de `main.py`, lo ejecutas y comparas la salida con la de este README. No se entrega.

## Antes de empezar

```bash
cd bootcamp/week-40-mlops_mlflow_servir_el_modelo_con_fastapi_y_drift/2-practicas/ejercicio-01-experimentos-con-mlflow/starter
uv run python main.py
```

La primera vez, uv instala MLflow completo, con su interfaz web: tarda un poco.

```
Ejercicio 01 · Experimentos con MLflow
600 medidas · niveles: {'medio': 363, 'alto': 123, 'bajo': 114}
```

`measurements` genera medidas en las que la etiqueta dice mucho del nivel, como las de `entrenamiento.csv` de tu proyecto. Las entradas del modelo son la etiqueta en *one-hot*; la salida, el nivel.

Cada ejecución borra `mlflow.db` y `mlruns/` y empieza con un MLflow vacío: así tu salida es la de este README. Con tu proyecto no lo harías: la gracia de MLflow es que los runs se quedan.

MLflow escribe sus mensajes (`Creating a new experiment`, avisos de scikit-learn) en la salida de errores. Si te molestan, ejecuta con `2> mlflow.log`.

## Pasos

### 1. Un run

Descomenta el **PASO 1** y ejecuta:

```
run: primero · FINISHED
parámetros: {'C': '1.0'}
métricas: {'exactitud_equilibrada': 0.89}
```

- `set_tracking_uri("sqlite:///mlflow.db")` dice dónde se guarda todo: un archivo SQLite en esta carpeta. Con tu proyecto será el servidor de `compose.yaml`.
- `set_experiment` elige el experimento, y lo crea si no existe.
- `with mlflow.start_run()` abre un run y lo cierra al salir: `FINISHED`, o `FAILED` si sale con una excepción.
- El parámetro vuelve como **texto** (`'1.0'`): MLflow guarda los parámetros como cadenas. Las métricas son números.

`MlflowClient` lee lo guardado: es la API de bajo nivel, la que usa tu Observatorio para el registro.

### 2. Comparar runs

Descomenta el **PASO 2** y ejecuta:

```
tags.mlflow.runName params.C  metrics.exactitud_equilibrada
               C=10     10.0                          0.890
              C=0.1      0.1                          0.890
            primero      1.0                          0.890
             C=0.01     0.01                          0.333
            C=0.001    0.001                          0.333
runs con más de 0.85: 3
```

`search_runs` devuelve un `DataFrame` con una fila por run y columnas `params.*`, `metrics.*` y `tags.*`. Ordena y filtra como una consulta: `filter_string` acepta `metrics.x > 0.85`, `params.C = '0.1'` (texto, entre comillas) o `tags.autor = 'ana'`.

La tabla dice algo que un solo run no decía: con `C` de 0.01 o menos, la regularización es tan fuerte que el modelo predice siempre el nivel más frecuente, y su exactitud equilibrada es la de la referencia, 1/3. Sin el registro, esta prueba de cinco valores estaría en tu memoria o en una celda borrada.

### 3. Una métrica por pasos

Descomenta el **PASO 3** y ejecuta:

```
pliegue: [(0, 0.932), (1, 0.886), (2, 0.843), (3, 0.877), (4, 0.913)]
la última: 0.913
```

Con `step`, una métrica guarda una serie: aquí, la de cada pliegue; en una red neuronal (semana 34), la pérdida de cada época. `get_metric_history` la devuelve entera; el run, en `data.metrics`, guarda solo el último valor. En la interfaz web, una métrica con pasos se dibuja como una curva.

### 4. Los datos, etiquetas y artefactos

Descomenta el **PASO 4** y ejecuta:

```
sha256: 3e79e2e3a1bb14b7 …
dataset: medidas · code · huella 4d38d87b
artefactos: ['entradas.json', 'niveles.txt']
entradas.json: {'etiquetas': ['Centro', 'Este', 'Norte', 'Oeste', 'Sur']}
```

Cuatro formas de guardar lo que no es un parámetro ni una métrica:

| Qué | Cómo | Para qué |
|---|---|---|
| Etiquetas | `set_tags` | Texto que describe el run y se puede buscar: la huella SHA-256 de tus datos, como en tu Observatorio |
| Un dataset | `log_input(mlflow.data.from_pandas(...))` | MLflow calcula su propia huella y guarda el esquema; el run dice con qué datos entrenó |
| Un diccionario | `log_dict` | Un JSON en los artefactos del run: tu Observatorio guarda así el perfil de los datos |
| Texto | `log_text` | Un `.txt`: un informe, una tabla |

`load_dict("runs:/<id>/entradas.json")` lo lee de vuelta, desde cualquier programa que hable con el mismo MLflow.

### 5. Autolog

Descomenta el **PASO 5** y ejecuta:

```
parámetros: 11 · por ejemplo {'best_C': '0.1'}
métricas: ['best_cv_score', 'training_accuracy_score', 'training_f1_score', 'training_log_loss', 'training_precision_score', 'training_recall_score', 'training_roc_auc', 'training_score']
runs hijos: 3
runs en el experimento: 11
```

Con `mlflow.sklearn.autolog()`, el `fit` de `GridSearchCV` registra solo: los parámetros del estimador, el mejor `C`, métricas y un run **hijo** por cada candidato (3). `log_models=False` evita que guarde además el modelo.

Mira los nombres de las métricas: casi todas empiezan por `training_`. Son las del modelo sobre los datos con los que se entrenó, y premian memorizar. La que decide es `best_cv_score`, la de validación. Por eso, en tu proyecto, registras a mano: lo que se registra es una decisión, y queda en el código.

### 6. La interfaz web

Ejecuta, desde la misma carpeta:

```bash
uv run mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5010
```

Abre `http://127.0.0.1:5010` y:

1. entra en el experimento `ejercicio-01`: los 11 runs, con sus parámetros y métricas en columnas;
2. marca los cinco runs del paso 2 y pulsa **Compare**: el gráfico de `C` frente a la métrica enseña dónde se rompe el modelo;
3. abre el run `pliegues` y mira la métrica `pliegue` como curva;
4. abre `con datos`: en **Artifacts**, los dos archivos; en **Datasets used**, `medidas`;
5. abre `autolog` y despliega sus runs hijos.

Para pararlo, `Ctrl+C`. Para terminar, registra un run tuyo con `C=0.3`, ordénalos otra vez con `search_runs` y comprueba dónde queda.

## 🧯 Si algo sale mal

| Síntoma | Qué hacer |
|---|---|
| Mensajes `INFO mlflow...` y avisos `FutureWarning` mezclados con tu salida | Van a la salida de errores. Ejecuta con `2> mlflow.log` |
| `MlflowException: ... params.C = 0.1` | Los parámetros son texto: `params.C = '0.1'` |
| La tabla del paso 2 tiene más runs | Has quitado el borrado de `mlflow.db` del principio: cada ejecución añade runs |
| `mlflow ui` dice `Address already in use` | Otro programa usa el puerto: `--port 5020` |
| La interfaz web está vacía | Ejecutaste `mlflow ui` en otra carpeta, o sin `--backend-store-uri`: tiene que leer el mismo `mlflow.db` |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [05 · MLOps en tu Observatorio](../../1-teoria/05-mlops-en-tu-observatorio.md) | **Ejercicio 01 · Experimentos con MLflow** | [Ejercicio 02 · El registro de modelos](../ejercicio-02-registro-de-modelos/README.md) |
