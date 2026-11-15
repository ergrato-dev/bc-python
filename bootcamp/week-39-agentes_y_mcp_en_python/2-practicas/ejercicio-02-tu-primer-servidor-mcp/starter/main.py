"""Ejercicio 02 · Tu primer servidor MCP: herramientas, errores, recursos y prompts.

Ejecuta `uv run python main.py` después de cada paso y compara con el README.
"""

import json
from collections.abc import Awaitable, Callable
from typing import Annotated

import anyio
from mcp import Client
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

STATIONS = {
    "Norte": {"ozono": "apagado", "pm10": "en servicio", "viento": "en servicio"},
    "Sur": {"ozono": "en servicio", "pm10": "en calibración"},
}
READINGS = {"Norte": [41.0, 39.5, 38.2, 36.9, 35.1, 33.8, 31.0, 29.4], "Sur": [22.1, 23.4, 24.0]}

# WARNING: sin él, el servidor anuncia cada petición que recibe.
mcp = MCPServer(
    "estaciones", instructions="El estado de la red de estaciones.", log_level="WARNING"
)


def show(action: Callable[[Client], Awaitable[None]]) -> None:
    """Conecta un cliente MCP al servidor, en memoria, y hace `action` con él."""

    async def main() -> None:
        async with Client(mcp) as client:
            await action(client)

    anyio.run(main)


print("Ejercicio 02 · Tu primer servidor MCP")

# ============================================
# PASO 1: Una herramienta
# ============================================
# Descomenta las siguientes líneas:


# @mcp.tool()
# def estado_estacion(estacion: str) -> dict[str, str]:
#     """El estado de cada equipo de una estación."""
#     return STATIONS[estacion]


# async def list_tools(client: Client) -> None:
#     for tool in (await client.list_tools()).tools:
#         print(f"{tool.name} · {tool.description}")
#         print("  entrada:", json.dumps(tool.input_schema, ensure_ascii=False))


# show(list_tools)

# ============================================
# PASO 2: Llamarla
# ============================================
# Descomenta las siguientes líneas:


# async def call_north(client: Client) -> None:
#     result = await client.call_tool("estado_estacion", {"estacion": "Norte"})
#     print("error:", result.is_error)
#     print("texto:", result.content[0].text.replace("\n", " "))
#     print("estructurado:", result.structured_content)


# show(call_north)

# ============================================
# PASO 3: Errores
# ============================================
# Descomenta las siguientes líneas:


# @mcp.tool()
# def equipos(estacion: str, estado: str) -> list[str]:
#     """Los equipos de una estación que están en un estado ("en servicio", "apagado"...)."""
#     if estacion not in STATIONS:
#         # ToolError: el mensaje llega al cliente tal cual. Que diga cómo corregir la llamada.
#         raise ToolError(f"no existe la estación {estacion}; valen: {', '.join(STATIONS)}")
#     return [name for name, state in STATIONS[estacion].items() if state == estado]


# async def call_wrong(client: Client) -> None:
#     for name, arguments in [
#         ("estado_estacion", {"estacion": "Oeste"}),
#         ("equipos", {"estacion": "Oeste", "estado": "apagado"}),
#         ("equipos", {"estacion": "Norte"}),
#     ]:
#         result = await client.call_tool(name, arguments)
#         text = result.content[0].text.splitlines()[0]
#         print(f"{name}{arguments} → error: {result.is_error} · {text}")


# show(call_wrong)

# ============================================
# PASO 4: Describir bien una herramienta
# ============================================
# Descomenta las siguientes líneas:


# @mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=False))
# def ultimas_lecturas(
#     estacion: Annotated[str, Field(description="Norte o Sur.")],
#     n: Annotated[int, Field(ge=1, le=24, description="Cuántas lecturas, de la más reciente.")] = 6,
# ) -> list[float]:
#     """Las últimas lecturas de ozono de una estación, en µg/m³, de la más antigua a la última.

#     Úsala para ver una tendencia; para saber si un equipo funciona, usa estado_estacion."""
#     return READINGS[estacion][-n:]


# async def describe(client: Client) -> None:
#     tool = next(t for t in (await client.list_tools()).tools if t.name == "ultimas_lecturas")
#     print("descripción:", tool.description)
#     print("entrada:", json.dumps(tool.input_schema["properties"], ensure_ascii=False))
#     print("anotaciones:", tool.annotations)
#     for n in [3, 100]:
#         result = await client.call_tool("ultimas_lecturas", {"estacion": "Norte", "n": n})
#         if result.is_error:
#             print(f"n={n} → error:", result.content[0].text.splitlines()[1:3])
#         else:
#             print(f"n={n} →", result.structured_content)


# show(describe)

# ============================================
# PASO 5: Recursos
# ============================================
# Descomenta las siguientes líneas:


# @mcp.resource("estaciones://red", mime_type="application/json")
# def red() -> str:
#     """Las estaciones de la red y sus equipos."""
#     return json.dumps({name: list(equipment) for name, equipment in STATIONS.items()})


# @mcp.resource("estaciones://{nombre}/manual")
# def manual(nombre: str) -> str:
#     """El manual de mantenimiento de una estación."""
#     return f"Manual de {nombre}: el filtro se cambia cada 30 días."


# async def resources(client: Client) -> None:
#     for resource in (await client.list_resources()).resources:
#         print("recurso:", resource.uri, "·", resource.description)
#     for template in (await client.list_resource_templates()).resource_templates:
#         print("plantilla:", template.uri_template, "·", template.description)
#     for uri in ["estaciones://red", "estaciones://Sur/manual"]:
#         contents = (await client.read_resource(uri)).contents
#         print(f"{uri} →", contents[0].text)


# show(resources)

# ============================================
# PASO 6: Prompts, y todo lo que ofrece el servidor
# ============================================
# Descomenta las siguientes líneas:


# @mcp.prompt()
# def aviso_guardia(estacion: str) -> str:
#     """Pide un aviso de dos frases para la guardia sobre una estación."""
#     return (
#         f"Consulta el estado de la estación {estacion} con estado_estacion y escribe un aviso"
#         " de dos frases para la guardia."
#     )


# async def everything(client: Client) -> None:
#     prompt = await client.get_prompt("aviso_guardia", {"estacion": "Norte"})
#     print("prompt:", prompt.messages[0].role, "·", prompt.messages[0].content.text)
#     tools = len((await client.list_tools()).tools)
#     fixed = len((await client.list_resources()).resources)
#     templates = len((await client.list_resource_templates()).resource_templates)
#     prompts = len((await client.list_prompts()).prompts)
#     print(f"herramientas: {tools} · recursos: {fixed} + {templates} plantilla · prompts: {prompts}")


# show(everything)
