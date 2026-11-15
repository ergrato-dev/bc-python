# Ejercicio 02 — Tu primer servidor MCP

⏱️ 1 h 30 min · Teoría previa: [03](../../1-teoria/03-mcp.md) y [04](../../1-teoria/04-mcp-en-python.md)

## Objetivo

Escribir un servidor MCP con el SDK oficial de Python y hablar con él desde un cliente MCP, sin Claude ni red:

- una herramienta, con el esquema que el SDK saca de la firma;
- llamarla y leer su resultado en texto y estructurado;
- los tres tipos de error: argumentos inválidos, `ToolError` y una excepción inesperada;
- describir bien una herramienta: docstring, `Field` con límites y anotaciones;
- recursos fijos y plantillas de recurso;
- un prompt, y todo lo que ofrece el servidor.

Es un ejercicio **guiado**: descomentas cada paso de `main.py`, lo ejecutas y comparas la salida con la de este README. No se entrega.

## Antes de empezar

```bash
cd bootcamp/week-39-agentes_y_mcp_en_python/2-practicas/ejercicio-02-tu-primer-servidor-mcp/starter
uv run python main.py
```

```
Ejercicio 02 · Tu primer servidor MCP
```

El servidor y el cliente viven en el mismo proceso: `Client(mcp)` los conecta **en memoria**, sin red ni subprocesos. Es la forma de probar un servidor, igual que `TestClient` en FastAPI (semana 20). El ejercicio 03 los separa en procesos distintos con stdio.

`show(action)` abre el cliente, hace `action` y lo cierra. El SDK es asíncrono, y `anyio.run` ejecuta la corrutina desde un script normal.

## Pasos

### 1. Una herramienta

Descomenta el **PASO 1** y ejecuta:

```
estado_estacion · El estado de cada equipo de una estación.
  entrada: {"type": "object", "properties": {"estacion": {"title": "Estacion", "type": "string"}}, "required": ["estacion"], "title": "estado_estacionArguments"}
```

`@mcp.tool()` convierte una función en una herramienta, y saca todo de ella:

- **el nombre**, del nombre de la función;
- **la descripción**, del docstring;
- **el esquema de entrada**, de las anotaciones de tipo. `estacion: str` sin valor por defecto es una propiedad `string` obligatoria.

Es lo mismo que escribías a mano en el `input_schema` de la semana 37, pero el SDK lo genera con Pydantic, y la firma y el esquema no pueden desincronizarse.

### 2. Llamarla

Descomenta el **PASO 2** y ejecuta:

```
error: False
texto: {   "ozono": "apagado",   "pm10": "en servicio",   "viento": "en servicio" }
estructurado: {'ozono': 'apagado', 'pm10': 'en servicio', 'viento': 'en servicio'}
```

Un resultado MCP trae el mismo dato de dos formas:

- **`content`**: bloques de texto, lo que lee un modelo. El SDK convierte el `dict` en JSON con sangría (aquí, con los saltos de línea cambiados por espacios).
- **`structured_content`**: el dato tal cual, para el código. Sale de la anotación de retorno, `-> dict[str, str]`.

`is_error` dice si la herramienta falló. Un fallo **no** es una excepción en el cliente: es un resultado más, que se le devuelve al modelo para que lo lea.

### 3. Errores

Descomenta el **PASO 3** y ejecuta:

```bash
uv run python main.py 2> servidor.log
```

```
estado_estacion{'estacion': 'Oeste'} → error: True · Error executing tool estado_estacion
equipos{'estacion': 'Oeste', 'estado': 'apagado'} → error: True · Error executing tool equipos: no existe la estación Oeste; valen: Norte, Sur
equipos{'estacion': 'Norte'} → error: True · Error executing tool equipos: 1 validation error for equiposArguments
```

Los tres tipos de error, de peor a mejor:

| Error | Qué ve el cliente | Para un modelo |
|---|---|---|
| Una excepción cualquiera (`KeyError`) | Solo «Error executing tool estado_estacion» | Sabe que falló, no por qué |
| `ToolError` con un mensaje | El mensaje, tal cual | Sabe qué valores valen y puede corregir la llamada |
| Argumentos que no cumplen el esquema | El error de Pydantic | Sabe qué argumento falta |

El SDK **oculta** el texto de una excepción inesperada: podría llevar rutas, consultas SQL o datos que no deben salir del servidor. La traza completa va al registro del servidor: abre `servidor.log` y verás el `KeyError: 'Oeste'`. Para errores que el modelo puede arreglar, lanza `ToolError` con un mensaje que diga **cómo**.

### 4. Describir bien una herramienta

Descomenta el **PASO 4** y ejecuta (con `2> servidor.log`, como en el paso 3):

