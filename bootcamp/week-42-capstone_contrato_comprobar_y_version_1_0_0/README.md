# Semana 42 — Capstone: contrato, comprobar y versión 1.0.0

> Tu Observatorio lee, analiza, entrena, responde preguntas y se protege. Le falta lo que separa un proyecto de un producto: que otras personas puedan instalarlo, usarlo en sus scripts y saber qué cambia de una versión a otra. Esta semana no aprendes una tecnología nueva: cierras. Guardas la superficie pública de la CLI en un contrato que la CI vigila, escribes un comando que dice si una máquina está lista, cuentas los cambios en un `CHANGELOG.md`, conviertes el `README.md` en una portada y publicas la versión 1.0.0 en GitHub. Sin dependencias nuevas.

---

## 🎯 Objetivos de la Semana

Al finalizar esta semana serás capaz de:

- **Explicar** el versionado semántico y qué promete una 1.0.0, y qué no
- **Definir** la superficie pública de una CLI y **decidir** qué versión pide cada cambio
- **Deprecar** una opción en vez de romperla
- **Escribir** comprobaciones del entorno que dicen dónde buscaron y qué hacer, sin enseñar secretos
- **Publicar** una versión: registro de cambios, etiqueta anotada, artefactos y *release* de GitHub
- **Presentar** tu Observatorio en cinco minutos, con su portada y lo que no hace

---

## 📋 Prerrequisitos

- [Semana 8](../week-08-proyectos_con_uv_modulos_paquetes_pyproject_ruff_y_lock/README.md): `pyproject.toml`, la versión del paquete y `uv build`.
- [Semana 15](../week-15-cli_con_typer_y_rich/README.md): la CLI con Typer, los códigos de salida y Rich.
- [Semana 18](../week-18-http_con_httpx_reintentos_secretos_y_env/README.md): `Settings`, el `.env` y los secretos.
- [Semana 40](../week-40-mlops_mlflow_servir_el_modelo_con_fastapi_y_drift/README.md): MLflow y el modelo en producción.
- El *pull request* `week-41` de tu proyecto fusionado en `main`, con la CI en verde.

---

## 🗂️ Estructura de la Semana

```
week-42-capstone_contrato_comprobar_y_version_1_0_0/
├── README.md                    # este archivo
├── rubrica-evaluacion.md        # cómo se evalúa la semana
├── 0-assets/                    # 3 diagramas SVG
├── 1-teoria/                    # 5 archivos, un concepto cada uno
├── 2-practicas/                 # 4 ejercicios guiados (descomentar y ejecutar)
├── 3-proyecto/                  # la capa 41 de tu Observatorio: el entregable
├── 4-recursos/                  # webgrafía, ebooks, vídeos
└── 5-glosario/                  # los términos de la semana, A-Z
```

---

## 📝 Contenidos

### Teoría

| Archivo | Tema | Duración |
|---|---|---|
| [01 · Del proyecto al producto](1-teoria/01-del-proyecto-al-producto.md) | Una semana sin tema nuevo, las versiones semánticas, qué es público en tu Observatorio y lo que la 1.0.0 no promete | 45 min |
| [02 · El contrato de tu CLI](1-teoria/02-el-contrato-de-tu-cli.md) | La superficie de una CLI, qué rompe y qué no, `contrato` paso a paso, deprecar en vez de romper y lo que el contrato no ve | 50 min |
| [03 · Comprobar el entorno](1-teoria/03-comprobar-el-entorno.md) | «En mi máquina funciona», del clon al listo, leer `comprobar`, lo que falta y lo que está roto, y escribir una comprobación | 50 min |
| [04 · Publicar una versión](1-teoria/04-publicar-una-version.md) | El registro de cambios, de los commits a la versión, la etiqueta, los artefactos, la *release* y la imagen Docker | 50 min |
| [05 · Tu Observatorio, de principio a fin](1-teoria/05-tu-observatorio-de-principio-a-fin.md) | Las 42 semanas, la demostración de cinco minutos, el README como portada, lo que no cubre el bootcamp y cómo mantenerlo | 45 min |

### Prácticas

| Ejercicio | Qué haces | Duración |
|---|---|---|
| [01 · Versiones semánticas](2-practicas/ejercicio-01-versiones-semanticas/README.md) | Leer una versión, ordenar como números y no como texto, subirla, qué parte sube cada cambio y lo que promete un rango | 1 h 30 min |
| [02 · El contrato de una CLI](2-practicas/ejercicio-02-contrato-de-una-cli/README.md) | Sacar la superficie de una CLI de Typer, comparar dos, el script que se rompe, qué versión pide y deprecar en vez de romper | 1 h 30 min |
| [03 · Comprobar el entorno](2-practicas/ejercicio-03-comprobar-el-entorno/README.md) | Un `comprobar` con la biblioteca estándar: Python y sus módulos, los programas, los secretos sin enseñarlos, si responde un servicio y el código de salida | 1 h 30 min |
| [04 · Notas de versión](2-practicas/ejercicio-04-notas-de-version/README.md) | Leer un commit convencional, la versión que piden, las secciones de Keep a Changelog y la entrada del `CHANGELOG.md` | 1 h 30 min |

### Proyecto

Añades a tu Observatorio:

- `core/release.py`: leer, ordenar y subir versiones, y qué cambios de la superficie rompen;
- `core/health.py`: el resultado de una comprobación y el resumen;
- los comandos `contrato` y `comprobar`;
- `contrato.json`, la superficie de la versión 1, y `CHANGELOG.md`;
- el `README.md` como portada, `demo.sh` y la *release* `v1.0.0` en GitHub.

78 tests nuevos: 77 de las versiones, el contrato, el registro de cambios y las comprobaciones, y un ejemplo tuyo. La versión sube a `1.0.0`. **Es el único entregable de la semana.**
→ [3-proyecto/README.md](3-proyecto/README.md)

---

## ⏱️ Distribución del Tiempo (18 horas)

| Actividad | Tiempo |
|---|---|
| Teoría (5 archivos) | 4 h |
| Ejercicio 01 | 1 h 30 min |
| Ejercicio 02 | 1 h 30 min |
| Ejercicio 03 | 1 h 30 min |
| Ejercicio 04 | 1 h 30 min |
| Proyecto | 6 h 30 min |
| Recursos y glosario | 30 min |
| Autoevaluación (cuestionario de la rúbrica) | 1 h |
| **Total** | **18 h** |

---

## 🎩 Trucos y atajos

| Truco | Cómo |
|---|---|
| ¿Qué versión pide lo que he cambiado? | `uv run observatorio contrato` |
| Ver qué cambió en la superficie | `git diff contrato.json` |
| ¿Está todo listo? | `uv run observatorio comprobar && echo listo` |
| La versión instalada | `uv run observatorio --version` |
| Los commits desde la última versión | `git log --oneline v1.0.0..HEAD` |
| Solo los que piden versión | `git log --oneline v1.0.0..HEAD \| grep -E '^\w+ (feat\|fix)'` |
| Las etiquetas, de la más nueva a la más vieja | `git tag --sort=-v:refname` |
| Las notas de una versión | `awk '/^## \[/{n++} n==2' CHANGELOG.md \| tail -n +2` |
| Probar la rueda fuera de tu proyecto | `uvx --from dist/observatorio-1.0.0-py3-none-any.whl observatorio --version` |

---

## 📌 Entregable

El único entregable es el **proyecto**, en tu dominio asignado:

1. ✅ Rama `week-42` de `python-<nombre>-<apellido>` con:
   - `core/release.py` y `core/health.py`, solo biblioteca estándar y sin reexportar en `core/__init__.py`;
   - los comandos `contrato` y `comprobar`, sin secretos en lo que escriben;
   - `contrato.json` al día y de la versión 1.0.0, y `CHANGELOG.md` con al menos tres versiones;
   - las imágenes `week-42` y la versión `1.0.0`;
   - al menos 6 tests propios en `tests/test_my_release.py`.

   Todo en verde en tu máquina, en Docker y en GitHub Actions.
2. ✅ `README.md` del repositorio como portada de la 1.0.0, y `demo.sh` con tu demostración de cinco minutos
3. ✅ Pull request `week-42` → `main` con:
   - las salidas de los ganchos, la cobertura, `alembic check` y la CI en verde;
   - una salida de `contrato` y otra de `comprobar`, con tu lectura;
   - la tabla de mutantes con las dos respuestas del paso 11 y las preguntas de quien probó tu README.
4. ✅ Con el *pull request* fusionado: la etiqueta `v1.0.0` y su *release* de GitHub, con las notas y los artefactos

El cuestionario de la [rúbrica](rubrica-evaluacion.md) es tu autoevaluación: respóndelo antes de mirar las respuestas.

---

## ✅ Verificación

En tu proyecto:

```bash
docker compose up -d --wait db
uv run pre-commit run --all-files
uv run pytest
uv run coverage run -m pytest -q && uv run coverage report
uv run alembic check
uv run observatorio --version
uv run observatorio contrato; echo $?
uv run observatorio comprobar; echo $?
docker compose build app && docker compose run --rm app
gh pr checks
```

Lo que debes ver:

- todos los ganchos en `Passed` (o `Skipped`);
- los tests terminan en `passed` sin `failed`, al menos 1836;
- `coverage report` termina sin `Coverage failure`;
- `alembic check` dice `No new upgrade operations detected.`;
- `--version` escribe `observatorio 1.0.0`;
- `contrato` dice `contrato.json: al día, 39 comandos, versión 1.0.0` y código 0;
- `comprobar` termina en `listo` o `listo, con avisos (N)` y código 0, con PostgreSQL y MLflow levantados;
- `gh pr checks` con `quality`, `tests` e `image` en `pass`.

Y, tras publicar, `gh release view v1.0.0` enseña las notas de la 1.0.0 y los dos artefactos.

En los ejercicios, cada paso descomentado da la salida que muestra su README.

---

## 🎓 Fin del bootcamp

Has terminado las 42 semanas. Tu Observatorio es tuyo: sigue en tu cuenta de GitHub, con su 1.0.0, su contrato y sus tests. La teoría 05 te deja lo que el bootcamp no cubre y cómo mantener lo que has hecho; el resto es seguir construyendo.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Semana 41](../week-41-ia_responsable_y_segura_prompt_injection_datos_personales_y_sesgos/README.md) | **Semana 42** | [Índice del bootcamp](../README.md) |
