# 04 · Publicar una versión

⏱️ 50 min

## 🎯 Objetivos

- Escribir un `CHANGELOG.md` para quien usa tu proyecto, con el formato de Keep a Changelog.
- Relacionar los Conventional Commits con la versión y con las notas.
- Publicar una versión: etiqueta anotada, *release* de GitHub y artefactos.
- Saber qué no hacer con una versión publicada.

## 1. El registro de cambios

Tu historial de Git cuenta **cómo** cambió el código, commit a commit, para quien lo desarrolla. Un **registro de cambios** (`CHANGELOG.md`) cuenta **qué** cambió para quien lo usa, versión a versión. Son públicos distintos: «refactor: split cli.py into commands» no le importa a nadie que use tu CLI, y «`equidad` ya no admite `--umbral`» le importa muchísimo.

El formato más extendido es [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/):

```markdown
# Registro de cambios

## [Unreleased]

## [1.0.0] - 2026-11-16

### Added

- `contrato`: compara la superficie de la CLI con `contrato.json`.
- `comprobar`: dice si la configuración, PostgreSQL, MLflow, Claude y el contrato están listos.

### Changed

- La CLI es pública: sus 39 comandos son el contrato de la versión 1.

## [0.41.0] - 2026-11-09
...
```

Las reglas:

- **La versión más nueva arriba**, cada una con su fecha en formato ISO (`AAAA-MM-DD`).
- **Seis secciones**, siempre con estos nombres: `Added` (lo nuevo), `Changed` (lo que cambia), `Deprecated` (lo que se irá), `Removed` (lo que se ha ido), `Fixed` (fallos arreglados) y `Security` (vulnerabilidades). La traducción al español de Keep a Changelog también los deja en inglés: así los reconocen las herramientas. Lo que escribes debajo va en tu idioma.
- **`[Unreleased]`** arriba del todo, para ir apuntando lo que entra antes de publicar. Al publicar, sus líneas pasan a la versión nueva.
- **Para personas**: cada línea dice qué notará quien lo usa, no qué archivo tocaste.

Tres tests de `test_release.py` vigilan el formato: la primera versión del archivo es la de `pyproject.toml`, las versiones van de la más nueva a la más vieja y solo hay secciones de esas seis.

## 2. Los commits, la versión y las notas

Desde las primeras semanas, tus commits siguen **Conventional Commits**: `feat:`, `fix:`, `docs:`… Ese formato no es solo estética: dice qué versión piden.

| Commit | Versión |
|---|---|
| `fix: ...` | PARCHE |
| `feat: ...` | MENOR |
| `feat!: ...`, o `BREAKING CHANGE:` en el cuerpo | MAYOR |
| `docs:`, `refactor:`, `test:`, `ci:`... | Ninguna por sí solos |

Herramientas como *release-please*, *python-semantic-release* o *commitizen* leen los commits desde la última etiqueta, deciden la versión y escriben el `CHANGELOG.md`. En el ejercicio 04 haces lo mismo con cuarenta líneas de Python, y verás su límite: el registro sale con el texto de los commits, en inglés y pensado para quien desarrolla. Un buen punto de partida, pero lo revisa una persona antes de publicarlo.

En tu Observatorio, la fuente de verdad sobre la versión no son los commits sino **el contrato**: `contrato` mira la superficie real, no lo que dijiste en un mensaje.

## 3. Publicar, paso a paso

Con el *pull request* `week-42` fusionado en `main` y la CI en verde:

```bash
git switch main && git pull
uv run observatorio contrato          # al día
uv run observatorio --version        # observatorio 1.0.0
git tag -a v1.0.0 -m "Observatorio 1.0.0"
git push origin v1.0.0
```

Una **etiqueta anotada** (`-a`) guarda quién la creó, cuándo y un mensaje; una ligera es solo un nombre para un commit. Para versiones, siempre anotadas. La `v` delante es la convención de casi todos los proyectos: la etiqueta es `v1.0.0`; la versión, `1.0.0`.

Luego, los **artefactos**: lo que alguien puede descargar. `uv build` crea los dos que entiende cualquier herramienta de Python:

```
$ uv build
Building source distribution...
Building wheel from source distribution...
Successfully built dist/observatorio-1.0.0.tar.gz
Successfully built dist/observatorio-1.0.0-py3-none-any.whl
```

El `.tar.gz` es la distribución de código fuente (*sdist*) y el `.whl`, la rueda (*wheel*), lista para instalar. `py3-none-any` quiere decir que vale para cualquier Python 3, sin código compilado y en cualquier sistema.

Por último, la ***release*** de GitHub: la etiqueta, unas notas y los artefactos, en una página. Las notas son la sección de la versión en tu `CHANGELOG.md`:

```bash
awk '/^## \[/{n++} n==2' CHANGELOG.md | tail -n +2 > notas.md
gh release create v1.0.0 dist/* --title "Observatorio 1.0.0" --notes-file notas.md
```

El `awk` cuenta los encabezados `## [`: con `[Unreleased]` arriba, la versión que publicas es el segundo (`n==2`); sin él, el primero (`n==1`). `tail -n +2` quita la línea del encabezado, que ya va en el título.

> 💡 ¿Y PyPI? `uv publish` sube los artefactos al índice de paquetes de Python, y `uv tool install observatorio` lo instalaría en cualquier máquina. Tu Observatorio es un proyecto, no una biblioteca, y su nombre ya existe en PyPI: no lo publiques. Si algún día publicas una biblioteca, prueba antes en TestPyPI.

## 4. La imagen Docker

Tu CI ya construye y escanea la imagen. Para la versión, etiquétala también con su número:

```bash
docker compose build api
docker tag local/observatorio:week-42 observatorio:1.0.0
docker run --rm observatorio:1.0.0 observatorio --version
```

Si quisieras publicarla, iría a un registro como GitHub Container Registry (`ghcr.io/<tu-usuario>/observatorio:1.0.0`). No hace falta para la entrega: la imagen se reconstruye igual desde la etiqueta `v1.0.0`, porque `uv.lock` y la imagen base están pinados.

## 5. Lo que no se hace

- **No mover una etiqueta.** `git tag -f v1.0.0` y `git push --force` cambian lo que otra persona ya descargó. Si hay un fallo, publica la `v1.0.1`.
- **No publicar desde una rama.** La versión sale de `main`, con la CI en verde, para que lo publicado sea lo revisado.
- **No olvidar el contrato.** Si `contrato` no está al día, la versión que publicas promete una superficie que no es la real.
- **No meter secretos en los artefactos.** Antes de `gh release create`, mira qué hay en `dist/`: `tar tzf dist/*.tar.gz` lista el contenido del *sdist*. El `.env` no debe aparecer.

## ✅ Resumen

- El `CHANGELOG.md` cuenta qué cambia para quien usa tu proyecto, con las seis secciones de Keep a Changelog y la versión más nueva arriba.
- Los Conventional Commits dicen qué versión piden, pero el contrato es quien manda en tu Observatorio.
- Publicar es: `main` en verde, etiqueta anotada `v1.0.0`, `uv build` y `gh release create` con las notas del registro.
- Una versión publicada no se cambia: los fallos se arreglan en la siguiente.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
|---|---|---|
| [03 · Comprobar el entorno](03-comprobar-el-entorno.md) | **04 · Publicar una versión** | [05 · Tu Observatorio, de principio a fin](05-tu-observatorio-de-principio-a-fin.md) |
