"""Ejercicio 04 · Detectar la deriva: PSI, Kolmogórov-Smirnov, ventanas y deriva de concepto.

Ejecuta `uv run python main.py` después de cada paso y compara con el README.
"""

import numpy as np
import pandas as pd
from scipy.stats import ks_2samp
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score

CENTERS = {"Norte": 6.0, "Oeste": 15.0, "Sur": 25.0, "Este": 40.0, "Centro": 60.0}
EPSILON = 1e-4


def measurements(
    rows: int,
    seed: int,
    shift: float = 0.0,
    weights: dict[str, float] | None = None,
    scale: tuple[float, float] = (10.0, 50.0),
) -> pd.DataFrame:
    """Medidas con su nivel. shift desplaza los valores; weights cambia cuánto sale cada
    etiqueta; scale son los bordes de la escala: de bajo a medio y de medio a alto."""
    rng = np.random.default_rng(seed)
    shares = weights or dict.fromkeys(CENTERS, 1.0)
    p = np.array(list(shares.values())) / sum(shares.values())
    labels = rng.choice(list(shares), size=rows, p=p)
    values = rng.normal([CENTERS.get(label, 30.0) for label in labels], 6.0) + shift
    low, high = scale
    levels = np.where(values < low, "bajo", np.where(values < high, "medio", "alto"))
    return pd.DataFrame({"etiqueta": labels, "valor": values.round(1), "nivel": levels})


def psi(expected: np.ndarray, actual: np.ndarray) -> float:
    """El índice de estabilidad de la población entre dos repartos de proporciones."""
    expected = np.clip(expected, EPSILON, None)
    actual = np.clip(actual, EPSILON, None)
    return float(np.sum((actual - expected) * np.log(actual / expected)))


def level(value: float) -> str:
    return "estable" if value < 0.1 else "moderada" if value < 0.25 else "grave"


reference = measurements(2000, seed=1)
print("Ejercicio 04 · Detectar la deriva")
print(f"referencia: {len(reference)} medidas, valor medio {reference['valor'].mean():.1f}")

# ============================================
# PASO 1: El PSI de un valor
# ============================================
# Descomenta las siguientes líneas:


# def value_psi(values: pd.Series, base: pd.Series = reference["valor"]) -> float:
#     """El PSI de unos valores nuevos en diez intervalos con la misma cantidad de medidas
#     de la base: sus deciles. Lo que cae fuera, al primero o al último."""
#     edges = np.quantile(base, np.linspace(0, 1, 11))
#     expected = np.histogram(base, edges)[0] / len(base)
#     inside = np.clip(values, edges[0], edges[-1])
#     return psi(expected, np.histogram(inside, edges)[0] / len(values))


# for shift in [0.0, 2.0, 5.0, 10.0]:
#     new = measurements(500, seed=2, shift=shift)
#     value = value_psi(new["valor"])
#     print(f"desplazados {shift:4.1f}: PSI {value:.3f} · {level(value)}")

# ============================================
# PASO 2: Kolmogórov-Smirnov y el tamaño
# ============================================
# Descomenta las siguientes líneas:

# for rows in [200, 2000, 50000]:
#     before = measurements(rows, seed=3)["valor"]
#     after = measurements(rows, seed=4, shift=0.5)["valor"]
#     test = ks_2samp(before, after)
#     print(
#         f"{rows:>6} y {rows:>6} medidas, desplazadas 0.5: KS {test.statistic:.3f},"
#         f" p {test.pvalue:.4f} · PSI {value_psi(after, before):.3f}"
#     )

# ============================================
# PASO 3: El PSI de una etiqueta
# ============================================
# Descomenta las siguientes líneas:


# def label_psi(labels: pd.Series) -> float:
#     """El PSI de las etiquetas nuevas. Una etiqueta que falta en un lado cuenta como 0."""
#     before = reference["etiqueta"].value_counts(normalize=True)
#     after = labels.value_counts(normalize=True)
#     names = sorted(set(before.index) | set(after.index))
#     return psi(
#         before.reindex(names, fill_value=0).to_numpy(),
#         after.reindex(names, fill_value=0).to_numpy(),
#     )


# cases = {
#     "igual": measurements(500, seed=4),
#     "el doble de Centro": measurements(
#         500, seed=4, weights={**dict.fromkeys(CENTERS, 1.0), "Centro": 2.0}
#     ),
#     "sin Sur": measurements(500, seed=4, weights={**dict.fromkeys(CENTERS, 1.0), "Sur": 0.0}),
#     "con Puerto": measurements(500, seed=4, weights={**dict.fromkeys(CENTERS, 1.0), "Puerto": 0.5}),
# }
# for name, new in cases.items():
#     value = label_psi(new["etiqueta"])
#     print(f"{name:>18}: PSI {value:.3f} · {level(value)}")

# ============================================
# PASO 4: Vigilar por semanas
# ============================================
# Descomenta las siguientes líneas:

# shifts = [0, 0, 0, 0, 3, 6, 9, 12]
# alarm = None
# for week, shift in enumerate(shifts, 1):
#     value = value_psi(measurements(300, seed=10 + week, shift=shift)["valor"])
#     print(f"semana {week}: PSI {value:.3f} · {level(value)}")
#     if alarm is None and level(value) == "grave":
#         alarm = week
# print(f"primera alarma: semana {alarm}")

# ============================================
# PASO 5: Deriva de concepto
# ============================================
# Descomenta las siguientes líneas:

# x = pd.get_dummies(reference["etiqueta"], dtype="float64")
# model = LogisticRegression().fit(x, reference["nivel"])
# for name, scale in [("la escala de siempre", (10.0, 50.0)), ("la escala nueva", (20.0, 35.0))]:
#     new = measurements(1000, seed=5, scale=scale)
#     predicted = model.predict(pd.get_dummies(new["etiqueta"], dtype="float64")[x.columns])
#     print(
#         f"{name}: PSI de la etiqueta {label_psi(new['etiqueta']):.3f},"
#         f" del valor {value_psi(new['valor']):.3f}"
#         f" · exactitud equilibrada {balanced_accuracy_score(new['nivel'], predicted):.3f}"
#     )
