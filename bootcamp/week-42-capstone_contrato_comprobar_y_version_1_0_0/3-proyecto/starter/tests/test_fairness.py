"""Tests de la semana 41: el modelo del nivel, medido etiqueta por etiqueta.

Qué: comprueban core/fairness.py (el acierto y el desajuste de cada etiqueta con
predicciones de validación cruzada, las etiquetas con pocas medidas y la brecha entre la
mejor y la peor) y el comando `equidad`.
Para qué: una métrica media puede esconder una etiqueta con la que el modelo falla. Estos
tests usan datos en los que se sabe con qué etiqueta falla, y predicciones fijas para
calcular el desajuste a mano.
Impacto: sin red ni PostgreSQL; cada auditoría entrena varios modelos y tarda un poco.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from test_validation import frame_of, signal
from typer.testing import CliRunner

from observatorio import cli
from observatorio.core import fairness
from observatorio.core.fairness import GAP, MIN_ROWS, Audit, Group, audit

runner = CliRunner()


def group(label: str, accuracy: float, rows: int = 100) -> Group:
    return Group(label, rows, accuracy, 0.0)


def test_group_needs_min_rows_to_be_compared() -> None:
    assert MIN_ROWS == 30
    assert group("Sur", 1.0, rows=30).enough
    assert not group("Sur", 1.0, rows=29).enough


def test_gap_is_the_best_accuracy_minus_the_worst() -> None:
    result = Audit((group("Sur", 0.95), group("Este", 0.9), group("Norte", 0.75)))
    assert result.gap == pytest.approx(0.2)


def test_gap_ignores_the_groups_with_few_rows() -> None:
    result = Audit((group("Sur", 0.95), group("Este", 0.9), group("Norte", 0.1, rows=5)))
    assert result.compared == (group("Sur", 0.95), group("Este", 0.9))
    assert result.gap == pytest.approx(0.05)


def test_gap_with_less_than_two_groups_is_zero() -> None:
    assert Audit((group("Sur", 0.9), group("Norte", 0.1, rows=5))).gap == 0.0
    assert Audit((group("Norte", 0.1, rows=5),)).gap == 0.0


def test_fair_tolerates_a_gap_up_to_the_limit() -> None:
    assert GAP == 0.1
    assert Audit((group("Sur", 0.95), group("Norte", 0.85))).fair()
    assert not Audit((group("Sur", 0.95), group("Norte", 0.84))).fair()
    assert Audit((group("Sur", 1.0), group("Norte", 0.5))).fair(0.5)
    assert Audit((group("Sur", 0.95), group("Norte", 0.84))).fair(0.2)


def noisy_north(size: int = 150) -> pd.DataFrame:
    """Sur y Centro con señal; Norte, de cualquier nivel al azar: el modelo falla con Norte."""
    rng = np.random.default_rng(3)
    centers = {"Sur": 30.0, "Centro": 70.0}
    rows = []
    for position in range(size):
        label = ["Sur", "Centro", "Norte"][position % 3]
        center = rng.choice([5.0, 30.0, 70.0]) if label == "Norte" else centers[label]
        rows.append((label, float(round(rng.normal(center, 2.0), 1))))
    return frame_of(rows)


def test_audit_with_a_clear_signal_is_fair() -> None:
    result = audit(signal())
    assert [g.label for g in result.groups] == ["Centro", "Norte", "Sur"]
    assert all(g.accuracy == 1.0 and g.mismatch == 0.0 for g in result.groups)
    assert result.fair()


def test_audit_finds_the_label_the_model_gets_wrong() -> None:
    result = audit(noisy_north())
    assert result.groups[-1].label == "Norte"
    assert result.gap > 0.3
    assert not result.fair()


def test_audit_counts_the_rows_of_each_label() -> None:
    assert {g.label: g.rows for g in audit(noisy_north()).groups} == dict.fromkeys(
        ["Sur", "Centro", "Norte"], 50
    )


def test_audit_mismatch_is_the_largest_difference_in_the_shares_of_levels(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    frame = signal()
    # Predicciones fijas: todas bien, salvo la mitad de Norte (bajo), que pasa a medio.
    predicted = frame["nivel"].to_numpy().copy()
    north = np.flatnonzero(frame["etiqueta"] == "Norte")[:20]
    predicted[north] = "medio"
    monkeypatch.setattr(fairness, "cross_val_predict", lambda *args, **kwargs: predicted)
    groups = {g.label: g for g in audit(frame).groups}
    assert groups["Norte"] == Group("Norte", 40, 0.5, 0.5)
    assert groups["Sur"] == Group("Sur", 40, 1.0, 0.0)


def test_audit_mismatch_counts_a_level_the_model_never_predicts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    frame = signal()
    # Centro es todo alto, y el modelo le predice todo medio: alto no está entre lo predicho.
    predicted = frame["nivel"].where(frame["etiqueta"] != "Centro", "medio").to_numpy()
    monkeypatch.setattr(fairness, "cross_val_predict", lambda *args, **kwargs: predicted)
    groups = {g.label: g for g in audit(frame).groups}
    assert groups["Centro"] == Group("Centro", 40, 0.0, 1.0)


def test_audit_orders_from_the_best_label_to_the_worst() -> None:
    accuracies = [g.accuracy for g in audit(noisy_north()).groups]
    assert accuracies == sorted(accuracies, reverse=True)


def test_audit_skips_the_rows_without_a_value() -> None:
    frame = signal()
    frame.loc[0, "valor"] = None
    assert sum(g.rows for g in audit(frame).groups) == 119


def test_audit_needs_two_labels() -> None:
    frame = signal().assign(etiqueta="Sur")
    with pytest.raises(ValueError, match="dos etiquetas o más"):
        audit(frame)


def test_audit_uses_the_same_folds_as_the_rest() -> None:
    assert audit(noisy_north(), 3) == audit(noisy_north(), 3)


def write_snapshot(tmp_path: Path, frame: pd.DataFrame) -> Path:
    path = tmp_path / "instantanea.csv"
    frame.to_csv(path, index=False)
    return path


def test_equidad_with_a_fair_model_ends_with_code_0(tmp_path: Path) -> None:
    result = runner.invoke(cli.app, ["equidad", str(write_snapshot(tmp_path, signal()))])
    assert result.exit_code == 0
    assert "instantanea.csv: 120 medidas · 5 pliegues" in result.output
    assert "Acierto por etiqueta" in result.output
    assert "brecha de acierto 0.000, entre Centro y Sur: dentro de 0.1" in result.output


def test_equidad_with_a_gap_names_the_worst_label_and_ends_with_code_1(tmp_path: Path) -> None:
    result = runner.invoke(cli.app, ["equidad", str(write_snapshot(tmp_path, noisy_north()))])
    assert result.exit_code == 1
    assert "revisa los datos de Norte" in result.output


def test_equidad_accepts_a_wider_gap(tmp_path: Path) -> None:
    path = write_snapshot(tmp_path, noisy_north())
    result = runner.invoke(cli.app, ["equidad", str(path), "--brecha", "1"])
    assert result.exit_code == 0
    assert "dentro de 1" in result.output


def test_equidad_marks_the_labels_with_few_rows(tmp_path: Path) -> None:
    frame = signal(60)
    result = runner.invoke(cli.app, ["equidad", str(write_snapshot(tmp_path, frame))])
    assert result.exit_code == 0
    assert result.output.count("(pocas)") == 3
    assert "nada que comparar" in result.output


def test_equidad_with_one_label_ends_with_code_1(tmp_path: Path) -> None:
    path = write_snapshot(tmp_path, signal().assign(etiqueta="Sur"))
    result = runner.invoke(cli.app, ["equidad", str(path)])
    assert result.exit_code == 1
    assert "dos etiquetas o más" in result.output


def test_equidad_checks_the_fingerprint(tmp_path: Path) -> None:
    path = write_snapshot(tmp_path, signal())
    result = runner.invoke(cli.app, ["equidad", str(path), "--huella", "0" * 64])
    assert result.exit_code == 1


def test_equidad_without_the_file_ends_with_code_2(tmp_path: Path) -> None:
    result = runner.invoke(cli.app, ["equidad", str(tmp_path / "no.csv")])
    assert result.exit_code == 2


def test_fairness_is_imported_only_by_equidad() -> None:
    source = Path(cli.__file__).read_text(encoding="utf-8")
    assert source.count("import fairness") == 1
