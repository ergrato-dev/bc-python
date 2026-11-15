"""Ejercicio 03 · Servir un modelo con FastAPI: el modelo de producción detrás de HTTP.

Ejecuta `uv run python main.py` después de cada paso y compara con el README.
"""

import logging
import os
import shutil
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

import mlflow
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.testclient import TestClient
from mlflow import MlflowClient
from mlflow.models import infer_signature
from pydantic import BaseModel, ConfigDict, Field
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

CENTERS = {"Norte": 6.0, "Oeste": 15.0, "Sur": 25.0, "Este": 40.0, "Centro": 60.0}
NAME = "estaciones-nivel"
ALIAS = "produccion"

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


def register(strength: float) -> str:
    """Entrena con esa C, registra el modelo y devuelve el número de la versión nueva."""
    frame = measurements(600, seed=3)
    x = frame[["etiqueta", "hora"]]
    prepare = ColumnTransformer(
        [
            ("etiqueta", OneHotEncoder(handle_unknown="ignore"), ["etiqueta"]),
            ("hora", StandardScaler(), ["hora"]),
        ]
    )
    pipeline = Pipeline([("prepare", prepare), ("model", LogisticRegression(C=strength))])
    pipeline.fit(x, frame["nivel"])
    with mlflow.start_run():
        info = mlflow.sklearn.log_model(
            pipeline,
            name="modelo",
            signature=infer_signature(x, pipeline.predict(x)),
            pip_requirements=["scikit-learn==1.9.1", "skops==0.16.0"],
            registered_model_name=NAME,
        )
    return str(info.registered_model_version)


Path("mlflow.db").unlink(missing_ok=True)
shutil.rmtree("mlruns", ignore_errors=True)
mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("ejercicio-03")
client = MlflowClient()
print("Ejercicio 03 · Servir un modelo con FastAPI")
print("versión", register(1.0), "registrada")
client.set_registered_model_alias(NAME, ALIAS, "1")

# ============================================
# PASO 1: La API
# ============================================
# Descomenta las siguientes líneas:


# class Point(BaseModel):
#     """Una medida que predecir: lo que el modelo necesita, y nada más."""

#     model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

#     etiqueta: Annotated[str, Field(min_length=1, max_length=50)]
#     hora: Annotated[float, Field(ge=0, lt=24)]


# class PredictIn(BaseModel):
#     model_config = ConfigDict(extra="forbid")

#     medidas: Annotated[list[Point], Field(min_length=1, max_length=1000)]


# class Prediction(BaseModel):
#     version: str
#     niveles: list[str]


# def load() -> tuple[str | None, Pipeline | None]:
#     """La versión en producción y su modelo, o (None, None) si no hay ninguna."""
#     aliases = client.get_registered_model(NAME).aliases
#     if ALIAS not in aliases:
#         return None, None
#     version = str(aliases[ALIAS])
#     return version, mlflow.sklearn.load_model(f"models:/{NAME}/{version}")


# def create_app() -> FastAPI:
#     @asynccontextmanager
#     async def lifespan(app: FastAPI) -> AsyncIterator[None]:
#         # Una vez, al arrancar: cada petición usa el modelo ya cargado.
#         app.state.version, app.state.model = load()
#         yield

#     app = FastAPI(title="Estaciones", lifespan=lifespan)

#     @app.get("/health")
#     def health(request: Request) -> dict[str, str | None]:
#         return {"status": "ok", "version": request.app.state.version}

#     @app.post("/predict")
#     def predict(body: PredictIn, request: Request) -> Prediction:
#         if request.app.state.model is None:
#             raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "no hay modelo en producción")
#         frame = pd.DataFrame([point.model_dump() for point in body.medidas])
#         levels = request.app.state.model.predict(frame)
#         return Prediction(version=request.app.state.version, niveles=levels.tolist())

#     return app


# BODY = {"medidas": [{"etiqueta": "Norte", "hora": 3}, {"etiqueta": "Centro", "hora": 15}]}
# with TestClient(create_app()) as api:
#     print("GET /health →", api.get("/health").json())
#     response = api.post("/predict", json=BODY)
#     print("POST /predict →", response.status_code, response.json())

# ============================================
# PASO 2: Lo que no se acepta
# ============================================
# Descomenta las siguientes líneas:

# wrong = {
#     "hora 25": {"medidas": [{"etiqueta": "Norte", "hora": 25}]},
#     "sin etiqueta": {"medidas": [{"etiqueta": " ", "hora": 3}]},
#     "campo de más": {"medidas": [{"etiqueta": "Norte", "hora": 3, "valor": 7.5}]},
#     "1001 medidas": {"medidas": [{"etiqueta": "Norte", "hora": 3}] * 1001},
#     "sin medidas": {"medidas": []},
# }
# with TestClient(create_app()) as api:
#     for name, body in wrong.items():
#         response = api.post("/predict", json=body)
#         problem = response.json()["detail"][0]
#         print(f"{name}: {response.status_code} · {problem['type']} en {problem['loc'][1:]}")

# ============================================
# PASO 3: Sin modelo en producción
# ============================================
# Descomenta las siguientes líneas:

# client.delete_registered_model_alias(NAME, ALIAS)
# with TestClient(create_app()) as api:
#     print("GET /health →", api.get("/health").json())
#     response = api.post("/predict", json=BODY)
#     print("POST /predict →", response.status_code, response.json())
# client.set_registered_model_alias(NAME, ALIAS, "1")

# ============================================
# PASO 4: Desplegar una versión nueva
# ============================================
# Descomenta las siguientes líneas:

# with TestClient(create_app()) as running:
#     print("versión", register(0.01), "registrada")
#     client.set_registered_model_alias(NAME, ALIAS, "2")
#     print("la API que ya corría:", running.post("/predict", json=BODY).json())
#     with TestClient(create_app()) as restarted:
#         print("la API reiniciada:   ", restarted.post("/predict", json=BODY).json())
# client.set_registered_model_alias(NAME, ALIAS, "1")
# with TestClient(create_app()) as restarted:
#     print("vuelta atrás:        ", restarted.post("/predict", json=BODY).json())

# ============================================
# PASO 5: Una a una o por lotes
# ============================================
# Descomenta las siguientes líneas:

# points = [{"etiqueta": label, "hora": 12} for label in list(CENTERS) * 40]
# with TestClient(create_app()) as api:
#     start = time.perf_counter()
#     one_by_one = [api.post("/predict", json={"medidas": [point]}).json() for point in points]
#     single = time.perf_counter() - start
#     start = time.perf_counter()
#     batch = api.post("/predict", json={"medidas": points}).json()
#     together = time.perf_counter() - start
# same = [answer["niveles"][0] for answer in one_by_one] == batch["niveles"]
# print(f"{len(points)} medidas · las mismas predicciones: {same}")
# print(f"una a una: {single:.2f} s · en un lote: {together:.3f} s")
# print(f"el lote es {single / together:.0f} veces más rápido")
