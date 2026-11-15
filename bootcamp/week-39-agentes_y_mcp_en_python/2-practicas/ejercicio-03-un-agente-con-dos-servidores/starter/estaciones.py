"""Servidor MCP de las estaciones: el estado de los equipos y la red, por stdio.

Lo lanza main.py como un proceso aparte. No lo cambies: es el servidor que usa el ejercicio.
"""

import json

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

STATIONS = {
    "Norte": {"ozono": "apagado: falla la fuente de alimentación", "pm10": "en servicio"},
    "Sur": {"ozono": "en servicio", "pm10": "en servicio"},
}
mcp = MCPServer("estaciones", log_level="WARNING")


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True))
def consultar(estacion: str) -> dict[str, str]:
    """El estado de cada equipo de una estación de la red."""
    if estacion not in STATIONS:
        raise ToolError(f"no existe la estación {estacion}; valen: {', '.join(STATIONS)}")
    return STATIONS[estacion]


@mcp.resource("estaciones://red", mime_type="application/json")
def red() -> str:
    """Las estaciones de la red y sus equipos."""
    return json.dumps({name: list(equipment) for name, equipment in STATIONS.items()})


if __name__ == "__main__":
    # stdio: habla por la entrada y la salida estándar. Nada más puede escribir en stdout.
    mcp.run()
