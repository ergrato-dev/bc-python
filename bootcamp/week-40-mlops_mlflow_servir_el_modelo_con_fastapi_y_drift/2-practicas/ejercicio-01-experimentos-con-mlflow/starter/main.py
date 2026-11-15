"""Ejercicio 01 · Experimentos con MLflow: runs, parámetros, métricas, artefactos y autolog.

Ejecuta `uv run python main.py` después de cada paso y compara con el README.
"""

import hashlib
import shutil
from pathlib import Path

import mlflow
import numpy as np
import pandas as pd
from mlflow import MlflowClient
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, cross_val_score

CENTERS = {"Norte": 6.0, "Oeste": 15.0, "Sur": 25.0, "Este": 40.0, "Centro": 60.0}


def measurements(rows: int, seed: int) -> pd.DataFrame:
    """Medidas en las que la etiqueta dice mucho del nivel: hay algo que aprender."""
    rng = np.random.default_rng(seed)
    labels = rng.choice(list(CENTERS), size=rows)
    values = rng.normal([CENTERS[label] for label in labels], 6.0).round(1)
    levels = np.where(values < 10, "bajo", np.where(values < 50, "medio", "alto"))
    return pd.DataFrame({"etiqueta": labels, "valor": values, "nivel": levels})


# Cada ejecución empieza con un MLflow vacío: así tu salida es la del README.
Path("mlflow.db").unlink(missing_ok=True)
shutil.rmtree("mlruns", ignore_errors=True)

frame = measurements(600, seed=1)
x = pd.get_dummies(frame["etiqueta"], dtype="float64")
y = frame["nivel"]

print("Ejercicio 01 · Experimentos con MLflow")
print(f"{len(frame)} medidas · niveles: {y.value_counts().to_dict()}")

# ============================================
# PASO 1: Un run
# ============================================
# Descomenta las siguientes líneas:

# # Dónde guarda MLflow lo que registras: aquí, un archivo SQLite en esta carpeta.
# mlflow.set_tracking_uri("sqlite:///mlflow.db")
# mlflow.set_experiment("ejercicio-01")

# with mlflow.start_run(run_name="primero") as run:
#     scores = cross_val_score(LogisticRegression(C=1.0), x, y, cv=5, scoring="balanced_accuracy")
#     mlflow.log_param("C", 1.0)
#     mlflow.log_metric("exactitud_equilibrada", scores.mean())

# client = MlflowClient()
# saved = client.get_run(run.info.run_id)
# print("run:", saved.info.run_name, "·", saved.info.status)
# print("parámetros:", saved.data.params)
# print("métricas:", {name: round(value, 3) for name, value in saved.data.metrics.items()})

# ============================================
# PASO 2: Comparar runs
# ============================================
# Descomenta las siguientes líneas:

# for strength in [0.001, 0.01, 0.1, 10.0]:
#     with mlflow.start_run(run_name=f"C={strength:g}"):
#         model = LogisticRegression(C=strength)
#         scores = cross_val_score(model, x, y, cv=5, scoring="balanced_accuracy")
#         mlflow.log_param("C", strength)
#         mlflow.log_metric("exactitud_equilibrada", scores.mean())

# runs = mlflow.search_runs(order_by=["metrics.exactitud_equilibrada DESC"])
# columns = ["tags.mlflow.runName", "params.C", "metrics.exactitud_equilibrada"]
# print(runs[columns].round(3).to_string(index=False))
# best = mlflow.search_runs(filter_string="metrics.exactitud_equilibrada > 0.85")
# print("runs con más de 0.85:", len(best))

# ============================================
# PASO 3: Una métrica por pasos
# ============================================
# Descomenta las siguientes líneas:

# with mlflow.start_run(run_name="pliegues") as run:
#     scores = cross_val_score(LogisticRegression(), x, y, cv=5, scoring="balanced_accuracy")
#     for fold, score in enumerate(scores):
#         mlflow.log_metric("pliegue", score, step=fold)
#     mlflow.log_metric("exactitud_equilibrada", scores.mean())

# history = client.get_metric_history(run.info.run_id, "pliegue")
# print("pliegue:", [(point.step, round(point.value, 3)) for point in history])
# print("la última:", round(client.get_run(run.info.run_id).data.metrics["pliegue"], 3))

# ============================================
# PASO 4: Los datos, etiquetas y artefactos
# ============================================
# Descomenta las siguientes líneas:

# data = frame.to_csv(index=False).encode()
# digest = hashlib.sha256(data).hexdigest()
# with mlflow.start_run(run_name="con datos") as run:
#     mlflow.set_tags({"sha256": digest, "autor": "tu nombre"})
#     mlflow.log_input(mlflow.data.from_pandas(frame, name="medidas", targets="nivel"))
#     mlflow.log_dict({"etiquetas": sorted(CENTERS)}, "entradas.json")
#     mlflow.log_text(y.value_counts().to_string(), "niveles.txt")

# saved = client.get_run(run.info.run_id)
# print("sha256:", saved.data.tags["sha256"][:16], "…")
# dataset = saved.inputs.dataset_inputs[0].dataset
# print("dataset:", dataset.name, "·", dataset.source_type, "· huella", dataset.digest)
# print("artefactos:", [item.path for item in client.list_artifacts(run.info.run_id)])
# print("entradas.json:", mlflow.artifacts.load_dict(f"runs:/{run.info.run_id}/entradas.json"))

# ============================================
# PASO 5: Autolog
# ============================================
# Descomenta las siguientes líneas:

# # Autolog registra por ti lo que hace scikit-learn: parámetros, métricas y el modelo.
# mlflow.sklearn.autolog(log_models=False)
# search = GridSearchCV(
#     LogisticRegression(), {"C": [0.01, 0.1, 1.0]}, cv=5, scoring="balanced_accuracy"
# )
# with mlflow.start_run(run_name="autolog") as run:
#     search.fit(x, y)
# mlflow.sklearn.autolog(disable=True)

# saved = client.get_run(run.info.run_id)
# print(
#     "parámetros:", len(saved.data.params), "· por ejemplo", {"best_C": saved.data.params["best_C"]}
# )
# print("métricas:", sorted(saved.data.metrics))
# children = mlflow.search_runs(filter_string=f"tags.mlflow.parentRunId = '{run.info.run_id}'")
# print("runs hijos:", len(children))
# print("runs en el experimento:", len(mlflow.search_runs()))
