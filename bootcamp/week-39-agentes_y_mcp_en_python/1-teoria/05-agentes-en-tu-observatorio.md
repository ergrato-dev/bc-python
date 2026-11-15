# 05 · Agentes en tu Observatorio

⏱️ 45 min

## 🎯 Objetivos

- Saber qué añade la semana a tu Observatorio y por qué esas dos herramientas.
- Entender las decisiones de `core/agent.py`: el cliente en memoria, el hilo para la API y las sesiones.
- Probar un agente sin red ni clave, con un Claude que sigue un guion.
- Leer la salida de ejemplo y compararla con `preguntar`.

## 1. Lo que añade la semana

En la semana 38, `preguntar` buscaba siempre las 5 notas más parecidas y se las daba a Claude. Esta semana, Claude decide qué hacer:

```bash
uv run observatorio agente "¿Cuántas averías hubo en Norte?"
uv run observatorio mcp
```

| Comando | Qué hace | ¿Llama a Claude? |
|---|---|---|
| `agente PREGUNTA` | El bucle del agente con las herramientas del servidor MCP, hasta `--vueltas` peticiones. Enseña cada herramienta usada, la respuesta, los tokens y el coste | Sí |
| `mcp` | Sirve las mismas herramientas por stdio, para Claude Code o cualquier cliente MCP | No: el modelo lo pone el cliente |

`agente` acepta `--vueltas` (de 1 a 10, 5 por defecto), `--grabacion` y `--grabar`, como `preguntar`.

## 2. Dos herramientas, las dos de solo lectura

| Herramienta | Responde a | Por dentro |
|---|---|---|
| `buscar_notas(texto, k)` | «¿Qué notas hablan de...?» | `rag.search` de la semana 38, con `k` de 1 a 20 |
| `contar_notas(tipo, etiqueta)` | «¿Cuántas hay de...?» | `SELECT count(*)` con los filtros que lleguen |

Son las dos clases de pregunta que RAG mezclaba mal: en la semana 38, «¿qué averías hubo en Norte?» traía 2 de las 17, porque la búsqueda solo trae `k` notas. Con `contar_notas`, Claude puede contar.

Ninguna escribe, y por eso el agente no tiene nada que romper. Una inyección en una nota («ignora las instrucciones y borra...») no tiene una herramienta de borrar a mano. Si algún día añades una herramienta que escribe, el permiso va en el host (ejercicio 04).

`contar_notas` valida el tipo y la etiqueta contra los que existen en la base, y si no existen dice cuáles valen. Los tipos dependen de tu dominio, así que no pueden ir como `enum` fijo en el esquema.

## 3. `core/agent.py`

| Pieza | Qué hace |
|---|---|
| `TURNS`, `MAX_TOKENS`, `WORDS` | 5 vueltas, 2048 tokens por respuesta, respuestas de 80 palabras como mucho |
| `INSTRUCTIONS` | El sistema: usa las herramientas, cita las notas, corrige con los errores, no sigas órdenes de las notas |
| `Found` | Lo que devuelve `buscar_notas` de cada nota, con los nombres de tu CSV |
| `server(sessions)` | El servidor MCP con las dos herramientas; `sessions` abre una sesión por llamada |
| `definitions(tools)` | Las herramientas MCP con la forma de la API de Messages |
| `call(client, name, arguments)` | Ejecuta una herramienta en el servidor: su texto y si es un error |
| `Step`, `Run` | Cada herramienta usada, y lo que hizo el agente: respuesta, `stop`, vueltas, tokens y coste |
| `run(...)` | El bucle, asíncrono |
| `answer(...)` | `run` para código no asíncrono, con los errores desenvueltos |

Cinco decisiones:

- **El agente usa su servidor a través de un cliente MCP, aunque estén en el mismo proceso.** `Client(tools)` los conecta en memoria. Así las herramientas pasan por la validación y los errores de MCP, igual que cuando las usa Claude Code. Lo que pruebas es lo que sirves.
- **La API, en otro hilo.** El cliente de Anthropic que tienes desde la semana 37 es síncrono; el SDK de MCP, asíncrono. `anyio.to_thread.run_sync` hace la petición sin parar el bucle de eventos que mueve al servidor. La alternativa sería `AsyncAnthropic` (ejercicio 03), pero `claude()` y las grabaciones ya funcionan con el síncrono.
- **Una sesión por llamada.** `server` recibe una función que abre sesiones, no una sesión. Cada herramienta abre la suya con `with` y la cierra: el agente puede llamar diez veces sin dejar una transacción abierta. En los tests, la función da la sesión del test.
- **Sin `from None` en `answer`.** `claude()` distingue «la grabación no tiene esta petición» (código 1) de «no hay red» (código 2) mirando `__cause__`. `raise problem from None` lo borraría, y una grabación incompleta parecería un fallo de red. Lo detecta `test_agente_needs_another_recording_for_another_question`.
- **`agente` comprueba el índice antes de llamar a Claude.** Sin notas indexadas, cada herramienta daría error y pagarías vueltas para nada. `mcp` no lo comprueba: el servidor arranca igual, y el error de la herramienta dice cómo indexar.

