# Semana 39 — Agentes y MCP en Python

> En la semana 38, tu código decidía qué notas leía Claude. Esta semana decide Claude: qué herramienta usar, con qué argumentos y cuándo ha terminado. Es un agente, y antes de construirlo aprendes cuándo **no** hace falta. Después conoces MCP, el protocolo que separa las herramientas de las aplicaciones que las usan, y escribes servidores y clientes con su SDK oficial de Python. Tu Observatorio gana un servidor MCP con dos herramientas de solo lectura, `buscar_notas` y `contar_notas`, y dos comandos: `agente`, que hace el bucle, y `mcp`, que sirve las mismas herramientas a Claude Code. Como siempre, las respuestas de Claude se graban y se repiten sin red ni clave.

---

## 🎯 Objetivos de la Semana

Al finalizar esta semana serás capaz de:

- **Distinguir** un workflow de un agente, y **elegir** el más sencillo que resuelve la tarea
- **Diseñar** herramientas para un modelo: nombres, descripciones, esquemas con límites, resultados que se pueden citar y errores que enseñan
- **Explicar** la arquitectura de MCP: host, cliente, servidor, herramientas, recursos, prompts y transportes
- **Escribir** servidores MCP con `MCPServer` y **usarlos** desde un cliente, en memoria y por stdio
- **Construir** el bucle de un agente con herramientas de uno o varios servidores MCP
- **Controlar** un agente con vueltas, presupuesto y permisos, y **evaluar** su trayectoria además de su respuesta

---

## 📋 Prerrequisitos

- [Semana 38](../week-38-rag_embeddings_pgvector_en_postgresql_y_evaluacion/README.md): RAG, pgvector, `buscar` y `preguntar`, y el gestor `claude()`.
- [Semana 37](../week-37-llms_por_api_prompting_salida_estructurada_y_tool_use/README.md): la API de Messages, *tool use*, el bucle de herramientas, el `tool_runner` y las grabaciones.
- [Semana 20](../week-20-fastapi_lo_justo_para_servir_tu_proyecto/README.md): probar una API con un cliente en memoria (`TestClient`).
- El *pull request* `week-38` de tu proyecto fusionado en `main`, con la CI en verde.
- **Opcional**: una clave de la API de Anthropic, con un límite de gasto, y Claude Code. Todo se puede hacer sin ellos.

---

## 🗂️ Estructura de la Semana

```
week-39-agentes_y_mcp_en_python/
├── README.md                    # este archivo
├── rubrica-evaluacion.md        # cómo se evalúa la semana
├── 0-assets/                    # 4 diagramas SVG
├── 1-teoria/                    # 5 archivos, un concepto cada uno
├── 2-practicas/                 # 4 ejercicios guiados (descomentar y ejecutar)
├── 3-proyecto/                  # la capa 38 de tu Observatorio: el entregable
├── 4-recursos/                  # webgrafía, ebooks, vídeos
└── 5-glosario/                  # los términos de la semana, A-Z
```

---

## 📝 Contenidos

### Teoría

| Archivo | Tema | Duración |
|---|---|---|
| [01 · Agentes](1-teoria/01-agentes.md) | Workflow o agente, encadenar, enrutar y paralelizar, el bucle y su coste, cuándo compensa, límites y evaluar la trayectoria | 50 min |
| [02 · Diseñar herramientas](1-teoria/02-disenar-herramientas.md) | Lo que ve el modelo, nombres y descripciones, esquemas con límites, resultados, errores que enseñan y el daño que puede hacer cada herramienta | 45 min |
| [03 · MCP](1-teoria/03-mcp.md) | Host, cliente y servidor, herramientas, recursos y prompts, JSON-RPC, stdio y HTTP, y la seguridad de un servidor ajeno | 50 min |
| [04 · MCP en Python](1-teoria/04-mcp-en-python.md) | `MCPServer`, lo que sale de la firma, tres tipos de error, el cliente en memoria y por stdio, y de MCP a la API | 50 min |
| [05 · Agentes en tu Observatorio](1-teoria/05-agentes-en-tu-observatorio.md) | `agente` y `mcp`, `core/agent.py`, sus decisiones, probar con un Claude con guion y la grabación de ejemplo | 45 min |

### Prácticas

| Ejercicio | Qué haces | Duración |
|---|---|---|
| [01 · ¿Workflow o agente?](2-practicas/ejercicio-01-workflow-o-agente/README.md) | La misma nota con una llamada, encadenando, enrutando, en paralelo y con un agente, y lo que cuesta cada forma | 1 h 30 min |
| [02 · Tu primer servidor MCP](2-practicas/ejercicio-02-tu-primer-servidor-mcp/README.md) | Una herramienta, su resultado, tres tipos de error, `Field` y anotaciones, recursos, plantillas y un prompt | 1 h 30 min |
| [03 · Un agente con dos servidores](2-practicas/ejercicio-03-un-agente-con-dos-servidores/README.md) | Dos servidores por stdio, prefijos, el bucle, un recurso como contexto y `async_mcp_tool` con el `tool_runner` | 1 h 30 min |
| [04 · Un agente bajo control](2-practicas/ejercicio-04-un-agente-bajo-control/README.md) | Permitir, preguntar y denegar, una inyección en la bitácora, un presupuesto, un registro JSONL y comprobar trayectorias | 1 h 30 min |

### Proyecto

Añades a tu Observatorio:

