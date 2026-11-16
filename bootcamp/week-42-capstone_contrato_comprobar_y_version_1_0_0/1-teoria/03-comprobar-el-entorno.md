# 03 · Comprobar el entorno

⏱️ 50 min

## 🎯 Objetivos

- Entender por qué «en mi máquina funciona» no basta y qué esconde.
- Seguir los pasos que da alguien que clona tu repositorio hasta tenerlo listo.
- Leer la salida de `observatorio comprobar` y saber qué hacer con cada estado.
- Distinguir lo que falla de lo que solo falta y es opcional.
- Escribir una comprobación nueva sin filtrar secretos ni gastar dinero.

## 1. «En mi máquina funciona»

Cuando dices que tu Observatorio funciona, en realidad dices que funciona **en tu máquina**, y tu máquina tiene cosas que no están en el código:

- un `.env` con la URL de PostgreSQL y la de MLflow;
- un PostgreSQL levantado con las migraciones aplicadas;
- un servidor de MLflow con un modelo en producción;
- quizá una `ANTHROPIC_API_KEY` en el entorno;
- un `contrato.json` al día con la CLI.

Quien clona tu repositorio no tiene nada de eso. Si ejecuta `observatorio servir` sin MLflow, lo que ve es un error de conexión de una biblioteca que no conoce. Los tests no le ayudan: prueban **tu código**, no **su máquina**.

La solución habitual en las herramientas serias es un comando que revisa el entorno y dice qué falta: `brew doctor`, `flutter doctor`, `docker info`. El de tu Observatorio es `comprobar`.

## 2. Del clon al listo

Estos son los pasos que da alguien que clona tu repositorio, y lo que `comprobar` le dice al final:

![Del clon al listo, y quién dice si lo está](../0-assets/02-del-clon-al-listo.svg)

| Paso | Comando | Qué deja listo |
|---|---|---|
| 1 | `git clone ...` y `cd` | El código, `uv.lock`, `compose.yaml`, `contrato.json` |
| 2 | `uv sync` | Las versiones exactas del lock en `.venv/` |
| 3 | `cp .env.example .env` | Las variables `OBSERVATORIO_*` |
| 4 | `docker compose up -d --wait db mlflow` | PostgreSQL y MLflow |
| 5 | `uv run alembic upgrade head` | Las tablas |
| 6 | `uv run observatorio entrenar ...` | Un modelo en producción |
| 7 | `uv run observatorio comprobar` | La respuesta: ¿está todo? |

Cada paso puede fallar sin que el siguiente lo note. Por eso `comprobar` va al final y revisa **todo** a la vez, en lugar de que cada comando descubra su parte cuando ya es tarde.

## 3. Leer `comprobar`

Con el `.env` copiado pero sin levantar los servicios (te saltaste el paso 4), esto es lo que sale:

```
$ uv run observatorio comprobar
Comprobaciones
┏━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Comprobación  ┃ Estado ┃ Detalle                                     ┃
┡━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ configuración │ bien   │ las variables OBSERVATORIO_* son válidas    │
│ PostgreSQL    │ mal    │ no responde en 127.0.0.1:5432               │
│ MLflow        │ mal    │ no responde (http://127.0.0.1:5010)         │
│ Claude        │ aviso  │ sin ANTHROPIC_API_KEY: solo con --grabacion │
│ contrato      │ bien   │ al día, versión 1.0.0                       │
└───────────────┴────────┴─────────────────────────────────────────────┘
error: 2 de 5 comprobaciones mal
$ echo $?
1
```

Hay tres estados, y cada uno pide algo distinto:

| Estado | Quiere decir | Qué haces |
|---|---|---|
| `bien` | Está y funciona | Nada |
| `aviso` | Falta algo **opcional**; los comandos que no lo usan funcionan | Decides si lo necesitas |
| `mal` | Algo está roto o falta algo que sí hace falta | Lo arreglas: el detalle dice cómo |

El **detalle** es la parte importante. No dice «error de conexión», dice **dónde** buscó (`127.0.0.1:5432`) y, cuando se sabe, **qué hacer** (`` `alembic upgrade head` ``, `` `entrenar` ``, `` `contrato --guardar` ``).

Si la configuración está mal, no tiene sentido probar PostgreSQL ni MLflow: sus URL salen de ella. `comprobar` se lo salta y lo dice con el mismo mensaje que el resto de comandos:

```
$ OBSERVATORIO_TIMEOUT=abc uv run observatorio comprobar
Comprobaciones
┏━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Comprobación  ┃ Estado ┃ Detalle                                                                 ┃
┡━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ configuración │ mal    │ OBSERVATORIO_TIMEOUT: Input should be a valid number, unable to parse   │
│               │        │ string as a number                                                      │
│ Claude        │ aviso  │ sin ANTHROPIC_API_KEY: solo con --grabacion                             │
│ contrato      │ bien   │ al día, versión 1.0.0                                                   │
└───────────────┴────────┴─────────────────────────────────────────────────────────────────────────┘
error: 1 de 3 comprobaciones mal
```

Y con todo levantado y un modelo entrenado, pero sin clave de Claude:

```
$ uv run observatorio comprobar
...
│ PostgreSQL    │ bien   │ 127.0.0.1:5432, migración 0002                │
│ MLflow        │ bien   │ observatorio-nivel v1 en producción           │
│ Claude        │ aviso  │ sin ANTHROPIC_API_KEY: solo con --grabacion   │
...
listo, con avisos (1)
$ echo $?
0
```