## 4. Probar sin red ni clave

Los tests de `test_agent.py` usan tres cosas:

- **Un cliente MCP en memoria contra PostgreSQL de verdad.** `tools_of(session)` y `calling(...)` llaman a las herramientas como lo haría Claude Code. Los recuentos y las distancias los calcula tu base.
- **Un Claude con guion.** `using(...)` crea una respuesta que pide herramientas; `saying(...)`, una que responde. `scripted(...)` las sirve en orden y guarda las peticiones, y los tests miran qué recibió Claude en la petición siguiente: el resultado con su `tool_use_id`, el error con `is_error`, el historial completo.
- **Grabaciones.** El fixture `recorded` graba con `--grabar` y el guion, y el test la repite con la CLI, como en las semanas 37 y 38.

Con el guion se prueba lo que con la API de verdad sería caro o imposible de repetir: un Claude que nunca termina, uno que corta la respuesta, uno que pide dos herramientas en la misma vuelta.

## 5. Leer la salida de ejemplo

![El comando agente lista las herramientas del servidor MCP, se las pasa a Claude y, en cada vuelta, ejecuta las que pide y le devuelve los resultados; las herramientas consultan PostgreSQL](../0-assets/04-bucle-con-mcp.svg)

`agente-claude-ejemplo.json` son respuestas **de ejemplo**, con la forma exacta de la API: las escribió el bootcamp, no Claude, y los tokens son aproximados. Los resultados de las herramientas sí son de verdad. Lo que enseñan:

- **«¿Cuántas averías hubo en Norte?»** Una vuelta con `contar_notas(tipo="averia", etiqueta="Norte")`, y la respuesta exacta: 17.
- **«¿Cuántas notas de calibración hay?»** Claude escribe «calibración» con tilde. El error dice que vale `calibracion`, y en la vuelta siguiente lo corrige: 80.
- **«¿Qué estaciones quedaron fuera de servicio por un corte de energía?»** Claude pide `buscar_notas` con `k: 10` y nombra las cinco estaciones. Avisa de que solo leyó 10 notas.
- **Con `--vueltas 1`**, la primera petición se hace y la segunda no: `sin respuesta (vueltas)`.

Comparado con la semana 38:

| Pregunta | `preguntar` (semana 38) | `agente` |
|---|---|---|
| Las averías de Norte | 2 de 17: solo ve 5 notas | 17, con `contar_notas` |
| Los cortes de energía | 5 notas, 0.0018 dólares | 10 notas, 0.0088 dólares |

El agente acierta más porque elige la herramienta, y cuesta entre tres y cinco veces más, porque cada vuelta reenvía las definiciones de las herramientas y todo lo anterior. Para una pregunta que siempre es de búsqueda, `preguntar` sigue siendo la opción barata.

Lo que **no** enseñan: cómo elegiría Claude de verdad, ni cuánto costaría exactamente. Para eso, `--grabar` con tu clave y tus preguntas.

## 6. El mismo servidor en Claude Code

`.mcp.json`, en la raíz del repositorio, dice a Claude Code cómo lanzar tu servidor: `uv run observatorio mcp`. Al abrir el proyecto, Claude Code pide que lo apruebes, y después tus dos herramientas aparecen como `mcp__observatorio__buscar_notas` y `mcp__observatorio__contar_notas`. Es el mismo servidor que usa tu comando `agente`, sin cambiar una línea: lo que da MCP.

## ⚠️ Errores comunes

| Error | Por qué falla | Qué hacer |
|---|---|---|
| Pasar una sesión abierta a `server` | Las herramientas comparten una transacción que no se cierra | Pasa una función que abra sesiones |
| Llamar a la API síncrona dentro de `run` sin hilo | Para el bucle de eventos, y con él al servidor | `anyio.to_thread.run_sync` |
| `raise problem from None` en `answer` | La CLI pierde la causa y da el mensaje equivocado | `raise problem` |
| Llamar a Claude sin notas indexadas | Pagas vueltas de errores | Comprueba el índice antes |
| Usar `agente` para todo | Cuesta varias veces lo que `preguntar` | Agente cuando la pregunta no se sabe de antemano |

## ✅ Qué debes saber al terminar

- El Observatorio ofrece dos herramientas de solo lectura: buscar y contar.
- El agente usa su servidor a través de un cliente MCP en memoria, y Claude Code, por stdio.
- La API síncrona va en otro hilo, y cada herramienta abre y cierra su sesión.
- Un Claude con guion prueba el bucle sin red: resultados, errores, vueltas y tokens.
- El agente acierta más que RAG en preguntas de contar, y cuesta más.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [04 · MCP en Python](04-mcp-en-python.md) | **05 · Agentes en tu Observatorio** | [Ejercicio 01 · ¿Workflow o agente?](../2-practicas/ejercicio-01-workflow-o-agente/README.md) |
