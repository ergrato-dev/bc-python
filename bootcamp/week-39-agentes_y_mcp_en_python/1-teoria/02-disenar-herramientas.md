# 02 · Diseñar herramientas para un modelo

⏱️ 45 min

## 🎯 Objetivos

- Saber qué ve el modelo de una herramienta, y qué no.
- Escribir nombres, descripciones y esquemas que lleven a la llamada correcta.
- Devolver resultados que el modelo pueda usar y citar, sin desbordar el contexto.
- Escribir errores que digan cómo corregir la llamada.
- Clasificar las herramientas por el daño que pueden hacer, y darle a un agente solo las que necesita.

## 1. Lo que ve el modelo

Claude no ve tu código. De una herramienta solo conoce:

- el **nombre**;
- la **descripción**;
- el **esquema** de entrada: los argumentos, sus tipos y sus descripciones;
- y, cuando la usa, el **resultado** o el **error**.

Todo lo que no esté ahí, no lo sabe: que `k` no debería pasar de 20, que los tipos se escriben sin tilde, que la etiqueta es el nombre de la estación. Una herramienta es una interfaz para otro programa, igual que una API, y merece el mismo cuidado que una API para personas. Si una persona nueva en tu equipo no sabría usarla leyendo solo esto, el modelo tampoco.

![Claude solo ve el nombre, la descripción, el esquema, el resultado y el error de una herramienta; según el daño que puede hacer, se permite, se pregunta o se deniega](../0-assets/02-anatomia-de-una-herramienta.svg)

## 2. Nombre y descripción

- **El nombre es un verbo y un objeto**, sin ambigüedad: `contar_notas`, `buscar_notas`. Si dos herramientas se pueden confundir por el nombre, el modelo las confundirá.
- **La descripción dice qué hace, qué devuelve y cuándo usarla**, con unidades y formato. Si hay otra herramienta parecida, di cuándo usar cada una: «para saber si un equipo funciona, usa `estado_estacion`» (ejercicio 02).
- **En el idioma de tus datos.** Tus notas tienen `etiqueta`, `tipo` y `texto`. Si la herramienta llama a lo mismo `label` y `kind`, el modelo tiene que traducir, y a veces se equivoca.

Pocas herramientas claras funcionan mejor que muchas que se solapan. Tu Observatorio tiene dos, y cada una responde a una clase de pregunta: **buscar** (¿qué notas hablan de esto?) y **contar** (¿cuántas hay?).

## 3. El esquema: que la llamada mala no se pueda escribir

El esquema es JSON Schema. Con Pydantic, sale de la firma de la función:

```python
def buscar_notas(
    texto: Annotated[str, Field(description="Lo que se busca, con palabras de las notas.")],
    k: Annotated[int, Field(ge=1, le=20, description="Cuántas notas traer.")] = 5,
) -> list[Found]:
```

```json
{"texto": {"type": "string", "description": "Lo que se busca, con palabras de las notas."},
 "k": {"type": "integer", "minimum": 1, "maximum": 20, "default": 5, "description": "Cuántas notas traer."}}
```

- **Límites** (`ge`, `le`): una llamada con `k=500` no llega a ejecutarse. Sin límite, el modelo podría pedir todas tus notas, y pagarías por leerlas.
- **Valores por defecto** razonables: el modelo puede omitir lo que no le importa.
- **Pocos argumentos**, y opcionales los que filtran: `contar_notas()` cuenta todo; `contar_notas(tipo="averia")`, solo las averías.
- **Cuando los valores son pocos y fijos, un `enum`** (`Literal["averia", "limpieza"]` en Python). Si cambian con los datos, como los tipos de cada dominio, valida en la herramienta y di en el error cuáles valen.

## 4. Resultados: lo justo, y que se pueda citar

Lo que devuelve una herramienta entra entero en el contexto, y se reenvía en cada vuelta. Por eso:

