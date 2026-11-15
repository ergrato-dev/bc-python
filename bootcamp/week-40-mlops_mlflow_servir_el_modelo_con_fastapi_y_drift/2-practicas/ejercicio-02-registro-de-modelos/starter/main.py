"""Ejercicio 02 · El registro de modelos: firma, versiones, alias y un formato seguro.

Ejecuta `uv run python main.py` después de cada paso y compara con el README.
"""

import logging
import os
import pickle
import shutil
from pathlib import Path

import mlflow
import numpy as np
import pandas as pd
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException
from mlflow.models import infer_signature
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

CENTERS = {"Norte": 6.0, "Oeste": 15.0, "Sur": 25.0, "Este": 40.0, "Centro": 60.0}
NAME = "estaciones-nivel"

# Sin los mensajes de cada registro ni las barras de progreso: la salida, la del README.
logging.getLogger("mlflow").setLevel(logging.WARNING)
os.environ["MLFLOW_ENABLE_ARTIFACTS_PROGRESS_BAR"] = "false"


def measurements(rows: int, seed: int) -> pd.DataFrame:
    """La etiqueta y la hora de cada medida, y su nivel."""
    rng = np.random.default_rng(seed)
    labels = rng.choice(list(CENTERS), size=rows)
    values = rng.normal([CENTERS[label] for label in labels], 6.0)
    levels = np.where(values < 10, "bajo", np.where(values < 50, "medio", "alto"))
    hours = rng.integers(0, 24, size=rows).astype("float64")
    return pd.DataFrame({"etiqueta": labels, "hora": hours, "nivel": levels})


def fit(frame: pd.DataFrame, strength: float) -> Pipeline:
    """La etiqueta en one-hot y la hora escalada, con una regresión logística."""
    prepare = ColumnTransformer(
        [
            ("etiqueta", OneHotEncoder(handle_unknown="ignore"), ["etiqueta"]),
            ("hora", StandardScaler(), ["hora"]),
        ]
    )
    pipeline = Pipeline([("prepare", prepare), ("model", LogisticRegression(C=strength))])
    return pipeline.fit(frame[["etiqueta", "hora"]], frame["nivel"])


Path("mlflow.db").unlink(missing_ok=True)
shutil.rmtree("mlruns", ignore_errors=True)
mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("ejercicio-02")
client = MlflowClient()

frame = measurements(600, seed=2)
x = frame[["etiqueta", "hora"]]
print("Ejercicio 02 · El registro de modelos")

# ============================================
# PASO 1: Guardar un modelo
# ============================================
# Descomenta las siguientes líneas:

# pipeline = fit(frame, 1.0)
# with mlflow.start_run(run_name="v1"):
#     info = mlflow.sklearn.log_model(
#         pipeline,
#         name="modelo",
#         signature=infer_signature(x, pipeline.predict(x)),
#         input_example=x.head(2),
#         pip_requirements=["scikit-learn==1.9.1", "skops==0.16.0"],
#     )

# folder = Path(mlflow.artifacts.download_artifacts(info.model_uri))
# print("archivos:", sorted(path.name for path in folder.iterdir()))
# print("sabores:", sorted(info.flavors))
# print("entradas:", info.signature.inputs.to_dict())
# print("salida:", info.signature.outputs.to_dict())
# print("requisitos:", (folder / "requirements.txt").read_text().split())

# ============================================
# PASO 2: La firma, al predecir
# ============================================
# Descomenta las siguientes líneas:

# model = mlflow.pyfunc.load_model(info.model_uri)
# new = pd.DataFrame({"etiqueta": ["Norte", "Centro"], "hora": [3.0, 15.0]})
# print("predice:", model.predict(new).tolist())
# for name, wrong in [
#     ("con la hora entera", new.astype({"hora": "int64"})),
#     ("sin la hora", new.drop(columns="hora")),
# ]:
#     try:
#         model.predict(wrong)
#     except MlflowException as problem:
#         print(f"{name}:", problem.message.split("Error: ")[-1].splitlines()[0])
# print(
#     "el modelo de scikit-learn, sin firma:",
#     pipeline.predict(new.astype({"hora": "int64"})).tolist(),
# )

# ============================================
# PASO 3: Registrar versiones
# ============================================
# Descomenta las siguientes líneas:

# first = mlflow.register_model(info.model_uri, NAME)
# with mlflow.start_run(run_name="v2"):
#     second_info = mlflow.sklearn.log_model(
#         fit(frame, 0.01),
#         name="modelo",
#         signature=info.signature,
#         pip_requirements=["scikit-learn==1.9.1", "skops==0.16.0"],
#         registered_model_name=NAME,
#     )
# client.update_model_version(NAME, "2", description="C=0.01: más regularizado")
# for version in client.search_model_versions(f"name = '{NAME}'", order_by=["version_number"]):
#     run_name = client.get_run(version.run_id).info.run_name
#     print(f"versión {version.version} · run {run_name} · {version.description or '-'}")
# print("la versión 1 viene de:", first.source == info.model_uri)

# ============================================
# PASO 4: Alias: desplegar y deshacer
# ============================================
# Descomenta las siguientes líneas:


# def production() -> str:
#     """Qué versión tiene el alias, y qué predice para Norte a las 3 y Centro a las 15."""
#     version = client.get_model_version_by_alias(NAME, "produccion").version
#     predicted = mlflow.pyfunc.load_model(f"models:/{NAME}@produccion").predict(new)
#     return f"produccion → versión {version}: {predicted.tolist()}"


# client.set_registered_model_alias(NAME, "produccion", "1")
# print(production())
# client.set_registered_model_alias(NAME, "produccion", "2")
# print(production())
# client.set_registered_model_alias(NAME, "produccion", "1")
# print("vuelta atrás:", production())
# print("alias:", client.get_registered_model(NAME).aliases)

# ============================================
# PASO 5: pickle o skops
# ============================================
# Descomenta las siguientes líneas:


# class Trap:
#     """Un objeto que, al cargarse con pickle, ejecuta lo que quiera quien lo creó."""

#     def __reduce__(self) -> tuple[object, tuple[str]]:
#         return print, ("¡pickle ha ejecutado código al cargar!",)


# pickle.loads(pickle.dumps(Trap()))

# import skops.io  # noqa: E402
# from sklearn.preprocessing import FunctionTransformer  # noqa: E402
# from skops.io.exceptions import UntrustedTypesFoundException  # noqa: E402

# skops.io.dump(pipeline, "modelo.skops")
# print("el pipeline · tipos sin aprobar:", skops.io.get_untrusted_types(file="modelo.skops"))
# print("se carga:", skops.io.load("modelo.skops").predict(new).tolist())
# skops.io.dump(FunctionTransformer(print), "trampa.skops")
# print("la trampa · tipos sin aprobar:", skops.io.get_untrusted_types(file="trampa.skops"))
# try:
#     skops.io.load("trampa.skops")
# except UntrustedTypesFoundException as problem:
#     print("skops no la carga:", problem)
