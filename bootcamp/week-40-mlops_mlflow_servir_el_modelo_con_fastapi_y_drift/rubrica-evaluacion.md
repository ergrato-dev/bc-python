# Rúbrica de Evaluación — Semana 40: MLOps: MLflow, servir el modelo con FastAPI y drift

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
| Desempeño 💪 | 40% | Proceso en el proyecto: historial de Git, ejecución y sustentación ante el instructor |
| Producto 📦 | 30% | Proyecto semanal: Observatorio, capa 39 |

**Nota mínima para aprobar**: 70% en cada tipo de evidencia. Los ejercicios guiados no se entregan ni se evalúan.

---

## 🧠 Conocimiento (30%)

Responde por escrito **antes** de abrir las respuestas.

| # | Pregunta | Puntaje |
| - | -------- | ------- |
| 1 | ¿Qué cuatro preguntas contesta MLOps? ¿Por qué no basta con Git para saber de dónde salió un modelo, y qué guarda tu Observatorio para unir código, datos y modelo? | 10 |
| 2 | ¿Qué diferencia un parámetro, una métrica, una etiqueta y un artefacto en MLflow? Pon un ejemplo de cada uno de tu `entrenar`. ¿Por qué `params.C = 0.1` no encuentra nada? | 10 |
| 3 | ¿Qué guarda el almacén de runs y qué el de artefactos, en local y con el servidor de `compose.yaml`? ¿Por qué MLflow tiene su propio PostgreSQL, y por qué la CLI no necesita acceso al volumen de artefactos? | 10 |
| 4 | ¿Por qué no usar autolog en tu proyecto? Mira las métricas que registró en el ejercicio 01: ¿cuál decide, y por qué las demás engañan? | 10 |
| 5 | ¿Qué es la firma de un modelo? En el ejercicio 02, ¿por qué una hora entera da error, y qué decisión de tu proyecto evita ese error con la posición? | 10 |
| 6 | Explica por qué cargar un `.pkl` puede ejecutar código, y qué hace skops distinto. ¿Por qué tu proyecto depende de `skops` aunque no lo importes? | 10 |
| 7 | ¿Qué es un alias del registro, y cómo se despliega y se deshace un despliegue con él? ¿Por qué la API carga `models:/observatorio-nivel/4` y no `@produccion`, y qué pasa si mueves el alias con la API en marcha? | 10 |
| 8 | Escribe la puerta de tu Observatorio. ¿Por qué registra la versión aunque no pase, y qué límite tiene comparar la métrica con la versión en producción? | 10 |
| 9 | Calcula el PSI entre (0.5, 0.5) y (0.25, 0.75). ¿Qué nivel es? ¿Por qué tu Observatorio usa el PSI y no el valor p de Kolmogórov-Smirnov? Usa las tres filas del ejercicio 04. | 10 |
| 10 | ¿Qué diferencia la deriva de los datos de la de concepto? ¿Por qué ningún PSI de las entradas detectó el cambio de escala del ejercicio 04, y qué haría falta? Si `deriva` sale con código 1, ¿qué haces antes de reentrenar? | 10 |

**Total**: 100 puntos → 30% de la nota final.

<details>
<summary>Respuestas</summary>

1. ¿De dónde salió el modelo?, ¿cuál es el bueno ahora?, ¿cómo lo usan los demás?, ¿sigue valiendo? Un modelo depende del código, de los datos y de los parámetros, y Git solo guarda el código: el mismo commit con otros datos da otro modelo. Tu Observatorio guarda en cada run la huella SHA-256 de la instantánea (etiqueta `sha256`), los parámetros y las métricas, y cada versión del registro apunta a su run.
2. Parámetro: lo que eliges, texto, una vez (`C`, `pliegues`, `filas`). Métrica: un número, con pasos opcionales (`exactitud_equilibrada`, `referencia`). Etiqueta: texto que describe el run y se puede cambiar (`sha256`). Artefacto: un archivo (`referencia.json`, el modelo). Los parámetros se guardan como texto: hay que escribir `params.C = '0.1'`.
3. El almacén de runs guarda experimentos, runs, parámetros, métricas, etiquetas y el registro: SQLite en local, PostgreSQL (`mlflow-db`) con el servidor. El de artefactos guarda los archivos: `mlruns/` en local, el volumen `mlartifacts` con el servidor. MLflow crea y migra sus tablas: compartir la base del Observatorio mezclaría sus migraciones con las de Alembic. Con `--artifacts-destination`, los clientes suben y bajan los artefactos a través del servidor por HTTP.
4. Registra decenas de parámetros que no cambias y métricas de entrenamiento, que miden el modelo sobre los datos que ya vio y premian memorizar. En el ejercicio 01 decide `best_cv_score`, la de validación; las siete `training_*` salen optimistas. Lo que se registra a mano es una decisión que se lee en el código.
5. El esquema de las entradas y la salida, inferido con `infer_signature`; `pyfunc` lo comprueba antes de predecir. Un entero no admite huecos (`NaN`), y MLflow no lo convierte a decimal por su cuenta: «Can not safely convert int64 to float64». Tu proyecto registra la posición como `float64`, y la API la convierte con `float(...)`.
6. pickle guarda instrucciones para reconstruir objetos, y una puede ser «llama a esta función» (`__reduce__`): cargar es ejecutar. skops solo reconstruye tipos de confianza (scikit-learn, NumPy, SciPy) y se niega con los demás (`builtins.print`). MLflow 3 guarda los modelos de scikit-learn con skops por defecto, y lo necesita al guardar y al cargar.
7. Un nombre que apunta a una versión y se puede mover. Desplegar es moverlo a la nueva y reiniciar la API; deshacer, moverlo a la anterior y reiniciar. `serving` resuelve el alias una vez y carga ese número, para que el modelo y su perfil sean de la misma versión aunque el alias se mueva entre las dos lecturas. Con la API en marcha, sigue sirviendo la versión que cargó al arrancar hasta que se reinicia.
8. Pasa si gana a la referencia en todos los pliegues y su métrica no es peor que la de la versión en producción (o no hay ninguna). Registrar todas guarda los modelos descartados y por qué (etiqueta `puerta`). El límite: dos versiones entrenadas con datos distintos se miden en pliegues distintos; la comparación justa sería con los mismos datos nuevos.
9. (0.75 − 0.5) · ln(0.75 / 0.5) + (0.25 − 0.5) · ln(0.25 / 0.5) = 0.25 · 0.405 + 0.25 · 0.693 = 0.275: grave. El valor p dice si hay diferencia, y con muchas medidas siempre la hay: con 50 000 medidas desplazadas 0.5, p = 0.0000 y PSI 0.003. El PSI mide cuánto cambia; pero con 200 medidas tiene ruido (0.140).
10. La de los datos cambia las entradas, P(x); la de concepto, la relación entre entradas y salida, P(y | x). Con la escala nueva, las etiquetas y los valores eran los mismos (PSI 0.01) y la exactitud equilibrada bajó de 0.881 a 0.697: solo se ve con etiquetas nuevas. Antes de reentrenar, mirar los datos: muchas alarmas son errores de la fuente (otra unidad, una etiqueta mal escrita), y reentrenar con ellos los aprendería.

