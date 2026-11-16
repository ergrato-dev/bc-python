"""Tests de la semana 42: la versión 1.0.0 y el contrato de la CLI.

Qué: comprueban core/release.py (leer, ordenar y subir versiones; qué cambios de la
superficie rompen y qué versión piden), cómo saca la CLI su superficie, el comando
`contrato` y que el contrato.json del repositorio sigue al día.
Para qué: quitar una opción no hace fallar ningún test del Observatorio, pero sí el script
de quien la usaba. El contrato convierte esa promesa en algo que la CI comprueba.
Impacto: ninguno necesita red ni base de datos. Los de `comprobar` están en test_health.py.
"""

import json
import re
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st
from typer.testing import CliRunner

import observatorio
from observatorio import cli
from observatorio.core.release import Change, Surface, Version, compare, kind, needed

runner = CliRunner()
ROOT = Path(__file__).parent.parent

OLD: Surface = {
    "equidad": {"INSTANTANEA": True, "--brecha": False},
    "revisar": {"NOTAS": True, "--salida": False, "-o": False},
}


def changed(**commands: dict[str, bool]) -> Surface:
    """OLD con estos comandos cambiados."""
    return {**OLD, **commands}


# --- Version ---


def test_parse_reads_the_three_numbers() -> None:
    assert Version.parse("1.20.3") == Version(1, 20, 3)


@pytest.mark.parametrize(
    "text", ["1.0", "1.0.0.0", "01.0.0", "1.00.0", "1.0.0-rc1", "v1.0.0", " 1.0.0", "uno.0.0", ""]
)
def test_parse_rejects_what_is_not_a_version(text: str) -> None:
    with pytest.raises(ValueError, match="no es una versión MAYOR.MENOR.PARCHE"):
        Version.parse(text)


@given(st.tuples(*[st.integers(0, 10_000)] * 3))
def test_str_and_parse_go_and_come_back(numbers: tuple[int, int, int]) -> None:
    version = Version(*numbers)
    assert Version.parse(str(version)) == version


def test_versions_compare_as_numbers_not_as_text() -> None:
    assert Version.parse("1.10.0") > Version.parse("1.9.0")
    assert Version.parse("2.0.0") > Version.parse("1.99.99")
    assert Version.parse("1.0.1") < Version.parse("1.1.0")


@pytest.mark.parametrize(
    ("step", "result"), [("major", "2.0.0"), ("minor", "1.5.0"), ("patch", "1.4.8")]
)
def test_bump_resets_what_is_to_the_right(step: str, result: str) -> None:
    assert str(Version(1, 4, 7).bump(step)) == result


# --- compare, kind y needed ---


def test_the_same_surface_has_no_changes() -> None:
    assert compare(OLD, changed()) == ()


def test_a_removed_command_breaks() -> None:
    new = {"revisar": OLD["revisar"]}
    assert compare(OLD, new) == (Change("equidad", "quitado", True),)


def test_a_new_command_does_not_break() -> None:
    new = changed(comprobar={})
    assert compare(OLD, new) == (Change("comprobar", "nuevo", False),)


def test_a_new_command_with_required_arguments_does_not_break() -> None:
    # Nadie tenía un script con `contrato ARCHIVO`: no hay nada que romper.
    new = changed(contrato={"ARCHIVO": True})
    assert compare(OLD, new) == (Change("contrato", "nuevo", False),)


def test_a_removed_option_breaks_even_if_another_form_stays() -> None:
    new = changed(revisar={"NOTAS": True, "--salida": False})
    assert compare(OLD, new) == (Change("revisar -o", "quitado", True),)


def test_a_new_optional_parameter_does_not_break() -> None:
    new = changed(equidad={**OLD["equidad"], "--pliegues": False})
    assert compare(OLD, new) == (Change("equidad --pliegues", "nuevo", False),)


def test_a_new_required_parameter_breaks() -> None:
    new = changed(equidad={**OLD["equidad"], "ETIQUETA": True})
    assert compare(OLD, new) == (Change("equidad ETIQUETA", "nuevo y obligatorio", True),)


def test_an_optional_parameter_that_becomes_required_breaks() -> None:
    new = changed(equidad={"INSTANTANEA": True, "--brecha": True})
    assert compare(OLD, new) == (Change("equidad --brecha", "ahora obligatorio", True),)


def test_a_required_parameter_that_becomes_optional_does_not_break() -> None:
    new = changed(equidad={"INSTANTANEA": False, "--brecha": False})
    assert compare(OLD, new) == (Change("equidad INSTANTANEA", "ahora opcional", False),)


