"""Tests de la semana 40: el ciclo de vida del modelo del nivel con MLflow.

Qué: comprueban core/mlops.py (el perfil de los datos, el PSI y la deriva; el registro en
MLflow con sus parámetros, métricas, perfil y modelo; la puerta que decide qué versión pasa
a producción; y la carga del modelo en producción), los comandos `entrenar` y `deriva`, y
la ruta POST /predict de la API.
Para qué: cada test usa un MLflow vacío en su carpeta temporal, con SQLite para los runs y
una carpeta para los artefactos: el almacén local de MLflow, sin servidor ni red. Lo que
se escribe en él es lo mismo que escribiría en el servidor de compose.yaml.
Impacto: un error en el ciclo de vida no rompe ningún cálculo: despliega el modelo que no
era, o no avisa cuando los datos cambian. Estos tests lo dicen antes que tus usuarios.
"""

import json
import math
import subprocess
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import mlflow
import numpy as np
import pandas as pd
import pytest
import sklearn
from fastapi.testclient import TestClient
from mlflow import MlflowClient
from mlflow.models import get_model_info
from test_learning import level_of
from test_validation import frame_of, noise, signal
from typer.testing import CliRunner

from observatorio import api, cli
from observatorio.core import mlops
from observatorio.core.mlops import (
    ALIAS,
    EXPERIMENT,
    NAME,
    REFERENCE,
    Drift,
    champion,
    drift,
    profile,
    psi,
    serving,
    train,
)

runner = CliRunner()
# Un puerto en el que nadie escucha: MLflow sin servidor.
NOBODY = "http://127.0.0.1:9"


def store(folder: Path) -> str:
    """Un MLflow vacío en `folder`: su URI de seguimiento."""
    uri = f"sqlite:///{folder / 'mlflow.db'}"
    MlflowClient(uri).create_experiment(
        EXPERIMENT, artifact_location=(folder / "artefactos").as_uri()
    )
    return uri


def blurred(size: int = 120) -> pd.DataFrame:
    """Como signal, con más ruido: gana a la referencia en todos los pliegues, pero acierta
    menos que signal."""
    rng = np.random.default_rng(3)
    centers = {"Norte": 5.0, "Sur": 30.0, "Centro": 70.0}
    labels = list(centers)
    rows = []
    for position in range(size):
        label = labels[position % 3]
        rows.append((label, float(round(rng.normal(centers[label], 12.0), 1))))
    return frame_of(rows)


def shifted(frame: pd.DataFrame, by: float) -> pd.DataFrame:
    """Las mismas medidas con el valor desplazado, y su nivel recalculado."""
    moved = frame.copy()
    moved["valor"] = moved["valor"] + by
    moved["nivel"] = [level_of(value) for value in moved["valor"]]
    return moved


def save(path: Path, frame: pd.DataFrame) -> Path:
    frame.to_csv(path, index=False, lineterminator="\n")
    return path


@dataclass(frozen=True)
class History:
    """Un MLflow con cuatro entrenamientos, en orden: signal, blurred, noise y signal."""

    uri: str
    trainings: tuple[mlops.Training, ...]


@pytest.fixture(scope="module")
def history(tmp_path_factory: pytest.TempPathFactory) -> History:
    """Entrena una vez por módulo: cada entrenamiento tarda segundos."""
    uri = store(tmp_path_factory.mktemp("historia"))
    frames = [signal(), blurred(), noise(), signal()]
    return History(uri, tuple(train(frame, f"huella{i}", uri) for i, frame in enumerate(frames)))


