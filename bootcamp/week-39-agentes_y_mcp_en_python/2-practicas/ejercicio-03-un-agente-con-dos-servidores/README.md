# Ejercicio 03 — Un agente con dos servidores

⏱️ 1 h 30 min · Teoría previa: [03](../../1-teoria/03-mcp.md) y [04](../../1-teoria/04-mcp-en-python.md)

## Objetivo

Ser el **host**: el programa que conecta a Claude con varios servidores MCP, cada uno en su proceso:

- lanzar un servidor por stdio y preguntarle qué ofrece;
- abrir dos servidores a la vez;
- dar a cada herramienta un nombre único, con el servidor delante;
- el bucle del agente, con herramientas de los dos servidores;
- leer un recurso y dárselo a Claude como contexto;
- hacer lo mismo con el `tool_runner` del SDK de Anthropic y `async_mcp_tool`.

Es un ejercicio **guiado**: descomentas cada paso de `main.py`, lo ejecutas y comparas la salida con la de este README. No se entrega.

## Antes de empezar

```bash
cd bootcamp/week-39-agentes_y_mcp_en_python/2-practicas/ejercicio-03-un-agente-con-dos-servidores/starter
uv run python main.py
```

```
Ejercicio 03 · Un agente con dos servidores
```

En `starter/` hay dos servidores ya escritos. Ábrelos antes de seguir; son como el del ejercicio 02:

- **`estaciones.py`**: la herramienta `consultar(estacion)` y el recurso `estaciones://red`;
- **`almacen.py`**: `consultar(pieza)` y `reservar(pieza, estacion)`, la única que cambia algo.

Los dos terminan con `mcp.run()`, que sirve por **stdio**: el programa lee peticiones de su entrada estándar y escribe respuestas en su salida. No los ejecutes tú: los lanza `main.py`.

Las respuestas de Claude salen de `respuestas.json`. Son **de ejemplo**, escritas para el bootcamp con la forma exacta de la API; los resultados de las herramientas, en cambio, son de verdad. Con tu clave, `CLAUDE_REAL=1 uv run python main.py` las pide de verdad. El cliente es `AsyncAnthropic`, la versión asíncrona del de las semanas 37 y 38, porque el SDK de MCP también es asíncrono.

## Pasos

### 1. Un servidor por stdio

Descomenta el **PASO 1** y ejecuta:

```
servidor: estaciones
herramientas: ['consultar']
recursos: ['estaciones://red']
```

`Client(SERVERS["estaciones"])` **lanza** `python estaciones.py` como un proceso hijo, hace el saludo de MCP (`initialize`) y pregunta qué ofrece. Al salir del `async with`, cierra el proceso.

`StdioServerParameters` dice qué programa lanzar. `sys.executable` es el Python de este entorno, el que tiene el SDK instalado. Claude Code hace lo mismo con el `command` y los `args` de un `.mcp.json`: lo verás en el proyecto.

### 2. Dos servidores a la vez

Descomenta el **PASO 2** y ejecuta:

```
estaciones: ['consultar']
almacen: ['consultar', 'reservar']
```

`AsyncExitStack` abre un número variable de gestores de contexto y los cierra **todos** al salir, también si algo falla a mitad. Es la forma de tener abiertos a la vez tantos clientes como servidores haya en `SERVERS`.

Los dos servidores tienen una herramienta `consultar`. La API de Messages rechaza dos herramientas con el mismo nombre, y aunque las aceptara, ¿a qué servidor iría la llamada?

### 3. Un nombre por herramienta

Descomenta el **PASO 3** y ejecuta:

```
estaciones__consultar · El estado de cada equipo de una estación de la red.
almacen__consultar · Cuántas unidades de una pieza quedan en el almacén (0 si no hay ninguna).
almacen__reservar · Reserva una unidad de una pieza para una estación: deja de estar disponible.
```

`catalog` pone el nombre del servidor delante: `estaciones__consultar`. Además guarda en `routes` a qué cliente hay que llamar y con qué nombre **original**: el servidor `almacen` no sabe nada de prefijos. Claude Code hace lo mismo con nombres como `mcp__almacen__consultar`.

### 4. El agente

Descomenta el **PASO 4** y ejecuta:

```
  vuelta 1: estaciones__consultar({"estacion": "Norte"}) → {   "ozono": "apagado: falla la fuente de alimentación",   "pm10": "en servicio" }
  vuelta 2: almacen__consultar({"pieza": "fuente de alimentación"}) → 2
  vuelta 3: almacen__reservar({"pieza": "fuente de alimentación", "estacion": "Norte"}) → reservada 1 fuente de alimentación para Norte; quedan 1
Sí: el ozono de Norte está apagado porque falla su fuente de alimentación, y en el almacén había 2. He reservado una para Norte; queda 1.
```

