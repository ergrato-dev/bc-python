# 05 · MLOps en tu Observatorio

⏱️ 45 min

## 🎯 Objetivos

- Saber qué añade la semana a tu Observatorio: dos comandos, una ruta y dos servicios.
- Entender las decisiones de `core/mlops.py`: el perfil, la puerta y la versión fija.
- Recorrer el ciclo entero: entrenar, servir, vigilar y volver atrás.
- Saber cómo se prueba sin servidor.

## 1. Lo que añade la semana

```bash
docker compose up -d --wait mlflow
uv run observatorio entrenar entrenamiento.csv
uv run observatorio deriva nuevas.csv
docker compose up -d --wait api
curl -X POST 127.0.0.1:8000/predict -H 'content-type: application/json' \
  -d '{"measurements": [{"label": "Norte", "position": 0}]}'
```

| Pieza | Qué hace |
|---|---|
| `entrenar INSTANTANEA` | Valida el modelo del nivel por pliegues, lo ajusta con todas las medidas y lo registra en MLflow; lo pasa a `produccion` si pasa la puerta |
| `deriva INSTANTANEA` | Compara unas medidas nuevas con el perfil de la versión en producción; sale con código 1 si alguna columna tiene deriva grave |
| `POST /predict` | El nivel de cada medida, con la versión en producción, y el número de esa versión |
| `mlflow` y `mlflow-db` en `compose.yaml` | El servidor de MLflow en `http://127.0.0.1:5010`, con su interfaz web, y su PostgreSQL |
| `OBSERVATORIO_MLFLOW_URI` | Dónde está MLflow, en el entorno o en `.env` |

El modelo es el de la semana 32: la etiqueta en *one-hot* y la posición escalada, con una regresión logística cuya `C` elige `GridSearchCV`. No cambia nada del modelo: cambia todo lo que lo rodea.

## 2. `core/mlops.py`

| Pieza | Qué hace |
|---|---|
| `NAME`, `ALIAS`, `METRIC` | `observatorio-nivel`, `produccion`, `exactitud_equilibrada` |
| `profile(frame)` | El perfil de los datos: cuántas filas, la proporción de cada etiqueta, los deciles del valor |
| `psi(expected, actual)` | El PSI entre dos repartos |
| `drift(reference, frame)` | El PSI de la etiqueta y del valor de unas medidas nuevas: dos `Drift`, cada uno con su `level` |
| `champion(client)` | La versión con el alias `produccion`, o `None` |
| `gate(client, result, metric)` | La puerta: ¿pasa, y por qué? |
| `train(frame, digest, tracking)` | Valida, ajusta, registra y, si pasa la puerta, mueve el alias. Devuelve un `Training` |
| `serving(tracking)` | La versión en producción, su pipeline y su perfil: un `Served` |

Lo que registra cada `entrenar`:

| En MLflow | Qué |
|---|---|
| Etiqueta del run `sha256` | La huella de la instantánea |
| Parámetros | `C`, `pliegues`, `filas` |
| Métricas | `exactitud_equilibrada` y `referencia`: las medias de los pliegues |
| Artefacto `referencia.json` | El perfil de los datos |
| Modelo `modelo` | El pipeline, con su firma, un ejemplo y `scikit-learn` y `skops` como requisitos |
| Versión de `observatorio-nivel` | Con la etiqueta `puerta`: la razón por la que pasó o no |

## 3. Las decisiones

- **El perfil viaja con el modelo.** `deriva` no vuelve a leer los datos de entrenamiento: lee `referencia.json` del run de la versión en producción. Cuando entra una versión nueva, la referencia cambia con ella, sin tocar nada.
- **Una versión por cada entrenamiento.** Pase o no la puerta, el modelo queda en el registro con su razón. Un modelo descartado también es información.
- **La versión, por número.** `serving` resuelve el alias una vez y carga `models:/observatorio-nivel/4`, no `@produccion`: si alguien mueve el alias mientras tanto, el modelo y su perfil siguen siendo de la misma versión.
- **La API arranca sin MLflow.** Si no hay servidor, o no hay versión en producción, `/predict` contesta 503 y las demás rutas siguen funcionando. Por eso `api` no tiene `depends_on: mlflow`.
- **La posición, como decimal.** La firma de MLflow no convierte enteros a decimales (teoría 03). Registrada como `float64`, acepta cualquier número.
- **MLflow, solo cuando se usa.** Como scikit-learn o el SDK de MCP, los comandos y la API importan `mlops` dentro de la función. `--version` no carga MLflow.
- **Reintentos cortos.** Sin servidor, MLflow reintenta siete veces con 120 s de plazo: minutos. `core/mlops.py` los baja a dos reintentos y 10 s, y la CLI da su error en segundos.

