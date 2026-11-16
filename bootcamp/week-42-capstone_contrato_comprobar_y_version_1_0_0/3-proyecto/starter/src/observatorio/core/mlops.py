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