El bucle del ejercicio 01. La diferencia está en cómo se ejecuta una herramienta: `routes[block.name]` da el cliente y el nombre original, y `client.call_tool` la ejecuta **en el otro proceso**. `is_error` vuelve a Claude con el resultado, como en el ejercicio 02.

Claude ha encadenado información de **dos servidores** que no se conocen entre sí: el estado dice qué pieza falla, y con esa pieza pregunta al almacén. Y ha usado `reservar`, que **cambia** el almacén, sin preguntarte. El ejercicio 04 pone permisos.

Cada vez que ejecutas `main.py`, el almacén vuelve a tener 2 fuentes: cada `connect()` lanza un proceso nuevo, con sus datos de partida.

### 5. Un recurso como contexto

Descomenta el **PASO 5** y ejecuta:

```
contexto: {"Norte": ["ozono", "pm10"], "Sur": ["ozono", "pm10"]}
  vuelta 1: estaciones__consultar({"estacion": "Norte"}) → {   "ozono": "apagado: falla la fuente de alimentación",   "pm10": "en servicio" }
  vuelta 1: estaciones__consultar({"estacion": "Sur"}) → {   "ozono": "en servicio",   "pm10": "en servicio" }
Solo Sur: su analizador de ozono está en servicio. El de Norte está apagado porque falla la fuente de alimentación.
```

Para responder, Claude tiene que saber **qué estaciones existen**, y ninguna herramienta las lista. Tu código lee el recurso `estaciones://red` y lo pone delante de la pregunta, entre `<red>` y `</red>`. Es lo que significa que un recurso lo controla la **aplicación**: Claude no lo pide, se lo das.

Con la lista, Claude pide las dos estaciones **en la misma vuelta**: dos bloques `tool_use` en una respuesta. El bucle ya lo admitía.

### 6. Lo mismo con el SDK de Anthropic

Descomenta el **PASO 6** y ejecuta:

```
Quedan 12 filtros de partículas en el almacén.
```

`async_mcp_tool` convierte una herramienta MCP en una herramienta para el `tool_runner` de la semana 37: el runner hace el bucle y llama a `client.call_tool` por ti. `max_iterations=5` es el límite de vueltas.

¿Por qué no usarlo siempre? Compara:

| | Tu bucle (pasos 3 y 4) | `tool_runner` con `async_mcp_tool` |
|---|---|---|
| Código | Unas 40 líneas | Unas 10 |
| Varios servidores con nombres repetidos | Sí, con prefijo | No: usa el nombre original |
| Ver o registrar cada paso | Sí, el `print` de cada vuelta | Iterando el runner con `async for` |
| Decidir antes de ejecutar (permisos) | Sí | No, ejecuta lo que pide Claude |

Para un servidor y herramientas que solo leen, el runner basta. Para un host de verdad, tu propio bucle te da el control. Tu Observatorio usa su propio bucle.

Para terminar, añade a `SERVERS` el servidor del ejercicio 02 (copia su `main.py` como `red.py` y termínalo con `mcp.run()`, quitando los `show(...)`). Mira en el paso 3 cómo salen sus herramientas.

## 🧯 Si algo sale mal

| Síntoma | Qué hacer |
|---|---|
| `LookupError: respuestas.json no tiene esta petición` | Cambiaste una pregunta, el sistema, un servidor o el prefijo: vuelve al código del paso, o pruébalo con tu clave y `CLAUDE_REAL=1` |
| `MCPError: Connection closed` al abrir un cliente | El servidor terminó al arrancar: ejecuta `uv run python estaciones.py` y mira el error. Si escribe en stdout con `print`, rompe el protocolo: usa stderr |
| El programa se queda parado al ejecutar `estaciones.py` tú | Es lo normal: espera peticiones por stdin. Sal con Ctrl+C |
| `KeyError: 'consultar'` en `routes` | Claude llamó a una herramienta sin prefijo: comprueba que `definitions` usa `name` y no `tool.name` |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Ejercicio 02 · Tu primer servidor MCP](../ejercicio-02-tu-primer-servidor-mcp/README.md) | **Ejercicio 03 · Un agente con dos servidores** | [Ejercicio 04 · Un agente bajo control](../ejercicio-04-un-agente-bajo-control/README.md) |
