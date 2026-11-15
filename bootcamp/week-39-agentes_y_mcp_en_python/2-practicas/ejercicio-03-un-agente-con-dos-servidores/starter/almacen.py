"""Servidor MCP del almacén: existencias y pedidos de piezas, por stdio.

Lo lanza main.py como un proceso aparte. No lo cambies: es el servidor que usa el ejercicio.
"""

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

STOCK = {"fuente de alimentación": 2, "filtro de partículas": 12, "bomba de muestreo": 0}
mcp = MCPServer("almacen", log_level="WARNING")


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True))
def consultar(pieza: str) -> int:
    """Cuántas unidades de una pieza quedan en el almacén (0 si no hay ninguna)."""
    return STOCK.get(pieza, 0)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False))
def reservar(pieza: str, estacion: str) -> str:
    """Reserva una unidad de una pieza para una estación: deja de estar disponible."""
    if STOCK.get(pieza, 0) == 0:
        return f"no queda {pieza}"
    STOCK[pieza] -= 1
    return f"reservada 1 {pieza} para {estacion}; quedan {STOCK[pieza]}"


if __name__ == "__main__":
    mcp.run()