**Los avisos no impiden estar listo.** El código de salida es 0 y un script (o la CI) puede seguir.

## 4. Lo que falta y lo que está roto

La diferencia entre `aviso` y `mal` es una decisión de diseño, no un detalle. La regla de tu Observatorio:

- **Falta y es opcional → `aviso`.** Sin `OBSERVATORIO_DATABASE_URL`, los comandos que leen archivos (`informe`, `filtrar`, `revisar`…) funcionan. Sin `ANTHROPIC_API_KEY`, `preguntar` y `agente` funcionan con `--grabacion`. Sin modelo en producción, todo menos `servir` y `POST /predict`.
- **Está, pero no funciona → `mal`.** Si pusiste una URL de PostgreSQL y no responde, lo normal es que quieras usarla: es un fallo.
- **Falta y no es opcional → `mal`.** Sin `contrato.json`, el test del contrato falla: tu repositorio no está entregable.

En el código, eso es un `bool | None` en `core/health.py`:

```python
STATES = {True: "bien", None: "aviso", False: "mal"}


@dataclass(frozen=True)
class Check:
    name: str
    ok: bool | None
    detail: str
```

Y `summary` cuenta solo los `False` como fallo:

```python
bad = sum(check.ok is False for check in checks)
```

Ojo con escribirlo como `sum(not check.ok for check in checks)`: `not None` es `True`, así que cada aviso contaría como un fallo. Es exactamente uno de los mutantes que tus tests deben matar.

> 💡 `core/health.py` es solo biblioteca estándar: no sabe de PostgreSQL ni de MLflow. Las comprobaciones de verdad viven en la CLI (`database_check`, `mlflow_check`, `claude_check`, `contract_check`), que es la que conoce la configuración. Así `summary` se prueba sin servicios.

## 5. Escribir una comprobación

Cada comprobación es una función pequeña que devuelve un `Check`. La de PostgreSQL:

```python
def database_check(settings: Settings) -> health.Check:
    if settings.database_url is None:
        return health.Check("PostgreSQL", None, "sin OBSERVATORIO_DATABASE_URL")
    url = settings.database_url.get_secret_value()
    ...
    try:
        with engine.connect() as connection:
            revision = connection.execute(text("SELECT version_num FROM alembic_version")).scalar()
    except OperationalError:
        return health.Check("PostgreSQL", False, f"no responde en {where.host}:{where.port}")
    except ProgrammingError:
        return health.Check("PostgreSQL", False, "sin tablas: `alembic upgrade head`")
    finally:
        engine.dispose()
    return health.Check("PostgreSQL", True, f"{where.host}:{where.port}, migración {revision}")
```

Cuatro reglas que cumple y que debe cumplir cualquier comprobación que añadas:

| Regla | Por qué | En el código |
|---|---|---|
| **Nunca el secreto en el detalle** | La salida de `comprobar` se pega en issues y en chats | `where.host` y `where.port`, nunca `url` |
| **Nunca una llamada que gaste** | Comprobar no debe costar dinero ni cuota | `claude_check` mira si la clave existe; no llama a Claude |
| **Un error esperado es un `Check`, no una excepción** | Una comprobación rota no debe tapar las demás | `except OperationalError` y `except ProgrammingError` |
| **Cerrar lo que abres** | `comprobar` puede ejecutarse en bucle en la CI | `finally: engine.dispose()` |

La de Claude es la más corta, y la primera regla es la que más importa:

```python
def claude_check() -> health.Check:
    # Solo si está: nunca su valor, ni una llamada que gaste.
    if os.environ.get("ANTHROPIC_API_KEY"):
        return health.Check("Claude", True, "ANTHROPIC_API_KEY definida")
    return health.Check("Claude", None, "sin ANTHROPIC_API_KEY: solo con --grabacion")
```

Si el detalle fuera `os.environ["ANTHROPIC_API_KEY"]`, tu clave acabaría en la terminal, en el historial de la CI y en cualquier captura. `test_health.py` lo comprueba: define una clave falsa y verifica que no aparece en la salida.

### Probarlas sin servicios de verdad

Los tests de `test_health.py` cubren cada estado de cada comprobación:

| Comprobación | `bien` | `aviso` | `mal` |
|---|---|---|---|
| PostgreSQL | La base de los tests (semana 19) | Sin la variable | Una URL no válida; un puerto cerrado; una base sin `alembic_version` |
| MLflow | Una carpeta con un modelo registrado (semana 40) | Una carpeta vacía | Un servidor que no existe, sin reintentos |
| Claude | Clave falsa con `monkeypatch.setenv` | `monkeypatch.delenv` | — |
| contrato | El `contrato.json` del repositorio | — | Falta; no es JSON; está desactualizado |

Ninguno necesita red ni Claude: la misma idea que en las semanas 18 y 37.

## ✅ Resumen

- Los tests prueban tu código; `comprobar` prueba la máquina en la que va a funcionar.
- Quien clona tu repositorio sigue siete pasos; `comprobar` dice al final si los dio todos y, si no, cuál falta.
- Tres estados: `bien`, `aviso` (falta algo opcional, código 0) y `mal` (algo roto, código 1).
- El detalle dice dónde buscó y qué hacer, y nunca incluye un secreto.
- Una comprobación no gasta, no lanza excepciones esperadas y cierra lo que abre.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
|---|---|---|
| [02 · El contrato de tu CLI](02-el-contrato-de-tu-cli.md) | **03 · Comprobar el entorno** | [04 · Publicar una versión](04-publicar-una-version.md) |