- **Devuelve lo que el modelo necesita**, no la fila entera de la base. `buscar_notas` devuelve número, etiqueta, tipo, texto y distancia; no el vector de 32 números, que a Claude no le dice nada.
- **Incluye identificadores** para citar: el número de cada nota. Sin ellos, no hay citas que comprobar (semana 38).
- **Limita el tamaño**: `k ≤ 20`. Si una consulta puede devolver miles de filas, devuelve un resumen o pagina.
- **Nombres que el modelo entienda**: `"tipo": "averia"` mejor que `"k": 2`.

MCP devuelve el resultado de dos formas: como **texto** (`content`), que es lo que lee el modelo, y **estructurado** (`structured_content`), que es para el código (ejercicio 02).

## 5. Errores que enseñan

Un error de una herramienta no es el final: vuelve al modelo como resultado, con `is_error`, y el modelo puede corregir la llamada. Para eso, el mensaje tiene que decir **qué** falló y **cómo** arreglarlo:

| Mensaje | Lo que puede hacer el modelo |
|---|---|
| `Error executing tool contar_notas` | Nada: sabe que falló, no por qué |
| `KeyError: 'calibración'` | Adivinar |
| `tipo desconocido: calibración; valen: averia, calibracion, limpieza` | Repetir la llamada con `calibracion` |

En el proyecto, Claude escribe «calibración» con tilde, como se escribe en español, y el error de la tercera fila le basta para corregirse en la vuelta siguiente. Un buen error vale una vuelta; uno malo puede costar el resto.

No todo error debe enseñar sus detalles: una excepción inesperada puede llevar rutas, consultas SQL o datos. Por eso el SDK de MCP la oculta y solo enseña el mensaje de los errores que lanzas a propósito (`ToolError`). Teoría 04.

## 6. El daño que puede hacer una herramienta

Clasifica cada herramienta por lo peor que puede pasar si se usa mal, por error del modelo o por una inyección:

| Clase | Ejemplo | Política |
|---|---|---|
| Solo lee | `buscar_notas`, `contar_notas` | Permitir |
| Cambia algo que se puede deshacer | `reservar_pieza` | Preguntar a una persona |
| No se puede deshacer, o sale fuera | `borrar_bitacora`, enviar un correo | Denegar, o preguntar con mucho cuidado |

Dos reglas:

- **Mínimo privilegio.** Dale a un agente solo las herramientas que necesita su tarea. El agente de tu Observatorio responde preguntas: solo lee. No tiene una herramienta para borrar notas, y por tanto ninguna inyección puede hacer que las borre.
- **Lo que no conoces, se deniega.** La política es una lista de lo permitido, no de lo prohibido (ejercicio 04).

MCP permite que el servidor **anote** sus herramientas: `readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`. Un cliente puede usarlas para decidir si pregunta. Pero son **pistas** del servidor, no garantías: un servidor mal hecho o malicioso puede anotar como «solo lectura» algo que borra. Los permisos los decide el cliente.

## ⚠️ Errores comunes

| Error | Por qué falla | Qué hacer |
|---|---|---|
| Una descripción de una línea genérica («busca notas») | El modelo no sabe cuándo usarla ni qué devuelve | Qué hace, qué devuelve, cuándo usarla, unidades |
| Argumentos sin límites | El modelo pide 500 resultados, o un número negativo | `Field(ge=..., le=...)` |
| Devolver la fila entera | Contexto lleno de datos inútiles, en cada vuelta | Solo lo que sirve para responder y citar |
| Errores sin pista | El modelo repite la misma llamada mala | Di qué valores valen |
| Fiarse de las anotaciones de un servidor ajeno | Son pistas que el servidor escribe | Permisos en el cliente |

## ✅ Qué debes saber al terminar

- El modelo solo ve el nombre, la descripción, el esquema y los resultados de una herramienta.
- El esquema, con límites y valores por defecto, impide llamadas malas antes de ejecutarlas.
- Un resultado lleva lo justo, con identificadores para citar.
- Un buen error dice cómo corregir la llamada.
- Las herramientas se clasifican por el daño que pueden hacer, y un agente solo recibe las que necesita.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [01 · Agentes](01-agentes.md) | **02 · Diseñar herramientas** | [03 · MCP](03-mcp.md) |
