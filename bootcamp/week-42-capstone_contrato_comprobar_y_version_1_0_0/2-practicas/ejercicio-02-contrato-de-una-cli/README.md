# Ejercicio 02 — El contrato de una CLI

⏱️ 1 h 30 min · Teoría previa: [02](../../1-teoria/02-el-contrato-de-tu-cli.md)

## Objetivo

Hacer a mano, con una CLI de Typer de dos comandos, lo que `observatorio contrato` hace con la tuya:

- sacar la superficie de la CLI: comandos, opciones en todas sus formas y argumentos;
- comparar dos superficies y decir qué rompe;
- ver un script romperse de verdad;
- calcular qué versión pide un cambio;
- deprecar una opción para no romper.

Es un ejercicio **guiado**: descomentas cada paso de `main.py`, lo ejecutas y comparas la salida con la de este README. No se entrega.

## Antes de empezar

```bash
cd bootcamp/week-42-capstone_contrato_comprobar_y_version_1_0_0/2-practicas/ejercicio-02-contrato-de-una-cli/starter
uv run python main.py
```

```
Ejercicio 02 · El contrato de una CLI
datos.csv exportado a x.csv
```

`make_v1()` construye la versión 1.4.0 de una CLI con dos comandos, `resumir` y `exportar`. `CliRunner` (el de tus tests desde la semana 15) la ejecuta sin abrir otro proceso: la segunda línea es un script que exporta con `--salida`.

## Pasos

### 1. La superficie de una CLI

Descomenta el **PASO 1** y ejecuta:

```
--- PASO 1 ---
exportar: {'ARCHIVO': True, '--salida': False, '-o': False}
resumir: {'ARCHIVO': True, '--desde': False}
```

- `typer.main.get_group(app)` convierte la app de Typer en el grupo de Click que hay debajo: el mismo objeto con el que Typer escribe `--help`.
- Cada opción cuenta **en todas sus formas**: `--salida` y `-o` son dos entradas. Un script puede usar cualquiera de las dos.
- Los argumentos van por su nombre visible (`ARCHIVO`, el `metavar`), y el booleano dice si son obligatorios.

### 2. Comparar dos superficies

Descomenta el **PASO 2** y ejecuta:

```
--- PASO 2 ---
comprobar          nuevo    no rompe
exportar --destino nuevo    no rompe
exportar --salida  quitado  rompe
resumir --hasta    nuevo    no rompe
```

La v2 renombra `--salida` a `--destino`, añade `--hasta` a `resumir` y añade el comando `comprobar`. `compare` trabaja con **conjuntos** de claves:

- `old.keys() - new.keys()`: lo que estaba y ya no; **siempre rompe**.
- `new.keys() - old.keys()`: lo nuevo; rompe solo si es obligatorio (un script viejo no lo pasa).

Mira lo que **no** sale: `-o`. La v2 lo mantiene como forma corta de `--destino`, así que un script que usaba `-o x.csv` sigue funcionando. Renombrar es quitar una forma y añadir otra; solo rompe la que quitas.

### 3. El script que se rompe

Descomenta el **PASO 3** y ejecuta:

```
--- PASO 3 ---
1.4.0: código 0 · datos.csv exportado a x.csv
v2: código 2 · No such option: --salida
```

El mismo script, contra las dos versiones. Con la v2, Click no encuentra la opción y sale con código 2. Quien tenía ese script en una tarea programada se entera cuando falla. Los tests de la v2 pasan todos, porque se escribieron para la v2: solo la comparación con la superficie vieja lo detecta.

### 4. Qué versión pide

Descomenta el **PASO 4** y ejecuta:

```
--- PASO 4 ---
de 1.4.0 con la v2: 2.0.0
```

Basta un cambio que rompa para pedir una versión mayor, y entonces la menor y el parche vuelven a cero. Es `release.needed` de tu Observatorio, en cinco líneas.

### 5. Deprecar en vez de romper

Descomenta el **PASO 5** y ejecuta:

```
--- PASO 5 ---
comprobar          nuevo    no rompe
exportar --destino nuevo    no rompe
resumir --hasta    nuevo    no rompe
de 1.4.0 con la v3: 1.5.0
aviso: --salida se quitará en la 2.0.0; usa --destino
datos.csv exportado a x.csv
```

La v3 es la v2 con `--salida` de vuelta, pero con `hidden=True`: ya no sale en `--help` y avisa al usarla. Para la superficie sigue existiendo, así que la comparación ya no ve nada que rompa y basta la 1.5.0. El script de siempre funciona, y su autor ve el aviso con tiempo.

`registered_commands` es la lista de comandos que guarda Typer: la v3 reutiliza los de la v2 y cambia solo `exportar`.

Para terminar, haz en `make_v2()` que `ARCHIVO` de `resumir` sea opcional (`str | None = None`) y vuelve a ejecutar. ¿Aparece en el paso 2? ¿Por qué tu `compare` no lo ve, y por qué `release.compare` de tu Observatorio sí?

## 🧯 Si algo sale mal

| Síntoma | Qué hacer |
|---|---|
| `ModuleNotFoundError: No module named 'typer'` | Ejecuta con `uv run` desde `starter/`: el `pyproject.toml` declara `typer==0.27.3` |
| `NameError: name 'V1' is not defined` | Descomenta los pasos en orden: el 2 usa lo del 1 |
| `-o` sale como `quitado` en el paso 2 | Has quitado `"-o"` de `typer.Option("--destino", "-o")` en la v2 |
| El paso 3 da `StopIteration` | El mensaje de Click ha cambiado de texto: imprime `result.stderr` para ver qué dice |
| La v3 pide 2.0.0 | Falta `--salida` en `exportar` de la v3, o lo has escrito con otro nombre |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
|---|---|---|
| [Ejercicio 01 · Versiones semánticas](../ejercicio-01-versiones-semanticas/README.md) | **Ejercicio 02 · El contrato de una CLI** | [Ejercicio 03 · Comprobar el entorno](../ejercicio-03-comprobar-el-entorno/README.md) |
