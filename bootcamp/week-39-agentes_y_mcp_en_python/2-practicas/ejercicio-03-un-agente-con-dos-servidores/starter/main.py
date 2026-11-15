"""Ejercicio 03 · Un agente con dos servidores: Claude usa herramientas de dos servidores MCP.

Ejecuta `uv run python main.py` después de cada paso y compara con el README.
"""

import hashlib
import json
import os
import sys
from collections.abc import AsyncIterator
from contextlib import AsyncExitStack, asynccontextmanager
from pathlib import Path
from typing import Any

import anthropic
import anyio
import httpx2
from anthropic.lib.tools.mcp import async_mcp_tool
from mcp import Client
from mcp.client.stdio import StdioServerParameters

MODEL = "claude-sonnet-5-5"


class Replay(httpx2.AsyncBaseTransport):
    """Repite las respuestas de respuestas.json sin salir a Internet: no hace falta clave.

    Cada respuesta está guardada con la huella de su petición (el cuerpo JSON). Si cambias
    una petición, la huella cambia y no hay respuesta: pruébala con tu clave (README)."""

    def __init__(self, path: Path) -> None:
        self.answers = json.loads(path.read_text(encoding="utf-8"))

    async def handle_async_request(self, request: httpx2.Request) -> httpx2.Response:
        body = json.dumps(json.loads(request.content), sort_keys=True)
        fingerprint = hashlib.sha256(body.encode()).hexdigest()
        if fingerprint not in self.answers:
            raise LookupError("respuestas.json no tiene esta petición: ¿la has cambiado?")
        status, answer = self.answers[fingerprint]
        return httpx2.Response(status, json=answer)


def make_client() -> anthropic.AsyncAnthropic:
    """Con CLAUDE_REAL=1, la API de verdad (y tu ANTHROPIC_API_KEY); si no, la grabación."""
    if os.environ.get("CLAUDE_REAL") == "1":
        return anthropic.AsyncAnthropic()
    transport = Replay(Path("respuestas.json"))
    return anthropic.AsyncAnthropic(
        api_key="grabacion",
        max_retries=0,
        http_client=httpx2.AsyncClient(transport=transport),
    )


claude = make_client()
# Cada servidor es un programa aparte: el cliente lo lanza y le habla por stdin y stdout.
# sys.executable es el Python de este entorno, el que tiene el SDK de MCP instalado.
SERVERS = {
    "estaciones": StdioServerParameters(command=sys.executable, args=["estaciones.py"]),
    "almacen": StdioServerParameters(command=sys.executable, args=["almacen.py"]),
}
SYSTEM = "Respondes en español, en dos frases como mucho. Usa las herramientas para comprobarlo."

print("Ejercicio 03 · Un agente con dos servidores")

# ============================================
# PASO 1: Un servidor por stdio
# ============================================
# Descomenta las siguientes líneas:


# async def one() -> None:
#     async with Client(SERVERS["estaciones"]) as client:
#         print("servidor:", client.server_info.name)
#         print("herramientas:", [tool.name for tool in (await client.list_tools()).tools])
#         print("recursos:", [str(r.uri) for r in (await client.list_resources()).resources])


# anyio.run(one)

# ============================================
# PASO 2: Dos servidores a la vez
# ============================================
# Descomenta las siguientes líneas:


# @asynccontextmanager
# async def connect() -> AsyncIterator[dict[str, Client]]:
#     """Un cliente por servidor, abiertos a la vez; al salir, se cierran todos."""
#     async with AsyncExitStack() as stack:
#         clients = {}
#         for name, params in SERVERS.items():
#             clients[name] = await stack.enter_async_context(Client(params))
#         yield clients


# async def two() -> None:
#     async with connect() as clients:
#         for name, client in clients.items():
#             print(f"{name}:", [tool.name for tool in (await client.list_tools()).tools])


# anyio.run(two)

# ============================================
# PASO 3: Un nombre por herramienta
# ============================================
# Descomenta las siguientes líneas:


# async def catalog(
#     clients: dict[str, Client],
# ) -> tuple[list[Any], dict[str, tuple[Client, str]]]:
#     """Las herramientas de todos los servidores, con el servidor delante del nombre, y a qué
#     cliente y con qué nombre original hay que llamar cada una."""
#     definitions: list[Any] = []
#     routes: dict[str, tuple[Client, str]] = {}
#     for server, client in clients.items():
#         for tool in (await client.list_tools()).tools:
#             name = f"{server}__{tool.name}"
#             routes[name] = (client, tool.name)
#             definitions.append(
#                 {"name": name, "description": tool.description, "input_schema": tool.input_schema}
#             )
#     return definitions, routes


# async def three() -> None:
#     async with connect() as clients:
#         definitions, _ = await catalog(clients)
#         for definition in definitions:
#             print(f"{definition['name']} · {definition['description']}")


# anyio.run(three)

# ============================================
# PASO 4: El agente
# ============================================
# Descomenta las siguientes líneas:


# async def agent(question: str, context: str = "") -> None:
#     """El bucle del agente con las herramientas de los dos servidores, hasta 5 vueltas."""
#     async with connect() as clients:
#         definitions, routes = await catalog(clients)
#         messages: list[Any] = [{"role": "user", "content": context + question}]
#         for turn in range(1, 6):
#             response = await claude.messages.create(
#                 model=MODEL, max_tokens=500, system=SYSTEM, tools=definitions, messages=messages
#             )
#             if response.stop_reason != "tool_use":
#                 print(next(block.text for block in response.content if block.type == "text"))
#                 return
#             messages.append({"role": "assistant", "content": response.content})
#             results = []
#             for block in response.content:
#                 if block.type != "tool_use":
#                     continue
#                 client, tool = routes[block.name]
#                 result = await client.call_tool(tool, block.input)
#                 text = "\n".join(c.text for c in result.content if c.type == "text")
#                 arguments = json.dumps(block.input, ensure_ascii=False)
#                 print(f"  vuelta {turn}: {block.name}({arguments}) → {text.replace(chr(10), ' ')}")
#                 results.append(
#                     {
#                         "type": "tool_result",
#                         "tool_use_id": block.id,
#                         "content": text,
#                         "is_error": result.is_error,
#                     }
#                 )
#             messages.append({"role": "user", "content": results})
#         print("sin respuesta: se acabaron las vueltas")


# anyio.run(agent, "¿Se puede arreglar hoy el analizador de ozono de Norte? Si hay pieza, resérvala.")

# ============================================
# PASO 5: Un recurso como contexto
# ============================================
# Descomenta las siguientes líneas:


# async def network() -> str:
#     async with Client(SERVERS["estaciones"]) as client:
#         contents = (await client.read_resource("estaciones://red")).contents
#         return contents[0].text  # type: ignore[union-attr]


# red = anyio.run(network)
# print("contexto:", red)
# anyio.run(agent, "¿Qué estaciones tienen el ozono en servicio?", f"<red>{red}</red>\n")

# ============================================
# PASO 6: Lo mismo con el SDK de Anthropic
# ============================================
# Descomenta las siguientes líneas:


# async def runner() -> None:
#     async with Client(SERVERS["almacen"]) as client:
#         tools = (await client.list_tools()).tools
#         run = claude.beta.messages.tool_runner(
#             model=MODEL,
#             max_tokens=500,
#             system=SYSTEM,
#             max_iterations=5,
#             tools=[async_mcp_tool(tool, client) for tool in tools],
#             messages=[{"role": "user", "content": "¿Cuántos filtros de partículas quedan?"}],
#         )
#         final = await run.until_done()
#         print(next(block.text for block in final.content if block.type == "text"))


# anyio.run(runner)
