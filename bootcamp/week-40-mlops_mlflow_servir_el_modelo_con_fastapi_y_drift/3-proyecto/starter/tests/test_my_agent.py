# Tus tests de la semana 39: sustituye este ejemplo por al menos 6 tests tuyos (paso 11).
# Usa las funciones de test_agent.py (tools_of, calling, text_of, using, saying, agent_run)
# con los tipos y las estaciones de tu dominio: un filtro que no existe, una búsqueda vacía,
# dos herramientas en una vuelta, un agente que se queda sin vueltas, una nota con órdenes...
from observatorio.core.agent import Run, Step


def test_example_a_run_lists_its_tools_in_the_order_it_used_them() -> None:
    steps = (
        Step(1, "contar_notas", {"tipo": "averia"}, "20", False),
        Step(2, "buscar_notas", {"texto": "roto"}, "[]", False),
    )
    done = Run("Hay 20.", "end_turn", steps, 3, 1000, 100)
    assert done.tools == ("contar_notas", "buscar_notas")