@pytest.fixture
def tracking(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    """Un MLflow vacío, en una carpeta sin .env, con la CLI apuntando a él."""
    monkeypatch.chdir(tmp_path)
    uri = store(tmp_path)
    monkeypatch.setenv("OBSERVATORIO_MLFLOW_URI", uri)
    return uri


@pytest.fixture
def no_retries(monkeypatch: pytest.MonkeyPatch) -> None:
    """Sin reintentos: un MLflow que no contesta falla enseguida."""
    monkeypatch.setenv("MLFLOW_HTTP_REQUEST_MAX_RETRIES", "0")


# --- PSI y Drift ---


def test_psi_is_zero_when_the_shares_are_equal() -> None:
    assert psi(np.array([0.2, 0.3, 0.5]), np.array([0.2, 0.3, 0.5])) == 0.0


def test_psi_of_a_known_case() -> None:
    # 0.25 · ln(0.5 / 0.25) + 0.25 · ln(0.75 / 0.5)
    expected = 0.25 * math.log(2) + 0.25 * math.log(1.5)
    assert psi(np.array([0.5, 0.5]), np.array([0.25, 0.75])) == pytest.approx(expected)


def test_psi_grows_as_the_shares_move_apart() -> None:
    reference = np.array([0.5, 0.5])
    assert psi(reference, np.array([0.6, 0.4])) < psi(reference, np.array([0.9, 0.1]))


def test_psi_is_symmetric() -> None:
    first, second = np.array([0.7, 0.3]), np.array([0.4, 0.6])
    assert psi(first, second) == pytest.approx(psi(second, first))


def test_psi_of_a_share_that_disappears_is_large_but_finite() -> None:
    value = psi(np.array([0.5, 0.5]), np.array([1.0, 0.0]))
    assert math.isfinite(value)
    assert value > mlops.SEVERE


def test_psi_of_a_share_that_appears_is_large_but_finite() -> None:
    value = psi(np.array([1.0, 0.0]), np.array([0.5, 0.5]))
    assert math.isfinite(value)
    assert value > mlops.SEVERE


@pytest.mark.parametrize(
    ("value", "level"),
    [(0.0, "estable"), (0.099, "estable"), (0.1, "moderada"), (0.249, "moderada"), (0.25, "grave")],
)
def test_drift_levels(value: float, level: str) -> None:
    assert Drift("valor", value).level == level


# --- profile ---


def test_profile_has_the_rows_the_label_shares_and_the_deciles() -> None:
    reference = profile(signal())
    assert reference["filas"] == 120
    assert reference["etiquetas"] == pytest.approx({"Centro": 1 / 3, "Norte": 1 / 3, "Sur": 1 / 3})
    assert len(reference["bordes"]) == mlops.BINS + 1
    assert reference["valor"] == pytest.approx([0.1] * mlops.BINS, abs=0.03)


def test_profile_shares_add_up_to_one() -> None:
    reference = profile(noise())
    assert sum(reference["etiquetas"].values()) == pytest.approx(1)
    assert sum(reference["valor"]) == pytest.approx(1)


def test_profile_ignores_measurements_without_value() -> None:
    frame = pd.concat([signal(), frame_of([("Este", math.nan)] * 30)], ignore_index=True)
    reference = profile(frame)
    assert reference["filas"] == 120
    assert "Este" not in reference["etiquetas"]


def test_profile_survives_json() -> None:
    reference = profile(signal())
    assert json.loads(json.dumps(reference)) == reference


# --- drift ---


def test_the_training_data_does_not_drift() -> None:
    frame = signal()
    assert [result.psi for result in drift(profile(frame), frame)] == [0.0, 0.0]


def test_drift_detects_shifted_values() -> None:
    frame = signal()
    label, value = drift(profile(frame), shifted(frame, 30))
    assert (label.level, value.level) == ("estable", "grave")


def test_drift_detects_a_new_label() -> None:
    frame = signal()
    # Las etiquetas de siempre siguen ahí: lo único nuevo es Oeste, un 25 % de las medidas.
    oeste = frame[frame["etiqueta"] == "Centro"].assign(etiqueta="Oeste")
    label, _ = drift(profile(frame), pd.concat([frame, oeste]))
    assert label.level == "grave"


def test_drift_detects_a_label_that_disappears() -> None:
    frame = signal()
    label, _ = drift(profile(frame), frame[frame["etiqueta"] != "Sur"])
    assert label.level == "grave"


def test_values_outside_the_edges_fall_in_the_end_bins() -> None:
    reference = profile(signal())
    high = frame_of([("Norte", 1000.0)] * 10)
    expected = np.array(reference["valor"])
    assert drift(reference, high)[1].psi == pytest.approx(psi(expected, np.eye(mlops.BINS)[-1]))


def test_drift_needs_the_snapshot_columns() -> None:
    with pytest.raises(ValueError, match="valor"):
        drift(profile(signal()), signal().drop(columns="valor"))


def test_drift_needs_measurements_with_value() -> None:
    with pytest.raises(ValueError, match="ninguna medida con valor"):
        drift(profile(signal()), frame_of([("Norte", math.nan)]))


# --- train y la puerta ---


def test_the_first_model_that_passes_goes_to_production(history: History) -> None:
    first = history.trainings[0]
    assert (first.version, first.promoted) == ("1", True)
    assert first.reason == "es la primera versión que pasa la puerta"


def test_train_logs_params_metrics_and_the_digest(history: History) -> None:
    first = history.trainings[0]
    run = MlflowClient(history.uri).get_run(first.run_id)
    assert run.data.params == {"C": str(first.params["C"]), "pliegues": "5", "filas": "120"}
    assert run.data.metrics == {mlops.METRIC: first.metric, "referencia": first.baseline}
    assert run.data.tags["sha256"] == "huella0"


def test_train_measures_the_model_and_the_baseline_by_folds(history: History) -> None:
    first = history.trainings[0]
    assert first.metric > 0.9
    assert first.baseline == pytest.approx(1 / 3)


def test_train_logs_the_profile_of_its_data(history: History) -> None:
    run_id = history.trainings[0].run_id
    mlflow.set_tracking_uri(history.uri)
    assert mlflow.artifacts.load_dict(f"runs:/{run_id}/{REFERENCE}") == profile(signal())


def test_the_model_has_a_signature_with_its_inputs(history: History) -> None:
    mlflow.set_tracking_uri(history.uri)
    info = get_model_info(f"models:/{NAME}/1")
    assert info.signature.inputs.input_names() == ["etiqueta", "posicion"]
    assert info.run_id == history.trainings[0].run_id


def test_the_model_requirements_are_pinned(history: History) -> None:
    mlflow.set_tracking_uri(history.uri)
    path = Path(mlflow.pyfunc.get_model_dependencies(f"models:/{NAME}/1"))
    lines = path.read_text().splitlines()
    assert f"scikit-learn=={sklearn.__version__}" in lines
    # Solo las que se piden: sin la lista, MLflow apunta las del entorno entero.
    assert [line for line in lines if not line.startswith("mlflow")] == mlops.REQUIREMENTS


def test_the_model_is_fitted_with_the_chosen_c(history: History) -> None:
    first = history.trainings[0]
    model = serving(history.uri).model.named_steps["model"]
    assert first.params["C"] != 1.0  # la C por defecto: si coincidiera, no se notaría
    assert model.C == first.params["C"]


def test_a_worse_model_does_not_replace_production(history: History) -> None:
    second = history.trainings[1]
    assert second.version == "2"
    assert not second.promoted
    assert second.reason.startswith("empeora la versión 1")


def test_a_model_that_does_not_beat_the_baseline_is_registered_anyway(history: History) -> None:
    third = history.trainings[2]
    assert (third.version, third.promoted) == ("3", False)
    assert third.reason.startswith("no gana a la referencia")


def test_an_equal_model_replaces_production(history: History) -> None:
    fourth = history.trainings[3]
    assert fourth.promoted
    assert fourth.reason.startswith("iguala o mejora la versión 1")
    current = champion(MlflowClient(history.uri))
    assert current is not None
    assert str(current.version) == "4"


def test_each_version_says_why_it_passed_or_not(history: History) -> None:
    client = MlflowClient(history.uri)
    for training in history.trainings:
        tags = client.get_model_version(NAME, training.version).tags
        assert tags["puerta"] == training.reason


def test_champion_is_none_without_models(tmp_path: Path) -> None:
    assert champion(MlflowClient(store(tmp_path))) is None


def test_champion_is_none_without_production(tmp_path: Path) -> None:
    uri = store(tmp_path)
    train(noise(), "huella", uri)
    # Otro alias no es producción.
    MlflowClient(uri).set_registered_model_alias(NAME, "candidata", "1")
    assert champion(MlflowClient(uri)) is None


# --- serving ---


def test_serving_without_production_raises_lookup_error(tmp_path: Path) -> None:
    with pytest.raises(LookupError, match="ejecuta `observatorio entrenar`"):
        serving(store(tmp_path))


def test_serving_loads_the_production_version_and_its_profile(history: History) -> None:
    served = serving(history.uri)
    assert served.version == "4"
    assert served.reference == profile(signal())


def test_the_served_model_predicts_the_levels(history: History) -> None:
    model = serving(history.uri).model
    frame = pd.DataFrame({"etiqueta": ["Norte", "Sur", "Centro"], "posicion": [0.0, 1.0, 2.0]})
    assert model.predict(frame).tolist() == ["bajo", "medio", "alto"]


def test_moving_the_alias_back_rolls_back(tmp_path: Path) -> None:
    uri = store(tmp_path)
    train(signal(), "huella", uri)
    train(signal(), "huella", uri)
    MlflowClient(uri).set_registered_model_alias(NAME, ALIAS, "1")
    assert serving(uri).version == "1"


def test_serving_loads_the_model_of_the_production_version(tmp_path: Path) -> None:
    uri = store(tmp_path)
    train(signal(), "huella", uri)
    train(blurred(), "huella", uri)
    MlflowClient(uri).set_registered_model_alias(NAME, ALIAS, "2")
    mlflow.set_tracking_uri(uri)
    expected = mlflow.sklearn.load_model(f"models:/{NAME}/2").named_steps["model"].coef_
    served = serving(uri).model.named_steps["model"].coef_
    assert np.array_equal(served, expected)


# --- entrenar y deriva ---


def test_entrenar_without_mlflow_uri(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("OBSERVATORIO_MLFLOW_URI", raising=False)
    result = runner.invoke(cli.app, ["entrenar", str(save(tmp_path / "a.csv", signal()))])
    assert result.exit_code == 2
    assert "falta OBSERVATORIO_MLFLOW_URI" in result.stderr


def test_entrenar_prints_the_run_and_the_verdict(tracking: str, tmp_path: Path) -> None:
    result = runner.invoke(cli.app, ["entrenar", str(save(tmp_path / "a.csv", signal()))])
    assert result.exit_code == 0, result.output
    run_id = MlflowClient(tracking).get_model_version(NAME, "1").run_id
    assert f"run {run_id} · {NAME} versión 1" in result.stdout
    assert f"en {ALIAS}: es la primera versión que pasa la puerta" in result.stdout
    assert "(referencia 0.333)" in result.stdout


def test_entrenar_uses_the_folds_it_is_given(tracking: str, tmp_path: Path) -> None:
    path = save(tmp_path / "a.csv", signal())
    result = runner.invoke(cli.app, ["entrenar", str(path), "--pliegues", "3"])
    assert result.exit_code == 0, result.output
    run_id = MlflowClient(tracking).get_model_version(NAME, "1").run_id
    assert MlflowClient(tracking).get_run(str(run_id)).data.params["pliegues"] == "3"


def test_entrenar_says_when_the_model_does_not_pass(tracking: str, tmp_path: Path) -> None:
    result = runner.invoke(cli.app, ["entrenar", str(save(tmp_path / "a.csv", noise()))])
    assert result.exit_code == 0
    assert f"no pasa a {ALIAS}: no gana a la referencia" in result.stdout


def test_entrenar_checks_the_digest(tracking: str, tmp_path: Path) -> None:
    path = save(tmp_path / "a.csv", signal())
    result = runner.invoke(cli.app, ["entrenar", str(path), "--huella", "0" * 64])
    assert result.exit_code == 1
    assert champion(MlflowClient(tracking)) is None


@pytest.mark.usefixtures("no_retries")
def test_entrenar_without_a_server(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("OBSERVATORIO_MLFLOW_URI", NOBODY)
    result = runner.invoke(cli.app, ["entrenar", str(save(tmp_path / "a.csv", signal()))])
    assert result.exit_code == 2
    assert f"no se pudo registrar el modelo en MLflow ({NOBODY})" in result.stderr


def test_entrenar_without_the_snapshot(tracking: str, tmp_path: Path) -> None:
    result = runner.invoke(cli.app, ["entrenar", str(tmp_path / "no.csv")])
    assert result.exit_code == 2
    assert "no se puede leer" in result.stderr


def test_deriva_without_the_snapshot(tracking: str, tmp_path: Path) -> None:
    result = runner.invoke(cli.app, ["deriva", str(tmp_path / "no.csv")])
    assert result.exit_code == 2
    assert "no se puede leer" in result.stderr


@pytest.mark.usefixtures("no_retries")
def test_deriva_without_a_server(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("OBSERVATORIO_MLFLOW_URI", NOBODY)
    result = runner.invoke(cli.app, ["deriva", str(save(tmp_path / "a.csv", signal()))])
    assert result.exit_code == 2
    assert f"no se pudo leer el modelo de MLflow ({NOBODY})" in result.stderr


def test_deriva_without_production(tracking: str, tmp_path: Path) -> None:
    result = runner.invoke(cli.app, ["deriva", str(save(tmp_path / "a.csv", signal()))])
    assert result.exit_code == 1
    assert "no hay ningún modelo en producción" in result.stderr


def test_deriva_of_the_training_data_is_stable(
    history: History, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("OBSERVATORIO_MLFLOW_URI", history.uri)
    result = runner.invoke(cli.app, ["deriva", str(save(tmp_path / "a.csv", signal()))])
    assert result.exit_code == 0, result.output
    assert f"frente a {NAME} versión 4, entrenada con 120" in result.stdout
    assert result.stdout.count("estable") == 2
    assert "sin deriva grave" in result.stdout


def test_deriva_checks_the_digest(
    history: History, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("OBSERVATORIO_MLFLOW_URI", history.uri)
    path = save(tmp_path / "a.csv", signal())
    result = runner.invoke(cli.app, ["deriva", str(path), "--huella", "0" * 64])
    assert result.exit_code == 1
    assert "la huella de a.csv es" in result.stderr


def test_deriva_exits_1_with_severe_drift(
    history: History, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("OBSERVATORIO_MLFLOW_URI", history.uri)
    path = save(tmp_path / "a.csv", shifted(signal(), 30))
    result = runner.invoke(cli.app, ["deriva", str(path)])
    assert result.exit_code == 1
    assert "grave" in result.stdout
    assert "deriva grave en valor: revisa los datos y reentrena" in result.stderr


def test_the_cli_and_the_api_load_mlflow_only_when_used() -> None:
    code = "import sys, observatorio.cli, observatorio.api; print('mlflow' in sys.modules)"
    result = subprocess.run(
        [sys.executable, "-c", code], check=False, capture_output=True, text=True
    )
    assert result.stdout.strip() == "False"


# --- POST /predict ---

BODY = {"measurements": [{"label": "Norte", "position": 0}, {"label": "Centro", "position": 1}]}


@pytest.fixture(scope="module")
def served_client(history: History) -> Iterator[TestClient]:
    with TestClient(api.create_app("postgresql+psycopg://x@127.0.0.1/x", history.uri)) as client:
        yield client


def test_predict_returns_a_level_per_measurement_and_the_version(
    served_client: TestClient,
) -> None:
    response = served_client.post("/predict", json=BODY)
    assert response.status_code == 200
    assert response.json() == {"version": "4", "levels": ["bajo", "alto"]}


def test_predict_answers_for_a_label_it_never_saw(served_client: TestClient) -> None:
    body = {"measurements": [{"label": "Oeste", "position": 7}]}
    response = served_client.post("/predict", json=body)
    assert response.status_code == 200
    assert len(response.json()["levels"]) == 1


@pytest.mark.parametrize(
    "body",
    [
        {"measurements": []},
        {"measurements": [{"label": "", "position": 0}]},
        {"measurements": [{"label": "Norte", "position": -1}]},
        {"measurements": [{"label": "Norte", "position": 0, "valor": 3}]},
        {"measurements": [{"label": "Norte", "position": 0}] * 1001},
    ],
    ids=["vacio", "sin-etiqueta", "posicion-negativa", "campo-de-mas", "demasiadas"],
)
def test_predict_rejects_invalid_bodies_with_422(
    served_client: TestClient, body: dict[str, object]
) -> None:
    assert served_client.post("/predict", json=body).status_code == 422


def test_predict_without_mlflow_is_503() -> None:
    with TestClient(api.create_app("postgresql+psycopg://x@127.0.0.1/x")) as client:
        response = client.post("/predict", json=BODY)
    assert response.status_code == 503
    assert response.json() == {"detail": "no hay modelo en producción"}


def test_predict_without_production_is_503(tmp_path: Path) -> None:
    with TestClient(api.create_app("postgresql+psycopg://x@127.0.0.1/x", store(tmp_path))) as c:
        assert c.post("/predict", json=BODY).status_code == 503


@pytest.mark.usefixtures("no_retries")
def test_the_api_starts_without_a_mlflow_server(caplog: pytest.LogCaptureFixture) -> None:
    with TestClient(api.create_app("postgresql+psycopg://x@127.0.0.1/x", NOBODY)) as client:
        assert client.post("/predict", json=BODY).status_code == 503
    assert "sin modelo para /predict" in caplog.text
