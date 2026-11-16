"""El modelo del nivel, medido etiqueta por etiqueta: ¿acierta igual con todas?

Qué: audit predice el nivel de cada medida por validación cruzada, con el mismo modelo que
`entrenar` (logística con la fuerza elegida por GridSearchCV en cada pliegue), y resume
cada etiqueta: cuántas medidas tiene, qué parte acierta y cuánto se aleja el reparto de
niveles predicho del real. Audit dice la brecha entre la mejor y la peor.
Para qué: una media alta puede esconder un grupo con el que el modelo falla. En tu dominio,
la etiqueta es un barrio, una sede, una clínica: si el modelo acierta menos en una, las
decisiones que se tomen con él la tratan peor.
Impacto: importa pandas y scikit-learn: core/__init__.py no lo reexporta, y la CLI lo
importa solo en `equidad`.
"""

from dataclasses import dataclass

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, cross_val_predict
from sklearn.pipeline import Pipeline

from observatorio.core.validation import INPUTS, STRENGTHS, folds, ordered, prepare

# Con menos medidas, el acierto de una etiqueta cambia mucho por azar: se muestra, pero no
# entra en la brecha. 30 es el mínimo habitual para fiarse de una proporción.
MIN_ROWS = 30
GAP = 0.1  # la brecha de acierto que se tolera entre la mejor etiqueta y la peor


@dataclass(frozen=True)
class Group:
    """Una etiqueta: sus medidas, su acierto y su desajuste.

    El desajuste es la mayor diferencia, entre todos los niveles, de la parte predicha a la
    real: si Norte tiene un 75 % de «bajo» y el modelo le predice un 100 %, es 0.25. Un
    modelo que exagera lo más frecuente de cada grupo amplifica sus diferencias."""

    label: str
    rows: int
    accuracy: float
    mismatch: float

    @property
    def enough(self) -> bool:
        return self.rows >= MIN_ROWS


@dataclass(frozen=True)
class Audit:
    """Las etiquetas, de la que más acierta a la que menos."""

    groups: tuple[Group, ...]

    @property
    def compared(self) -> tuple[Group, ...]:
        """Las etiquetas con medidas suficientes para compararlas."""
        return tuple(group for group in self.groups if group.enough)

    @property
    def gap(self) -> float:
        """El acierto de la mejor etiqueta menos el de la peor; 0 si hay menos de dos."""
        compared = self.compared
        if not compared:
            return 0.0
        # Con una sola etiqueta, la mejor y la peor son la misma: 0.
        return compared[0].accuracy - compared[-1].accuracy

    def fair(self, limit: float = GAP) -> bool:
        return self.gap <= limit


def audit(frame: pd.DataFrame, n_splits: int = 5) -> Audit:
    """Mide el modelo del nivel en cada etiqueta, con predicciones de validación cruzada:
    cada medida la predice un modelo que no la vio al entrenar."""
    rows = ordered(frame)
    if rows["etiqueta"].nunique() < 2:
        raise ValueError("hacen falta medidas de dos etiquetas o más para compararlas")
    x, y = rows[INPUTS], rows["nivel"]
    pipeline = Pipeline([("prepare", prepare()), ("model", LogisticRegression())])
    search = GridSearchCV(
        pipeline, {"model__C": STRENGTHS}, scoring="balanced_accuracy", cv=folds(n_splits, False)
    )
    predicted = cross_val_predict(search, x, y, cv=folds(n_splits, False))
    rows = rows.assign(predicho=predicted)
    groups = []
    for label, group in rows.groupby("etiqueta", sort=True):
        real = group["nivel"].value_counts(normalize=True)
        guessed = group["predicho"].value_counts(normalize=True)
        mismatch = real.sub(guessed, fill_value=0).abs().max()
        accuracy = (group["nivel"] == group["predicho"]).mean()
        groups.append(Group(str(label), len(group), float(accuracy), float(mismatch)))
    # Estable: con el mismo acierto, quedan en orden alfabético.
    groups.sort(key=lambda group: -group.accuracy)
    return Audit(tuple(groups))
