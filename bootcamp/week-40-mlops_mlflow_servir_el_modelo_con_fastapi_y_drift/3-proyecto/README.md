# Proyecto — Observatorio, capa 39: el modelo del nivel, en producción

> Desde la semana 32, `ajustar` valida el modelo del nivel y te dice si gana a la referencia, y ahí termina. Esta semana el modelo sigue vivo después: `entrenar` lo registra en MLflow con la huella de los datos, sus parámetros, su métrica y un perfil de los datos, y solo lo pasa a producción si cumple una regla escrita. Tu API lo sirve en `POST /predict`. Y `deriva` compara medidas nuevas con el perfil, y sale con código 1 cuando ya no se parecen. MLflow corre como un servicio más de tu `compose.yaml`; los tests no lo necesitan.

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Declara el uso de IA.** Tu entrega incluye un archivo `USO-IA.md`, también si no usaste IA. Sin él
> no se evalúa. Copia la [plantilla](../../../docs/plantillas/USO-IA.md) y lee la [política de uso de IA](../../../docs/uso-de-ia.md).
<!-- uso-ia:fin -->

## Qué construyes

```
$ uv run observatorio entrenar entrenamiento.csv
🏃 View run legendary-cub-533 at: http://127.0.0.1:5010/#/experiments/1/runs/a80016f5d955409dbd520287f66df016
🧪 View experiment at: http://127.0.0.1:5010/#/experiments/1
entrenamiento.csv: 2000 medidas · sha256: 05a35abf92b44cf24a15f3455b2aa8b5c620023757851ba7eb61e7c7b3e1f019
exactitud equilibrada: 0.893 (referencia 0.333) con C=0.01, media de 5 pliegues
run a80016f5d955409dbd520287f66df016 · observatorio-nivel versión 1
en produccion: es la primera versión que pasa la puerta

$ uv run observatorio deriva nuevas.csv
nuevas.csv: 500 medidas · frente a observatorio-nivel versión 1, entrenada con 2000
     Deriva (PSI)
┏━━━━━━━━━━┳━━━━━━━┳━━━━━━━━┓
┃ Columna  ┃   PSI ┃ Deriva ┃
┡━━━━━━━━━━╇━━━━━━━╇━━━━━━━━┩
│ etiqueta │ 0.295 │ grave  │
│ valor    │ 1.478 │ grave  │
└──────────┴───────┴────────┘
error: deriva grave en etiqueta, valor: revisa los datos y reentrena

$ curl -s -X POST 127.0.0.1:8000/predict -H 'content-type: application/json' \
  -d '{"measurements": [{"label": "Norte", "position": 0}, {"label": "Centro", "position": 1}]}'
{"version":"1","levels":["bajo","alto"]}
```

Las dos primeras líneas de `entrenar` las escribe MLflow: son los enlaces al run en la interfaz web.

| Pieza | Qué hace |
|---|---|
| `core/mlops.py` | `profile` resume los datos de entrenamiento; `psi` y `drift` comparan con ellos medidas nuevas. `train` valida, ajusta y registra el modelo, y `gate` decide si pasa a producción. `serving` carga la versión de producción con su perfil |
| `entrenar INSTANTANEA` | Entrena y registra; dice el run, la versión y si pasa a `produccion`, y por qué |
| `deriva INSTANTANEA` | El PSI de la etiqueta y del valor frente a la versión en producción; código 1 si alguno es grave |
| `POST /predict` | El nivel de cada medida, con la versión de producción, cargada al arrancar la API |
| `mlflow` y `mlflow-db` | El servidor de MLflow en `127.0.0.1:5010` y su PostgreSQL |

Dos dependencias nuevas: `mlflow-skinny`, el cliente de MLflow, y `skops`, el formato seguro en el que MLflow guarda los modelos de scikit-learn.

```
entrenamiento.csv                 # nuevo: viene en el starter, la instantánea de ejemplo
nuevas.csv                        # nuevo: viene en el starter, medidas que derivan
scripts/generar_instantaneas.py   # nuevo: viene en el starter, genera las dos
.env.example                      # modificado: OBSERVATORIO_MLFLOW_URI
.pre-commit-config.yaml           # modificado: uv.lock, fuera del límite de tamaño
Dockerfile                        # modificado: la etapa mlflow
compose.yaml                      # modificado: mlflow, mlflow-db y las imágenes week-40
src/observatorio/
├── settings.py                   # modificado: mlflow_uri
├── api.py                        # modificado: POST /predict
├── cli.py                        # modificado: entrenar y deriva
└── core/
    └── mlops.py                  # nuevo: sin reexportar en core/__init__.py
tests/
├── test_mlops.py                 # nuevo: los tests del bootcamp
├── test_my_mlops.py              # nuevo: los tuyos
├── test_api.py                   # modificado: /predict en el esquema OpenAPI
├── test_delivery.py              # modificado: la etapa mlflow y las imágenes week-40
├── test_notebook.py              # modificado: la imagen week-40-notebook
└── test_package.py               # modificado: mlflow-skinny y skops fijadas, la versión 0.40.0
pyproject.toml                    # modificado: dependencias, el grupo mlflow y la versión
uv.lock                           # modificado
```

## Dónde trabajas

En **tu repositorio** `python-<nombre>-<apellido>`, en una rama nueva `week-40`. El `starter/` trae la capa 38 resuelta: `core/agent.py` y los comandos `agente` y `mcp`. **Tú** escribes `mlops.py`, los dos comandos, la ruta y los servicios.

## Pasos

### 1. Rama de la semana

Comprueba que el *pull request* `week-39` está fusionado en `main` y que su CI está en verde. Después:

```bash
cd ~/proyectos/python-<nombre>-<apellido>
git switch main
git pull
git switch -c week-40
```

### 2. Copia los archivos nuevos