## 4. El ciclo entero

Con `entrenamiento.csv` y `nuevas.csv`, las dos instantáneas de ejemplo que genera `scripts/generar_instantaneas.py`:

```
$ uv run observatorio entrenar entrenamiento.csv
entrenamiento.csv: 2000 medidas · sha256: 05a35abf92b44cf2...
exactitud equilibrada: 0.893 (referencia 0.333) con C=0.01, media de 5 pliegues
run a80016f5d955409dbd520287f66df016 · observatorio-nivel versión 1
en produccion: es la primera versión que pasa la puerta
```

```
$ uv run observatorio deriva nuevas.csv
nuevas.csv: 500 medidas · frente a observatorio-nivel versión 1, entrenada con 2000
│ etiqueta │ 0.295 │ grave  │
│ valor    │ 1.478 │ grave  │
error: deriva grave en etiqueta, valor: revisa los datos y reentrena
```

`nuevas.csv` tiene el triple de Centro y los valores 10 unidades más altos: las dos columnas derivan. La alarma no reentrena: primero, alguien mira si es un cambio real o un error de los datos (teoría 04).

Si entrenas otra vez con la misma instantánea, la versión 2 iguala a la 1 y pasa la puerta. Para deshacer un despliegue, mueves el alias en la interfaz web (*Models* → `observatorio-nivel` → la versión → *Aliases*) o con `MlflowClient().set_registered_model_alias(...)`, y reinicias la API.

## 5. Probar sin servidor

`tests/test_mlops.py` no necesita Docker para MLflow: cada test crea un MLflow vacío en su carpeta temporal, con SQLite para los runs y una carpeta para los artefactos (`store(tmp_path)`). Es el almacén local de MLflow, y lo que se escribe en él es lo mismo que se escribiría en el servidor. Tres técnicas:

- **Una historia, una vez por módulo.** Cada entrenamiento tarda segundos. La fixture `history` entrena cuatro veces (`signal`, `blurred`, `noise` y otra vez `signal`) y muchos tests leen de ella: la primera pasa, la segunda es peor, la tercera no gana a la referencia y la cuarta iguala.
- **Datos con y sin señal.** `signal()` y `noise()` son los de la semana 32: con los dos se prueban los dos lados de la puerta.
- **Un servidor que no existe.** `http://127.0.0.1:9`, con `MLFLOW_HTTP_REQUEST_MAX_RETRIES=0`, prueba que la CLI da su error y que la API arranca sin modelo.

## ⚠️ Errores comunes

| Error | Por qué falla | Qué hacer |
|---|---|---|
| `entrenar` sin el servidor arrancado | `no se pudo registrar el modelo en MLflow` | `docker compose up -d --wait mlflow` |
| La API arrancó antes que MLflow | Arrancó sin modelo | `docker compose restart api` |
| Mover el alias y no reiniciar la API | Sigue sirviendo la versión anterior | Reiniciar es desplegar |
| Comparar `deriva` con datos de otra escala | La deriva es la escala, no el mundo | Mira los datos antes de reentrenar |
| Reutilizar la base de tu Observatorio para MLflow | Las migraciones se pisan | `mlflow-db` |

## ✅ Qué debes saber al terminar

- `entrenar` registra el modelo con su linaje y lo despliega solo si pasa la puerta.
- `deriva` compara con el perfil de la versión en producción, y avisa con un código de salida.
- La API carga una versión fija al arrancar y arranca aunque MLflow no esté.
- Los tests usan un MLflow local en una carpeta temporal: sin servidor ni red.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
|---|---|---|
| [04 · Deriva](04-deriva.md) | **05 · MLOps en tu Observatorio** | [Ejercicio 01 · Experimentos con MLflow](../2-practicas/ejercicio-01-experimentos-con-mlflow/README.md) |
