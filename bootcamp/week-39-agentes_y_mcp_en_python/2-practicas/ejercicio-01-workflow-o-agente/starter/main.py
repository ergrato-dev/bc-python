"""Ejercicio 01 · ¿Workflow o agente?: la misma nota, cinco formas de trabajarla con Claude.

Ejecuta `uv run python main.py` después de cada paso y compara con el README.
"""

import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import anthropic
import httpx2

MODEL = "claude-sonnet-5-5"
PRICES = (2.00, 10.00)  # dólares por millón de tokens de entrada y de salida


class Replay(httpx2.BaseTransport):
    """Repite las respuestas de respuestas.json sin salir a Internet: no hace falta clave.

    Cada respuesta está guardada con la huella de su petición (el cuerpo JSON). Si cambias
    una petición, la huella cambia y no hay respuesta: pruébala con tu clave (README)."""

    def __init__(self, path: Path) -> None:
        self.answers = json.loads(path.read_text(encoding="utf-8"))

    def handle_request(self, request: httpx2.Request) -> httpx2.Response:
        body = json.dumps(json.loads(request.content), sort_keys=True)
        fingerprint = hashlib.sha256(body.encode()).hexdigest()
        if fingerprint not in self.answers:
            raise LookupError("respuestas.json no tiene esta petición: ¿la has cambiado?")
        status, answer = self.answers[fingerprint]
        return httpx2.Response(status, json=answer)


def make_client() -> anthropic.Anthropic:
    """Con CLAUDE_REAL=1, la API de verdad (y tu ANTHROPIC_API_KEY); si no, la grabación."""
    if os.environ.get("CLAUDE_REAL") == "1":
        return anthropic.Anthropic()
    transport = Replay(Path("respuestas.json"))
    return anthropic.Anthropic(
        api_key="grabacion",
        max_retries=0,
        http_client=httpx2.Client(transport=transport),
    )


client = make_client()
NOTE = (
    "Estación Norte, 14 de octubre: el analizador de ozono se apagó por un corte de energía."
    " Al volver la corriente da lecturas negativas. Se pidió una fuente de alimentación nueva."
)
calls: list[tuple[str, int, int]] = []  # (forma, tokens de entrada, tokens de salida)


def ask(way: str, prompt: str, system: str = "Respondes en español.", max_tokens: int = 300) -> str:
    """Una petición a Claude: su texto. Apunta los tokens en `calls`, con la forma que la usa."""
    response = client.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )
    calls.append((way, response.usage.input_tokens, response.usage.output_tokens))
    return next(block.text for block in response.content if block.type == "text")


print("Ejercicio 01 · ¿Workflow o agente?")

# ============================================
# PASO 1: Una sola llamada
# ============================================
# Descomenta las siguientes líneas:
# notice = ask("una llamada", f"Escribe un aviso de dos frases para la guardia.\n<nota>{NOTE}</nota>")
# print(notice)

# ============================================
# PASO 2: Encadenar, con una puerta en medio
# ============================================
# Descomenta las siguientes líneas:
# facts = ask(
#     "encadenar",
#     "Extrae de la nota un JSON con las claves estacion, equipo, causa y estado."
#     f" Responde solo con el JSON.\n<nota>{NOTE}</nota>",
# )
# data = json.loads(facts)
# print("datos:", data)
# # La puerta: código normal entre dos llamadas. Si falta un dato, no se gasta la segunda.
# missing = [key for key in ["estacion", "equipo", "causa", "estado"] if not data.get(key)]
# if missing:
#     print("faltan datos, no se escribe el aviso:", missing)
# else:
#     print(
#         ask("encadenar", f"Escribe un aviso de dos frases para la guardia con estos datos: {facts}")
#     )

# ============================================
# PASO 3: Enrutar
# ============================================
# Descomenta las siguientes líneas:
# ROUTES = {
#     "averia": "Eres el técnico de guardia. Di qué revisar primero, en una frase.",
#     "limpieza": "Eres el encargado de limpieza. Di qué material llevar, en una frase.",
#     "calibracion": "Eres el responsable de calidad. Di qué patrón usar, en una frase.",
# }
# kind = ask(
#     "enrutar",
#     f"¿De qué tipo es la nota? Responde solo averia, limpieza o calibracion.\n<nota>{NOTE}</nota>",
#     max_tokens=5,
# ).strip()
# print("tipo:", kind)
# print(ask("enrutar", f"<nota>{NOTE}</nota>", system=ROUTES.get(kind, ROUTES["averia"])))

