# Webgrafía — Semana 40

Casi todo en inglés. La documentación sigue la última versión de cada proyecto; si algo no coincide con `mlflow` 3.17.2, manda lo que ves al ejecutar.

| Recurso | Para qué |
|---|---|
| [MLOps: continuous delivery and automation pipelines in machine learning](https://cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning) (Google Cloud) | Los niveles de madurez 0, 1 y 2, con sus piezas. La teoría 01, sección 5 |
| [Hidden Technical Debt in Machine Learning Systems](https://papers.nips.cc/paper/5656-hidden-technical-debt-in-machine-learning-systems) (NeurIPS 2015) | El artículo clásico: el modelo es una parte pequeña del sistema, y todo lo demás acumula deuda. La teoría 01 |
| [Rules of Machine Learning](https://developers.google.com/machine-learning/guides/rules-of-ml) (Google) | Reglas prácticas para llevar un modelo a producción, entre ellas vigilar el desfase entre entrenar y servir. Las teorías 01 y 04 |
| [MLflow Tracking](https://mlflow.org/docs/latest/ml/tracking/) | Runs, experimentos, parámetros, métricas, artefactos y `search_runs`. La teoría 02 y el ejercicio 01 |
| [El servidor de seguimiento de MLflow](https://mlflow.org/docs/latest/ml/tracking/server/) | El almacén de runs, el de artefactos y el servidor como intermediario. La teoría 02, sección 4, y tu `compose.yaml` |
| [MLflow y scikit-learn](https://mlflow.org/docs/latest/ml/traditional-ml/sklearn/) | El sabor `sklearn`, autolog y los formatos para guardar el modelo. El ejercicio 02 |
| [Firmas de modelos](https://mlflow.org/docs/latest/ml/model/signatures/) | Cómo se infiere y se comprueba una firma, y por qué los enteros dan problemas. La teoría 03, sección 2 |
| [El registro de modelos](https://mlflow.org/docs/latest/ml/model-registry/) | Modelos registrados, versiones, etiquetas y alias. La teoría 03, secciones 4 y 5 |
| [Model persistence](https://scikit-learn.org/stable/model_persistence.html) (scikit-learn) | Las formas de guardar un modelo y sus riesgos de seguridad: pickle, joblib, skops y ONNX. La teoría 03, sección 3 |
| [skops: persistencia segura](https://skops.readthedocs.io/en/stable/persistence.html) | Cómo carga skops, qué son los tipos de confianza y cómo aprobar otros. El ejercicio 02, paso 5 |
| [pickle](https://docs.python.org/3/library/pickle.html) (Python) | El aviso del principio: nunca cargues datos de pickle de una fuente en la que no confías. La teoría 03, sección 3 |
| [Lifespan events](https://fastapi.tiangolo.com/advanced/events/) (FastAPI) | Cargar un modelo al arrancar y liberarlo al parar, con el mismo ejemplo de un modelo de ML. El ejercicio 03 |
| [Data distribution shifts and monitoring](https://huyenchip.com/2022/02/07/data-distribution-shifts-and-monitoring.html) (Chip Huyen) | Los tipos de deriva, cómo detectarlos y qué vigilar en producción, con mucho detalle. La teoría 04 |
| [`scipy.stats.ks_2samp`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ks_2samp.html) | El test de Kolmogórov-Smirnov para dos muestras. El ejercicio 04, paso 2 |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Proyecto](../../3-proyecto/README.md) | **Webgrafía** | [Ebooks gratuitos](../ebooks-free/README.md) |
