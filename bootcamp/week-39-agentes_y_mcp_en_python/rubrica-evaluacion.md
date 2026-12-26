# Rúbrica de Evaluación — Semana 39: Agentes y MCP en Python

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Condición para evaluar:** la entrega incluye `USO-IA.md` completo, según la
> [política de uso de IA](../../docs/uso-de-ia.md). Si falta, se devuelve sin nota y se puede corregir una vez. Ocultar
> el uso de IA se trata como plagio. Declararlo no baja la nota.
<!-- uso-ia:fin -->

## 📊 Distribución de Evidencias

| Tipo | Peso | Instrumento |
| ---- | ---- | ----------- |
| Conocimiento 🧠 | 30% | Cuestionario de autoevaluación (10 preguntas) |
| Desempeño 💪 | 40% | Proceso en el proyecto: historial de Git, ejecución y sustentación ante el instructor |
| Producto 📦 | 30% | Proyecto semanal: Observatorio, capa 38 |

**Nota mínima para aprobar**: 70% en cada tipo de evidencia. Los ejercicios guiados no se entregan ni se evalúan.

---

## 🧠 Conocimiento (30%)

Responde por escrito **antes** de abrir las respuestas.

| # | Pregunta | Puntaje |
| - | -------- | ------- |
| 1 | ¿Qué diferencia un workflow de un agente? Pon un ejemplo de cada uno con tus notas. ¿Por qué se recomienda empezar por lo más sencillo? | 10 |
| 2 | Explica encadenar, enrutar y paralelizar. ¿Qué es la «puerta» del patrón encadenado, y por qué va en código y no en otra llamada? | 10 |
| 3 | ¿Por qué cada vuelta de un agente cuesta más que la anterior? En el ejercicio 01, ¿cuánto más caro fue el agente que una llamada, y qué obtuviste a cambio? | 10 |
| 4 | ¿Qué ve el modelo de una herramienta? Corrige esta herramienta: `def notas(q, n)`, sin docstring, que devuelve las filas enteras de la tabla. | 10 |
| 5 | Compara tres errores de `contar_notas` con un tipo mal escrito: un `KeyError`, un `ToolError` sin pista y el mensaje de tu proyecto. ¿Qué recibe el cliente MCP en cada caso, y qué puede hacer Claude? | 10 |
| 6 | Describe host, cliente y servidor en MCP con tu proyecto y con Claude Code. ¿Por qué el modelo nunca habla con un servidor, y quién pone los permisos? | 10 |
| 7 | ¿Qué son las herramientas, los recursos y los prompts de un servidor, y quién elige cada uno? ¿Cómo usaste un recurso en el ejercicio 03? | 10 |
| 8 | ¿Cuándo usarías stdio y cuándo HTTP? ¿Por qué un `print` rompe un servidor stdio? ¿Qué riesgos tiene aprobar un servidor de un `.mcp.json` ajeno? | 10 |
| 9 | En el ejercicio 04, una nota pedía reservar 5 bombas. ¿Qué es una inyección indirecta? ¿Por qué no bastó la instrucción del sistema, qué la paró, y por qué tu agente del proyecto no corre ese riesgo? | 10 |
| 10 | ¿Qué es evaluar una trayectoria y por qué no basta con evaluar la respuesta? Con 3334 tokens de entrada y 132 de salida por pregunta (2 $ y 10 $ por millón), ¿cuánto cuestan mil preguntas al día durante 30 días con `agente`? ¿Y con `preguntar`, a 571 y 70? | 10 |

**Total**: 100 puntos → 30% de la nota final.

<details>
<summary>Respuestas</summary>

1. En un workflow, tu código fija los pasos (extraer los datos de una nota, comprobarlos, escribir un aviso); en un agente, el modelo los elige en un bucle con herramientas (para «¿se puede arreglar hoy?», mira el estado, después el almacén, después reserva). Lo sencillo es más barato, más rápido, hace siempre el mismo camino y se prueba como cualquier código; un agente solo compensa si los pasos dependen de lo que se descubre.
2. Encadenar: la salida de una llamada es la entrada de la siguiente. Enrutar: una llamada clasifica y la clase elige el prompt de la siguiente. Paralelizar: llamadas independientes a la vez, por partes o para votar. La puerta es una comprobación entre dos llamadas («¿están todos los datos?»): en código no cuesta tokens, no se equivoca y corta el camino antes de pagar la siguiente llamada.
3. Cada petición reenvía toda la conversación: las definiciones de las herramientas, la pregunta y cada llamada y resultado anteriores. En el ejercicio 01, 0,0063 $ frente a 0,0008 $, unas ocho veces más, con entradas de 612, 721 y 812 tokens. A cambio, el aviso decía algo que la nota no sabía: que no quedaba ninguna fuente en el almacén.
4. El nombre, la descripción, el esquema de entrada y, al usarla, el resultado o el error. Corregida: `buscar_notas(texto, k)` con un docstring que diga qué devuelve y cuándo usarla, `Field` con descripciones y `k` entre 1 y 20, y un resultado con solo número, etiqueta, tipo, texto y distancia: lo que sirve para responder y citar, sin el vector.
5. Con un `KeyError`, el SDK lo oculta: `is_error` y «Error executing tool contar_notas», y Claude solo sabe que falló. Con un `ToolError` sin pista, ve «tipo desconocido» y tiene que adivinar. Con el mensaje del proyecto, «tipo desconocido: calibración; valen: averia, calibracion, limpieza», repite la llamada con `calibracion` en la vuelta siguiente, como en la grabación de ejemplo.
6. Host: la aplicación con el modelo (`observatorio agente`, o Claude Code). Cliente: su conexión con un servidor (`Client(tools)` en `agent.run`; uno por servidor en Claude Code). Servidor: `agent.server(...)`, en memoria para `agente` y por stdio con `observatorio mcp`. El modelo solo pide herramientas en su respuesta; el host decide si las ejecuta y se las pide al servidor. Por eso los permisos los pone el host.
7. Herramientas: funciones que elige el modelo. Recursos: datos que se leen por URI y elige la aplicación o el usuario. Prompts: plantillas de mensaje que elige el usuario (comandos `/` en Claude Code). En el ejercicio 03, el código leyó `estaciones://red` y lo puso delante de la pregunta entre `<red>` y `</red>`, para que Claude supiera qué estaciones existen.
8. stdio para servidores locales que lanza el propio cliente (tus archivos, tu base); HTTP para servidores remotos y compartidos, con autenticación. En stdio, la salida estándar del servidor es el canal de los mensajes JSON-RPC: un `print` mete texto entre ellos y rompe la conexión. Un servidor por stdio es código que corre con tus permisos: puede leer archivos y claves, sus descripciones pueden traer instrucciones escondidas y sus resultados son datos ajenos.
9. Una orden escondida en los datos que lee el agente, no en lo que pide el usuario. La instrucción del sistema ayuda, pero un modelo puede no cumplirla. La paró la política: `reservar_pieza` se pregunta, y la persona de guardia dijo que no. El agente del proyecto solo tiene herramientas de lectura: ninguna orden escondida puede hacerle reservar o borrar, porque no tiene con qué.
10. Comprobar qué herramientas usó, con qué argumentos y en qué orden: una respuesta correcta puede venir de un camino inaceptable (borrar, reservar por una orden de la bitácora, gastar diez vueltas). Con `agente`: 3334 × 2 / 1 000 000 + 132 × 10 / 1 000 000 = 0,006668 + 0,00132 = 0,007988 $ por pregunta; 30 000 preguntas, 239,64 $. Con `preguntar`: 0,001842 $ por pregunta, 55,26 $. El agente cuesta más de cuatro veces más.