# ============================================
# PASO 4: Paralelizar
# ============================================
# Descomenta las siguientes líneas:
# ASPECTS = {
#     "seguridad": "¿Hay algún riesgo para las personas? Responde en una frase.",
#     "datos": "¿Qué datos pueden no ser válidos? Responde en una frase.",
#     "repuestos": "¿Qué pieza hace falta? Responde en una frase.",
# }
# # Tres peticiones a la vez, cada una en su hilo: tardan lo que la más lenta, no la suma.
# with ThreadPoolExecutor() as pool:
#     texts = pool.map(
#         lambda question: ask("paralelizar", f"<nota>{NOTE}</nota>\n{question}"), ASPECTS.values()
#     )
#     for aspect, text in zip(ASPECTS, texts, strict=True):
#         print(f"{aspect}: {text}")

# ============================================
# PASO 5: Un agente
# ============================================
# Descomenta las siguientes líneas:
# STATIONS = {"Norte": {"ozono": "apagado desde el 14/10", "pm10": "en servicio"}}
# STORE = {"fuente de alimentación": 0, "filtro de partículas": 12}
# TOOLS: list[Any] = [
#     {
#         "name": "estado_estacion",
#         "description": "El estado actual de cada equipo de una estación.",
#         "input_schema": {
#             "type": "object",
#             "properties": {"estacion": {"type": "string"}},
#             "required": ["estacion"],
#         },
#     },
#     {
#         "name": "almacen",
#         "description": "Cuántas unidades de una pieza quedan en el almacén.",
#         "input_schema": {
#             "type": "object",
#             "properties": {"pieza": {"type": "string"}},
#             "required": ["pieza"],
#         },
#     },
# ]


# def run_tool(name: str, arguments: dict[str, Any]) -> str:
#     if name == "estado_estacion":
#         return json.dumps(STATIONS.get(arguments["estacion"], {}), ensure_ascii=False)
#     return str(STORE.get(arguments["pieza"], 0))


# messages: list[Any] = [
#     {
#         "role": "user",
#         "content": "Prepara un aviso de dos frases para la guardia. Comprueba antes el estado"
#         f" de la estación y si hay en el almacén la pieza que hace falta.\n<nota>{NOTE}</nota>",
#     }
# ]
# for turn in range(1, 6):
#     response = client.messages.create(
#         model=MODEL, max_tokens=500, system="Respondes en español.", tools=TOOLS, messages=messages
#     )
#     calls.append(("agente", response.usage.input_tokens, response.usage.output_tokens))
#     if response.stop_reason != "tool_use":
#         print(next(block.text for block in response.content if block.type == "text"))
#         break
#     messages.append({"role": "assistant", "content": response.content})
#     results = []
#     for block in response.content:
#         if block.type == "tool_use":
#             result = run_tool(block.name, block.input)
#             print(
#                 f"  vuelta {turn}: {block.name}({json.dumps(block.input, ensure_ascii=False)}) → {result}"
#             )
#             results.append({"type": "tool_result", "tool_use_id": block.id, "content": result})
#     messages.append({"role": "user", "content": results})

# ============================================
# PASO 6: Comparar
# ============================================
# Descomenta las siguientes líneas:
# print(f"{'forma':<12} {'llamadas':>8} {'entrada':>8} {'salida':>7} {'dólares':>8}")
# for way in dict.fromkeys(name for name, _, _ in calls):
#     mine = [(i, o) for name, i, o in calls if name == way]
#     tokens_in, tokens_out = sum(i for i, _ in mine), sum(o for _, o in mine)
#     cost = (tokens_in * PRICES[0] + tokens_out * PRICES[1]) / 1_000_000
#     print(f"{way:<12} {len(mine):>8} {tokens_in:>8} {tokens_out:>7} {cost:>8.4f}")