```
descripción: Las últimas lecturas de ozono de una estación, en µg/m³, de la más antigua a la última.

Úsala para ver una tendencia; para saber si un equipo funciona, usa estado_estacion.
entrada: {"estacion": {"description": "Norte o Sur.", "title": "Estacion", "type": "string"}, "n": {"default": 6, "description": "Cuántas lecturas, de la más reciente.", "maximum": 24, "minimum": 1, "title": "N", "type": "integer"}}
anotaciones: title=None read_only_hint=True destructive_hint=None idempotent_hint=None open_world_hint=False
n=3 → {'result': [33.8, 31.0, 29.4]}
n=100 → error: ['n', '  Input should be less than or equal to 24 [type=less_than_equal, input_value=100, input_type=int]']
```

Lo que lee el modelo para decidir es solo esto: el nombre, la descripción y el esquema. Por eso (teoría 02):

- **la descripción dice para qué sirve y cuándo no usarla**, con unidades;
- **`Field`** pone una descripción a cada argumento y **límites** (`ge=1, le=24`). El SDK los comprueba antes de llamar a tu función: con `n=100`, la función no llega a ejecutarse;
- **las anotaciones** (`readOnlyHint`, `openWorldHint`) son pistas para el cliente: esta herramienta no cambia nada ni sale a Internet. Un cliente puede usarlas para no pedir permiso. Son pistas, no garantías: un servidor podría mentir.

Una lista no es un objeto JSON, así que `structured_content` la envuelve en `{"result": [...]}`.

### 5. Recursos

Descomenta el **PASO 5** y ejecuta (con `2> servidor.log`):

```
recurso: estaciones://red · Las estaciones de la red y sus equipos.
plantilla: estaciones://{nombre}/manual · El manual de mantenimiento de una estación.
estaciones://red → {"Norte": ["ozono", "pm10", "viento"], "Sur": ["ozono", "pm10"]}
estaciones://Sur/manual → Manual de Sur: el filtro se cambia cada 30 días.
```

Un **recurso** es un dato que se lee por su URI, como un archivo. Hay dos clases:

- **fijo** (`estaciones://red`): sale en `list_resources`;
- **plantilla** (`estaciones://{nombre}/manual`): el `{nombre}` de la URI llega como argumento de la función. Sale en `list_resource_templates`.

La diferencia con una herramienta está en **quién decide** usarlo. Una herramienta la elige el **modelo**. Un recurso lo elige la **aplicación** o el usuario, por ejemplo adjuntándolo a la conversación. En el ejercicio 03, el agente lee un recurso y lo pone en el prompt antes de empezar.

### 6. Prompts, y todo lo que ofrece el servidor

Descomenta el **PASO 6** y ejecuta (con `2> servidor.log`):

```
prompt: user · Consulta el estado de la estación Norte con estado_estacion y escribe un aviso de dos frases para la guardia.
herramientas: 3 · recursos: 1 + 1 plantilla · prompts: 1
```

Un **prompt** es una plantilla de mensaje que el servidor ofrece al **usuario**. En Claude Code, los prompts de un servidor MCP aparecen como comandos con `/`. Con eso tienes las tres primitivas de un servidor MCP:

| Primitiva | Quién la elige | Para qué |
|---|---|---|
| Herramienta | El modelo | Hacer algo o consultar algo |
| Recurso | La aplicación | Dar contexto |
| Prompt | El usuario | Empezar una tarea frecuente |

Para terminar, añade una herramienta `media(estacion)` que devuelva la media de las lecturas, con un `ToolError` si la estación no existe. Llámala con una estación que exista y con otra que no.

## 🧯 Si algo sale mal

| Síntoma | Qué hacer |
|---|---|
| Una traza larga en la terminal en los pasos 3 a 6 | Es el registro del servidor (el `KeyError` del paso 3), en la salida de errores. Ejecuta con `2> servidor.log` |
| Aviso `Tool already exists: estado_estacion` | Has descomentado o copiado dos veces la misma función: el servidor solo registra una. Cada herramienta, una vez |
| `TypeError: 'coroutine' object is not iterable` | Falta un `await`: `await client.list_tools()`, no `client.list_tools()` |
| `MCPError: Unknown resource: ...` | La URI no es de ningún recurso ni encaja con ninguna plantilla: revisa el `estaciones://` y las barras |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Ejercicio 01 · ¿Workflow o agente?](../ejercicio-01-workflow-o-agente/README.md) | **Ejercicio 02 · Tu primer servidor MCP** | [Ejercicio 03 · Un agente con dos servidores](../ejercicio-03-un-agente-con-dos-servidores/README.md) |