```bash
STARTER=<ruta-al-bootcamp>/bootcamp/week-40-mlops_mlflow_servir_el_modelo_con_fastapi_y_drift/3-proyecto/starter
cp $STARTER/tests/test_mlops.py $STARTER/tests/test_my_mlops.py tests/
cp $STARTER/tests/test_api.py $STARTER/tests/test_delivery.py $STARTER/tests/test_notebook.py $STARTER/tests/test_package.py tests/
cp $STARTER/entrenamiento.csv $STARTER/nuevas.csv .
cp $STARTER/scripts/generar_instantaneas.py scripts/
git status --short
```

- **Nuevos:**
  - `test_mlops.py`, con 64 tests;
  - `test_my_mlops.py`, con un ejemplo;
  - `entrenamiento.csv` y `nuevas.csv`, y el script que las genera.
- **Modificados:**
  - `test_api.py` espera `/predict` en el esquema OpenAPI;
  - `test_delivery.py` espera la etapa `mlflow` del `Dockerfile` y las imágenes `week-40`;
  - `test_notebook.py`, la imagen `week-40-notebook`;
  - `test_package.py`, `mlflow-skinny==3.17.2`, `skops==0.16.0` y la versión `0.40.0`.

`entrenamiento.csv` tiene 2000 medidas en las que la etiqueta dice mucho del nivel: con tu instantánea de la semana 29, el modelo quizá no gane a la referencia, y no verías la puerta abrirse. `nuevas.csv` tiene el triple de Centro y los valores 10 unidades más altos. Cambia `CENTERS` en el script por las etiquetas de tu dominio y genera las tuyas: `uv run python scripts/generar_instantaneas.py`.

### 3. Tests en rojo

```bash
docker compose up -d --wait db
uv run pytest -q
```

```
E   ModuleNotFoundError: No module named 'mlflow'
...
!!!!!!!!!!!!!!!!!!! Interrupted: 2 errors during collection !!!!!!!!!!!!!!!!!!!!
```

Antes de seguir, lee `test_mlops.py`. Fíjate en:

- `store(folder)`: un MLflow vacío en una carpeta temporal, con SQLite para los runs y una carpeta para los artefactos. Ningún test necesita el servidor;
- la fixture `history`, con `scope="module"`: entrena cuatro veces, una sola vez para todo el archivo, y muchos tests leen de ella. Cada entrenamiento tarda segundos;
- `signal()`, `blurred()` y `noise()`: datos con señal, con menos señal y sin señal. Con ellos se prueban los tres caminos de la puerta;
- `NOBODY` y `no_retries`: un MLflow que no existe, para probar los errores sin esperar minutos;
- `served_client`: la API con el MLflow de `history`, sin PostgreSQL: `/predict` no toca la base.

### 4. Las dependencias

```bash
uv add mlflow-skinny==3.17.2 skops==0.16.0
```

`mlflow-skinny` es el cliente de MLflow: registrar, buscar, guardar y cargar modelos. El paquete `mlflow` completo trae además el servidor y la interfaz web, con Flask, pyarrow y docenas más: no los necesitas en tu imagen. `skops` es el formato en el que MLflow 3 guarda los modelos de scikit-learn (teoría 03).

Como en la semana 39, mira si alguna dependencia nueva tiene menos de dos semanas. Con el lock del bootcamp, del 14 de noviembre de 2026, cuatro las tenían:

```bash
uv lock --upgrade-package cachetools==7.2.7 --upgrade-package databricks-sdk==0.158.0 \
  --upgrade-package google-auth==2.62.0 --upgrade-package sqlparse==0.6.0
```

Si haces esto más tarde, quizá no haga falta, o hagan falta otras: comprueba la fecha de cada versión nueva en PyPI. Después, en `pyproject.toml`, el grupo del servidor, después del grupo `notebook`:

```toml
# El servidor de MLflow de compose.yaml, con su interfaz web: solo para la imagen de la
# etapa `mlflow` del Dockerfile. Tu proyecto solo necesita el cliente, mlflow-skinny.
mlflow = [
    "mlflow==3.17.2",
    "psycopg[binary]==3.3.6",
]
```

```bash
uv lock
uv lock --upgrade-package graphql-core==3.2.13 --upgrade-package huey==3.5.3
```

`uv sync` no instala el grupo: solo lo usa la imagen del servidor. Pero va en `uv.lock`, con todas sus versiones fijadas, y la imagen es reproducible.

Con el grupo, `uv.lock` pasa de 500 KB, y el gancho `check-added-large-files` de la semana 21 no te dejaría hacer el commit. El lock lo escribe uv, no tú: exclúyelo del gancho en `.pre-commit-config.yaml`, y el límite sigue valiendo para los demás archivos:

```yaml
      - id: check-added-large-files
        # uv.lock crece con cada dependencia (con MLflow pasa de 500 KB) y lo escribe uv,
        # no tú: el límite es para los demás archivos.
        exclude: ^uv\.lock$
```

### 5. El perfil y la deriva

Crea `src/observatorio/core/mlops.py`:

```python
"""El ciclo de vida del modelo del nivel: entrenar, registrar en MLflow, servir y vigilar.

Qué: train valida el modelo del nivel por pliegues, lo ajusta con todas las medidas y lo
registra en MLflow con sus parámetros, sus métricas, la huella de la instantánea y un perfil
de los datos; solo lo promueve al alias de producción si pasa la puerta. serving carga el
modelo de producción y su perfil, y drift compara el perfil con medidas nuevas (PSI).
Para qué: un modelo que vive fuera de un notebook necesita saber de dónde salió (qué datos,
qué parámetros, qué resultado), quién decide que sustituye al anterior, y cuándo los datos
que recibe ya no se parecen a los de su entrenamiento.
Impacto: importa MLflow, pandas y scikit-learn: core/__init__.py no lo reexporta, y la CLI
y la API lo importan solo cuando lo usan.
"""

import logging
import os
from dataclasses import dataclass
from importlib import metadata
from statistics import mean
from typing import Any

import mlflow
import numpy as np
import pandas as pd
import sklearn
from mlflow import MlflowClient
from mlflow.entities.model_registry import ModelVersion
from mlflow.models import infer_signature
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from observatorio.core import validation
from observatorio.core.validation import INPUTS, ordered, prepare

# Los avisos de MLflow sí; sus mensajes de cada registro y sus barras de progreso, no:
# ensucian la salida de la CLI.
logging.getLogger("mlflow").setLevel(logging.WARNING)
os.environ.setdefault("MLFLOW_ENABLE_ARTIFACTS_PROGRESS_BAR", "false")
# Si el servidor de MLflow no contesta, error en segundos y no en minutos: por defecto,
# MLflow reintenta 7 veces cada vez más despacio, con 120 s de plazo.
os.environ.setdefault("MLFLOW_HTTP_REQUEST_MAX_RETRIES", "2")
os.environ.setdefault("MLFLOW_HTTP_REQUEST_TIMEOUT", "10")

EXPERIMENT = "observatorio"
NAME = "observatorio-nivel"
# El alias que sirve la API. Moverlo es desplegar; moverlo atrás, deshacer el despliegue.
ALIAS = "produccion"
METRIC = "exactitud_equilibrada"
REFERENCE = "referencia.json"
BINS = 10
# Lo que necesita quien cargue el modelo, con las versiones de uv.lock.
REQUIREMENTS = [f"scikit-learn=={sklearn.__version__}", f"skops=={metadata.version('skops')}"]
# Umbrales habituales del PSI: por debajo de 0.1 los datos son estables; de 0.25 en
# adelante, la deriva es grave.
MODERATE = 0.1
SEVERE = 0.25
# Una proporción de 0 haría infinito el logaritmo del PSI: se cuenta como casi 0.
EPSILON = 1e-4


@dataclass(frozen=True)
class Drift:
    """El PSI de una columna entre el perfil del entrenamiento y unas medidas nuevas."""

    column: str
    psi: float

    @property
    def level(self) -> str:
        if self.psi < MODERATE:
            return "estable"
        return "moderada" if self.psi < SEVERE else "grave"


def measured(frame: pd.DataFrame) -> pd.DataFrame:
    """Las medidas con valor. Lanza ValueError si faltan columnas o si no hay ninguna."""
    missing = {"etiqueta", "valor"} - set(frame.columns)
    if missing:
        raise ValueError(f"a la instantánea le faltan las columnas {', '.join(sorted(missing))}")
    rows = frame[frame["valor"].notna()]
    if rows.empty:
        raise ValueError("la instantánea no tiene ninguna medida con valor")
    return rows


def profile(frame: pd.DataFrame) -> dict[str, Any]:
    """Lo que hay que recordar de los datos de entrenamiento para compararlos después: la
    proporción de cada etiqueta y los bordes de los deciles del valor, con su proporción."""
    rows = measured(frame)
    values = rows["valor"].to_numpy()
    # unique: con muchos valores repetidos, dos deciles pueden caer en el mismo borde.
    edges = np.unique(np.quantile(values, np.linspace(0, 1, BINS + 1)))
    counts, _ = np.histogram(values, edges)
    labels = rows["etiqueta"].value_counts(normalize=True).sort_index()
    return {
        "filas": len(rows),
        "etiquetas": {str(label): float(share) for label, share in labels.items()},
        "bordes": edges.tolist(),
        "valor": (counts / len(values)).tolist(),
    }


def psi(expected: np.ndarray, actual: np.ndarray) -> float:
    """El índice de estabilidad de la población: 0 si las proporciones coinciden, y más
    cuanto más se separan."""
    expected = np.clip(expected, EPSILON, None)
    actual = np.clip(actual, EPSILON, None)
    return float(np.sum((actual - expected) * np.log(actual / expected)))


def drift(reference: dict[str, Any], frame: pd.DataFrame) -> tuple[Drift, Drift]:
    """El PSI de la etiqueta y del valor de unas medidas nuevas frente al perfil.

    Una etiqueta que el entrenamiento no vio cuenta como deriva; un valor fuera de los
    bordes cae en el primer o el último decil.
    """
    rows = measured(frame)
    shares = rows["etiqueta"].value_counts(normalize=True)
    known: dict[str, float] = reference["etiquetas"]
    labels = sorted(set(known) | {str(label) for label in shares.index})
    expected = np.array([known.get(label, 0.0) for label in labels])
    actual = np.array([float(shares.get(label, 0.0)) for label in labels])
    edges = np.array(reference["bordes"])
    values = np.clip(rows["valor"].to_numpy(), edges[0], edges[-1])
    counts, _ = np.histogram(values, edges)
    return (
        Drift("etiqueta", psi(expected, actual)),
        Drift("valor", psi(np.array(reference["valor"]), counts / len(values))),
    )
```

- **Las variables de entorno** van con `setdefault`: si tú pones otro valor, manda el tuyo. MLflow las lee al hacer cada petición, no al importarse.
- **`profile`** es un diccionario de tipos de JSON (`float(...)`, `.tolist()`): se guarda como artefacto con `log_dict`, y un `np.float64` no se puede escribir en JSON.
- **`drift`** usa la **unión** de las etiquetas: una que solo está en las medidas nuevas cuenta con proporción 0 en el entrenamiento, y sale grave. Los valores fuera de los bordes se recortan con `np.clip`: si no, `np.histogram` los ignoraría y la deriva más fuerte sería invisible.
- **`measured`** solo pide la etiqueta y el valor. Para comparar no hace falta el nivel ni la carga.

