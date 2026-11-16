"""Ejercicio 04 · Mitigar y documentar: etiquetas, pesos, umbrales, límites y la ficha.

Ejecuta `uv run python main.py` después de cada paso y compara con el README.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

INPUTS = ["gravedad", "distancia"]


def notices(rows: int = 3000, seed: int = 41) -> pd.DataFrame:
    """Avisos de vecinos: gravedad, distancia a la estación más cercana, barrio, si de
    verdad era urgente y si se marcó urgente. En la periferia, el historial marcó menos
    avisos urgentes con la misma gravedad: el sesgo está en las etiquetas, no en el mundo."""
    rng = np.random.default_rng(seed)
    barrio = rng.choice(["centro", "periferia"], size=rows, p=[0.8, 0.2])
    periphery = barrio == "periferia"
    gravedad = rng.normal(0, 1, rows).round(2)
    distancia = np.where(periphery, rng.normal(8, 1.5, rows), rng.normal(2, 1, rows)).round(1)
    real = gravedad + rng.normal(0, 0.3, rows) > 0.5
    marcado = gravedad + rng.normal(0, 0.3, rows) - 0.8 * periphery > 0.5
    return pd.DataFrame(
        {
            "barrio": barrio,
            "gravedad": gravedad,
            "distancia": distancia,
            "urgente": real,
            "marcado": marcado,
        }
    )


def report(name: str, predicted: np.ndarray) -> dict[str, float]:
    """Frente a lo que de verdad era urgente: el acierto, el cociente de marcados
    (periferia entre centro) y la parte de urgentes que marca en cada barrio (TPR)."""
    frame = pd.DataFrame(
        {"barrio": test["barrio"].to_numpy(), "y": test["urgente"].to_numpy(), "p": predicted}
    )
    marked = frame.groupby("barrio")["p"].mean()
    tpr = frame[frame["y"]].groupby("barrio")["p"].mean()
    result = {
        "acierto": float((frame["y"] == frame["p"]).mean()),
        "cociente": float(marked["periferia"] / marked["centro"]),
        "TPR centro": float(tpr["centro"]),
        "TPR periferia": float(tpr["periferia"]),
    }
    print(f"{name:22} " + " · ".join(f"{key} {value:.3f}" for key, value in result.items()))
    return result


data = notices()
train, test = train_test_split(data, test_size=0.3, random_state=41, stratify=data["barrio"])
biased = LogisticRegression().fit(train[INPUTS], train["marcado"])
print("Ejercicio 04 · Mitigar y documentar")
before = report("historial", biased.predict(test[INPUTS]))

# ============================================
# PASO 1: Arreglar las etiquetas
# ============================================
# Descomenta las siguientes líneas:

# print("\n--- PASO 1 ---")
# # Una revisión de 300 avisos al azar: alguien comprueba si de verdad eran urgentes.
# reviewed = train.sample(300, random_state=1)
# relabeled = LogisticRegression().fit(reviewed[INPUTS], reviewed["urgente"])
# report("300 revisados", relabeled.predict(test[INPUTS]))
# everything = LogisticRegression().fit(train[INPUTS], train["urgente"])
# report("todos revisados", everything.predict(test[INPUTS]))

# ============================================
# PASO 2: Reponderar
# ============================================
# Descomenta las siguientes líneas:

# print("\n--- PASO 2 ---")
# # Cada combinación de barrio y etiqueta pesa lo que pesaría si fueran independientes.
# share_group = train["barrio"].value_counts(normalize=True)
# share_label = train["marcado"].value_counts(normalize=True)
# share_both = train.groupby(["barrio", "marcado"]).size() / len(train)
# weights = train.apply(
#     lambda row: (
#         share_group[row["barrio"]]
#         * share_label[row["marcado"]]
#         / share_both[(row["barrio"], row["marcado"])]
#     ),
#     axis=1,
# )
# print(weights.groupby([train["barrio"], train["marcado"]]).first().round(2).to_string())
# weighted = LogisticRegression().fit(train[INPUTS], train["marcado"], sample_weight=weights)
# report("reponderado", weighted.predict(test[INPUTS]))

# ============================================
# PASO 3: Un umbral por grupo
# ============================================
# Descomenta las siguientes líneas:

# print("\n--- PASO 3 ---")
# scores = biased.predict_proba(test[INPUTS])[:, 1]
# periphery = test["barrio"].to_numpy() == "periferia"
# target = (scores[~periphery] >= 0.5).mean()
# # El umbral de la periferia que marca la misma parte de avisos que el 0.5 del centro.
# threshold = float(np.quantile(scores[periphery], 1 - target))
# print(f"umbral del centro 0.500 · de la periferia {threshold:.3f}")
# adjusted = np.where(periphery, scores >= threshold, scores >= 0.5)
# report("umbral por barrio", adjusted)

# ============================================
# PASO 4: No se puede todo a la vez
# ============================================
# Descomenta las siguientes líneas:

# print("\n--- PASO 4 ---")
# rng = np.random.default_rng(4)
# for barrio, base in [("A", 0.3), ("B", 0.1)]:
#     # Una puntuación calibrada: de los avisos con puntuación s, una parte s es urgente.
#     score = rng.beta(base * 4, (1 - base) * 4, 100_000)
#     urgent = rng.random(100_000) < score
#     marked = score >= 0.5
#     print(
#         f"grupo {barrio}: urgentes {urgent.mean():.3f}"
#         f" · de los de puntuación 0.6-0.7, urgentes {urgent[(score >= 0.6) & (score < 0.7)].mean():.3f}"
#         f" · TPR {marked[urgent].mean():.3f} · FPR {marked[~urgent].mean():.3f}"
#     )

# ============================================
# PASO 5: La ficha del modelo
# ============================================
# Descomenta las siguientes líneas:

# print("\n--- PASO 5 ---")
# final = everything.predict(test[INPUTS])
# metrics = report("modelo de la ficha", final)
# card = f"""# Ficha del modelo: prioridad de avisos

# - **Qué hace**: marca un aviso como urgente a partir de su gravedad y su distancia.
# - **Para qué no sirve**: decidir sin una persona; avisos de otra ciudad.
# - **Datos**: {len(train)} avisos de entrenamiento, etiquetas revisadas una a una.
# - **Por barrio**: TPR centro {metrics["TPR centro"]:.3f}, periferia {metrics["TPR periferia"]:.3f};
#   cociente de marcados {metrics["cociente"]:.2f}.
# - **Límites**: la periferia tiene {periphery.sum()} avisos de prueba; su acierto varía más.
# - **Antes de este modelo**: el historial marcaba menos la periferia (cociente {before["cociente"]:.2f}).
# """
# Path("salida").mkdir(exist_ok=True)
# Path("salida/ficha.md").write_text(card, encoding="utf-8")
# print(f"salida/ficha.md: {len(card.splitlines())} líneas")
