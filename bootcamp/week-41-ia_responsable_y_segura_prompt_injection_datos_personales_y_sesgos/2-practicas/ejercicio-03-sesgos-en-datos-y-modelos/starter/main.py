"""Ejercicio 03 · Sesgos en los datos y en el modelo: tasas, paridad, proxies y errores.

Ejecuta `uv run python main.py` después de cada paso y compara con el README.
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split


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


data = notices()
train, test = train_test_split(data, test_size=0.3, random_state=41, stratify=data["barrio"])
print("Ejercicio 03 · Sesgos en los datos y en el modelo")
print(f"{len(data)} avisos: {len(train)} para entrenar, {len(test)} para medir")

# ============================================
# PASO 1: Las tasas de cada grupo
# ============================================
# Descomenta las siguientes líneas:

# print("\n--- PASO 1 ---")
# summary = data.groupby("barrio").agg(
#     avisos=("gravedad", "size"),
#     gravedad=("gravedad", "mean"),
#     urgentes=("urgente", "mean"),
#     marcados=("marcado", "mean"),
# )
# print(summary.round(3).to_string())

# ============================================
# PASO 2: Paridad demográfica
# ============================================
# Descomenta las siguientes líneas:


# def fit(columns: list[str]) -> np.ndarray:
#     """Entrena con las etiquetas del historial y predice los avisos de prueba."""
#     x = pd.get_dummies(train[columns], dtype=float)
#     model = LogisticRegression().fit(x, train["marcado"])
#     return model.predict(
#         pd.get_dummies(test[columns], dtype=float).reindex(columns=x.columns, fill_value=0)
#     )


# def parity(predicted: np.ndarray) -> tuple[float, float, float]:
#     """La parte de avisos que el modelo marca urgentes en cada barrio, y su cociente."""
#     rates = pd.Series(predicted).groupby(test["barrio"].to_numpy()).mean()
#     return rates["centro"], rates["periferia"], rates["periferia"] / rates["centro"]


# print("\n--- PASO 2 ---")
# with_barrio = fit(["gravedad", "distancia", "barrio"])
# centre, periphery, ratio = parity(with_barrio)
# print(f"marcados urgentes: centro {centre:.3f} · periferia {periphery:.3f}")
# print(
#     f"diferencia {centre - periphery:.3f} · cociente {ratio:.2f} (la regla del 80 %: {ratio >= 0.8})"
# )

# ============================================
# PASO 3: Quitar la columna no basta
# ============================================
# Descomenta las siguientes líneas:

# print("\n--- PASO 3 ---")
# without = fit(["gravedad", "distancia"])
# print(f"sin barrio: cociente {parity(without)[2]:.2f}")
# only_severity = fit(["gravedad"])
# print(f"solo gravedad: cociente {parity(only_severity)[2]:.2f}")
# guess = (data["distancia"] > 5).map({True: "periferia", False: "centro"})
# print(f"la distancia acierta el barrio en el {(guess == data['barrio']).mean():.1%} de los avisos")

# ============================================
# PASO 4: Igualdad de oportunidades
# ============================================
# Descomenta las siguientes líneas:


# def rates_by_group(predicted: np.ndarray, truth: str) -> pd.DataFrame:
#     """Por barrio: de los urgentes de verdad, cuántos marca (TPR); de los que no, cuántos (FPR)."""
#     frame = pd.DataFrame(
#         {"barrio": test["barrio"].to_numpy(), "y": test[truth].to_numpy(), "p": predicted}
#     )
#     return frame.groupby("barrio").apply(
#         lambda g: pd.Series(
#             {
#                 "acierto": (g["y"] == g["p"]).mean(),
#                 "TPR": g.loc[g["y"], "p"].mean(),
#                 "FPR": g.loc[~g["y"], "p"].mean(),
#             }
#         ),
#         include_groups=False,
#     )


# print("\n--- PASO 4 ---")
# print("frente al historial (marcado):")
# print(rates_by_group(without, "marcado").round(3).to_string())
# print("frente a lo que de verdad era urgente:")
# print(rates_by_group(without, "urgente").round(3).to_string())

# ============================================
# PASO 5: Pocos datos, más error
# ============================================
# Descomenta las siguientes líneas:


# def interval(hits: np.ndarray, seed: int = 5) -> tuple[float, float]:
#     """El intervalo del 95 % del acierto, con 1000 remuestreos (bootstrap, semana 28)."""
#     rng = np.random.default_rng(seed)
#     samples = [rng.choice(hits, size=len(hits)).mean() for _ in range(1000)]
#     low, high = np.quantile(samples, [0.025, 0.975])
#     return float(low), float(high)


# print("\n--- PASO 5 ---")
# hits = only_severity == test["urgente"].to_numpy()
# for barrio in ["centro", "periferia"]:
#     group = hits[test["barrio"].to_numpy() == barrio]
#     low, high = interval(group)
#     print(
#         f"{barrio}: {len(group)} avisos de prueba · acierto {group.mean():.3f} [{low:.3f}, {high:.3f}]"
#     )