Con esto pasan los tests de `psi`, `Drift`, `profile` y `drift`:

```bash
uv run pytest -q tests/test_mlops.py -k "psi or level or profile or drift" -p no:randomly
```

### 6. Entrenar, la puerta y servir

Añade a `mlops.py`, después de `EPSILON`, las dos dataclasses de los resultados:

```python
@dataclass(frozen=True)
class Training:
    """Un entrenamiento registrado: su run, su versión y si pasó la puerta."""

    run_id: str
    version: str
    metric: float
    baseline: float
    params: dict[str, float]
    promoted: bool
    reason: str


@dataclass(frozen=True)
class Served:
    """El modelo de producción, ya cargado, con la versión y el perfil de sus datos."""

    version: str
    model: Pipeline
    reference: dict[str, Any]
```

Y al final del archivo:

```python
def champion(client: MlflowClient) -> ModelVersion | None:
    """La versión con el alias de producción, o None si todavía no hay ninguna."""
    # Buscar en vez de pedir: pedir un modelo o un alias que no existen es una excepción,
    # con un código distinto en cada caso.
    for model in client.search_registered_models(filter_string=f"name = '{NAME}'"):
        if ALIAS in model.aliases:
            return client.get_model_version(NAME, model.aliases[ALIAS])
    return None


def gate(
    client: MlflowClient, result: validation.CrossValidation, metric: float
) -> tuple[bool, str]:
    """La puerta: gana a la referencia en todos los pliegues y no empeora la producción."""
    if not result.improves:
        return False, f"no gana a la referencia en todos los pliegues ({sum(result.beats)})"
    current = champion(client)
    if current is None:
        return True, "es la primera versión que pasa la puerta"
    best = client.get_run(str(current.run_id)).data.metrics[METRIC]
    if metric < best:
        return False, f"empeora la versión {current.version} ({metric:.3f} < {best:.3f})"
    return True, f"iguala o mejora la versión {current.version} ({metric:.3f} ≥ {best:.3f})"


def train(frame: pd.DataFrame, digest: str, tracking: str, n_splits: int = 5) -> Training:
    """Valida, ajusta y registra el modelo del nivel; lo promueve si pasa la puerta.

    Cada llamada crea una versión en el registro, pase o no: así queda constancia de los
    modelos que se descartaron y de por qué.
    """
    result = validation.validate(frame, "nivel", n_splits)
    rows = ordered(frame)
    # La posición como decimal: en el esquema del modelo, un entero no admite huecos.
    x, y = rows[INPUTS].astype({"posicion": "float64"}), rows["nivel"]
    model = LogisticRegression(C=result.params["C"])
    pipeline = Pipeline([("prepare", prepare()), ("model", model)]).fit(x, y)
    metric, baseline = mean(result.model), mean(result.baseline)
    mlflow.set_tracking_uri(tracking)
    mlflow.set_experiment(EXPERIMENT)
    client = MlflowClient(tracking)
    with mlflow.start_run() as run:
        mlflow.set_tag("sha256", digest)
        mlflow.log_params({"C": result.params["C"], "pliegues": n_splits, "filas": len(rows)})
        mlflow.log_metrics({METRIC: metric, "referencia": baseline})
        mlflow.log_dict(profile(frame), REFERENCE)
        info = mlflow.sklearn.log_model(
            pipeline,
            name="modelo",
            signature=infer_signature(x, pipeline.predict(x)),
            input_example=x.head(3),
            registered_model_name=NAME,
            # Sin esta lista, MLflow deduce las dependencias del entorno entero: tarda
            # segundos y apunta paquetes que el modelo no usa.
            pip_requirements=REQUIREMENTS,
        )
    version = str(info.registered_model_version)
    promoted, reason = gate(client, result, metric)
    client.set_model_version_tag(NAME, version, "puerta", reason)
    if promoted:
        client.set_registered_model_alias(NAME, ALIAS, version)
    return Training(run.info.run_id, version, metric, baseline, result.params, promoted, reason)


def serving(tracking: str) -> Served:
    """El modelo de producción y su perfil. Lanza LookupError si no hay ninguno."""
    client = MlflowClient(tracking)
    current = champion(client)
    if current is None:
        raise LookupError("no hay ningún modelo en producción: ejecuta `observatorio entrenar`")
    mlflow.set_tracking_uri(tracking)
    # Por número de versión, no por alias: si el alias se mueve mientras tanto, el modelo y
    # su perfil siguen siendo de la misma versión.
    model = mlflow.sklearn.load_model(f"models:/{NAME}/{current.version}")
    reference = mlflow.artifacts.load_dict(f"runs:/{current.run_id}/{REFERENCE}")
    # str: según el almacén, MLflow da el número de versión como texto o como entero.
    return Served(str(current.version), model, reference)
```

Lo que reutiliza y lo que decide:

- **La métrica es la de la semana 32.** `validation.validate` mide el modelo con validación anidada y la referencia en los mismos pliegues; `train` registra sus medias. El modelo que se guarda se ajusta después con **todas** las medidas y la `C` elegida: la validación dice cómo de bueno es; el ajuste final es el que se usa.
- **`champion` busca, no pide.** `get_model_version_by_alias` lanza una excepción si el modelo o el alias no existen, con códigos distintos según el almacén. `search_registered_models` devuelve una lista vacía.
- **La puerta se consulta después de registrar.** La versión nueva ya existe, pero el alias aún apunta a la anterior: `champion` devuelve la de producción, que es con la que hay que comparar.
- **`str(current.version)`**: con SQLite, MLflow da el número como entero; por HTTP, como texto. Un test lo comprueba.

```bash
uv run pytest -q tests/test_mlops.py -p no:randomly
```

Pasan los de `train`, `gate`, `champion` y `serving`. Fallan los de los comandos y la API.

