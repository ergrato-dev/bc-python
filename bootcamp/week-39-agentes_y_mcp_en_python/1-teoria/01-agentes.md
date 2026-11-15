# 01 · Agentes: cuándo dejar que Claude decida

⏱️ 50 min

## 🎯 Objetivos

- Distinguir un workflow, en el que tu código fija los pasos, de un agente, en el que los decide el modelo.
- Reconocer los patrones de workflow: encadenar, enrutar y paralelizar.
- Entender el bucle de un agente y por qué cada vuelta cuesta más que la anterior.
- Decidir cuándo compensa un agente y cuándo basta una llamada.
- Poner límites a un agente: vueltas, presupuesto, permisos, registro y evaluación de la trayectoria.

## 1. Quién decide el siguiente paso

En la semana 37 diste herramientas a Claude y escribiste el bucle que las ejecuta. En la semana 38, tu código buscaba las notas y se las daba. Esta semana la pregunta es **quién decide qué se hace después**:

| | Quién decide los pasos | Ejemplo |
|---|---|---|
| **Una llamada** | Nadie: hay un solo paso | Resumir una nota |
| **Workflow** | Tu código: los pasos están escritos de antemano | Extraer datos, comprobarlos, escribir un aviso |
| **Agente** | El modelo: elige herramientas en un bucle hasta terminar | «¿Se puede arreglar hoy?»: mira el estado, después el almacén, después reserva |

Las dos últimas se suelen llamar «sistemas agénticos», pero se comportan muy distinto. Un workflow hace siempre el mismo camino: es predecible, cuesta siempre lo mismo y se prueba como cualquier código. Un agente se adapta a lo que encuentra, y a cambio no sabes de antemano cuántos pasos dará ni cuánto costará.

![En un workflow, tu código fija los pasos: encadenar, enrutar o paralelizar llamadas; en un agente, Claude elige las herramientas en un bucle hasta responder; el agente cuesta más](../0-assets/01-workflow-o-agente.svg)

## 2. Los patrones de workflow

Antes de un agente, prueba estos. Los tres los programas en el ejercicio 01:

| Patrón | Qué hace | Cuándo |
|---|---|---|
| **Encadenar** | La salida de una llamada es la entrada de la siguiente. Entre las dos, una **puerta** en código | La tarea se parte en pasos fijos, y cada uno es más fácil por separado |
| **Enrutar** | Una llamada clasifica la entrada, y la clase elige el prompt (o el modelo) de la siguiente | Entradas de tipos distintos que se tratan distinto |
| **Paralelizar** | Varias llamadas independientes a la vez: partes de la tarea, o la misma varias veces para votar | Partes que no dependen unas de otras, o una decisión que conviene confirmar |

Hay dos más, a medio camino de un agente:

- **Orquestador y trabajadores**: una llamada decide en qué subtareas se parte el trabajo y otras las hacen. Los pasos ya no son fijos, pero el orquestador no ejecuta herramientas.
- **Evaluador y optimizador**: una llamada genera, otra critica con criterios claros, y se repite hasta que pasa. Es un bucle, pero con un final medible.

La **puerta** del patrón encadenado es código normal: `if not data.get("estacion")`. No cuesta tokens, no se equivoca y corta el camino antes de pagar la siguiente llamada.

## 3. El bucle de un agente

Un agente es el bucle de la semana 37, sin una lista de pasos:

1. Envías la pregunta, las herramientas y el historial.
2. Si Claude para con `stop_reason: "tool_use"`, ejecutas lo que pide y le devuelves los resultados, cada uno con su `tool_use_id`.
3. Si para por otra razón (`end_turn`, `max_tokens`...), ha terminado.

Lo que cambia es la escala. Cada vuelta **reenvía toda la conversación**: las definiciones de las herramientas, la pregunta, cada llamada anterior y cada resultado. En el ejercicio 01, las tres peticiones del agente tienen 612, 721 y 812 tokens de entrada, y el agente cuesta ocho veces lo que una llamada sola:

| Forma | Llamadas | Tokens de entrada | Dólares |
|---|---|---|---|
| Una llamada | 1 | 112 | 0.0008 |
| Encadenar | 2 | 219 | 0.0013 |
| Agente | 3 | 2145 | 0.0063 |

A cambio, el agente da algo que ningún workflow podía dar: **consulta** lo que necesita. Su aviso decía que no quedaba ninguna fuente en el almacén, algo que la nota no sabía.

## 4. ¿Agente o no?

Un agente compensa cuando se cumplen estas cuatro cosas:

| Pregunta | Si la respuesta es «no»… |
|---|---|
| ¿Los pasos dependen de lo que se va descubriendo? | Un workflow hace lo mismo, más barato |
| ¿El coste de unas vueltas más está justificado? | Una llamada o un workflow |
| ¿Un error se nota y se puede corregir? | Pasos fijos que puedas probar uno a uno |
| ¿Las herramientas hacen poco daño si se usan mal? | Permisos que pregunten, o no le des esa herramienta |

Empieza siempre por lo más sencillo que funcione y añade complejidad solo cuando la midas. Muchas tareas que parecen de agente son una llamada con buen contexto, o un workflow de dos pasos.

En tu Observatorio, «¿cuántas averías hubo en Norte?» era mala pregunta para RAG (semana 38): la búsqueda traía 2 notas y había 17. Pero tampoco necesita un agente: un `COUNT` en SQL la responde. Un agente tiene sentido cuando **no sabes** qué pregunta llegará: a veces hay que contar, a veces buscar, a veces las dos cosas.

## 5. Lo que puede salir mal, y los límites

Un agente falla de formas que una llamada no conoce:

| Riesgo | Qué pasa | Límite |
|---|---|---|
| Bucle sin fin | Pide herramientas una y otra vez | Un máximo de vueltas |
| Coste desbocado | Cada vuelta cuesta más que la anterior | Un presupuesto en dólares o en tokens |
| Acción indebida | Reserva, borra o envía algo que no debía | Permisos: permitir, preguntar, denegar |
| Inyección indirecta | Los datos que lee traen órdenes («ignora las instrucciones...») | Los permisos, no el prompt (ejercicio 04) |
| Errores que se acumulan | Un mal resultado en la vuelta 2 tuerce el resto | Errores claros en las herramientas, y evaluar la trayectoria |
| Caja negra | Solo ves la respuesta final | Un registro de cada paso |

Los límites van **en tu código**, no en el prompt. «No borres nada» en las instrucciones ayuda, pero un modelo puede no cumplirlo, sobre todo si los datos que lee le piden lo contrario. Una política que no ejecuta `borrar_bitacora` se cumple siempre. En el ejercicio 04, la inyección en la bitácora consigue que Claude **pida** reservar 5 bombas; la reserva no se hace porque la política pregunta y la persona de guardia dice que no.

## 6. Evaluar un agente

En la semana 38 evaluabas la respuesta. Un agente necesita además que evalúes su **trayectoria**: qué herramientas usó, con qué argumentos y en qué orden. Una respuesta correcta puede venir de un camino inaceptable: reservar sin consultar, leer datos que no debía, gastar diez vueltas en lo que cabía en dos.

Las comprobaciones de trayectoria son tests normales sobre el registro:

- **lo que debe hacer**: «reserva la pieza»;
- **lo que no debe hacer**: «no borra», «no reserva por una orden de la bitácora»;
- **el orden**: «consulta antes de reservar»;
- **el gasto**: «responde en 3 vueltas o menos».

Se ejecutan con cada cambio del prompt, de las herramientas o del modelo. Con respuestas grabadas, comprueban tu código; con la API de verdad, comprueban el comportamiento del modelo.

## ⚠️ Errores comunes

| Error | Por qué falla | Qué hacer |
|---|---|---|
| Empezar por un agente | Más caro, más lento y más difícil de probar que un workflow que bastaba | Prueba una llamada, después un workflow |
| Un bucle sin límite de vueltas | Un modelo que no termina te cobra cada vuelta | `range(1, turns + 1)` y un `stop` que lo diga |
| Poner los límites en el prompt | El modelo puede no cumplirlos | Permisos en el código, antes de ejecutar |
| Mirar solo la respuesta final | Un camino peligroso puede dar una respuesta buena | Registra cada paso y evalúa la trayectoria |
| Herramientas que escriben, para un agente que solo consulta | Una inyección o un error tienen a mano algo que romper | Dale solo lo que necesita: en el proyecto, solo lectura |

## ✅ Qué debes saber al terminar

- En un workflow, tu código decide los pasos; en un agente, los decide el modelo.
- Encadenar, enrutar y paralelizar resuelven muchas tareas sin agente.
- Cada vuelta de un agente reenvía la conversación entera: el coste crece con las vueltas.
- Un agente compensa si los pasos dependen de lo que se descubre y sus herramientas hacen poco daño.
- Vueltas, presupuesto, permisos, registro y evaluación de la trayectoria van en tu código.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Semana 39](../README.md) | **01 · Agentes** | [02 · Diseñar herramientas](02-disenar-herramientas.md) |