</details>

---

## 💪 Desempeño (40%)

Se evalúa **cómo** construiste el proyecto, con evidencia del repositorio y una sustentación corta (10 min) con el instructor.

| Criterio | Evidencia | Puntaje |
| -------- | --------- | ------- |
| Pasos pequeños y rojo a verde | Un commit por paso, sin cambiar los tests del bootcamp, cada uno con los ganchos; puede decir qué tests pasaron a verde con cada paso | 8 |
| Ejecución en vivo | Ante el instructor: `docker compose up -d --wait mlflow`, `entrenar` dos veces, la interfaz web con los dos runs, `deriva` con las dos instantáneas y su código de salida, `POST /predict` con la API en Docker, y `pytest` en verde | 8 |
| Rompe y explica | Cambia `if metric < best` por `if metric <= best` y explica qué test falla y qué versión quedaría en producción; quita `pip_requirements` y explica qué cambia en el modelo guardado | 8 |
| Vuelta atrás | Mueve el alias a la versión anterior, reinicia la API y enseña con `/predict` que contesta la versión anterior; explica por qué sin reiniciar no cambia | 8 |
| Lee la deriva | Con una instantánea de su dominio, explica el PSI de cada columna, si es un cambio real o un error de los datos, y qué haría | 8 |
| **Total** | | **40** |

**Total Desempeño**: 40 puntos → 40% de la nota final.

---

## 📦 Producto (30%)

### Proyecto Semanal — Observatorio, capa 39

| Criterio | Descripción | Puntaje |
| -------- | ----------- | ------- |
| Entrenar y registrar | `train` con la validación por pliegues, el pipeline ajustado con todas las medidas y la posición decimal; el run con `sha256`, parámetros, métricas, `referencia.json` y el modelo con firma, ejemplo y `pip_requirements`; una versión por entrenamiento con su etiqueta `puerta` | 20 |
| La puerta y servir | `gate` con sus tres casos; `champion` sin depender de códigos de error; `serving` por número de versión; `POST /predict` con límites, la versión en la respuesta y 503 sin modelo, con la API arrancando aunque MLflow no esté | 20 |
| Deriva y comandos | `profile`, `psi` y `drift` con la unión de etiquetas, `EPSILON` y los valores fuera de los bordes; `entrenar` y `deriva` con sus errores y códigos de salida, `deriva` con 1 si hay deriva grave; MLflow importado solo dentro | 15 |
| Tests propios | Al menos 6 tests en `tests/test_my_mlops.py` con etiquetas y valores de su dominio, sin red ni servidor, cada uno visto fallar con un mutante | 20 |
| Calidad | `pre-commit run --all-files`, `coverage report` y `alembic check` sin avisos; `docker compose run --rm app` y la CI en verde; `mlflow-skinny==3.17.2` y `skops==0.16.0`, el grupo `mlflow`, las transitivas recientes bajadas en el lock; los servicios `mlflow` y `mlflow-db`, imágenes `week-40` y versión `0.40.0` | 10 |
| Git y README | Rama `week-40` en `python-<nombre>-<apellido>`; README con la sección "MLOps", e `informe/README.md` con el resultado en "Siguientes pasos" | 5 |
| Pull request | Salidas, CI, una salida de `entrenar` y otra de `deriva` con su lectura, y la tabla de mutantes con las dos respuestas | 10 |
| **Total** | | **100** |

**Total Producto**: 100 puntos → 30% de la nota final.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Glosario](5-glosario/README.md) | **Rúbrica de evaluación** | [Semana 41](../week-41-ia_responsable_y_segura_prompt_injection_datos_personales_y_sesgos/rubrica-evaluacion.md) |
