# Tus tests de la semana 40: sustituye este ejemplo por al menos 6 tests tuyos (paso 11).
# Usa las funciones de test_mlops.py (store, save, shifted, blurred) con las etiquetas y los
# valores de tu dominio: una etiqueta nueva, una que desaparece, un valor que se desplaza
# poco y uno que se desplaza mucho, un modelo peor que el de producción, una vuelta atrás...
import numpy as np

from observatorio.core.mlops import Drift, psi


def test_example_a_small_change_in_the_shares_is_stable() -> None:
    value = psi(np.array([0.5, 0.5]), np.array([0.52, 0.48]))
    assert Drift("etiqueta", value).level == "estable"
