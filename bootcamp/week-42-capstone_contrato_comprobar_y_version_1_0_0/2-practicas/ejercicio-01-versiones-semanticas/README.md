# Ejercicio 01 — Versiones semánticas

⏱️ 1 h 30 min · Teoría previa: [01](../../1-teoria/01-del-proyecto-al-producto.md)

## Objetivo

Trabajar con versiones semánticas (`MAYOR.MENOR.PARCHE`) solo con la biblioteca estándar:

- leer una versión y rechazar lo que no lo es;
- ordenarlas como números, no como texto;
- subir la versión según el tipo de cambio;
- decidir qué número sube por cada cambio de una CLI;
- entender qué promete un rango como `>=1.2.0,<2.0.0`.

Es un ejercicio **guiado**: descomentas cada paso de `main.py`, lo ejecutas y comparas la salida con la de este README. No se entrega.

## Antes de empezar

```bash
cd bootcamp/week-42-capstone_contrato_comprobar_y_version_1_0_0/2-practicas/ejercicio-01-versiones-semanticas/starter
uv run python main.py
```

```
Ejercicio 01 · Versiones semánticas
9 etiquetas: 1.0.0, 0.41.0, 1.10.0, 1.9.2, v1.2.0, 1.2, 01.4.0, 1.0.0-rc1, 2.0.0
```

`TAGS` son nueve etiquetas como las que verías en las *releases* de un repositorio. No todas son versiones semánticas.

## Pasos

### 1. Leer una versión

Descomenta el **PASO 1** y ejecuta:

```
--- PASO 1 ---
     1.0.0 -> (1, 0, 0)
    0.41.0 -> (0, 41, 0)
    1.10.0 -> (1, 10, 0)
     1.9.2 -> (1, 9, 2)
    v1.2.0 -> no es MAYOR.MENOR.PARCHE
       1.2 -> no es MAYOR.MENOR.PARCHE
    01.4.0 -> no es MAYOR.MENOR.PARCHE
 1.0.0-rc1 -> no es MAYOR.MENOR.PARCHE
     2.0.0 -> (2, 0, 0)
```

- `PATTERN` pide tres números separados por puntos. `(0|[1-9]\d*)` es «un cero solo, o un número que no empieza por cero»: `01.4.0` no vale, porque SemVer prohíbe los ceros a la izquierda.
- `fullmatch` exige que **todo** el texto encaje. Con `match`, `1.0.0-rc1` pasaría como `1.0.0`, porque `match` solo mira el principio.
- `v1.2.0` se rechaza: la `v` es una costumbre de las etiquetas de Git, no parte de la versión. En tu Observatorio, la etiqueta es `v1.0.0` y la versión, `1.0.0`.
- `1.0.0-rc1` es una versión **previa** válida en SemVer, pero tu Observatorio no las usa: aquí no cuenta.

### 2. Ordenar como números, no como texto

Descomenta el **PASO 2** y ejecuta:

```
--- PASO 2 ---
como texto:   0.41.0, 1.0.0, 1.10.0, 1.9.2, 2.0.0
como números: 0.41.0, 1.0.0, 1.9.2, 1.10.0, 2.0.0
la última 1.x como texto: 1.9.2
la última 1.x como números: 1.10.0
```

Como texto, `"1.10.0" < "1.9.2"`, porque compara carácter a carácter y `"1" < "9"`. Como tuplas de enteros, `(1, 10, 0) > (1, 9, 2)`. Si un script busca «la última versión» con `max` sobre textos, se queda con la 1.9.2 aunque exista la 1.10.0.

Por eso `release.Version` de tu Observatorio guarda tres enteros en una `dataclass` con `order=True`: se compara campo a campo, como una tupla, sin escribir ningún `__lt__`.

### 3. Subir la versión

Descomenta el **PASO 3** y ejecuta:

```
--- PASO 3 ---
1.9.2 + patch -> 1.9.3
1.9.2 + minor -> 1.10.0
1.9.2 + major -> 2.0.0
```

Al subir un número, los de su derecha vuelven a cero: después de la 1.9.2, una versión menor es la 1.10.0, no la 1.10.2. Es lo mismo que hace `uv version --bump minor`.

### 4. Qué subir por cada cambio

Descomenta el **PASO 4** y ejecuta:

```
--- PASO 4 ---
patch · arreglas que `resumir` contaba mal las medidas vacías
minor · añades la opción --desde a `resumir`
minor · añades el comando `comprobar`
major · renombras --salida a --destino en `exportar`
major · `equidad` pasa a pedir la etiqueta como argumento obligatorio
patch · cambias el formato del registro DEBUG
la versión siguiente a 1.9.2 con todo junto: 2.0.0
```

La regla, con los ojos de quien usa tu CLI en sus scripts:

- **patch**: arreglas algo sin cambiar cómo se usa. El formato del registro DEBUG no es parte del contrato.
- **minor**: añades algo; lo que funcionaba sigue funcionando.
- **major**: un script que funcionaba deja de funcionar. Renombrar una opción y volver obligatorio un argumento rompen.

Si una versión junta varios cambios, manda el más fuerte: `max` con `key=ORDER.index` lo elige.

### 5. Lo que promete un rango

Descomenta el **PASO 5** y ejecuta:

```
--- PASO 5 ---
observatorio>=1.2.0,<2.0.0 admite:
   0.41.0 no
    1.0.0 no
    1.9.2 sí
   1.10.0 sí
    2.0.0 no
```

Quien usa tu Observatorio como dependencia escribe `observatorio>=1.2.0,<2.0.0`: «cualquier versión con lo que necesito, mientras no rompa». Es la promesa de SemVer: dentro de la misma versión mayor, subir es seguro.

La 0.41.0 queda fuera aunque sea «vieja»: antes de la 1.0.0 no había promesa, y cualquier versión menor podía romper. Por eso la 1.0.0 importa.

Para terminar, añade `"1.10.1"` y `"10.0.0"` a `TAGS`. ¿Dónde aparecen en el paso 2, ordenados como texto y como números? ¿Las admite el rango del paso 5?

## 🧯 Si algo sale mal

| Síntoma | Qué hacer |
|---|---|
| `NameError: name 'VERSIONS' is not defined` en el paso 2 | Descomenta los pasos en orden: el 2 usa lo del 1 |
| `1.0.0-rc1` sale como `(1, 0, 0)` | Has cambiado `fullmatch` por `match` o por `search`: solo `fullmatch` exige que encaje todo |
| `01.4.0` sale como `(1, 4, 0)` | Has simplificado el patrón a `\d+`: SemVer no admite ceros a la izquierda |
| La última 1.x sale 1.9.2 «como números» | Estás comparando los textos de `text(version)` en lugar de las tuplas |
| `1.9.2 + minor` da `1.10.2` | `bump` no pone el parche a cero al subir la versión menor |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
|---|---|---|
| [05 · Tu Observatorio, de principio a fin](../../1-teoria/05-tu-observatorio-de-principio-a-fin.md) | **Ejercicio 01 · Versiones semánticas** | [Ejercicio 02 · El contrato de una CLI](../ejercicio-02-contrato-de-una-cli/README.md) |
