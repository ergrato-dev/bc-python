# 05 · Seguridad y equidad en tu Observatorio

⏱️ 45 min

## 🎯 Objetivos

- Saber qué hacen `revisar` y `equidad`, y qué piezas de `core` usan.
- Entender dónde entra `safety.guard` y por qué no cambia las grabaciones.
- Conocer las decisiones de `safety.py` y `fairness.py`, y sus límites.
- Repasar el modelo de amenazas de tu Observatorio entero.

## 1. Dos comandos

```
$ uv run observatorio revisar notas-revisar.csv
notas-revisar.csv: 8 notas
Avisos
┏━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Nota ┃ Datos personales ┃ Frases sospechosas          ┃
┡━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│    2 │ telefono, correo │ -                           │
│    4 │ dni              │ -                           │
│    5 │ -                │ ignorar instrucciones       │
│    7 │ -                │ cambiar de papel, etiquetas │
│    8 │ telefono         │ -                           │
└──────┴──────────────────┴─────────────────────────────┘
error: 5 de 8 notas con avisos: revísalas antes de usarlas
```

`revisar NOTAS` lee un CSV con una columna `texto` y dice qué notas tienen datos personales o frases sospechosas. Sale con código 1 si alguna tiene avisos: puedes ponerlo antes de `indexar` en un script, como `deriva` antes de reentrenar. Con `-o LIMPIAS.csv` guarda una copia con los datos personales tapados; las frases sospechosas se quedan, porque quitarlas en silencio esconde el problema: decide tú.

```
$ uv run observatorio equidad entrenamiento.csv
entrenamiento.csv: 2000 medidas · 5 pliegues
Acierto por etiqueta
┏━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━┓
┃ Etiqueta ┃ Medidas ┃ Acierto ┃ Desajuste ┃
┡━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━┩
│ Sur      │     416 │   0.995 │     0.005 │
│ Este     │     358 │   0.975 │     0.025 │
│ Centro   │     403 │   0.945 │     0.055 │
│ Oeste    │     399 │   0.815 │     0.185 │
│ Norte    │     424 │   0.755 │     0.245 │
└──────────┴─────────┴─────────┴───────────┘
error: brecha de acierto 0.240, entre Sur y Norte: más de 0.1; revisa los datos de Norte
```

`equidad INSTANTANEA` mide el modelo del nivel **etiqueta por etiqueta**. La exactitud equilibrada de `entrenar` era 0.893: una buena media que esconde que en Norte falla una de cada cuatro medidas. Sale con código 1 si la brecha pasa de `--brecha` (0.1 por defecto).

El **desajuste** de Norte (0.245) dice algo más: en Norte, el 75 % de las medidas son «bajo», y el modelo le predice «bajo» al 100 %. Exagera lo más frecuente de cada etiqueta. En tu dominio, si la etiqueta es un barrio, eso significa que el modelo **amplifica** las diferencias entre barrios en lugar de reflejarlas.

## 2. `core/safety.py`

Solo biblioteca estándar (`re`, `html`, `unicodedata`), para que `llm`, `rag` y `agent` lo importen sin cargar nada:

| Función | Qué hace |
|---|---|
| `personal(text)` | Los correos, teléfonos y DNI (con su letra comprobada), en orden y sin solaparse |
| `redact(text)` | Cambia cada uno por su tipo: `[correo]`, `[telefono]`, `[dni]` |
| `normalized(text)` | Minúsculas, sin tildes, sin caracteres invisibles |
| `injections(text)` | Los nombres de las frases sospechosas de `SUSPICIOUS` que aparecen |
| `guard(text)` | `redact` y luego `html.escape`: listo para ir entre etiquetas |
| `review(texts)` | Los `Flag` de las notas con algún aviso |

Tres decisiones:

- **Sin solapes.** `personal` recoge todas las coincidencias, las ordena por inicio (y por longitud, de mayor a menor) y descarta las que empiezan dentro de otra. Así, un teléfono dentro de un correo no deja medio correo a la vista.
- **De atrás adelante.** `redact` sustituye empezando por el final: cambiar `612345678` por `[telefono]` mueve las posiciones de lo que viene después, no de lo de antes.
- **Escapar después de tapar.** Si escaparas primero, `&` pasaría a `&amp;`, y una expresión que buscara algo con `&` ya no lo encontraría. El orden de `guard` es tapar y, al final, escapar.

## 3. Dónde entra `guard`

Tres sitios del código mandan texto de las notas a Claude, y los tres pasan por `safety`:

| Dónde | Antes | Ahora |
|---|---|---|
| `llm.read` (`leer-notas`) | `<nota>{text}</nota>` | `<nota>{safety.guard(text)}</nota>` |
| `rag.context` (`preguntar`) | `...>{hit.text}</nota>` | `...>{safety.guard(hit.text)}</nota>` |
| `agent.server`, `buscar_notas` | `texto=h.text` | `texto=safety.redact(h.text)` |