</details>

---

## 💪 Desempeño (40%)

Se evalúa **cómo** construiste el proyecto, con evidencia del repositorio y una sustentación corta (10 min) con el instructor.

| Criterio | Evidencia | Puntaje |
| -------- | --------- | ------- |
| Pasos pequeños y rojo a verde | Un commit por paso, sin cambiar los tests del bootcamp, cada uno con los ganchos; puede decir qué tests pasaron a verde con cada paso | 8 |
| Ejecución en vivo | Ante el instructor: `indexar` con sus notas, `agente` con una grabación, con `--vueltas 1` y sin clave (el error), `mcp` conectado a un cliente (Claude Code o el del ejercicio 03), y `pytest` en verde | 8 |
| Rompe y explica | Cambia `raise problem` por `raise problem from None` en `answer` y explica qué test falla y qué mensaje vería un usuario; borra el `messages.append` del asistente y explica qué haría la API de verdad | 8 |
| Explica su agente | Con una salida de `agente` de su dominio, explica cada vuelta: qué herramienta, por qué esos argumentos, qué devolvió y cuánto costó | 8 |
| Agente, RAG o SQL | Con tres preguntas de su dominio, dice cuáles van a `preguntar`, cuáles a `agente` y cuáles a una consulta SQL, y lo justifica con coste y acierto | 8 |
| **Total** | | **40** |

**Total Desempeño**: 40 puntos → 40% de la nota final.

---

## 📦 Producto (30%)

### Proyecto Semanal — Observatorio, capa 38

| Criterio | Descripción | Puntaje |
| -------- | ----------- | ------- |
| El servidor | `server` con `buscar_notas` y `contar_notas`: solo lectura y anotadas, `k` entre 1 y 20, nombres de las notas, `ToolError` que dice cómo corregir, una sesión por llamada con `with`, `log_level="WARNING"`; sin reexportar en `core/__init__.py` | 20 |
| El bucle | `definitions` y `call`; `run` con el cliente en memoria, la API en otro hilo, los resultados con su `tool_use_id` e `is_error`, sin leer respuestas cortadas y con `stop` «vueltas»; `Step` y `Run` con tokens y coste; `answer` que desenvuelve el grupo sin borrar la causa | 20 |
| Los comandos | `agente` con `claude()`, el índice comprobado antes de llamar, `--vueltas` de 1 a 10, la tabla con los resultados acortados y los errores marcados; `mcp` por stdio con el motor cerrado al final; los imports dentro; `.mcp.json` en la raíz | 15 |
| Tests propios | Al menos 6 tests en `tests/test_my_agent.py` con tipos y estaciones de su dominio, sin red, cada uno visto fallar con un mutante | 20 |
| Calidad | `pre-commit run --all-files`, `coverage report` y `alembic check` sin avisos; `docker compose run --rm app` y la CI en verde sin ninguna clave; `mcp==2.3.0` con `sse-starlette` 3.6.0 en el lock, imágenes `week-39` y versión `0.39.0` | 10 |
| Git y README | Rama `week-39` en `python-<nombre>-<apellido>`; README con la sección "Agente y MCP", e `informe/README.md` con el resultado en "Siguientes pasos"; ninguna clave en el historial | 5 |
| Pull request | Salidas, CI, una salida de `agente` con su lectura, y la tabla de mutantes con las dos respuestas | 10 |
| **Total** | | **100** |

**Total Producto**: 100 puntos → 30% de la nota final.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Glosario](5-glosario/README.md) | **Rúbrica de evaluación** | [Semana 40](../week-40-mlops_mlflow_servir_el_modelo_con_fastapi_y_drift/README.md) |
