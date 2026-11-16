# Tus tests de la semana 42: sustituye este ejemplo por al menos 6 tests tuyos (paso 10).
# Piensa en tu CLI y en quien la usa: un comando de tu dominio que desaparece, una opción
# corta que se queda sin su forma larga, un argumento que pasa a tener valor por defecto,
# la versión que pide cada caso, una comprobación de `comprobar` que en tu máquina avisa...
from observatorio.core.release import Change, Version, needed


def test_example_a_new_option_after_a_patch_needs_the_next_minor() -> None:
    changes = (Change("resumir --desde", "nuevo", False),)
    assert needed(Version(1, 0, 3), changes) == Version(1, 1, 0)
