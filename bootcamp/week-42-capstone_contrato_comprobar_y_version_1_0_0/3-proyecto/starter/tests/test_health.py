"""Tests de la semana 42: `comprobar`, ¿está todo listo para usar el Observatorio?

Qué: comprueban core/health.py (los tres estados y el resumen) y el comando `comprobar`
con cada pieza presente, ausente o rota: la configuración, PostgreSQL, MLflow, la clave
de Claude y el contrato.
Para qué: quien clona tu repositorio, o tú dentro de seis meses, ejecuta `comprobar` y
sabe qué le falta antes de que un comando falle con un error que no se entiende.
Impacto: los de PostgreSQL usan la base de los tests, como los de la semana 19; los de
MLflow, una carpeta vacía, como los de la semana 40. Ninguno necesita red ni Claude.
"""

from pathlib import Path
from types import SimpleNamespace

import pytest
from db_fixtures import TEST_URL
from sqlalchemy import make_url
from test_mlops import NOBODY, no_retries, tracking
from typer.testing import CliRunner

from observatorio import cli
from observatorio.core import mlops
from observatorio.core.health import Check, summary

__all__ = ["no_retries", "tracking"]

runner = CliRunner()
SECRET = "nadie-debe-ver-esto"


@pytest.fixture
def clean(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Una carpeta con el contrato al día y sin .env, y un entorno sin nada configurado."""
    monkeypatch.chdir(tmp_path)
    for name in ["OBSERVATORIO_DATABASE_URL", "OBSERVATORIO_MLFLOW_URI", "ANTHROPIC_API_KEY"]:
        monkeypatch.delenv(name, raising=False)
    assert runner.invoke(cli.app, ["contrato", "--guardar"]).exit_code == 0
    return tmp_path


def row(stdout: str, name: str) -> str:
    """La fila de la tabla de una comprobación, sin los bordes."""
    for line in stdout.splitlines():
        cells = [cell.strip() for cell in line.split("│")[1:-1]]
        if cells and cells[0] == name:
            return " | ".join(cells)
    raise AssertionError(f"no hay fila {name} en\n{stdout}")


# --- Check y summary ---


@pytest.mark.parametrize(("ok", "state"), [(True, "bien"), (None, "aviso"), (False, "mal")])
def test_state_of_a_check(ok: bool | None, state: str) -> None:
    assert Check("a", ok, "").state == state


def test_summary_when_everything_is_fine() -> None:
    assert summary([Check("a", True, ""), Check("b", True, "")]) == (True, "listo")


def test_summary_of_nothing_is_ready() -> None:
    assert summary([]) == (True, "listo")


def test_summary_with_warnings_is_still_ready() -> None:
    checks = [Check("a", None, ""), Check("b", True, ""), Check("c", None, "")]
    assert summary(checks) == (True, "listo, con avisos (2)")


def test_summary_with_one_bad_check_is_not_ready() -> None:
    checks = [Check("a", None, ""), Check("b", False, ""), Check("c", True, "")]
    assert summary(checks) == (False, "1 de 3 comprobaciones mal")


# --- comprobar: la configuración, Claude y el contrato ---


def test_comprobar_with_nothing_configured(clean: Path) -> None:
    result = runner.invoke(cli.app, ["comprobar"])
    assert result.exit_code == 0
    assert row(result.stdout, "configuración") == (
        "configuración | bien | las variables OBSERVATORIO_* son válidas"
    )
    assert row(result.stdout, "PostgreSQL") == "PostgreSQL | aviso | sin OBSERVATORIO_DATABASE_URL"
    assert row(result.stdout, "MLflow") == "MLflow | aviso | sin OBSERVATORIO_MLFLOW_URI"
    assert row(result.stdout, "Claude") == (
        "Claude | aviso | sin ANTHROPIC_API_KEY: solo con --grabacion"
    )
    assert row(result.stdout, "contrato") == "contrato | bien | al día, versión 1.0.0"
    assert result.stdout.endswith("listo, con avisos (3)\n")


def test_comprobar_writes_the_checks_in_order(clean: Path) -> None:
    result = runner.invoke(cli.app, ["comprobar"])
    names = ["configuración", "PostgreSQL", "MLflow", "Claude", "contrato"]
    places = [result.stdout.index(f"│ {name} ") for name in names]
    assert places == sorted(places)


def test_comprobar_with_the_key_does_not_show_it(
    clean: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", SECRET)
    result = runner.invoke(cli.app, ["comprobar"])
    assert row(result.stdout, "Claude") == "Claude | bien | ANTHROPIC_API_KEY definida"
    assert SECRET not in result.stdout + result.stderr


def test_comprobar_with_an_invalid_setting(clean: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OBSERVATORIO_TIMEOUT", "-1")
    result = runner.invoke(cli.app, ["comprobar"])
    assert result.exit_code == 1
    assert row(result.stdout, "configuración").startswith(
        "configuración | mal | OBSERVATORIO_TIMEOUT: Input should be"
    )
    # Sin configuración no se puede comprobar ni la base de datos ni MLflow.
    assert "PostgreSQL" not in result.stdout
    assert "MLflow" not in result.stdout
    assert "│ Claude " in result.stdout
    assert "│ contrato " in result.stdout
    assert "error: 1 de 3 comprobaciones mal" in result.stderr


def test_comprobar_without_the_contract(clean: Path) -> None:
    (clean / "contrato.json").unlink()
    result = runner.invoke(cli.app, ["comprobar"])
    assert result.exit_code == 1
    assert row(result.stdout, "contrato") == (
        "contrato | mal | falta contrato.json: `contrato --guardar`"
    )
    assert "error: 1 de 5 comprobaciones mal" in result.stderr


def test_comprobar_with_a_broken_contract(clean: Path) -> None:
    (clean / "contrato.json").write_text("{}", encoding="utf-8")
    result = runner.invoke(cli.app, ["comprobar"])
    assert row(result.stdout, "contrato") == "contrato | mal | contrato.json no es un contrato"


def test_comprobar_with_an_old_contract(clean: Path) -> None:
    path = clean / "contrato.json"
    path.write_text(path.read_text(encoding="utf-8").replace('"--brecha"', '"--umbral"'))
    result = runner.invoke(cli.app, ["comprobar"])
    assert result.exit_code == 1
    assert row(result.stdout, "contrato") == (
        "contrato | mal | cambios sin guardar (2): `contrato`"
    )


# --- comprobar: PostgreSQL ---


@pytest.mark.usefixtures("engine")
def test_comprobar_with_the_database(clean: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OBSERVATORIO_DATABASE_URL", TEST_URL)
    result = runner.invoke(cli.app, ["comprobar"])
    where = make_url(TEST_URL)
    detail = row(result.stdout, "PostgreSQL")
    assert detail.startswith(f"PostgreSQL | bien | {where.host}:{where.port}, migración ")
    assert detail != f"PostgreSQL | bien | {where.host}:{where.port}, migración None"
    assert str(where.password) not in result.stdout


def test_comprobar_with_a_database_without_tables(
    clean: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # La base `postgres` del mismo servidor existe siempre y no tiene las migraciones.
    url = make_url(TEST_URL).set(database="postgres").render_as_string(hide_password=False)
    monkeypatch.setenv("OBSERVATORIO_DATABASE_URL", url)
    result = runner.invoke(cli.app, ["comprobar"])
    assert result.exit_code == 1
    assert row(result.stdout, "PostgreSQL") == (
        "PostgreSQL | mal | sin tablas: `alembic upgrade head`"
    )


def test_comprobar_without_a_database_server(clean: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    url = f"postgresql+psycopg://observatorio:{SECRET}@127.0.0.1:9/observatorio"
    monkeypatch.setenv("OBSERVATORIO_DATABASE_URL", url)
    result = runner.invoke(cli.app, ["comprobar"])
    assert result.exit_code == 1
    assert row(result.stdout, "PostgreSQL") == "PostgreSQL | mal | no responde en 127.0.0.1:9"
    assert SECRET not in result.stdout + result.stderr


def test_comprobar_with_an_invalid_database_url(
    clean: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("OBSERVATORIO_DATABASE_URL", f"nada://{SECRET}")
    result = runner.invoke(cli.app, ["comprobar"])
    assert result.exit_code == 1
    assert row(result.stdout, "PostgreSQL") == (
        "PostgreSQL | mal | OBSERVATORIO_DATABASE_URL no es válida"
    )
    assert SECRET not in result.stdout + result.stderr


# --- comprobar: MLflow ---


@pytest.mark.usefixtures("clean")
def test_comprobar_with_mlflow_and_no_model(tracking: str) -> None:
    result = runner.invoke(cli.app, ["comprobar"])
    assert result.exit_code == 0
    assert row(result.stdout, "MLflow") == (
        "MLflow | aviso | sin modelo en producción: ejecuta `entrenar`"
    )


@pytest.mark.usefixtures("clean")
def test_comprobar_with_a_model_in_production(
    tracking: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(mlops, "champion", lambda client: SimpleNamespace(version="3"))
    result = runner.invoke(cli.app, ["comprobar"])
    assert row(result.stdout, "MLflow") == f"MLflow | bien | {mlops.NAME} v3 en producción"


@pytest.mark.usefixtures("clean", "no_retries")
def test_comprobar_without_a_mlflow_server(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OBSERVATORIO_MLFLOW_URI", NOBODY)
    result = runner.invoke(cli.app, ["comprobar"])
    assert result.exit_code == 1
    assert row(result.stdout, "MLflow") == f"MLflow | mal | no responde ({NOBODY})"
