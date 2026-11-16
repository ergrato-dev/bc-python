# Ejercicio 04 — Notas de versión

⏱️ 1 h 30 min · Teoría previa: [04](../../1-teoria/04-publicar-una-version.md)

## Objetivo

Pasar de una lista de commits a una entrada de `CHANGELOG.md`, solo con la biblioteca estándar:

- leer los commits convencionales (*Conventional Commits*) y detectar los que rompen;
- calcular la versión que piden;
- repartirlos en las secciones de *Keep a Changelog*;
- escribir la entrada;
- ponerla en su sitio, la más nueva arriba.

Es un ejercicio **guiado**: descomentas cada paso de `main.py`, lo ejecutas y comparas la salida con la de este README. No se entrega.

## Antes de empezar

```bash
cd bootcamp/week-42-capstone_contrato_comprobar_y_version_1_0_0/2-practicas/ejercicio-04-notas-de-version/starter
uv run python main.py
```

```
Ejercicio 04 · Notas de versión
8 commits desde v1.0.0
```

`COMMITS` son los mensajes desde la etiqueta `v1.0.0`, como los daría `git log v1.0.0..HEAD --format=%B%x00` (el `%x00` separa un mensaje de otro, porque un mensaje puede tener varias líneas). `CHANGELOG` es el registro de cambios actual.

## Pasos

### 1. Leer un commit convencional

Descomenta el **PASO 1** y ejecuta:

```
--- PASO 1 ---
feat     add --desde to resumir
fix      count empty readings in resumir
docs     explain contrato in the README
feat     rename --salida to --destino in exportar (rompe)
fix      redact phone numbers with dots
refactor split cli.py into commands
no convencional: added some stuff
feat     add comprobar (rompe)
```

- La cabecera es `tipo(ámbito)!: asunto`. El ámbito y el `!` son opcionales; los grupos con nombre (`?P<type>`) dejan leerlos como `found["type"]`.
- Un cambio **rompe** si lleva `!` tras el tipo **o** `BREAKING CHANGE:` en el cuerpo. El último commit no lleva `!` y rompe igual: hay que leer el cuerpo.
- `added some stuff` no es convencional. Un generador de notas no puede clasificarlo: por eso los commits de este bootcamp siguen la convención desde la semana 1.

### 2. La versión que piden

Descomenta el **PASO 2** y ejecuta:

```
--- PASO 2 ---
el mayor cambio: major
la versión siguiente a 1.0.0: 2.0.0
```

`feat` pide una versión menor, `fix` un parche, y cualquier cambio que rompa, una mayor. `docs` y `refactor` no piden nada (`None`): no cambian lo que ve quien usa la CLI. Manda el mayor, como en el ejercicio 01.

Herramientas como `python-semantic-release` o `release-please` hacen esto mismo en la CI. En tu Observatorio lo decide `contrato`, que mira la CLI y no los mensajes: un mensaje puede mentir, la superficie no.

### 3. Las secciones de Keep a Changelog

Descomenta el **PASO 3** y ejecuta:

```
--- PASO 3 ---
fuera: docs: explain contrato in the README
fuera: refactor: split cli.py into commands
Added: 1
Fixed: 1
Changed: 2
Security: 1
```

El `CHANGELOG.md` no es el `git log`: es para **quien usa** tu proyecto, no para quien lo programa. Por eso `docs` y `refactor` se quedan fuera.

Las secciones son las de *Keep a Changelog*: `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed` y `Security`. Lo que rompe va en `Changed`, marcado, para que se vea al primer vistazo. El arreglo de los teléfonos con puntos va en `Security` aunque sea un `fix`: es la sección que mira quien tiene que decidir si actualiza ya.

### 4. La entrada del CHANGELOG

Descomenta el **PASO 4** y ejecuta:

```
--- PASO 4 ---
## [2.0.0] - 2026-11-16

### Changed

- **Rompe:** rename --salida to --destino in exportar
- **Rompe:** add comprobar

### Added

- add --desde to resumir

### Fixed

- count empty readings in resumir

### Security

- redact phone numbers with dots
```

`ORDER_OF_SECTIONS` pone primero lo que rompe: es lo que quien actualiza necesita leer antes que nada. Los asuntos salen en inglés, como los commits; al escribir tu `CHANGELOG.md` de verdad, los reescribes en el idioma de quien lo lee, como en el de tu Observatorio. El generador te da el borrador; las notas las escribes tú.

### 5. Ponerla en su sitio

Descomenta el **PASO 5** y ejecuta:

```
--- PASO 5 ---
versiones: 2.0.0, 1.0.0
de la más nueva a la más vieja: True
# Registro de cambios

Los cambios de cada versión que importan a quien usa el Observatorio.

## [2.0.0] - 2026-11-16
```

La entrada nueva va **antes** de la primera versión (`\n## [`), y no al final: quien abre el archivo ve lo último primero. El paso lo comprueba leyendo las versiones y ordenándolas como tuplas, no como texto: la lección del ejercicio 01.

Para terminar, cambia el último commit para que no rompa (quita la línea `BREAKING CHANGE:`). ¿Qué versión sale ahora? Y si además quitas el `!` del cuarto, ¿cuál?

## 🧯 Si algo sale mal

| Síntoma | Qué hacer |
|---|---|
| `NameError: name 'PARSED' is not defined` | Descomenta los pasos en orden: el 2 usa lo del 1 |
| `add comprobar` no sale como `(rompe)` | Estás buscando `BREAKING CHANGE:` en la cabecera: está en el cuerpo, después de `partition("\n")` |
| `fix(safety)` sale como no convencional | Al patrón le falta el ámbito opcional `(?:\((?P<scope>[^)]+)\))?` |
| `ValueError: None is not in list` | Falta `None` al principio de `ORDER`: los commits de `docs` no piden versión |
| La entrada nueva sale al final del archivo | Estás sumando `ENTRY` después de `CHANGELOG` en lugar de partirlo por la primera versión |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
|---|---|---|
| [Ejercicio 03 · Comprobar el entorno](../ejercicio-03-comprobar-el-entorno/README.md) | **Ejercicio 04 · Notas de versión** | [Proyecto](../../3-proyecto/README.md) |