def test_compare_sorts_the_changes() -> None:
    new = {"revisar": {"NOTAS": True}, "agrupar": {}}
    assert [change.what for change in compare(OLD, new)] == [
        "agrupar",
        "equidad",
        "revisar --salida",
        "revisar -o",
    ]


def test_kind_without_changes_is_none() -> None:
    assert kind(()) is None


def test_kind_without_breaking_changes_is_minor() -> None:
    assert kind((Change("a", "nuevo", False), Change("b", "nuevo", False))) == "minor"


def test_kind_with_one_breaking_change_is_major() -> None:
    assert kind((Change("a", "nuevo", False), Change("b", "quitado", True))) == "major"


def test_needed_without_changes_is_the_saved_version() -> None:
    assert needed(Version(1, 2, 3), ()) == Version(1, 2, 3)


def test_needed_for_new_things_is_the_next_minor() -> None:
    assert needed(Version(1, 2, 3), (Change("a", "nuevo", False),)) == Version(1, 3, 0)


def test_needed_for_a_breaking_change_is_the_next_major() -> None:
    assert needed(Version(1, 2, 3), (Change("a", "quitado", True),)) == Version(2, 0, 0)


# --- La superficie de la CLI ---


def test_surface_has_every_command_and_the_program() -> None:
    surface = cli.surface()
    assert len(surface) == len(cli.app.registered_commands) + 1 == 40
    assert {"observatorio", "informe", "leer-notas", "contrato", "comprobar"} <= surface.keys()


def test_surface_has_the_general_options() -> None:
    assert cli.surface()["observatorio"] == {
        "--verbose": False,
        "-v": False,
        "--version": False,
        "-V": False,
    }


def test_surface_has_arguments_and_every_form_of_an_option() -> None:
    assert cli.surface()["revisar"] == {"NOTAS": True, "--salida": False, "-o": False}


def test_surface_has_both_forms_of_a_flag() -> None:
    assert {"--grabar", "--no-grabar"} <= cli.surface()["preguntar"].keys()


# --- El comando contrato ---


def save(path: Path, version: str, commands: Surface) -> Path:
    path.write_text(json.dumps({"version": version, "comandos": commands}), encoding="utf-8")
    return path


def test_contrato_guardar_writes_the_surface_and_the_version(tmp_path: Path) -> None:
    path = tmp_path / "contrato.json"
    result = runner.invoke(cli.app, ["contrato", "--archivo", str(path), "--guardar"])
    assert result.exit_code == 0
    assert result.stdout == f"contrato.json: 39 comandos, versión {observatorio.__version__}\n"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data == {"version": observatorio.__version__, "comandos": cli.surface()}


def test_contrato_guardar_writes_the_same_bytes_twice(tmp_path: Path) -> None:
    path = tmp_path / "contrato.json"
    runner.invoke(cli.app, ["contrato", "--archivo", str(path), "--guardar"])
    first = path.read_bytes()
    runner.invoke(cli.app, ["contrato", "--archivo", str(path), "--guardar"])
    assert path.read_bytes() == first
    assert first.endswith(b"}\n")
    # sort_keys: los comandos y sus parámetros en orden, para que el diff de un PR se lea.
    commands = json.loads(first)["comandos"]
    assert list(commands) == sorted(commands)
    assert list(commands["revisar"]) == sorted(commands["revisar"])


def test_contrato_guardar_where_it_cannot_write(tmp_path: Path) -> None:
    path = tmp_path / "no" / "contrato.json"
    result = runner.invoke(cli.app, ["contrato", "--archivo", str(path), "--guardar"])
    assert result.exit_code == 2
    assert "no se puede escribir" in result.stderr


def test_contrato_up_to_date(tmp_path: Path) -> None:
    path = save(tmp_path / "c.json", "1.2.3", cli.surface())
    result = runner.invoke(cli.app, ["contrato", "--archivo", str(path)])
    assert result.exit_code == 0
    assert result.stdout == "c.json: al día, 39 comandos, versión 1.2.3\n"