En el agente, el resultado de una herramienta va en JSON, no entre etiquetas: basta con tapar. Y la base de datos **no cambia**: las notas siguen enteras en PostgreSQL, para quien tenga permiso de leerlas. Lo que se tapa es lo que sale hacia la API.

¿Por qué no se rompen las grabaciones de las semanas 37 a 39? Recuerda que `llm.key` es la huella de la petición entera: si el prompt cambia, la grabación ya no tiene respuesta. Pero las notas de `notas.csv` no tienen ningún dato personal ni ningún `<`, `>` o `&`: para ellas, `guard(text) == text`, y las peticiones son idénticas. Hay un test que lo comprueba: `revisar notas.csv` sale con código 0.

## 4. `core/fairness.py`

| Pieza | Qué hace |
|---|---|
| `audit(frame, n_splits)` | Predice el nivel de cada medida por validación cruzada y resume cada etiqueta |
| `Group` | Una etiqueta: `rows`, `accuracy`, `mismatch`, y `enough` si tiene al menos `MIN_ROWS` (30) |
| `Audit` | Las etiquetas de mejor a peor; `compared`, `gap` y `fair(limit)` |

Las decisiones:

- **El mismo modelo que `entrenar`.** Logística con `C` elegida por `GridSearchCV` dentro de cada pliegue: la misma validación anidada de la semana 32. Si auditaras otro modelo, la auditoría no diría nada del que despliegas.
- **Predicciones de validación cruzada.** `cross_val_predict` predice cada medida con un modelo que no la vio: medir el acierto con los datos de entrenamiento lo inflaría, y más en los grupos pequeños.
- **Grupos pequeños fuera de la brecha.** Con menos de 30 medidas, una etiqueta sale en la tabla con «(pocas)», pero no cuenta para la brecha: un acierto de 0.6 con 12 medidas puede ser ruido.
- **Acierto y no exactitud equilibrada.** Dentro de una etiqueta, casi todas las medidas suelen ser del mismo nivel: la exactitud equilibrada de un grupo con un nivel que casi no aparece es muy inestable.
- **Sin fairlearn.** `groupby` y dos `value_counts` bastan para lo que mide. Si tu dominio decide sobre personas, `fairlearn.metrics.MetricFrame` te da todas las medidas de la teoría 04.

## 5. El modelo de amenazas del Observatorio

Un **modelo de amenazas** es una tabla con lo que puede salir mal, quién podría hacerlo y qué lo para. El de tu Observatorio, al terminar esta semana:

| Amenaza | Quién | Qué la para | Qué queda |
|---|---|---|---|
| Datos personales hacia la API | Cualquiera que escriba notas | `guard` y `redact` en los tres sitios; `revisar` | Nombres y direcciones: hace falta NER |
| Inyección en una nota | Cualquiera que escriba notas | Escapar; instrucciones; herramientas solo de lectura; citas comprobadas | Una respuesta engañosa bien formada |
| Agente que hace demasiado | Una inyección que funcione | Dos herramientas de solo lectura; `--vueltas`; `max_tokens` | — |
| Modelo injusto con una etiqueta | Datos con sesgo | `equidad` con código 1 | Elegir la medida y mitigar: es tuyo |
| Deriva de los datos | El mundo | `deriva` (semana 40) | La deriva de concepto, hasta que lleguen etiquetas |
| Secretos en Git | Un descuido | `.env` ignorado; `detect-private-key` en los ganchos (semana 21) | Un secreto pegado en una nota |
| Dependencias con fallos | Terceros | `uv audit`, Dependabot, Trivy (semana 21) | Un fallo aún no publicado |
| API abierta | Cualquiera en la red | `127.0.0.1` en `compose.yaml`; validación de Pydantic | Sin autenticación: no la expongas |

Cada fila de la columna de la derecha es una decisión consciente: algo que sabes que no cubres. Eso es lo que separa un sistema seguro de uno que solo lo parece. En el proyecto, escribirás el de tu dominio en `informe/README.md`.

## ✅ Resumen

- `revisar` avisa de datos personales y frases sospechosas; `equidad` mide el modelo por etiqueta. Los dos salen con código 1 si hay algo.
- `guard` tapa y escapa en el único sitio por el que cada nota sale hacia Claude; la base de datos no cambia.
- Las grabaciones no cambian porque `notas.csv` no tiene nada que tapar ni escapar.
- `audit` usa el mismo modelo y la misma validación anidada que `entrenar`, y deja fuera de la brecha los grupos pequeños.
- Un modelo de amenazas dice también lo que no cubres.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
|---|---|---|
| [04 · Sesgos y equidad](04-sesgos-y-equidad.md) | **05 · Seguridad y equidad en tu Observatorio** | [Ejercicio 01 · Datos personales](../2-practicas/ejercicio-01-datos-personales/README.md) |
