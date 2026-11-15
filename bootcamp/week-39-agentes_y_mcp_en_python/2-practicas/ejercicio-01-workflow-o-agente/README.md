# Ejercicio 01 — ¿Workflow o agente?

⏱️ 1 h 30 min · Teoría previa: [01](../../1-teoria/01-agentes.md)

## Objetivo

Resolver la misma tarea con cinco formas de usar Claude, y comparar lo que cuesta cada una:

- una sola llamada;
- dos llamadas **encadenadas**, con una comprobación en código entre ellas;
- **enrutar**: una llamada decide qué instrucciones usa la siguiente;
- **paralelizar**: tres preguntas independientes a la vez;
- un **agente**: Claude decide qué herramientas usar y cuándo ha terminado;
- una tabla con las llamadas, los tokens y el coste de cada forma.

Es un ejercicio **guiado**: descomentas cada paso de `main.py`, lo ejecutas y comparas la salida con la de este README. No se entrega.

## Antes de empezar

```bash
cd bootcamp/week-39-agentes_y_mcp_en_python/2-practicas/ejercicio-01-workflow-o-agente/starter
uv run python main.py
```

```
Ejercicio 01 · ¿Workflow o agente?
```

La tarea es siempre la misma: una nota de un técnico sobre el analizador de ozono de la estación Norte, y un aviso para el equipo de guardia. Las respuestas salen de `respuestas.json`, como en las semanas 37 y 38. Son **de ejemplo**: las escribió el bootcamp con la forma exacta de la API, no Claude, y los tokens son aproximados. Con tu clave, `CLAUDE_REAL=1 uv run python main.py` las pide de verdad.

`ask` hace una petición y apunta sus tokens en `calls`, con el nombre de la forma que la usa. El paso 6 los suma.

## Pasos

### 1. Una sola llamada

Descomenta el **PASO 1** y ejecuta:

```
El analizador de ozono de la estación Norte está fuera de servicio desde el 14 de octubre por un corte de energía. Da lecturas negativas: no uséis sus datos hasta que llegue la fuente de alimentación nueva.
```

Para muchas tareas, esto basta. Antes de montar nada más, prueba siempre una llamada con un buen prompt: es la forma más barata, la más rápida y la más fácil de probar.

### 2. Encadenar, con una puerta en medio

Descomenta el **PASO 2** y ejecuta:

```
datos: {'estacion': 'Norte', 'equipo': 'analizador de ozono', 'causa': 'corte de energía', 'estado': 'lecturas negativas, fuente de alimentación pedida'}
El analizador de ozono de Norte da lecturas negativas tras un corte de energía. Está pedida una fuente de alimentación nueva: hasta entonces, sus datos no valen.
```

La tarea se parte en dos llamadas: la primera **extrae** los datos y la segunda **escribe** con ellos. Entre las dos hay código normal: la **puerta**. Si falta un dato, no se hace la segunda llamada, y no pagas por un aviso con huecos.

Cada llamada es más sencilla que la del paso 1, y puedes probar cada una por separado. A cambio, son dos llamadas. Aquí la primera pide «solo el JSON» con palabras; en la semana 37 viste la forma segura de pedirlo, la salida estructurada.

### 3. Enrutar

Descomenta el **PASO 3** y ejecuta:

```
tipo: averia
Revisa primero la fuente de alimentación del analizador: si está dañada, las lecturas negativas vienen de ahí.
```

Una primera llamada **clasifica** la nota con `max_tokens=5`, y el tipo elige las instrucciones de la segunda. Cada tipo tiene un prompt especializado, y ninguno tiene que servir para todo.

`ROUTES.get(kind, ROUTES["averia"])` cubre una respuesta inesperada, como «Avería» con tilde: el código decide qué hacer, no se rompe. La clasificación podría hacerla un modelo más barato, o el clasificador de la semana 36, sin pagar a Claude.

### 4. Paralelizar

Descomenta el **PASO 4** y ejecuta:

```
seguridad: No hay riesgo para las personas: basta con no abrir el analizador con la corriente conectada.
datos: Las lecturas de ozono desde el 14 de octubre, porque son negativas.
repuestos: Una fuente de alimentación para el analizador de ozono.
```

Tres preguntas independientes sobre la misma nota, cada una en su hilo con `ThreadPoolExecutor`. Tardan lo que la más lenta, no la suma de las tres. Cada respuesta es mejor que si las tres fueran en un solo prompt, porque Claude se concentra en una cosa.

`pool.map` devuelve los resultados **en el orden de las preguntas**, aunque terminen en otro. En la grabación, el orden de llegada no importa: cada petición se reconoce por su huella.

### 5. Un agente

Descomenta el **PASO 5** y ejecuta:

```
  vuelta 1: estado_estacion({"estacion": "Norte"}) → {"ozono": "apagado desde el 14/10", "pm10": "en servicio"}
  vuelta 2: almacen({"pieza": "fuente de alimentación"}) → 0
El analizador de ozono de Norte sigue apagado desde el 14 de octubre y no queda ninguna fuente de alimentación en el almacén. Hay que esperar a la pedida: el PM10 de Norte sigue en servicio.
```

El bucle de la semana 37, con dos herramientas. Aquí **tu código no decide los pasos**: Claude pide el estado de la estación, después pregunta al almacén por la pieza que ha leído en la nota, y para cuando tiene lo que necesita. El bucle tiene un límite de 5 vueltas.

El aviso es mejor que los anteriores: dice algo que la nota no sabía (no queda ninguna fuente en el almacén). Ese es el valor de un agente: **consulta** lo que necesita, aunque no sepas de antemano qué será.

### 6. Comparar

Descomenta el **PASO 6** y ejecuta:

```
forma        llamadas  entrada  salida  dólares
una llamada         1      112      58   0.0008
encadenar           2      219      91   0.0013
enrutar             2      221      32   0.0008
paralelizar         3      333      58   0.0012
agente              3     2145     201   0.0063
```

El agente cuesta **ocho veces** lo que la llamada sola. Cada vuelta reenvía toda la conversación: las definiciones de las herramientas, la nota, las llamadas anteriores y sus resultados. Por eso la entrada crece en cada vuelta: 612, 721 y 812 tokens.

La regla de la teoría 01:

- si sabes los pasos de antemano, usa un **workflow** (pasos 1 a 4). Es más barato, más rápido y da siempre los mismos pasos;
- si los pasos dependen de lo que se va descubriendo, usa un **agente**, con un límite de vueltas y herramientas que hagan poco daño si se usan mal.

Para terminar, cambia `STORE` para que queden 3 fuentes de alimentación y ejecuta con tu clave. ¿Cambia el aviso? ¿Cambian las vueltas? Sin clave, la grabación no tiene esa petición: el error te lo dirá.

## 🧯 Si algo sale mal

| Síntoma | Qué hacer |
|---|---|
| `LookupError: respuestas.json no tiene esta petición` | Cambiaste la nota, un prompt, una herramienta o `STORE`: vuelve al código del paso, o pruébalo con tu clave y `CLAUDE_REAL=1` |
| `json.decoder.JSONDecodeError` en el paso 2 con tu clave | Claude respondió con texto alrededor del JSON: imprime `facts`, y usa la salida estructurada de la semana 37 |
| `NameError: name 'calls' is not defined` | Ejecuta desde `starter/` el `main.py` completo: `calls` está al principio |
| El paso 4 imprime en otro orden | No puede: `pool.map` conserva el orden. Comprueba que usas `zip(ASPECTS, texts)` |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [05 · Agentes en tu Observatorio](../../1-teoria/05-agentes-en-tu-observatorio.md) | **Ejercicio 01 · ¿Workflow o agente?** | [Ejercicio 02 · Tu primer servidor MCP](../ejercicio-02-tu-primer-servidor-mcp/README.md) |