### 7. Los comandos

En `settings.py`, después de `database_url`:

```python
    # Dónde está MLflow: la URL de su servidor (http://127.0.0.1:5010 con compose.yaml).
    mlflow_uri: str | None = None
```

Y actualiza su docstring: «OBSERVATORIO_TOKEN, _TIMEOUT, _RETRIES, _DATABASE_URL y _MLFLOW_URI». En `.env.example` y en tu `.env`:

```
# El servidor de MLflow de `docker compose up -d --wait mlflow`.
OBSERVATORIO_MLFLOW_URI=http://127.0.0.1:5010
```

En `cli.py`, después de `mcp`:

```python
def mlflow_uri() -> str:
    """La URL de OBSERVATORIO_MLFLOW_URI; si falta, sale con código 2."""
    uri = read_settings().mlflow_uri
    if uri is None:
        raise fail("falta OBSERVATORIO_MLFLOW_URI (en el entorno o en .env)", 2)
    return uri


@app.command()
def entrenar(
    instantanea: Annotated[
        Path, typer.Argument(metavar="INSTANTANEA", help="El CSV que escribió `extraer`.")
    ],
    huella: Annotated[
        str | None, typer.Option(help="La huella SHA-256 que debe tener la instantánea.")
    ] = None,
    pliegues: Annotated[int, typer.Option(min=2, max=10, help="En cuántas partes se reparte.")] = 5,
) -> None:
    """Entrena el modelo del nivel, lo registra en MLflow y lo pasa a producción si pasa la
    puerta.

    Lee OBSERVATORIO_MLFLOW_URI del entorno o de .env.
    """
    uri = mlflow_uri()
    # Importar aquí: MLflow y scikit-learn tardan en cargarse, y el resto de comandos no los usa.
    from mlflow.exceptions import MlflowException

    from observatorio.core import findings, mlops

    try:
        frame, digest = findings.read_snapshot(instantanea, huella)
        training = mlops.train(frame, digest, uri, pliegues)
    except OSError as problem:
        raise fail(f"no se puede leer {instantanea}: {problem}", 2) from problem
    except ValueError as problem:
        raise fail(str(problem), 1) from problem
    except MlflowException:
        raise fail(f"no se pudo registrar el modelo en MLflow ({uri})", 2) from None
    params = ", ".join(f"{name}={value:g}" for name, value in training.params.items())
    out.print(f"{instantanea.name}: {len(frame)} medidas · sha256: {digest}")
    out.print(
        f"exactitud equilibrada: {training.metric:.3f} (referencia {training.baseline:.3f})"
        f" con {params}, media de {pliegues} pliegues"
    )
    out.print(f"run {training.run_id} · {mlops.NAME} versión {training.version}")
    verdict = f"en {mlops.ALIAS}" if training.promoted else f"no pasa a {mlops.ALIAS}"
    out.print(f"{verdict}: {training.reason}")


@app.command()
def deriva(
    instantanea: Annotated[
        Path, typer.Argument(metavar="INSTANTANEA", help="El CSV de las medidas nuevas.")
    ],
    huella: Annotated[
        str | None, typer.Option(help="La huella SHA-256 que debe tener la instantánea.")
    ] = None,
) -> None:
    """Compara unas medidas nuevas con las del entrenamiento del modelo en producción.

    Sale con código 1 si alguna columna tiene deriva grave. Lee OBSERVATORIO_MLFLOW_URI.
    """
    uri = mlflow_uri()
    from mlflow.exceptions import MlflowException

    from observatorio.core import findings, mlops

    try:
        frame, _ = findings.read_snapshot(instantanea, huella)
        served = mlops.serving(uri)
        drifts = mlops.drift(served.reference, frame)
    except OSError as problem:
        raise fail(f"no se puede leer {instantanea}: {problem}", 2) from problem
    except (LookupError, ValueError) as problem:
        raise fail(str(problem), 1) from problem
    except MlflowException:
        raise fail(f"no se pudo leer el modelo de MLflow ({uri})", 2) from None
    out.print(
        f"{instantanea.name}: {len(frame)} medidas · frente a {mlops.NAME} versión"
        f" {served.version}, entrenada con {served.reference['filas']}"
    )
    table = Table(title="Deriva (PSI)")
    table.add_column("Columna")
    table.add_column("PSI", justify="right")
    table.add_column("Deriva")
    for result in drifts:
        table.add_row(result.column, f"{result.psi:.3f}", result.level)
    out.print(table)
    severe = [result.column for result in drifts if result.level == "grave"]
    if severe:
        raise fail(f"deriva grave en {', '.join(severe)}: revisa los datos y reentrena", 1)
    out.print("sin deriva grave")
```

- **Los códigos de salida** siguen la regla del Observatorio: 2 si falta algo para empezar (la URL, el archivo, el servidor); 1 si los datos no permiten responder, o si la respuesta es «hay deriva grave».
- **`deriva` sale con 1** cuando hay deriva grave: un programador de tareas o una CI saben que algo va mal sin leer la tabla.
- **`MlflowException`, sin su texto.** Con un servidor caído, el mensaje de MLflow es una traza de `urllib3` de veinte líneas. La URL basta para saber qué mirar.

Actualiza el docstring del módulo: «treinta y cinco comandos», con `entrenar` y `deriva` después de `mcp`.

### 8. La ruta `/predict`

En `api.py`, añade `import logging` y `from pandas import DataFrame` a los imports, y estos modelos antes de `Health`:

```python
class Point(BaseModel):
    """Una medida en el cuerpo de POST /predict: lo que el modelo usa para predecir."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    label: Annotated[str, Field(min_length=1, max_length=100)]
    position: Annotated[int, Field(ge=0)]


class PredictIn(BaseModel):
    """El cuerpo de POST /predict. Con un límite: cada medida es trabajo del servidor."""

    model_config = ConfigDict(extra="forbid")

    measurements: Annotated[list[Point], Field(min_length=1, max_length=1000)]


class Prediction(BaseModel):
    """La respuesta de POST /predict: la versión que predijo y un nivel por medida."""

    version: str
    levels: list[str]
```

La ruta, antes de `database_unavailable`:

```python
@router.post("/predict")
def predict(body: PredictIn, request: Request) -> Prediction:
    """El nivel de cada medida, con el modelo en producción de MLflow."""
    served = request.app.state.served
    if served is None:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "no hay modelo en producción")
    frame = DataFrame(
        {
            "etiqueta": [point.label for point in body.measurements],
            "posicion": [float(point.position) for point in body.measurements],
        }
    )
    levels = served.model.predict(frame)
    return Prediction(version=served.version, levels=[str(level) for level in levels])
```

Y `create_app`, con el modelo en el `lifespan`:

```python
def create_app(url: str, tracking: str | None = None) -> FastAPI:
    """La aplicación de la API, con su motor para `url`, abierto al arrancar y cerrado al
    parar, y el modelo en producción del MLflow de `tracking`, si lo hay."""

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.engine = make_engine(url)
        app.state.served = None
        if tracking is not None:
            # Importar aquí: sin MLflow configurado, la API ni siquiera carga MLflow.
            from mlflow.exceptions import MlflowException

            from observatorio.core import mlops

            # Una vez al arrancar: la API sirve esa versión hasta que se reinicia. Sin
            # modelo, o sin MLflow, las demás rutas siguen funcionando.
            try:
                app.state.served = mlops.serving(tracking)
            except (LookupError, MlflowException) as problem:
                logging.getLogger(__name__).warning("sin modelo para /predict: %s", problem)
        yield
        app.state.engine.dispose()
```

El resto de `create_app` no cambia. En `servir`, pasa la URL de MLflow, que puede faltar:

```python
    uvicorn.run(create_app(url, read_settings().mlflow_uri), host=host, port=puerto)
```

Y su docstring: «Lee OBSERVATORIO_DATABASE_URL y, para POST /predict, OBSERVATORIO_MLFLOW_URI.». Actualiza también el docstring de `api.py` con `/predict`.

- **Los nombres de la ruta, en inglés**, como `/loads` y `/stats`: `label` y `position`. Por dentro, el modelo recibe las columnas de su firma, `etiqueta` y `posicion` (decimal).
- **Una etiqueta que el modelo no vio** no es un error: el `OneHotEncoder(handle_unknown="ignore")` de la semana 32 le da una fila de ceros, y el modelo predice algo. Para eso está `deriva`.

```bash
uv run pytest -q
```

Ya solo fallan los tests de la versión, de las imágenes y de la etapa `mlflow` del `Dockerfile`: son del paso 9.

### 9. MLflow en Docker, versión e imágenes

En el `Dockerfile`, entre la etapa `notebook` y la de `runtime` (que sigue siendo la última):

```dockerfile
# Etapa 5: el servidor de MLflow de compose.yaml, con el grupo `mlflow` de uv.lock y nada
# del proyecto: ni tu código ni sus dependencias. Guarda los artefactos en /mlartifacts.
FROM python:3.14.10-slim-trixie@sha256:9aaa474097d094040649f2162a627c0049b408f52138d980916788d80f04802f AS mlflow
COPY --from=uv /uv /bin/
ENV UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH="/opt/venv/bin:$PATH"
WORKDIR /app
COPY pyproject.toml uv.lock .python-version README.md ./
RUN uv sync --locked --only-group mlflow --no-install-project --no-cache
# La carpeta, de este usuario: el volumen de compose.yaml se crea con su dueño.
RUN useradd --no-create-home --shell /usr/sbin/nologin --uid 10001 mlflow \
    && mkdir /mlartifacts \
    && chown 10001:10001 /mlartifacts
USER 10001:10001
EXPOSE 5010
```

Cambia el comentario de la etapa `runtime` a «Etapa 6, la última». En `compose.yaml`, actualiza el comentario del principio (seis servicios), añade a `api` la variable:

```yaml
      # Al arrancar, la API carga de aquí el modelo en producción para POST /predict. Sin
      # depends_on: si MLflow no está, la API arranca igual, y /predict contesta 503.
      OBSERVATORIO_MLFLOW_URI: http://mlflow:5010
```

y, antes de `notebook`, los dos servicios:

```yaml
  mlflow-db:
    # La base de MLflow, aparte de la tuya: MLflow crea sus propias tablas, y las de tu
    # Observatorio son de Alembic. La misma imagen que `db`, para no descargar otra.
    image: pgvector/pgvector:0.8.7-pg18-trixie@sha256:ab49524d18df7200b74ac9a475e1db6297fc1eb57da4c214c63d10ecc4b754fa
    environment:
      POSTGRES_USER: mlflow
      POSTGRES_PASSWORD: mlflow
      POSTGRES_DB: mlflow
    # Sin `ports`: solo el servidor de MLflow, dentro de la red de compose, habla con ella.
    volumes:
      - mlflowdata:/var/lib/postgresql
    healthcheck:
      test: ["CMD", "pg_isready", "-U", "mlflow", "-d", "mlflow"]
      interval: 2s
      timeout: 5s
      retries: 15

  mlflow:
    build:
      context: .
      target: mlflow
    image: local/observatorio:week-40-mlflow
    # Los runs y el registro, en mlflow-db; los artefactos (modelos, perfiles), en un
    # volumen. Los clientes suben y bajan los artefactos a través del servidor: ni tu
    # máquina ni la API necesitan acceso al volumen. --allowed-hosts: los nombres con
    # los que se le puede llamar; los demás, MLflow los rechaza.
    command:
      - mlflow
      - server
      - --host=0.0.0.0
      - --port=5010
      - --backend-store-uri=postgresql+psycopg://mlflow:mlflow@mlflow-db:5432/mlflow
      - --artifacts-destination=/mlartifacts
      - --allowed-hosts=localhost:5010,127.0.0.1:5010,mlflow:5010
    volumes:
      - mlartifacts:/mlartifacts
    # 5010 y no 5000, el puerto habitual de MLflow: en macOS, 5000 lo ocupa AirPlay.
    ports:
      - "127.0.0.1:5010:5010"
    depends_on:
      mlflow-db:
        condition: service_healthy
    healthcheck:
      test:
        - CMD
        - python
        - -c
        - "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5010/health')"
      interval: 2s
      timeout: 5s
      retries: 30
```

