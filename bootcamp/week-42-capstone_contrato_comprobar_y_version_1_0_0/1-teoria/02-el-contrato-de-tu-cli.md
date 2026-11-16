# 02 · El contrato de tu CLI

⏱️ 50 min

## 🎯 Objetivos

- Describir la superficie de una CLI: comandos, opciones, argumentos y cuáles son obligatorios.
- Distinguir los cambios que rompen de los que no.
- Usar `contrato` para saber qué versión pide un cambio y guardarlo.
- Deprecar una opción en vez de quitarla de golpe.
- Conocer lo que el contrato no ve.

## 1. La superficie de una CLI

La **superficie** de tu CLI es lo que alguien puede escribir en una terminal o en un script: cada comando, cada opción en todas sus formas (`--salida` y `-o` son dos) y cada argumento, sabiendo si es obligatorio. Typer ya la tiene: es lo que usa para escribir `--help`. Tu Observatorio la saca con `typer.main.get_group(app)` y la guarda en `contrato.json`:

```json
{
  "comandos": {
    "equidad": {
      "--brecha": false,
      "--huella": false,
      "--pliegues": false,
      "INSTANTANEA": true
    },
    "revisar": {
      "--salida": false,
      "-o": false,
      "NOTAS": true
    }
  },
  "version": "1.0.0"
}
```

`true` quiere decir obligatorio. Las opciones generales del programa (`--version`, `-V`, `--verbose`, `-v`) van con la clave `observatorio`, como si fueran un comando más.

El archivo se escribe con las claves ordenadas y siempre igual: si la superficie no cambia, `contrato --guardar` escribe los mismos bytes. Así, en un *pull request*, el diff de `contrato.json` **es** la lista de lo que cambia para quien usa tu CLI:

```diff
+    "comprobar": {},
     "equidad": {
+      "--brecha": false,
       "--huella": false,
       "--pliegues": false,
-      "--umbral": false,
       "INSTANTANEA": true
```

## 2. Qué rompe y qué no

Un cambio **rompe** si un script que funcionaba deja de funcionar. Con esa regla:

| Cambio | ¿Rompe? | Por qué |
|---|---|---|
| Quitar un comando | Sí | `observatorio equidad ...` da «No such command» |
| Quitar una opción, aunque quede otra forma (`-o` sin `--salida`) | Sí | El script usaba la que quitaste |
| Renombrar una opción | Sí | Es quitar una y añadir otra |
| Añadir un argumento obligatorio a un comando que ya existía | Sí | Los scripts no lo pasan |
| Volver obligatoria una opción | Sí | Lo mismo |
| Añadir un comando | No | Nadie lo usaba |
| Añadir una opción con valor por defecto | No | Sin ella, todo sigue igual |
| Volver opcional algo obligatorio | No | Los scripts siguen pasándolo |

`release.compare` aplica la tabla y `release.kind` decide: **major** si algún cambio rompe, **minor** si solo los hay que no, `None` si no hay ninguno. `release.needed` sube la versión del contrato guardado según eso. El diagrama lo resume:

![Qué versión pide un cambio](../0-assets/01-que-version-pide-un-cambio.svg)

## 3. `contrato`, paso a paso

Imagina que en tu 1.0.0 la opción de `equidad` se llamaba `--umbral`, la renombras a `--brecha` y, de paso, añades `comprobar`. Los tests pasan, pero el de `test_release.py` que compara el contrato del repositorio falla. `contrato` te dice por qué:

```
$ uv run observatorio contrato
Cambios
┏━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━┓
┃ Comando o parámetro ┃ Cambio  ┃ ¿Rompe? ┃
┡━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━┩
│ comprobar           │ nuevo   │ no      │
│ equidad --brecha    │ nuevo   │ no      │
│ equidad --umbral    │ quitado │ sí      │
└─────────────────────┴─────────┴─────────┘
error: la versión debe ser al menos 2.0.0, y es 1.0.0: súbela
```

Tienes dos caminos:

1. **Aceptar la ruptura**: subes a `2.0.0` en `pyproject.toml`, ejecutas `uv run observatorio contrato --guardar` y lo cuentas en el `CHANGELOG.md`, en la sección `Removed`.
2. **No romper**: dejas `--umbral` como forma antigua (sección 4), y entonces solo has añadido cosas. Con `comprobar` sola, la salida sería:

```
$ uv run observatorio contrato
Cambios
┏━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━┓
┃ Comando o parámetro ┃ Cambio ┃ ¿Rompe? ┃
┡━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━┩
│ comprobar           │ nuevo  │ no      │
└─────────────────────┴────────┴─────────┘
error: la versión debe ser al menos 1.1.0, y es 1.0.0: súbela
```

Subes a `1.1.0`, y `contrato` ya no se queja de la versión, pero sigue saliendo con código 1:

```
error: cambios sin guardar (1): guárdalos con `contrato --guardar`
```

Los cambios no se aceptan solos: alguien tiene que guardarlos, y ese alguien eres tú, en un commit que se revisa.

Cuando todo cuadra:

```
$ uv run observatorio contrato
contrato.json: al día, 39 comandos, versión 1.0.0
```

El orden habitual al cambiar la CLI es: cambias el código → `contrato` te dice la versión → la subes en `pyproject.toml` → `contrato --guardar` → escribes el `CHANGELOG.md` → un solo commit con todo.

## 4. Deprecar en vez de romper

**Deprecar** es avisar de que algo se va a quitar, sin quitarlo todavía. Para una opción renombrada:

```python
destino: Annotated[str, typer.Option("--destino", "-o")] = "salida.csv",
salida: Annotated[str | None, typer.Option("--salida", hidden=True)] = None,
...
if salida is not None:
    err.print("aviso: --salida se quitará en la 2.0.0; usa --destino")
    destino = salida
```

`hidden=True` la saca de `--help`, pero sigue en la superficie: los scripts viejos funcionan y avisan. En el `CHANGELOG.md` va en la sección `Deprecated`. En la siguiente versión mayor la quitas, y entonces sí va en `Removed`. Lo practicarás en el ejercicio 02.

¿Cuánto tiempo mantener lo deprecado? Depende de quién use tu CLI. Para tu Observatorio basta con una regla simple: lo deprecado en una 1.x se quita, como pronto, en la 2.0.0.

## 5. Lo que el contrato no ve

La superficie es solo una parte de la promesa. `contrato` **no** detecta:

| Cambio | Qué lo vigila |
|---|---|
| El valor por defecto de una opción (`--brecha` de 0.1 a 0.05) | Los tests de cada comando |
| El tipo de una opción (`--pliegues` de entero a texto) | Los tests de cada comando |
| Un código de salida (1 en vez de 2) | `test_cli.py` y los tests de cada comando |
| El formato de lo que escribe un comando | Los tests que comparan la salida |
| Las rutas y los esquemas de la API HTTP | `test_api.py` |

Podrías guardar más cosas en el contrato (los valores por defecto, por ejemplo), pero cada cosa más es un falso aviso cuando la cambias a propósito. El contrato vigila lo que más se rompe sin querer; los tests vigilan el resto.

> 💡 La misma idea sirve para la API HTTP: `app.openapi()` devuelve su esquema OpenAPI, y herramientas como `oasdiff` comparan dos esquemas y dicen qué cambios rompen. Tu Observatorio no lo necesita esta semana, pero es el siguiente paso natural.

## ✅ Resumen

- La superficie de una CLI son sus comandos, opciones en todas sus formas y argumentos, con cuáles son obligatorios.
- Rompe lo que hace fallar un script que funcionaba: quitar, renombrar, volver obligatorio. Añadir no rompe.
- `contrato` compara la superficie con `contrato.json`, dice qué versión piden los cambios y sale con código 1 hasta que la subes y los guardas.
- Deprecar mantiene lo viejo oculto y con aviso hasta la siguiente versión mayor.
- El contrato no ve valores por defecto, tipos, códigos de salida ni formatos: eso lo vigilan los tests.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
|---|---|---|
| [01 · Del proyecto al producto](01-del-proyecto-al-producto.md) | **02 · El contrato de tu CLI** | [03 · Comprobar el entorno](03-comprobar-el-entorno.md) |
