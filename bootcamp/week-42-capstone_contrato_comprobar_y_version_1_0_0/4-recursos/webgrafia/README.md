# Webgrafía — Semana 42

Casi todo en inglés; las especificaciones de versiones, registro de cambios y commits tienen traducción al español. Las guías de uv, GitHub y Typer siguen su última versión: si algo no coincide con lo que ves al ejecutar, manda lo que ves.

| Recurso | Para qué |
|---|---|
| [Versionado Semántico 2.0.0](https://semver.org/lang/es/) | La especificación entera: qué es la API pública, qué sube cada parte y qué significa la 0.y.z. La teoría 01, sección 2, y el ejercicio 01 |
| [Keep a Changelog 1.1.0](https://keepachangelog.com/es-ES/1.1.0/) | El formato de `CHANGELOG.md`: `[Unreleased]`, una sección por versión y los seis tipos de cambio. La teoría 04, sección 1, y el ejercicio 04 |
| [Conventional Commits 1.0.0](https://www.conventionalcommits.org/es/v1.0.0/) | El formato de tus commits desde la semana 1, y cómo `feat!:` y `BREAKING CHANGE:` piden una versión mayor. La teoría 04, sección 2 |
| [SemVer will not save you](https://hynek.me/articles/semver-will-not-save-you/) (Hynek Schlawack) | Por qué un número de versión no garantiza nada por sí solo, y lo que sí ayuda: tests, registro de cambios y deprecar con tiempo. La teoría 01, sección 4 |
| [Command Line Interface Guidelines](https://clig.dev/) | Cómo diseñar una CLI para personas y para scripts: códigos de salida, mensajes de error y cambios sin romper. Las teorías 02 y 03 |
| [Typer: ayuda de los comandos](https://typer.tiangolo.com/tutorial/commands/help/) | `help`, `hidden` y `deprecated` en comandos y opciones. La teoría 02, sección 4, y el ejercicio 02 |
| [Building distributions](https://docs.astral.sh/uv/concepts/projects/build/) y [Building and publishing a package](https://docs.astral.sh/uv/guides/package/) (uv) | `uv build`, el sdist y la rueda, y `uv publish`. La teoría 04, sección 3 |
| [Python Packaging User Guide](https://packaging.python.org/en/latest/) | La guía oficial: qué es una rueda, cómo se nombra y qué hay dentro. Ampliación de la teoría 04 |
| [Etiquetado](https://git-scm.com/book/es/v2/Fundamentos-de-Git-Etiquetado) (Pro Git) | Etiquetas ligeras y anotadas, y cómo subirlas. La teoría 04, sección 3 |
| [About releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) y [`gh release create`](https://cli.github.com/manual/gh_release_create) (GitHub) | Qué es una *release* de GitHub y cómo crearla desde la terminal con notas y artefactos. La teoría 04, sección 3, y el paso 12 del proyecto |
| [`docker image tag`](https://docs.docker.com/reference/cli/docker/image/tag/) (Docker) | Poner a una imagen el nombre de su versión. La teoría 04, sección 4 |
| [The Twelve-Factor App](https://12factor.net/es/) | La configuración en el entorno, los servicios como recursos y la paridad entre entornos: por qué existe `comprobar`. La teoría 03 |
| [Make a README](https://www.makeareadme.com/) | Qué secciones lleva un buen `README.md`, con ejemplos. La teoría 05, sección 3 |
| [Dependabot](https://docs.github.com/en/code-security/dependabot) (GitHub) | Las actualizaciones de dependencias y de seguridad que mantienen viva tu 1.0.0. La teoría 05, sección 5 |
| [oasdiff](https://github.com/oasdiff/oasdiff) | El `contrato` de una API HTTP: compara dos esquemas OpenAPI y dice qué cambios rompen. Ampliación de la teoría 02, sección 5 |
| [python-semantic-release](https://python-semantic-release.readthedocs.io/en/latest/) y [release-please](https://github.com/googleapis/release-please) | Herramientas que calculan la versión y escriben el registro de cambios a partir de los commits. Ampliación del ejercicio 04 |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Proyecto](../../3-proyecto/README.md) | **Webgrafía** | [Ebooks gratuitos](../ebooks-free/README.md) |
