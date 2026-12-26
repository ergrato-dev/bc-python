# Rúbrica de Evaluación — Semana 42: Capstone: contrato, comprobar y versión 1.0.0

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Condición para evaluar:** la entrega incluye `USO-IA.md` completo, según la
> [política de uso de IA](../../docs/uso-de-ia.md). Si falta, se devuelve sin nota y se puede corregir una vez. Ocultar
> el uso de IA se trata como plagio. Declararlo no baja la nota.
<!-- uso-ia:fin -->

## 📊 Distribución de Evidencias

| Tipo | Peso | Instrumento |
| ---- | ---- | ----------- |
| Conocimiento 🧠 | 30% | Cuestionario de autoevaluación (10 preguntas) |
| Desempeño 💪 | 40% | Proceso en el proyecto: historial de Git, ejecución, demostración y sustentación ante el instructor |
| Producto 📦 | 30% | Proyecto semanal: Observatorio, capa 41, y su *release* 1.0.0 |

**Nota mínima para aprobar**: 70% en cada tipo de evidencia. Los ejercicios guiados no se entregan ni se evalúan.

---

## 🧠 Conocimiento (30%)

Responde por escrito **antes** de abrir las respuestas.

| # | Pregunta | Puntaje |
| - | -------- | ------- |
| 1 | ¿Qué sube cada parte de MAYOR.MENOR.PARCHE? ¿Qué cambia al pasar de la 0.y.z a la 1.0.0? Nombra tres cosas que la 1.0.0 **no** promete. | 10 |
| 2 | Ordena `1.9.0`, `1.10.0` y `1.2.0` como texto y como versiones. ¿Por qué `Version.parse` usa `fullmatch` y no `match`? ¿Qué versión sigue a `1.4.2` con un cambio menor? | 10 |
| 3 | ¿Qué es la superficie pública de tu CLI y de dónde la saca `surface`? ¿Por qué `revisar -o` y `revisar --salida` son dos entradas del contrato? | 10 |
| 4 | Clasifica estos cambios como «rompe» o «no rompe» y di qué versión piden desde la 1.2.3: un comando nuevo con un argumento obligatorio; quitar `-o`; volver obligatoria `--huella`; volver opcional un argumento. | 10 |
| 5 | Renombras `--umbral` a `--brecha`. ¿Qué dice `contrato`, y qué dos caminos tienes? ¿Cómo se deprecia una opción en Typer, en qué sección del `CHANGELOG.md` va y cuándo se puede quitar? | 10 |
| 6 | Nombra cinco cambios que `contrato` no detecta y qué los vigila. ¿Por qué no guardar también los valores por defecto en `contrato.json`? | 10 |
| 7 | ¿Qué diferencia `aviso` de `mal` en `comprobar`, y qué código de salida da cada caso? ¿Por qué no se prueban PostgreSQL ni MLflow si la configuración no es válida? | 10 |
| 8 | ¿Por qué `database_check` escribe `127.0.0.1:5432` y no la URL, y por qué `claude_check` no llama a la API? ¿Qué comprueba `SELECT version_num FROM alembic_version` además de la conexión? | 10 |
| 9 | Desde la `1.0.3` llegan estos commits: `docs: fix typo in README`, `fix: escape notes in agente`, `feat: add --desde to resumir`, `test: cover contrato`. ¿Qué versión toca? ¿Y si uno fuera `feat!:`? ¿En qué se diferencia un `CHANGELOG.md` de un `git log`? | 10 |
| 10 | ¿Qué guarda una etiqueta anotada que no guarda una ligera, y por qué no se mueve una etiqueta publicada? ¿Qué hay en el `.tar.gz` y en el `.whl` de `uv build`, y qué quiere decir `py3-none-any`? | 10 |

**Total**: 100 puntos → 30% de la nota final.

<details>
<summary>Respuestas</summary>