def test_contrato_uses_contrato_json_by_default(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    assert runner.invoke(cli.app, ["contrato", "--guardar"]).exit_code == 0
    assert (tmp_path / "contrato.json").exists()
    assert runner.invoke(cli.app, ["contrato"]).exit_code == 0


def test_contrato_with_new_things_and_a_version_that_allows_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    surface = cli.surface()
    del surface["comprobar"]
    path = save(tmp_path / "c.json", "1.0.0", surface)
    monkeypatch.setattr(cli, "__version__", "1.1.0")
    result = runner.invoke(cli.app, ["contrato", "--archivo", str(path)])
    assert result.exit_code == 1
    assert "│ comprobar           │ nuevo  │ no      │" in result.stdout
    assert "cambios sin guardar (1): guárdalos con `contrato --guardar`" in result.stderr


def test_contrato_with_new_things_and_the_same_version(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    surface = cli.surface()
    del surface["comprobar"]
    path = save(tmp_path / "c.json", "1.0.0", surface)
    monkeypatch.setattr(cli, "__version__", "1.0.1")
    result = runner.invoke(cli.app, ["contrato", "--archivo", str(path)])
    assert result.exit_code == 1
    assert "la versión debe ser al menos 1.1.0, y es 1.0.1: súbela" in result.stderr


def test_contrato_with_a_breaking_change(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    surface = cli.surface()
    surface["equidad"]["--umbral"] = False
    path = save(tmp_path / "c.json", "1.0.0", surface)
    monkeypatch.setattr(cli, "__version__", "1.9.0")
    result = runner.invoke(cli.app, ["contrato", "--archivo", str(path)])
    assert result.exit_code == 1
    assert "│ equidad --umbral    │ quitado │ sí      │" in result.stdout
    assert "la versión debe ser al menos 2.0.0, y es 1.9.0: súbela" in result.stderr


def test_contrato_with_a_breaking_change_and_a_new_major(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    surface = cli.surface()
    surface["equidad"]["--umbral"] = False
    path = save(tmp_path / "c.json", "1.0.0", surface)
    monkeypatch.setattr(cli, "__version__", "2.0.0")
    result = runner.invoke(cli.app, ["contrato", "--archivo", str(path)])
    assert result.exit_code == 1
    assert "cambios sin guardar" in result.stderr


def test_contrato_without_the_file(tmp_path: Path) -> None:
    result = runner.invoke(cli.app, ["contrato", "--archivo", str(tmp_path / "no.json")])
    assert result.exit_code == 2
    assert "no se puede leer" in result.stderr


@pytest.mark.parametrize(
    ("content", "problem"),
    [
        ("no es JSON", "Expecting value"),
        ("[]", "le falta la superficie"),
        ('{"version": "1.0.0"}', "le falta la superficie"),
        ('{"version": "1.0.0", "comandos": {"a": []}}', "le falta la superficie"),
        ('{"version": "1.0", "comandos": {}}', "no es una versión"),
        ('{"comandos": {}}', "no es una versión"),
    ],
)
def test_contrato_with_a_file_that_is_not_a_contract(
    tmp_path: Path, content: str, problem: str
) -> None:
    path = tmp_path / "c.json"
    path.write_text(content, encoding="utf-8")
    result = runner.invoke(cli.app, ["contrato", "--archivo", str(path)])
    assert result.exit_code == 2
    assert "c.json no es un contrato" in result.stderr
    assert problem in result.stderr


# --- El repositorio ---


def test_the_contract_of_the_repository_is_up_to_date() -> None:
    """Si falla, has cambiado la CLI: sube la versión que pida y guarda el contrato."""
    result = runner.invoke(cli.app, ["contrato", "--archivo", str(ROOT / "contrato.json")])
    assert result.exit_code == 0, result.stdout + result.stderr


def test_the_contract_of_the_repository_is_from_this_major() -> None:
    data = json.loads((ROOT / "contrato.json").read_text(encoding="utf-8"))
    saved = Version.parse(data["version"])
    assert saved.major == Version.parse(observatorio.__version__).major >= 1


# --- El registro de cambios ---

HEADING = re.compile(r"^## \[(?P<version>[^\]]+)\] - \d{4}-\d{2}-\d{2}$", re.MULTILINE)
# Los nombres de Keep a Changelog, que su traducción al español también deja en inglés.
SECTIONS = {"Added", "Changed", "Deprecated", "Removed", "Fixed", "Security"}


def changelog() -> str:
    return (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")


def test_the_changelog_starts_with_this_version() -> None:
    first = HEADING.search(changelog())
    assert first is not None, "CHANGELOG.md no tiene ninguna `## [X.Y.Z] - AAAA-MM-DD`"
    assert first["version"] == observatorio.__version__


def test_the_changelog_goes_from_the_newest_version_to_the_oldest() -> None:
    versions = [Version.parse(found["version"]) for found in HEADING.finditer(changelog())]
    assert len(versions) >= 2
    assert versions == sorted(versions, reverse=True)
    assert len(set(versions)) == len(versions)


def test_the_changelog_uses_the_sections_of_keep_a_changelog() -> None:
    sections = re.findall(r"^### (.+)$", changelog(), re.MULTILINE)
    assert sections
    assert set(sections) <= SECTIONS
