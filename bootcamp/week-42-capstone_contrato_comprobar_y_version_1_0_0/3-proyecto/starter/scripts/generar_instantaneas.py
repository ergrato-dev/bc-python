"""Genera dos instantáneas de ejemplo para la semana 40: entrenamiento.csv y nuevas.csv.

Uso: uv run python scripts/generar_instantaneas.py

entrenamiento.csv: 2000 medidas en las que la etiqueta dice mucho del nivel, para que el
modelo tenga algo que aprender. nuevas.csv: 500 medidas de después, con los valores más
altos y más Centro: datos que derivan. La semilla es fija: salen siempre los mismos archivos.
Cambia CENTERS por las etiquetas de tu dominio.
"""

import csv
import random
from pathlib import Path

CENTERS = {"Norte": 6.0, "Oeste": 15.0, "Sur": 25.0, "Este": 40.0, "Centro": 60.0}
SPREAD = 6.0


def level(value: float) -> str:
    return "bajo" if value < 10 else "medio" if value < 50 else "alto"


def write(path: Path, rows: int, shift: float, weights: list[float], seed: int) -> None:
    rng = random.Random(seed)
    with path.open("w", newline="", encoding="utf-8") as file:
        out = csv.writer(file, lineterminator="\n")
        out.writerow(["carga", "posicion", "etiqueta", "valor", "nivel"])
        for position in range(rows):
            label = rng.choices(list(CENTERS), weights)[0]
            value = round(max(0.0, rng.gauss(CENTERS[label] + shift, SPREAD)), 1)
            out.writerow([1, position, label, value, level(value)])


if __name__ == "__main__":
    write(Path("entrenamiento.csv"), 2000, 0.0, [1, 1, 1, 1, 1], 40)
    write(Path("nuevas.csv"), 500, 10.0, [1, 1, 1, 1, 3], 41)
