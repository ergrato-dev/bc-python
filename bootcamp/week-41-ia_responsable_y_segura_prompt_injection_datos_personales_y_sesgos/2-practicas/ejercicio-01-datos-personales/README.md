# Ejercicio 01 — Datos personales en el texto libre

⏱️ 1 h 30 min · Teoría previa: [02](../../1-teoria/02-datos-personales.md)

## Objetivo

Encontrar y proteger los datos personales que se cuelan en unas notas, solo con la biblioteca estándar:

- correos y teléfonos con expresiones regulares;
- el DNI, con su letra de control;
- taparlos, y por qué importa el orden;
- seudonimizar con una clave (HMAC), y por qué un resumen sin clave no protege;
- el anonimato *k* de una tabla sin nombres.

Es un ejercicio **guiado**: descomentas cada paso de `main.py`, lo ejecutas y comparas la salida con la de este README. No se entrega.

## Antes de empezar

```bash
cd bootcamp/week-41-ia_responsable_y_segura_prompt_injection_datos_personales_y_sesgos/2-practicas/ejercicio-01-datos-personales/starter
uv run python main.py
```

```
Ejercicio 01 · Datos personales
6 notas
```

`NOTES` son seis notas como las de tu Observatorio. Algunas llevan datos de personas: un teléfono, un correo, un DNI. Otras llevan números que **no** lo son: un lote, un código.

## Pasos

### 1. Buscar con expresiones regulares

Descomenta el **PASO 1** y ejecuta:

```
--- PASO 1 ---
nota 1: correos [] · teléfonos []
nota 2: correos ['marta.gil@correo.es'] · teléfonos ['612 345 678']
nota 3: correos [] · teléfonos []
nota 4: correos [] · teléfonos []
nota 5: correos [] · teléfonos ['+34 698 765 432']
nota 6: correos ['612345678@sms.operador.es'] · teléfonos ['612345678']
```

- `EMAIL` busca algo, una arroba y un dominio con al menos un punto. No comprueba que el correo exista: solo que tiene forma de correo.
- `PHONE` busca nueve cifras que empiezan por 6, 7, 8 o 9, en grupos de tres separados o no por espacios o guiones, con `+34` delante o sin él. `(?<![\w+])` y `(?!\w)` exigen que el número empiece y termine ahí: las cifras de un número más largo no cuentan.

Mira la nota 6: el teléfono está **dentro** del correo. Las dos expresiones lo encuentran, y en el paso 3 eso da un problema.

Fíjate también en lo que no aparece: el nombre «Marta Gil» de la nota 2. Un nombre no tiene forma fija; para encontrarlo hace falta un modelo de entidades (NER), como el de Presidio. Lo verás en la teoría.

### 2. La letra del DNI

Descomenta el **PASO 2** y ejecuta:

```
--- PASO 2 ---
12345678Z: válido
12345678A: no es un DNI
87654321X: válido
87654321A: no es un DNI
parecen DNI: ['12345678Z', '87654321A'] · lo son: ['12345678Z']
```

La letra de un DNI no se elige: es el número módulo 23 en la tabla `TRWAGMYFPDXBNJZSQVHLCKE`. Con esa regla, `87654321A` (el lote de la nota 4) tiene forma de DNI pero no lo es.

Comprobar la letra quita **falsos positivos**: tapar un lote estropearía la nota sin proteger a nadie. El precio es dejar pasar un DNI mal escrito. Decide según tu dominio: en datos médicos, quizás prefieras tapar de más.

### 3. Tapar, y en qué orden

Descomenta el **PASO 3** y ejecuta:

```
--- PASO 3 ---
primero teléfonos: Respuesta enviada a [telefono]@sms.operador.es.
primero correos:   Respuesta enviada a [correo].
Calibrado en Centro. Dudas a Marta Gil, [telefono] o [correo].
Avisó el vecino del 3.º, DNI [dni]: la caja de Este estaba abierta.
Calibrado en Sur con el patrón del lote 87654321A.
```

