# 02 · Datos personales en el texto libre

⏱️ 45 min

## 🎯 Objetivos

- Distinguir identificadores directos, cuasiidentificadores y datos de categoría especial.
- Saber por qué seudonimizar no es anonimizar.
- Encontrar datos personales con expresiones regulares, y conocer sus límites.
- Decidir qué se manda a una API y qué se queda en casa.

## 1. Qué es un dato personal

Para el RGPD, un **dato personal** es cualquier información sobre una persona **identificada o identificable**: no hace falta el nombre, basta con poder llegar a ella.

| Tipo | Qué es | Ejemplos |
|---|---|---|
| Identificador directo | Señala a una persona por sí solo | Nombre y apellidos, DNI, teléfono, correo |
| **Cuasiidentificador** | Solo no basta, combinado sí | Edad, código postal, profesión, fecha de una visita |
| Categoría especial | Protegido con más fuerza (art. 9) | Salud, origen étnico, religión, orientación sexual, datos biométricos |

Los cuasiidentificadores son los traicioneros. Un estudio clásico de Latanya Sweeney (2000) estimó que el **87 %** de la población de EE. UU. queda identificada solo con el código postal, la fecha de nacimiento y el sexo. Una tabla sin nombres no es anónima por no tener nombres.

En tu Observatorio, las medidas no son datos personales (son de estaciones). Las **notas**, sí pueden serlo: las escriben técnicos, y en ellas aparecen vecinos, teléfonos y quién avisó de qué.

## 2. Anonimizar y seudonimizar

| | Qué haces | ¿Se puede volver atrás? | ¿Sigue siendo dato personal? |
|---|---|---|---|
| **Borrar** (*redactar*) | Quitas el dato: `[telefono]` | No | No, si no queda nada más que identifique |
| **Seudonimizar** | Lo cambias por un código estable: `persona-06e21668` | Sí, con la clave | **Sí** |
| **Anonimizar** | Lo transformas hasta que nadie pueda llegar a la persona | No | No |

Seudonimizar es útil: puedes contar cuántas notas hay de la misma persona sin saber quién es. Pero quien tenga la clave (o una tabla de correspondencias) puede deshacerlo, y por eso el RGPD lo sigue tratando como dato personal.

Para seudonimizar, **nunca un resumen sin clave**. `sha256("612345678")` siempre da lo mismo, y los teléfonos posibles son pocos: cualquiera puede calcular el de todos y buscar el tuyo. En el ejercicio 01 lo recuperas en 679 intentos. Un **HMAC** mezcla el valor con una clave secreta: sin la clave, no hay nada que probar.

## 3. El anonimato k

Una tabla tiene **anonimato k** (*k-anonymity*) si cada combinación de cuasiidentificadores aparece al menos *k* veces: cada persona se confunde con al menos *k − 1* más. Se consigue **generalizando** (décadas en lugar de edades, tres cifras del código postal en lugar de cinco) o **suprimiendo** las filas raras.

Tiene límites conocidos. Si las *k* personas de un grupo comparten el dato sensible (las tres de 30 a 39 años del 280** avisaron por ruido), saber el grupo ya dice el dato: hace falta además **diversidad l** (*l-diversity*). Y la **privacidad diferencial** va más allá: añade ruido calculado a los resultados, para que ninguno cambie mucho por una persona. Es lo que usan los censos modernos. Para tu proyecto basta con saber que existen.

## 4. Encontrarlos en el texto

Para los datos con **forma fija**, una expresión regular funciona:

| Dato | Forma | Lo que la expresión tiene que cuidar |
|---|---|---|
| Correo | algo `@` dominio `.` algo | Que no se coma la puntuación de alrededor |
| Teléfono (España) | 9 cifras desde 6, 7, 8 o 9, con `+34` opcional | Que no tome nueve cifras de un número más largo: `(?<![\w+])` y `(?!\w)` |
| DNI | 8 cifras y una letra | Comprobar la letra: número módulo 23 en `TRWAGMYFPDXBNJZSQVHLCKE` |
| IBAN | 2 letras, 2 cifras de control y hasta 30 caracteres | Comprobar el control: módulo 97 |

Las cifras de control (la letra del DNI, el módulo 97 del IBAN) quitan **falsos positivos**: un número de lote con forma de DNI no se tapa. Comprueba cómo se escriben en tu dominio: un número de historia clínica, una matrícula, un número de la seguridad social.

Para los datos **sin forma fija** (nombres, direcciones, «el vecino del tercero») no hay expresión. Hace falta un modelo de **reconocimiento de entidades** (NER), como los de spaCy, o una herramienta que combina los dos enfoques, como **Microsoft Presidio**. Son más pesadas (un modelo de cientos de megas) y también fallan: un nombre que también es un apellido, un apodo. En tu Observatorio te quedas con las expresiones, y sabes lo que no cubren.

Y un detalle que importa: cuando dos coincidencias se pisan (un teléfono dentro de un correo, `612345678@sms.operador.es`), hay que elegir una. Si tapas primero el teléfono, queda `[telefono]@sms.operador.es`, y el correo ya no se reconoce. `safety.personal` busca todo a la vez y se queda con la que empieza antes y es más larga.

## 5. Qué sale de tu máquina

Cada vez que `leer-notas`, `preguntar` o `agente` llaman a Claude, el texto de las notas sale hacia la API de Anthropic. Las preguntas que te tienes que hacer:

| Pregunta | En tu Observatorio |
|---|---|
| ¿Necesita el modelo este dato para la tarea? | Para clasificar una avería, no necesita el teléfono de nadie: se tapa |
| ¿Dónde más queda? | En las grabaciones de los tests (`*-claude-ejemplo.json`) y en los logs: tapar **antes** de enviar lo arregla en los tres sitios |
| ¿Qué hace el proveedor con él? | Lee sus condiciones: retención, si entrena con tus datos, dónde se procesa |
| ¿Puede cambiar la respuesta? | Tapar cambia el texto: con `[telefono]` en lugar del número, la clasificación es la misma |

La regla práctica es la **minimización**: tapar lo que no hace falta, lo más cerca posible de donde entra. En tu Observatorio, `safety.guard` está justo en el sitio donde se construye cada prompt: ninguna nota llega a Claude sin pasar por ahí.

## ✅ Resumen

- Dato personal es todo lo que permite llegar a una persona, también la combinación de cuasiidentificadores.
- Seudonimizar con HMAC permite contar sin saber quién; sigue siendo dato personal.
- El anonimato k mide cuántas personas comparten cada combinación; se sube generalizando.
- Las expresiones regulares cubren lo que tiene forma fija; para nombres hace falta NER.
- Minimiza: tapa antes de que el texto salga de tu máquina.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
|---|---|---|
| [01 · IA responsable](01-ia-responsable.md) | **02 · Datos personales** | [03 · Inyección de prompts](03-inyeccion-de-prompts.md) |
