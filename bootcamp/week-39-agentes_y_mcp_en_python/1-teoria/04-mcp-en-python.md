# 04 · MCP en Python: servidores y clientes con el SDK oficial

⏱️ 50 min

## 🎯 Objetivos

- Escribir un servidor con `MCPServer`: herramientas, recursos y prompts.
- Saber qué saca el SDK de la firma de una función y qué devuelve al cliente.
- Distinguir los tres tipos de error de una herramienta.
- Usar un servidor desde un cliente: en memoria para probarlo, por stdio para servirlo.
- Pasar las herramientas de un cliente MCP a la API de Messages, a mano o con el SDK de Anthropic.

## 1. El SDK

El SDK oficial de Python es el paquete `mcp`. Esta semana usas la versión **2.3.0** (`docs/stack-versions.md`). Si lees tutoriales de la versión 1, verás `FastMCP`: en la 2 se llama `MCPServer`, y algunas cosas cambiaron. Importar `mcp.server.fastmcp` con la 2 da un error que lo explica.

```python
from mcp import Client
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
```

El SDK es **asíncrono** (con `anyio`), y el servidor y el cliente son objetos distintos que pueden vivir en el mismo proceso o en dos.

## 2. Un servidor y sus herramientas

```python
mcp = MCPServer("estaciones", instructions="El estado de la red de estaciones.", log_level="WARNING")


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True))
def ultimas_lecturas(
    estacion: Annotated[str, Field(description="Norte o Sur.")],
    n: Annotated[int, Field(ge=1, le=24, description="Cuántas lecturas, de la más reciente.")] = 6,
) -> list[float]:
    """Las últimas lecturas de ozono de una estación, en µg/m³."""
    return READINGS[estacion][-n:]
```

El decorador saca de la función todo lo que ve el cliente:

| De | Sale |
|---|---|
| El nombre de la función | El nombre de la herramienta |
| El docstring | La descripción |
| Las anotaciones de los argumentos, con `Field` | El esquema de entrada, con descripciones, límites y valores por defecto |
| La anotación de retorno | El esquema de salida y el `structured_content` |
| `annotations=` | Las pistas para el cliente: solo lectura, destructiva, idempotente, sale a Internet |

Antes de llamar a tu función, el SDK valida los argumentos con Pydantic: con `n=100`, tu función no se ejecuta y el cliente recibe el error de validación.

El resultado llega de dos formas: `content`, una lista de bloques de texto (un `dict` o un modelo de Pydantic se convierte en JSON; una lista, en un bloque por elemento), y `structured_content`, el dato para el código. Si el resultado no es un objeto JSON, como una lista o un número, va envuelto: `{"result": [33.8, 31.0, 29.4]}`.

Una herramienta puede ser `def` o `async def`. Si es `def`, el SDK la ejecuta en otro hilo para no parar el bucle de eventos: puedes usar SQLAlchemy síncrono dentro, como en tu Observatorio.

## 3. Tres tipos de error

| Lo que pasa en la herramienta | Lo que recibe el cliente |
|---|---|
| Los argumentos no cumplen el esquema | `is_error`, con el error de Pydantic |
| `raise ToolError("tipo desconocido: x; valen: ...")` | `is_error`, con tu mensaje |
| Cualquier otra excepción (`KeyError`...) | `is_error`, con «Error executing tool X» y **nada más** |

El último caso es a propósito: el texto de una excepción inesperada puede llevar datos internos. La traza completa va al registro del servidor, en la salida de errores. Lanza `ToolError` cuando el modelo pueda corregir la llamada, con un mensaje que diga cómo (teoría 02).

`log_level="WARNING"` evita que el servidor anuncie cada petición en el registro; los errores se siguen registrando.

## 4. Recursos y prompts

```python
@mcp.resource("estaciones://red", mime_type="application/json")
def red() -> str:
    """Las estaciones de la red y sus equipos."""
    return json.dumps(...)


@mcp.resource("estaciones://{nombre}/manual")
def manual(nombre: str) -> str:
    """El manual de mantenimiento de una estación."""


@mcp.prompt()
def aviso_guardia(estacion: str) -> str:
    """Pide un aviso de dos frases para la guardia sobre una estación."""
    return f"Consulta el estado de la estación {estacion} y escribe un aviso..."
```

- Una URI fija es un **recurso**; una con `{nombre}` es una **plantilla**, y el trozo de la URI llega como argumento.
- Un **prompt** devuelve el texto de un mensaje del usuario, con sus argumentos ya puestos.

## 5. El cliente