Al final, los dos volúmenes nuevos, `mlflowdata` y `mlartifacts`, junto a `pgdata`. Y como cada semana: `version = "0.40.0"` en `pyproject.toml`, y las imágenes `week-40-test`, `week-40` y `week-40-notebook`.

- **`--allowed-hosts`**: el servidor de MLflow 3 rechaza las peticiones cuyo `Host` no conoce, una defensa contra páginas web que intentan hablar con servicios de tu máquina. La API lo llama `mlflow:5010`; tú, `127.0.0.1:5010`.
- **El PostgreSQL de MLflow, aparte**: MLflow crea y migra sus tablas al arrancar. En la base de tu Observatorio, su `alembic_version` y la tuya chocarían.

```bash
uv run pytest -q
docker compose build app api mlflow
docker images local/observatorio
```

```
1668 passed
...
local/observatorio:week-40-mlflow   ...   1.38GB
local/observatorio:week-40          ...   2.72GB
local/observatorio:week-39          ...   2.62GB
```

`mlflow-skinny`, `skops` y sus dependencias añaden unos 100 MB a la imagen de la API. La del servidor es grande porque el paquete completo de MLflow trae pandas, scikit-learn, pyarrow y SciPy; no va a producción con tu API.

### 10. El ciclo entero

```bash
docker compose up -d --wait db mlflow
uv run observatorio entrenar entrenamiento.csv
uv run observatorio entrenar entrenamiento.csv
uv run observatorio deriva entrenamiento.csv
uv run observatorio deriva nuevas.csv; echo "código $?"
docker compose up -d --wait api
curl -s -X POST 127.0.0.1:8000/predict -H 'content-type: application/json' \
  -d '{"measurements": [{"label": "Norte", "position": 0}, {"label": "Centro", "position": 1}]}'
```

Lo que verás, y lo que significa:

- **El primer `entrenar`** crea la versión 1 y la pasa a `produccion`: no había ninguna.
- **El segundo** crea la versión 2, con la misma métrica: `iguala o mejora la versión 1`, y el alias pasa a la 2. Con tus datos de verdad, una versión peor diría `empeora la versión ...` y el alias no se movería.
- **`deriva entrenamiento.csv`**: PSI 0.000 en las dos columnas. Son los mismos datos.
- **`deriva nuevas.csv`**: grave en las dos, y código 1.
- **`/predict`** contesta con la versión 2.

Abre `http://127.0.0.1:5010`: en **Experiments** → `observatorio`, los dos runs con sus parámetros, métricas, la etiqueta `sha256` y, en **Artifacts**, `referencia.json` y el modelo. En **Models** → `observatorio-nivel`, las dos versiones, el alias y la etiqueta `puerta` de cada una.

**Deshaz el despliegue**: en la interfaz, mueve el alias `produccion` a la versión 1 (o con `MlflowClient().set_registered_model_alias(...)`, como en el ejercicio 02). Haz otra vez el `curl`: sigue contestando la 2. Después `docker compose restart api`, y otra vez: ahora contesta la 1.

Con **tus** datos: extrae una instantánea de tu base (`extraer`, semana 29), entrénala, y compara con `deriva` una instantánea de otra carga. Añade a `informe/README.md`, en **Siguientes pasos**, una línea con el resultado: si tu modelo pasó la puerta, y si tus cargas derivan entre sí.

### 11. Una prueba de mutación, y tus tests

Haz cada cambio **de uno en uno**. Después de cada uno, ejecuta `uv run pytest -x -q tests/test_mlops.py tests/test_my_mlops.py` y deshazlo con `git checkout <archivo>`:

| Archivo | Mutante | ¿Lo detectan? |
|---|---|---|
| `mlops.py` | `if self.psi < MODERATE:` por `if self.psi <= MODERATE:` | |
| `mlops.py` | `rows = frame[frame["valor"].notna()]` por `rows = frame` | |
| `mlops.py` | `labels = sorted(set(known) \| {...})` por `labels = sorted(set(known))` | |
| `mlops.py` | quitar el `np.clip` de `values` en `drift` | |
| `mlops.py` | `if ALIAS in model.aliases:` por `if model.aliases:` | |
| `mlops.py` | `if not result.improves:` por `if not any(result.beats):` | |
| `mlops.py` | `if metric < best:` por `if metric <= best:` | |
| `mlops.py` | borrar `mlflow.log_dict(profile(frame), REFERENCE)` | |
| `mlops.py` | `LogisticRegression(C=result.params["C"])` por `LogisticRegression()` | |
| `mlops.py` | cargar `models:/{NAME}/1` en `serving` | |
| `cli.py` | `if severe:` por `if False:` en `deriva` | |
| `api.py` | `Field(min_length=1, max_length=1000)` por `Field(min_length=1)` | |

Los doce mueren. Mira **qué** test mata cada uno. Dos preguntas para el *pull request*:

- Con `if metric <= best`, ¿qué versión estaría en producción después de entrenar dos veces con los mismos datos? ¿Es un error, o una regla distinta igual de válida?
- Sin la unión de etiquetas en `drift`, una estación nueva que envía el 30 % de las medidas, ¿qué PSI daría en la etiqueta? ¿Qué test lo detecta?

En el *bootcamp* se probaron 28 mutantes. Nueve sobrevivieron a la primera versión de los tests, y ocho pidieron un test nuevo. Por ejemplo, sin la unión de etiquetas, una etiqueta nueva solo se notaba si sustituía a otra: por eso `test_drift_detects_a_new_label` añade Oeste sin quitar nada. El noveno sigue vivo: quitar `signature=` no cambia nada, porque MLflow infiere la misma firma del `input_example`. Es un mutante **equivalente**. Un mutante que sobrevive no siempre es un test que falta: a veces el cambio no cambia nada. Hay que pensar cuál de las dos cosas es.

Después, en `tests/test_my_mlops.py`, sustituye el ejemplo por **al menos 6 tests** tuyos. Usa tus etiquetas y valores, y las funciones de `test_mlops.py` (`store`, `save`, `shifted`, `blurred`). Ideas:

- el perfil de tu instantánea tiene tus etiquetas, y sus proporciones suman 1;
- una estación nueva de tu dominio da deriva grave en la etiqueta;
- un desplazamiento pequeño de tus valores es estable, y uno grande es grave;
- `/predict` con tus etiquetas contesta un nivel por medida;
- entrenar con tus datos sin señal registra una versión y no la pasa a producción;
- mover el alias a la versión anterior hace que `serving` cargue esa versión.

Haz que cada uno falle una vez, con un mutante, antes de darlo por bueno. Al final, al menos 1673 tests en verde.

### 12. README y pull request

En el `README.md` de tu repositorio, añade una sección «MLOps» con tres cosas:

- qué hacen `entrenar`, `deriva` y `POST /predict`, y cuál es tu puerta;
- cómo arrancar MLflow (`docker compose up -d --wait mlflow`) y dónde ver los runs;
- cómo deshacer un despliegue.

Commits sugeridos, en este orden:

1. `test: add mlops tests`
2. `build: add mlflow-skinny and skops`
3. `feat: add data profile and drift`
4. `feat: train, register and promote the level model`
5. `feat: add entrenar and deriva commands`
6. `feat: serve the production model on post /predict`
7. `build: add mlflow server to compose`
8. `chore: bump version to 0.40.0`
9. `docs: add mlops results to the report`
10. `test: add my mlops tests`

```bash
git push -u origin week-40
gh pr create --fill
gh pr checks --watch
```

En GitHub, abre el *pull request* `week-40` → `main` con:

1. La salida de `uv run pre-commit run --all-files`, `uv run coverage report` y `uv run alembic check`, y la CI en verde.
2. Una salida de `entrenar` y otra de `deriva`, y tu lectura en tres frases:
   - ¿pasó tu modelo la puerta, y por qué?
   - ¿qué deriva encontraste en tus datos, y es un cambio real o un error de los datos?
   - ¿qué regla de la puerta cambiarías para tu dominio?
3. La tabla de mutantes del paso 11 y las respuestas a sus dos preguntas.

## 🧯 Si algo sale mal

| Síntoma | Qué hacer |
|---|---|
| `ModuleNotFoundError: No module named 'mlflow'` | Falta el paso 4: `uv add mlflow-skinny==3.17.2 skops==0.16.0` |
| `ModuleNotFoundError: No module named 'skops'` al entrenar | MLflow 3 guarda los modelos de scikit-learn con skops: añádelo |
| `error: no se pudo registrar el modelo en MLflow (http://127.0.0.1:5010)` | El servidor no está: `docker compose up -d --wait mlflow`, y `docker compose logs mlflow` si no arranca |
| `Bind for 127.0.0.1:5010 failed: port is already allocated` | Otro programa usa el puerto: cambia `5010` en `compose.yaml`, en `.env` y en `--allowed-hosts` |
| `Invalid Host header` en los registros del servidor | Lo llamas con un nombre que no está en `--allowed-hosts` |
| `/predict` contesta 503 con la API en Docker | La API arrancó antes de que hubiera una versión en producción, o antes que MLflow: `docker compose restart api` |
| `test_the_cli_and_the_api_load_mlflow_only_when_used` falla | `cli.py` o `api.py` importan `mlops` o `mlflow` fuera de una función |
| `Can not safely convert int64 to float64` | La posición llega entera al modelo: `astype({"posicion": "float64"})` al entrenar, `float(...)` en `/predict` |
| `test_dockerfile_stages` falla | La etapa `mlflow` tiene que ir antes de `runtime`, que sigue siendo la última |

## Entrega

1. Rama `week-40` con todo esto:
   - `core/mlops.py`, los comandos `entrenar` y `deriva` y la ruta `POST /predict`;
   - `mlflow-skinny==3.17.2` y `skops==0.16.0`, el grupo `mlflow`, las transitivas recientes bajadas en el lock;
   - los servicios `mlflow` y `mlflow-db`, las imágenes `week-40` y la versión `0.40.0`;
   - al menos 6 tests tuyos en `test_my_mlops.py`.
2. Todo en verde en tres sitios:
   - en tu máquina: `pre-commit run --all-files`, `pytest`, `coverage report` y `alembic check`;
   - en Docker: `docker compose run --rm app`;
   - en GitHub Actions.
3. `README.md` con la sección «MLOps», e `informe/README.md` con el resultado en **Siguientes pasos**.
4. *Pull request* `week-40` → `main` con lo que pide el paso 12.

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Ejercicio 04 · Detectar la deriva](../2-practicas/ejercicio-04-detectar-la-deriva/README.md) | **Proyecto** | [Semana 40](../README.md) |
