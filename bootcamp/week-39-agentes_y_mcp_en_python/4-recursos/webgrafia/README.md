# Webgrafía — Semana 39

Casi todo en inglés. La documentación sigue la última versión de cada proyecto; si algo no coincide con `mcp` 2.3.0 o `anthropic` 2.3.0, manda lo que ves al ejecutar.

| Recurso | Para qué |
|---|---|
| [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) (Anthropic) | Workflows y agentes, los patrones (encadenar, enrutar, paralelizar, orquestador, evaluador) y cuándo no construir un agente. La teoría 01 |
| [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) (Anthropic) | Cómo diseñar, probar y mejorar herramientas para un modelo: nombres, respuestas, errores y evaluación. La teoría 02 |
| [Claude Docs: tool use](https://docs.claude.com/en/docs/agents-and-tools/tool-use/overview) | La API de herramientas: `tool_use`, `tool_result`, `is_error` y buenas descripciones. Repaso de la semana 37 para las teorías 01 y 02 |
| [Model Context Protocol](https://modelcontextprotocol.io/) | La documentación oficial: arquitectura, primitivas, transportes y guías para servidores y clientes. La teoría 03 |
| [La especificación de MCP](https://modelcontextprotocol.io/specification/) | Los mensajes exactos: `initialize`, `tools/list`, `tools/call`, recursos, prompts, transportes y seguridad. La teoría 03, secciones 4 a 6 |
| [JSON-RPC 2.0](https://www.jsonrpc.org/specification) | El formato de los mensajes de MCP: peticiones, respuestas, errores y notificaciones. La teoría 03, sección 4 |
| [SDK de Python de MCP](https://github.com/modelcontextprotocol/python-sdk) | El código y los ejemplos del paquete `mcp`. Las teorías 04 y 05 |
| [Documentación del SDK de Python](https://py.sdk.modelcontextprotocol.io/) | `MCPServer`, `Client`, transportes y la guía para pasar de la versión 1 (`FastMCP`) a la 2. La teoría 04 |
| [MCP Inspector](https://modelcontextprotocol.io/docs/tools/inspector) | Una herramienta para conectarse a un servidor MCP y probar sus herramientas a mano. Para tu servidor, después del paso 9 del proyecto |
| [Claude Code: MCP](https://docs.claude.com/en/docs/claude-code/mcp) | Cómo conecta Claude Code con servidores MCP: `.mcp.json`, ámbitos, aprobación y permisos. El paso 9 del proyecto |
| [Cookbook: agentes](https://github.com/anthropics/claude-cookbooks/tree/main/patterns/agents) (Anthropic) | Los patrones de la teoría 01 en cuadernos de Python. Ampliación del ejercicio 01 |
| [OWASP Top 10 para aplicaciones con LLM](https://owasp.org/www-project-top-10-for-large-language-model-applications/) | Inyección de prompt, permisos excesivos y otros riesgos de un agente. El ejercicio 04 y la semana 41 |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Proyecto](../../3-proyecto/README.md) | **Webgrafía** | [Ebooks gratuitos](../ebooks-free/README.md) |