```python
async with Client(mcp) as client:                       # en memoria: el servidor es un objeto
    tools = (await client.list_tools()).tools
    result = await client.call_tool("ultimas_lecturas", {"estacion": "Norte", "n": 3})
    print(result.is_error, result.structured_content)
```

`Client` acepta tres cosas:

| `Client(...)` | Qué hace | Para qué |
|---|---|---|
| Un `MCPServer` | Lo conecta en memoria, sin procesos ni red | Probar un servidor; usarlo desde tu programa |
| `StdioServerParameters(command=..., args=[...])` | Lanza el servidor como proceso hijo y le habla por stdio | Servidores locales, como hace Claude Code |
| Una URL | Se conecta por HTTP | Servidores remotos |

Al salir del `async with`, el cliente cierra la conexión y, con stdio, el proceso. Para varios clientes a la vez, `contextlib.AsyncExitStack` (ejercicio 03).

Desde código que no es asíncrono, como un script o un comando de Typer, `anyio.run(funcion, args...)` ejecuta una corrutina y devuelve su resultado. Los errores de dentro de un `async with Client(...)` pueden llegar envueltos en un `ExceptionGroup`, porque el cliente usa un grupo de tareas: tu código tiene que sacarlos para tratarlos (`agent.answer`).

## 6. Servir por stdio

```python
if __name__ == "__main__":
    mcp.run()
```

`run()` sirve por stdio hasta que el cliente cierra. En tu Observatorio, el comando `observatorio mcp` hace eso mismo: crea el servidor con un motor de base de datos y llama a `run()`. Recuerda: mientras sirve, nada puede escribir en la salida estándar.

## 7. De MCP a la API de Messages

Las herramientas de `list_tools()` tienen `name`, `description` e `input_schema`, justo lo que pide la API. Tienes dos caminos:

**A mano**, como `agent.definitions` y el bucle del proyecto:

```python
definitions = [
    {"name": t.name, "description": t.description or "", "input_schema": t.input_schema}
    for t in tools
]
# ... y en el bucle, para cada bloque tool_use:
result = await client.call_tool(block.name, block.input)
```

**Con el SDK de Anthropic**, que trae `mcp_tool` y `async_mcp_tool`: convierten una herramienta MCP en una herramienta del `tool_runner` de la semana 37, que hace el bucle por ti:

```python
from anthropic.lib.tools.mcp import async_mcp_tool

run = claude.beta.messages.tool_runner(
    model=MODEL, max_tokens=500, max_iterations=5,
    tools=[async_mcp_tool(tool, client) for tool in tools],
    messages=[{"role": "user", "content": "¿Cuántos filtros quedan?"}],
)
final = await run.until_done()
```

El runner es más corto; tu bucle te deja poner prefijos a los nombres, registrar cada paso y decidir **antes** de ejecutar (permisos). Tu Observatorio usa su propio bucle (ejercicio 03, paso 6).

## 8. Probar un servidor

Un servidor se prueba con un cliente de verdad, en memoria, igual que una API de FastAPI con `TestClient`:

```python
def test_contar_notas_counts_one_type(indexed_session: Session) -> None:
    result = calling(tools_of(indexed_session), "contar_notas", {"tipo": "averia"})
    assert result.structured_content == {"result": 20}
```

Así pruebas lo que reciben los clientes: el esquema, la validación de argumentos, el texto de los errores. Probar la función Python sola no lo comprobaría.

## ⚠️ Errores comunes

| Error | Por qué falla | Qué hacer |
|---|---|---|
| Copiar código de `FastMCP` de la versión 1 | Esta es la 2 | `from mcp.server.mcpserver import MCPServer` |
| `client.list_tools()` sin `await` | Es una corrutina | `await client.list_tools()` |
| Lanzar `ValueError` esperando que el modelo lea el mensaje | El SDK lo oculta | `ToolError` con el mensaje |
| Leer `result.content[0].text` sin mirar `is_error` | Lees un error como si fuera el resultado | Mira `is_error` primero |
| Capturar `MCPError` en la CLI y no lo encuentras | Llega dentro de un `ExceptionGroup` | Desenvuélvelo, como `agent.answer` |

## ✅ Qué debes saber al terminar

- `MCPServer` y sus decoradores sacan nombre, descripción y esquemas de la función.
- El resultado va como texto para el modelo y estructurado para el código.
- Validación, `ToolError` y excepciones inesperadas llegan distinto al cliente.
- `Client` conecta en memoria, por stdio o por HTTP, y es asíncrono.
- Las herramientas MCP se pasan a la API copiando tres campos, o con `async_mcp_tool` y el `tool_runner`.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [03 · MCP](03-mcp.md) | **04 · MCP en Python** | [05 · Agentes en tu Observatorio](05-agentes-en-tu-observatorio.md) |
