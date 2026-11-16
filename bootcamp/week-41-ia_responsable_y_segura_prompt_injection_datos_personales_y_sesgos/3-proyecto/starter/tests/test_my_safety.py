# Tus tests de la semana 41: sustituye este ejemplo por al menos 6 tests tuyos (paso 11).
# Usa notas y etiquetas de tu dominio: un dato personal que tu dominio tenga y estos no
# (una matrícula, un número de historia clínica...), una frase sospechosa escrita a tu
# manera, una nota normal que no debe dar aviso, una etiqueta con la que tu modelo falle...
from observatorio.core.safety import redact


def test_example_a_mobile_with_the_prefix_is_redacted() -> None:
    assert redact("Avisar al +34 698 765 432") == "Avisar al [telefono]"
