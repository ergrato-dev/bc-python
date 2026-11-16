# Semana 40 — MLOps: MLflow, servir el modelo con FastAPI y drift

> Desde la semana 31 entrenas modelos y los validas por pliegues, pero cada modelo termina con el comando que lo entrenó. Esta semana le das una vida después: cada entrenamiento queda registrado en MLflow con sus datos, sus parámetros y su métrica; una regla escrita decide qué versión pasa a producción; tu API sirve esa versión en `POST /predict`; y un comando avisa cuando los datos nuevos dejan de parecerse a los del entrenamiento. Todo con un servidor de MLflow en tu `compose.yaml`, y probado sin él.

---

## 🎯 Objetivos de la Semana

Al finalizar esta semana serás capaz de:

- **Explicar** qué le pasa a un modelo después de entrenarlo y qué puede salir mal
- **Registrar** experimentos con MLflow: parámetros, métricas, etiquetas, datos y artefactos, y **compararlos**
- **Guardar** un modelo con su firma y sus dependencias, en un formato que no ejecuta código al cargarlo
- **Versionar** modelos en un registro y **desplegarlos** con un alias, detrás de una puerta escrita
- **Servir** el modelo de producción con FastAPI
- **Detectar** la deriva de los datos con el PSI, y **distinguirla** de la deriva de concepto

---

## 📋 Prerrequisitos

- [Semana 32](../week-32-features_pipelines_validacion_cruzada_y_tuning/README.md): el pipeline con el preprocesado dentro, la validación anidada y la regla de ganar en todos los pliegues.
- [Semana 29](../week-29-eda_notebooks_reproducibles_y_etl_desde_postgresql/README.md): la instantánea de `extraer` y su huella SHA-256.
- [Semana 20](../week-20-fastapi_lo_justo_para_servir_tu_proyecto/README.md): tu API, el `lifespan` y `TestClient`.
- [Semana 28](../week-28-estadistica_aplicada_con_scipy_y_statsmodels/README.md): los tests de hipótesis y el valor p.
- El *pull request* `week-39` de tu proyecto fusionado en `main`, con la CI en verde.

---

## 🗂️ Estructura de la Semana

```
week-40-mlops_mlflow_servir_el_modelo_con_fastapi_y_drift/
├── README.md                    # este archivo
├── rubrica-evaluacion.md        # cómo se evalúa la semana
├── 0-assets/                    # 4 diagramas SVG
├── 1-teoria/                    # 5 archivos, un concepto cada uno
├── 2-practicas/                 # 4 ejercicios guiados (descomentar y ejecutar)
├── 3-proyecto/                  # la capa 39 de tu Observatorio: el entregable
├── 4-recursos/                  # webgrafía, ebooks, vídeos
└── 5-glosario/                  # los términos de la semana, A-Z
```

---

## 📝 Contenidos

### Teoría

| Archivo | Tema | Duración |
|---|---|---|
| [01 · MLOps](1-teoria/01-mlops.md) | La vida de un modelo después del notebook, código, datos y modelo, lo que puede salir mal, entrenar y servir, niveles de madurez | 50 min |
| [02 · Seguimiento de experimentos](1-teoria/02-seguimiento-de-experimentos.md) | MLflow, experimentos y runs, buscar y comparar, el almacén de runs y el de artefactos, el servidor, autolog | 45 min |
| [03 · Registro y despliegue](1-teoria/03-registro-y-despliegue.md) | El modelo guardado, la firma, pickle y skops, el registro, alias, la puerta y servir con FastAPI | 50 min |
| [04 · Deriva](1-teoria/04-deriva.md) | Deriva de datos, de etiquetas y de concepto, el PSI, el ruido de muestreo, Kolmogórov-Smirnov, ventanas y qué hacer con una alarma | 50 min |
| [05 · MLOps en tu Observatorio](1-teoria/05-mlops-en-tu-observatorio.md) | `entrenar`, `deriva` y `/predict`, `core/mlops.py`, sus decisiones, el ciclo entero y probar sin servidor | 45 min |

### Prácticas

| Ejercicio | Qué haces | Duración |
|---|---|---|
| [01 · Experimentos con MLflow](2-practicas/ejercicio-01-experimentos-con-mlflow/README.md) | Runs, comparar con `search_runs`, métricas con pasos, datos y artefactos, autolog y la interfaz web | 1 h 30 min |
| [02 · El registro de modelos](2-practicas/ejercicio-02-registro-de-modelos/README.md) | Los archivos de un modelo, la firma, versiones, alias para desplegar y deshacer, pickle frente a skops | 1 h 30 min |
| [03 · Servir un modelo con FastAPI](2-practicas/ejercicio-03-servir-un-modelo-con-fastapi/README.md) | Cargar al arrancar, validar con límites, 503 sin modelo, desplegar con la API en marcha, por lotes | 1 h 30 min |
| [04 · Detectar la deriva](2-practicas/ejercicio-04-detectar-la-deriva/README.md) | El PSI de un valor y de una etiqueta, Kolmogórov-Smirnov y el tamaño, vigilar por semanas, deriva de concepto | 1 h 30 min |