- `core/agent.py`: el servidor MCP (`server`, con `buscar_notas` y `contar_notas`), `definitions`, `call`, `Step`, `Run`, el bucle `run` y `answer`;
- la dependencia `mcp`, con `sse-starlette` fijada en el lock a una versión con más de dos semanas;
- los comandos `agente PREGUNTA` y `mcp`;
- `.mcp.json`, para que Claude Code lance tu servidor.

44 tests nuevos: 43 del agente, su servidor y sus comandos, y un ejemplo tuyo. La versión sube a `0.39.0`. **Es el único entregable de la semana.**
→ [3-proyecto/README.md](3-proyecto/README.md)

---

## ⏱️ Distribución del Tiempo (18 horas)

| Actividad | Tiempo |
|---|---|
| Teoría (5 archivos) | 4 h |
| Ejercicio 01 | 1 h 30 min |
| Ejercicio 02 | 1 h 30 min |
| Ejercicio 03 | 1 h 30 min |
| Ejercicio 04 | 1 h 30 min |
| Proyecto | 6 h 30 min |
| Recursos y glosario | 30 min |
| Autoevaluación (cuestionario de la rúbrica) | 1 h |
| **Total** | **18 h** |

---

## 🎩 Trucos y atajos

| Truco | Cómo |
|---|---|
| Probar un servidor sin procesos | `async with Client(mcp) as client:` |
| Ver qué ofrece un servidor | `await client.list_tools()`, `list_resources()`, `list_prompts()` |
| Un error que el modelo puede leer | `raise ToolError("...; valen: ...")` |
| Límites en un argumento | `Annotated[int, Field(ge=1, le=20)]` |
| Llamar a código asíncrono desde un script | `anyio.run(funcion, args...)` |
| Varios clientes a la vez | `contextlib.AsyncExitStack` |
| Herramientas MCP para el `tool_runner` | `from anthropic.lib.tools.mcp import async_mcp_tool` |
| Tus herramientas en Claude Code | `.mcp.json` en la raíz, y `/mcp` para verlas |
| Repetir sin gastar | `agente ... --grabacion agente-claude.json` |
| Un agente que no se pasa | `--vueltas 3` |

---

## 📌 Entregable

El único entregable es el **proyecto**, en tu dominio asignado:

1. ✅ Rama `week-39` de `python-<nombre>-<apellido>` con:
   - `core/agent.py` sin reexportar en `core/__init__.py`, y los comandos `agente` y `mcp`, con los imports dentro;
   - `.mcp.json` en la raíz;
   - `mcp==2.3.0` con `sse-starlette` 3.6.0 en `uv.lock`, las imágenes `week-39` y la versión `0.39.0`;
   - al menos 6 tests propios en `tests/test_my_agent.py`.

   Todo en verde en tu máquina, en Docker y en GitHub Actions, sin ninguna clave en el repositorio.
2. ✅ `README.md` del repositorio con la sección "Agente y MCP", e `informe/README.md` con el resultado en "Siguientes pasos"
3. ✅ Pull request `week-39` → `main` con:
   - las salidas de los ganchos, la cobertura, `alembic check` y la CI en verde;
   - una salida de `agente` y tu lectura;
   - la tabla de mutantes con las dos respuestas del paso 11.

El cuestionario de la [rúbrica](rubrica-evaluacion.md) es tu autoevaluación: respóndelo antes de mirar las respuestas.

---

## ✅ Verificación

En tu proyecto:

```bash
docker compose up -d --wait db
uv run pre-commit run --all-files
uv run pytest
uv run coverage run -m pytest -q && uv run coverage report
uv run alembic check
uv run observatorio --version
uv run observatorio indexar $STARTER/notas.csv
uv run observatorio agente "¿Cuántas notas de calibración hay?" --grabacion agente-claude-ejemplo.json
uv run observatorio agente "¿Cuántas averías hubo en Norte?" --vueltas 1 --grabacion agente-claude-ejemplo.json
uv run observatorio agente "¿Qué?"; echo $?
uv run python -c "import sys, observatorio.cli; print([m in sys.modules for m in ('mcp', 'pgvector', 'sklearn', 'anthropic')])"
git grep -n "sk-ant-" || echo "sin claves"
docker compose build app api && docker compose run --rm app
gh pr checks
```

Lo que debes ver:

- todos los ganchos en `Passed` (o `Skipped`);
- los tests terminan en `passed` sin `failed`, al menos 1608;
- `coverage report` termina sin `Coverage failure`;
- `alembic check` dice `No new upgrade operations detected.`;
- `--version` escribe `observatorio 0.39.0`;
- la pregunta de las calibraciones usa `contar_notas` dos veces, la primera con error, y responde `Hay 80 notas de calibración.`;
- con `--vueltas 1`, `sin respuesta (vueltas)` y `vueltas: 1`;
- `agente` sin clave da `error: falta ANTHROPIC_API_KEY` y código 2;
- la comprobación de `sys.modules` escribe `[False, False, False, False]`, y `git grep` escribe `sin claves`;
- `gh pr checks` con `quality`, `tests` e `image` en `pass`.

En los ejercicios, cada paso descomentado da la salida que muestra su README.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Semana 38](../week-38-rag_embeddings_pgvector_en_postgresql_y_evaluacion/README.md) | **Semana 39** | [Semana 40](../week-40-mlops_mlflow_servir_el_modelo_con_fastapi_y_drift/README.md) |