1. MAYOR, un cambio que rompe la API pública; MENOR, algo nuevo que no rompe; PARCHE, un arreglo que no cambia la superficie. En la 0.y.z todo puede cambiar en cualquier momento; la 1.0.0 define la API pública y, desde ahí, romperla exige subir a la 2.0.0. No promete que no cambie (crece en versiones menores), que no tenga fallos (para eso están los parches) ni que sea para siempre (una 2.0.0 puede romper, avisando).
2. Como texto: `1.10.0`, `1.2.0`, `1.9.0` (se compara carácter a carácter y `1` < `2` < `9`). Como versiones: `1.2.0`, `1.9.0`, `1.10.0`. `match` solo mira el principio: aceptaría `1.0.0-rc1` o `1.0.0abc`. Con un cambio menor, `1.5.0`: subir una parte pone a cero las de su derecha.
3. Lo que quien usa la CLI puede escribir en un script: cada comando, sus opciones y argumentos, y si son obligatorios, más las opciones generales del programa. `surface` la saca del grupo de Click que construye Typer (`typer.main.get_group(app)`), del mismo código que se ejecuta, no de una lista a mano. Son dos formas que un script puede usar: si quitas `-o`, el script que la usa falla aunque quede `--salida`.
4. Comando nuevo con argumento obligatorio: no rompe (ningún script lo usaba), 1.3.0. Quitar `-o`: rompe, 2.0.0. Volver obligatoria `--huella`: rompe (los scripts que no la pasan fallan), 2.0.0. Volver opcional un argumento: no rompe, 1.3.0.
5. `equidad --umbral` quitado (rompe) y `equidad --brecha` nuevo (no rompe): «la versión debe ser al menos 2.0.0». Aceptar la ruptura (2.0.0, `contrato --guardar` y la sección `Removed`), o no romper: dejar `--umbral` con `hidden=True`, que avise al usarse y pase su valor a `--brecha`; entonces solo has añadido, 1.1.0. Va en `Deprecated`, y se quita como pronto en la siguiente mayor, la 2.0.0, en `Removed`.
6. El valor por defecto de una opción, su tipo, un código de salida, el formato de lo que escribe un comando y las rutas y esquemas de la API HTTP. Los vigilan los tests de cada comando, `test_cli.py` y `test_api.py`. Cada cosa más en el contrato es un falso aviso cuando la cambias a propósito: el contrato vigila lo que más se rompe sin querer.
7. `aviso`: falta algo opcional y los comandos que no lo usan funcionan; `mal`: algo está roto o falta algo que hace falta. Con avisos y sin nada `mal`, código 0 («listo, con avisos (N)»); con algo `mal`, código 1. Las URL de PostgreSQL y MLflow salen de la configuración: si no es válida, probarlas no tiene sentido, y el detalle dice qué variable falla.
8. La URL lleva la contraseña: el detalle dice dónde buscó sin enseñar el secreto. Una comprobación que gasta dinero cada vez que alguien la ejecuta acaba sin ejecutarse, y la clave puede estar y no tener saldo: basta con saber si está. La consulta falla si las migraciones no están aplicadas (`ProgrammingError`), y devuelve la migración en la que está la base.
9. `1.1.0`: hay un `feat`, que pide menor y gana al `fix`; `docs` y `test` no piden versión. Con un `feat!:`, `2.0.0`. El `git log` es para quien desarrolla, con cada commit; el `CHANGELOG.md` es para quien usa el proyecto: solo lo que le importa, agrupado por versión y por tipo de cambio, y escrito para personas.
10. Quién la creó, cuándo y un mensaje. Quien ya descargó la `v1.0.0` tendría un código distinto del que dice la etiqueta: una versión publicada no se cambia; si está mal, se publica una 1.0.1. El `.tar.gz` es el código fuente (sdist) con lo necesario para construir; el `.whl` es la rueda ya construida, lista para instalar. `py3-none-any`: cualquier Python 3, sin código compilado, en cualquier sistema.

</details>

---

## 💪 Desempeño (40%)

Se evalúa **cómo** construiste el proyecto, con evidencia del repositorio y una sustentación corta (10 min) con el instructor.

| Criterio | Evidencia | Puntaje |
| -------- | --------- | ------- |
| Pasos pequeños y rojo a verde | Un commit por paso, sin cambiar los tests del bootcamp, cada uno con los ganchos; puede decir qué tests pasaron a verde con cada paso | 8 |
| Demostración de cinco minutos | Ante el instructor, con `demo.sh` y sin red: `comprobar`, los datos, el modelo y su equidad, una pregunta con citas y lo que no hace | 8 |
| Rompe y explica | Renombra una opción y lee la salida de `contrato`; la deprecia en su lugar y explica por qué basta una menor | 8 |
| Comprobar en otra máquina | Clona su repositorio en una carpeta nueva, sigue su `README.md` hasta `comprobar` y explica cada aviso o fallo que salga | 8 |
| Publicación | Explica su `CHANGELOG.md`, la etiqueta `v1.0.0`, los artefactos de la *release* y qué haría para publicar una 1.0.1 | 8 |
| **Total** | | **40** |

**Total Desempeño**: 40 puntos → 40% de la nota final.

---

## 📦 Producto (30%)

### Proyecto Semanal — Observatorio, capa 41

| Criterio | Descripción | Puntaje |
| -------- | ----------- | ------- |
| Versiones y superficie | `Version` con `parse`, orden numérico y `bump`; `compare` con lo que rompe y lo que no, ordenado; `kind` y `needed`; `surface` con cada forma de cada opción y el programa | 20 |
| `contrato` | Al día, cambios con la versión mínima, cambios sin guardar, `--guardar` con los mismos bytes, y los códigos 0, 1 y 2; `contrato.json` de la 1.0.0 al día | 15 |
| `comprobar` | Los tres estados y el resumen; configuración, PostgreSQL, MLflow, Claude y contrato, cada uno con un detalle útil y sin secretos; código 1 solo si algo sale `mal` | 15 |
| Tests propios | Al menos 6 tests en `tests/test_my_release.py` con comandos y opciones de su CLI, cada uno visto fallar con un mutante | 15 |
| Calidad | `pre-commit run --all-files`, `coverage report` y `alembic check` sin avisos; `docker compose run --rm app` y la CI en verde; sin dependencias nuevas, imágenes `week-42` y versión `1.0.0` | 10 |
| Registro y portada | `CHANGELOG.md` con al menos tres versiones, escrito para quien usa el proyecto; `README.md` con instalación copiable, qué es público e IA responsable; `demo.sh` | 10 |
| Pull request y *release* | Salidas, CI, `contrato` y `comprobar` con su lectura, la tabla de mutantes con las dos respuestas; etiqueta `v1.0.0` y *release* con notas y artefactos | 15 |
| **Total** | | **100** |

**Total Producto**: 100 puntos → 30% de la nota final.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Glosario](5-glosario/README.md) | **Rúbrica de evaluación** | [Índice del bootcamp](../README.md) |