Si tapas primero el teléfono, el correo deja de tener forma de correo y queda medio a la vista: `@sms.operador.es` dice quién es el operador. Tapando primero el correo, desaparece entero. `redact` va de lo largo a lo corto: correos, teléfonos y DNI con la letra correcta.

En tu Observatorio, `safety.personal` no depende del orden: busca todo a la vez y, si dos coincidencias se pisan, se queda con la que empieza antes y es más larga.

### 4. Seudonimizar con una clave

Descomenta el **PASO 4** y ejecuta:

```
--- PASO 4 ---
sha256 sin clave: d500e1b5b11d
recuperado probando 612345000-612345999: 612345678, en 679 intentos
HMAC: persona-06e21668 · otra vez: persona-06e21668
otro teléfono: persona-ad333106
con otra clave: persona-656b0fb6
```

A veces no quieres borrar el dato, sino poder decir «estas dos notas son de la misma persona» sin saber quién es. Eso es **seudonimizar**.

- Un **resumen** (SHA-256) sin clave no sirve: los teléfonos son pocos (unos 400 millones), y cualquiera puede calcular el resumen de todos y buscar el tuyo. Aquí bastan 679 intentos, porque las seis primeras cifras ya se sabían.
- Un **HMAC** mezcla el valor con una **clave secreta**: el mismo teléfono da siempre el mismo seudónimo, pero sin la clave no se puede probar nada. La clave vive en `.env`, como la de la API de Claude, y no en Git.

Un dato seudonimizado sigue siendo un dato personal para el RGPD: quien tiene la clave puede volver atrás.

### 5. El anonimato k

Descomenta el **PASO 5** y ejecuta:

```
--- PASO 5 ---
edad y código postal exactos: k = 1
década y tres cifras del código: k = 2
  30-39 años, 280**: 3 avisos
  50-59 años, 280**: 3 avisos
  60-69 años, 280**: 2 avisos
```

`NOTICES` no tiene nombres ni teléfonos, y aun así no es anónima: la edad y el código postal juntos (los **cuasiidentificadores**) señalan a una sola persona en cada fila (k = 1). Quien sepa que su vecino de 52 años vive en el 28045 sabe por qué avisó.

Una tabla tiene **anonimato k** si cada combinación de cuasiidentificadores aparece al menos *k* veces. Para subir *k*, se **generaliza**: décadas en lugar de años, tres cifras del código en lugar de cinco. Con k = 2, cada fila se confunde al menos con otra. Pierdes detalle a cambio: es el precio de la privacidad.

Para terminar, añade a `NOTICES` un aviso de alguien de 81 años. ¿Qué pasa con *k*? ¿Cómo lo arreglarías sin borrar la fila?

## 🧯 Si algo sale mal

| Síntoma | Qué hacer |
|---|---|
| `NameError: name 'EMAIL' is not defined` en el paso 3 | Descomenta los pasos en orden: el 3 usa lo del 1 y el 2 |
| `PHONE` encuentra el lote `87654321A` | Has quitado `(?<![\w+])` o `(?!\w)`: sin ellos, cualquier tramo de nueve cifras cuenta |
| `ValueError: invalid literal for int() with base 10` en `valid_dni` | Le has pasado un texto que no empieza por ocho cifras: llámala solo con lo que encuentra `DNI` |
| El seudónimo cambia en cada ejecución | Estás generando la clave al azar al arrancar: tiene que ser fija, y guardada fuera del código |
| Números distintos a los del README | Has cambiado `NOTES`, `NOTICES` o la clave: con los del archivo, sale exactamente esto |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [05 · Seguridad y equidad en tu Observatorio](../../1-teoria/05-seguridad-y-equidad-en-tu-observatorio.md) | **Ejercicio 01 · Datos personales** | [Ejercicio 02 · Inyección de prompts](../ejercicio-02-inyeccion-de-prompts/README.md) |
