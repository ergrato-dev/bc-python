# Glosario — Semana 39

| Término | Definición |
|---|---|
| **Agente** | Un modelo que elige herramientas en un bucle, a partir de lo que va descubriendo, hasta dar una respuesta. Los pasos los decide el modelo, no tu código |
| **Anotaciones de herramienta** | Pistas que un servidor MCP da sobre una herramienta: `readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`. Las escribe el servidor y no son garantías |
| **`AsyncExitStack`** | Un gestor de contexto de `contextlib` que abre un número variable de gestores asíncronos y los cierra todos al salir |
| **Cliente MCP** | La conexión de un host con un servidor MCP. Un host tiene un cliente por servidor |
| **Encadenar** (*prompt chaining*) | Un workflow en el que la salida de una llamada es la entrada de la siguiente, con comprobaciones en código entre ellas |
| **Enrutar** (*routing*) | Un workflow en el que una llamada clasifica la entrada y la clase elige el prompt o el modelo de la siguiente |
| **Host** | La aplicación con el modelo que se conecta a servidores MCP: decide qué herramientas ve el modelo y con qué permisos. Claude Code, o tu comando `agente` |
| **Inyección indirecta** | Instrucciones escondidas en los datos que lee un agente (una nota, un documento, un resultado), no en lo que pide el usuario |
| **`is_error`** | En un resultado de herramienta, la marca de que falló. El error vuelve al modelo como un resultado más, para que pueda corregir la llamada |
| **JSON-RPC** | El formato de los mensajes de MCP: peticiones con `id`, `method` y `params`, y respuestas con `result` o `error` |
| **JSONL** | Un objeto JSON por línea. Formato habitual de los registros: se añade una línea sin leer el resto |
| **MCP** (*Model Context Protocol*) | Un protocolo abierto para conectar aplicaciones con modelos a herramientas, datos y prompts, escritos una vez como servidores |
| **`.mcp.json`** | El archivo, en la raíz de un proyecto, que le dice a Claude Code qué servidores MCP lanzar y cómo |
| **`MCPServer`** | La clase del SDK de Python para escribir un servidor MCP. En la versión 1 se llamaba `FastMCP` |
| **Mínimo privilegio** | Dar a un agente solo las herramientas que necesita su tarea, para que un error o una inyección tengan poco que romper |
| **Paralelizar** | Un workflow con varias llamadas independientes a la vez, por partes de la tarea o para votar |
| **Plantilla de recurso** | Un recurso con parámetros en la URI, como `estaciones://{nombre}/manual` |
| **Política de permisos** | La regla, en el host, que decide antes de ejecutar una herramienta si se permite, se pregunta a una persona o se deniega |
| **Presupuesto** | Un límite de gasto de un agente, en dólares o en tokens, que el bucle comprueba antes de cada petición |
| **Prompt** (primitiva MCP) | Una plantilla de mensaje que ofrece un servidor y que elige el usuario, como un comando `/` |
| **Puerta** | Una comprobación en código entre dos llamadas de un workflow: si no se cumple, no se hace la siguiente |
| **Recurso** (*resource*) | Un dato de un servidor MCP que se lee por su URI y que elige la aplicación, no el modelo |
| **Servidor MCP** | El programa que ofrece herramientas, recursos y prompts a los clientes MCP |
| **stdio** | El transporte en el que el cliente lanza el servidor como proceso hijo y le habla por la entrada y la salida estándar |
| **Streamable HTTP** | El transporte de MCP para servidores remotos: peticiones HTTP, con respuestas que pueden llegar en *streaming* |
| **`structured_content`** | El resultado de una herramienta MCP como dato, para el código; `content` es el mismo resultado como texto, para el modelo |
| **`ToolError`** | La excepción del SDK de MCP cuyo mensaje llega al cliente tal cual. Las demás excepciones se ocultan |
| **Trayectoria** | Lo que hizo un agente: qué herramientas usó, con qué argumentos, en qué orden y con qué resultado |
| **Vuelta** (*turn*) | Una petición al modelo dentro del bucle de un agente. Un límite de vueltas evita los bucles sin fin |
| **Workflow** | Un sistema con un modelo en el que tu código fija los pasos de antemano |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Videografía](../4-recursos/videografia/README.md) | **Glosario** | [Rúbrica de evaluación](../rubrica-evaluacion.md) |