### Proyecto

Añades a tu Observatorio:

- `core/mlops.py`: el perfil de los datos, el PSI y `drift`; `train`, con la puerta, y `serving`;
- las dependencias `mlflow-skinny` y `skops`, y el grupo `mlflow` para la imagen del servidor;
- los comandos `entrenar INSTANTANEA` y `deriva INSTANTANEA`, y la ruta `POST /predict`;
- los servicios `mlflow` y `mlflow-db` en `compose.yaml`, con su etapa en el `Dockerfile`.

65 tests nuevos: 64 del ciclo de vida del modelo, sus comandos y su ruta, y un ejemplo tuyo. La versión sube a `0.40.0`. **Es el único entregable de la semana.**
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
| Ver tus runs | `http://127.0.0.1:5010`, con `docker compose up -d --wait mlflow` |
| Un MLflow local, sin servidor | `mlflow.set_tracking_uri("sqlite:///mlflow.db")` |
| Comparar runs en código | `mlflow.search_runs(order_by=["metrics.exactitud_equilibrada DESC"])` |
| Leer un artefacto | `mlflow.artifacts.load_dict("runs:/<id>/referencia.json")` |
| Qué versión está en producción | `MlflowClient().get_registered_model("observatorio-nivel").aliases` |
| Deshacer un despliegue | `set_registered_model_alias("observatorio-nivel", "produccion", "<anterior>")` y reiniciar la API |
| Un modelo con su firma | `signature=infer_signature(x, pipeline.predict(x))` |
| Mirar un `.skops` antes de cargarlo | `skops.io.get_untrusted_types(file=...)` |
| La deriva en un script | `uv run observatorio deriva nuevas.csv \|\| echo "¡deriva!"` |
| Bajar una transitiva recién salida | `uv lock --upgrade-package paquete==versión` |

---

## 📌 Entregable

El único entregable es el **proyecto**, en tu dominio asignado:

1. ✅ Rama `week-40` de `python-<nombre>-<apellido>` con:
   - `core/mlops.py` sin reexportar en `core/__init__.py`, los comandos `entrenar` y `deriva` y la ruta `POST /predict`, con MLflow importado solo dentro;
   - `mlflow-skinny==3.17.2` y `skops==0.16.0`, el grupo `mlflow`, las transitivas recientes bajadas en el lock;
   - los servicios `mlflow` y `mlflow-db`, las imágenes `week-40` y la versión `0.40.0`;
   - al menos 6 tests propios en `tests/test_my_mlops.py`.

   Todo en verde en tu máquina, en Docker y en GitHub Actions.
2. ✅ `README.md` del repositorio con la sección "MLOps", e `informe/README.md` con el resultado en "Siguientes pasos"
3. ✅ Pull request `week-40` → `main` con:
   - las salidas de los ganchos, la cobertura, `alembic check` y la CI en verde;
   - una salida de `entrenar` y otra de `deriva`, con tu lectura;
   - la tabla de mutantes con las dos respuestas del paso 11.

El cuestionario de la [rúbrica](rubrica-evaluacion.md) es tu autoevaluación: respóndelo antes de mirar las respuestas.

---

## ✅ Verificación

En tu proyecto:

```bash
docker compose up -d --wait db mlflow
uv run pre-commit run --all-files
uv run pytest
uv run coverage run -m pytest -q && uv run coverage report
uv run alembic check
uv run observatorio --version
uv run observatorio entrenar entrenamiento.csv
uv run observatorio deriva entrenamiento.csv
uv run observatorio deriva nuevas.csv; echo $?
uv run python -c "import sys, observatorio.cli, observatorio.api; print('mlflow' in sys.modules)"
docker compose build app api && docker compose run --rm app
docker compose up -d --wait api
curl -s -X POST 127.0.0.1:8000/predict -H 'content-type: application/json' -d '{"measurements": [{"label": "Norte", "position": 0}]}'
gh pr checks
```

Lo que debes ver:

- todos los ganchos en `Passed` (o `Skipped`);
- los tests terminan en `passed` sin `failed`, al menos 1668;
- `coverage report` termina sin `Coverage failure`;
- `alembic check` dice `No new upgrade operations detected.`;
- `--version` escribe `observatorio 0.40.0`;
- `entrenar` termina en `en produccion: es la primera versión que pasa la puerta` (o `iguala o mejora...` si ya habías entrenado);
- `deriva` con `entrenamiento.csv` dice `sin deriva grave`; con `nuevas.csv`, `deriva grave en etiqueta, valor` y código 1;
- la comprobación de `sys.modules` escribe `False`;
- `/predict` contesta con la versión en producción y un nivel;
- `gh pr checks` con `quality`, `tests` e `image` en `pass`.

En los ejercicios, cada paso descomentado da la salida que muestra su README.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Semana 39](../week-39-agentes_y_mcp_en_python/README.md) | **Semana 40** | [Semana 41](../week-41-ia_responsable_y_segura_prompt_injection_datos_personales_y_sesgos/README.md) |
