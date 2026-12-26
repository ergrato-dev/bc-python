# Proyecto — Observatorio, capa 41: la versión 1.0.0

> Durante 41 semanas, tu Observatorio ha estado en la 0.y.z: cada semana podías renombrar un comando o quitar una opción sin avisar a nadie. Esta semana lo conviertes en un producto que otros pueden usar en sus scripts: `contrato` guarda la superficie pública de la CLI y te dice qué versión pide cada cambio, `comprobar` le dice a quien clona tu repositorio si su máquina está lista, el `CHANGELOG.md` cuenta lo que cambia en cada versión y, con el *pull request* fusionado, publicas la `v1.0.0` en GitHub. Sin dependencias nuevas.

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Declara el uso de IA.** Tu entrega incluye un archivo `USO-IA.md`, también si no usaste IA. Sin él
> no se evalúa. Copia la [plantilla](../../../docs/plantillas/USO-IA.md) y lee la [política de uso de IA](../../../docs/uso-de-ia.md).
<!-- uso-ia:fin -->

## Qué construyes

```
$ uv run observatorio contrato
contrato.json: al día, 39 comandos, versión 1.0.0

$ uv run observatorio comprobar
Comprobaciones
┏━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Comprobación  ┃ Estado ┃ Detalle                                     ┃
┡━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ configuración │ bien   │ las variables OBSERVATORIO_* son válidas    │
│ PostgreSQL    │ bien   │ 127.0.0.1:5432, migración 0002              │
│ MLflow        │ mal    │ no responde (http://127.0.0.1:5010)         │
│ Claude        │ aviso  │ sin ANTHROPIC_API_KEY: solo con --grabacion │
│ contrato      │ bien   │ al día, versión 1.0.0                       │
└───────────────┴────────┴─────────────────────────────────────────────┘
error: 1 de 5 comprobaciones mal
```

| Pieza | Qué hace |
|---|---|
| `core/release.py` | `Version` lee, ordena y sube versiones semánticas; `compare` dice qué comandos y parámetros aparecen, desaparecen o cambian, y cuáles rompen; `kind` y `needed`, qué versión piden. Solo biblioteca estándar |
| `core/health.py` | `Check`, el resultado de una comprobación (`bien`, `aviso` o `mal`) con su detalle, y `summary`, si todo está listo. Solo biblioteca estándar |
| `contrato` | Compara la superficie de la CLI con `contrato.json`; código 1 si ha cambiado, con la versión que hace falta. `--guardar` la guarda |
| `comprobar` | La configuración, PostgreSQL, MLflow, la clave de Claude y el contrato; código 1 si alguna sale `mal` |
| `contrato.json` | La superficie pública de la versión 1: lo que prometes no romper hasta la 2.0.0 |
| `CHANGELOG.md` | Lo que cambia en cada versión, para quien usa tu Observatorio |

```
CHANGELOG.md                      # nuevo: lo escribes tú, desde tu historial
contrato.json                     # nuevo: lo genera `contrato --guardar`
compose.yaml                      # modificado: las imágenes week-42
README.md                         # modificado: la portada de la 1.0.0
src/observatorio/
├── cli.py                        # modificado: contrato y comprobar
└── core/
    ├── release.py                # nuevo: sin reexportar en core/__init__.py
    └── health.py                 # nuevo: sin reexportar en core/__init__.py
tests/
├── test_release.py               # nuevo: los tests del bootcamp de release, contrato y el registro
├── test_health.py                # nuevo: los de health y comprobar
├── test_my_release.py            # nuevo: los tuyos
├── test_delivery.py              # modificado: las imágenes week-42
├── test_notebook.py              # modificado: la imagen week-42-notebook
└── test_package.py               # modificado: la versión 1.0.0
pyproject.toml                    # modificado: la versión
uv.lock                           # modificado
```

## Dónde trabajas

En **tu repositorio** `python-<nombre>-<apellido>`, en una rama nueva `week-42`. El `starter/` trae la capa 40 resuelta: `core/safety.py`, `core/fairness.py` y los comandos `revisar` y `equidad`. **Tú** escribes `release.py`, `health.py`, los dos comandos, el `CHANGELOG.md` y la portada del `README.md`.

## Pasos

### 1. Rama de la semana

Comprueba que el *pull request* `week-41` está fusionado en `main` y que su CI está en verde. Después:

```bash
cd ~/proyectos/python-<nombre>-<apellido>
git switch main
git pull
git switch -c week-42
```

### 2. Copia los archivos nuevos

```bash
STARTER=<ruta-al-bootcamp>/bootcamp/week-42-capstone_contrato_comprobar_y_version_1_0_0/3-proyecto/starter
cp $STARTER/tests/test_release.py $STARTER/tests/test_health.py $STARTER/tests/test_my_release.py tests/
cp $STARTER/tests/test_delivery.py $STARTER/tests/test_notebook.py $STARTER/tests/test_package.py tests/
git status --short
```

- **Nuevos:**
  - `test_release.py`, con 56 tests;
  - `test_health.py`, con 21;
  - `test_my_release.py`, con un ejemplo.
- **Modificados:**
  - `test_delivery.py` y `test_notebook.py` esperan las imágenes `week-42`;
  - `test_package.py`, la versión `1.0.0`.

### 3. Tests en rojo

```bash
docker compose up -d --wait db
uv run pytest -q
```

```
E   ModuleNotFoundError: No module named 'observatorio.core.health'
E   ModuleNotFoundError: No module named 'observatorio.core.release'
E   ModuleNotFoundError: No module named 'observatorio.core.release'
!!!!!!!!!!!!!!!!!!! Interrupted: 3 errors during collection !!!!!!!!!!!!!!!!!!!!
```

Antes de seguir, lee `test_release.py` y `test_health.py`. Fíjate en:

- `OLD` y `changed()`: una superficie pequeña con `equidad` y `revisar`, y los cambios que le hacen los tests para ver qué rompe;
- `test_a_removed_option_breaks_even_if_another_form_stays`: quitar `-o` rompe aunque quede `--salida`;
- `test_str_and_parse_go_and_come_back`: Hypothesis prueba que `str` y `parse` son inversas con miles de versiones;
- `test_the_contract_of_the_repository_is_up_to_date`: el que te frena si cambias la CLI sin subir la versión;
- los tres de `CHANGELOG.md`: la versión de ahora arriba, de la más nueva a la más vieja y solo con las secciones de Keep a Changelog;
- `clean` en `test_health.py`: una carpeta temporal con el contrato al día y sin ninguna variable, para que `comprobar` vea lo que tú decidas;
- `test_comprobar_with_the_key_does_not_show_it`: la clave no aparece nunca, ni en la salida ni en los errores.

### 4. La versión y la superficie

Crea `src/observatorio/core/release.py`:

```python
"""La superficie pública de tu Observatorio y la versión que pide cada cambio.

Qué: Version lee, compara y sube versiones semánticas (MAYOR.MENOR.PARCHE). compare dice
qué comandos y parámetros de la CLI aparecen, desaparecen o cambian entre dos superficies,
y kind qué parte de la versión hay que subir por ellos.
Para qué: con la 1.0.0 prometes que los scripts de quien usa tu CLI seguirán funcionando
hasta la 2.0.0. Una promesa que solo vive en tu cabeza se rompe sin querer; el contrato la
deja en un archivo que un test compara con el código.
Impacto: solo biblioteca estándar. La CLI saca la superficie de Typer y la guarda en
contrato.json; este módulo no sabe que Typer existe.
"""

import re
from dataclasses import dataclass

# Sin ceros a la izquierda ni nada detrás: 1.0.0 sí; 01.0.0, 1.0 y 1.0.0-rc1, no.
PATTERN = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")

# Cada comando, con sus parámetros: "--brecha", "-o" o "INSTANTANEA", y si son obligatorios.
Surface = dict[str, dict[str, bool]]


@dataclass(frozen=True, order=True)
class Version:
    """Una versión MAYOR.MENOR.PARCHE; se ordenan número a número, no como texto."""

    major: int
    minor: int
    patch: int

    @classmethod
    def parse(cls, text: str) -> Version:
        found = PATTERN.fullmatch(text)
        if found is None:
            raise ValueError(f"{text!r} no es una versión MAYOR.MENOR.PARCHE")
        return cls(*map(int, found.groups()))

    def __str__(self) -> str:
        return f"{self.major}.{self.minor}.{self.patch}"

    def bump(self, kind: str) -> Version:
        """La siguiente versión: subir una parte pone a cero las de su derecha."""
        if kind == "major":
            return Version(self.major + 1, 0, 0)
        if kind == "minor":
            return Version(self.major, self.minor + 1, 0)
        return Version(self.major, self.minor, self.patch + 1)


@dataclass(frozen=True)
class Change:
    """Un cambio de la superficie: qué ("equidad --brecha"), cómo, y si rompe algo."""

    what: str
    how: str
    breaking: bool


def compare(old: Surface, new: Surface) -> tuple[Change, ...]:
    """Los cambios de `old` a `new`, en orden alfabético.

    Rompe lo que hace fallar un script que funcionaba: quitar un comando o un parámetro,
    añadir uno obligatorio a un comando que ya existía o volver obligatorio uno opcional.
    Lo demás amplía sin romper.
    """
    changes = []
    for command in old.keys() - new.keys():
        changes.append(Change(command, "quitado", True))
    for command in new.keys() - old.keys():
        changes.append(Change(command, "nuevo", False))
    for command in old.keys() & new.keys():
        before, after = old[command], new[command]
        for name in before.keys() - after.keys():
            changes.append(Change(f"{command} {name}", "quitado", True))
        for name in after.keys() - before.keys():
            required = after[name]
            how = "nuevo y obligatorio" if required else "nuevo"
            changes.append(Change(f"{command} {name}", how, required))
        for name in before.keys() & after.keys():
            if before[name] != after[name]:
                how = "ahora obligatorio" if after[name] else "ahora opcional"
                changes.append(Change(f"{command} {name}", how, after[name]))
    return tuple(sorted(changes, key=lambda change: change.what))


def kind(changes: tuple[Change, ...]) -> str | None:
    """Qué subir por estos cambios: "major" si alguno rompe, "minor" si no, None sin cambios.

    El parche no sale de aquí: arreglar un fallo no cambia la superficie."""
    if any(change.breaking for change in changes):
        return "major"
    return "minor" if changes else None


def needed(saved: Version, changes: tuple[Change, ...]) -> Version:
    """La menor versión que admite estos cambios sobre la del contrato guardado."""
    step = kind(changes)
    return saved if step is None else saved.bump(step)
```

- **`order=True`** compara las versiones campo a campo, como tuplas de enteros: `Version(1, 10, 0) > Version(1, 9, 0)`, aunque como texto `"1.10.0" < "1.9.0"`.
- **`fullmatch`, no `match`**: `match` aceptaría `1.0.0-rc1`, porque solo mira el principio.
- **`Surface`** es un alias: cada comando con sus parámetros, y si son obligatorios. `release` no sabe que Typer existe; la CLI le da la superficie ya hecha.
- **Lo que rompe** es lo que hace fallar un script que funcionaba (teoría 02, sección 2). Un comando nuevo, aunque tenga argumentos obligatorios, no rompe nada: ningún script lo usaba.
- **`sorted`** deja los cambios en el mismo orden siempre, para que la tabla de `contrato` y los tests no dependan del orden de un conjunto.

```bash
uv run pytest -q tests/test_release.py
```

```
25 failed, 31 passed in 0.68s
```

Los 31 en verde son los de `Version`, `compare`, `kind` y `needed`. Los demás necesitan la CLI y el `CHANGELOG.md`.

### 5. Las comprobaciones

Crea `src/observatorio/core/health.py`:

```python
"""Las comprobaciones del entorno: ¿está todo listo para usar el Observatorio?

Qué: Check es el resultado de una comprobación (bien, aviso o mal) con su detalle, y
summary resume una lista de ellas.
Para qué: «en mi máquina funciona» suele querer decir «en mi máquina hay un .env, un
PostgreSQL y un modelo en producción». `comprobar` lo dice antes de que falle un comando,
y quien clona tu repositorio sabe qué le falta.
Impacto: solo biblioteca estándar. Las comprobaciones de verdad (conectar, preguntar a
MLflow) están en la CLI, que es la que sabe de la configuración.
"""

from dataclasses import dataclass

STATES = {True: "bien", None: "aviso", False: "mal"}


@dataclass(frozen=True)
class Check:
    """Una comprobación. ok es None cuando falta algo opcional: avisa, pero no falla."""

    name: str
    ok: bool | None
    detail: str

    @property
    def state(self) -> str:
        return STATES[self.ok]


def summary(checks: list[Check]) -> tuple[bool, str]:
    """Si todo está listo y la frase que lo dice: los avisos no impiden estar listo."""
    bad = sum(check.ok is False for check in checks)
    warned = sum(check.ok is None for check in checks)
    if bad:
        return False, f"{bad} de {len(checks)} comprobaciones mal"
    if warned:
        return True, f"listo, con avisos ({warned})"
    return True, "listo"
```

`ok` tiene tres valores, no dos: `None` es «falta algo opcional», y `summary` lo cuenta como aviso, que no impide estar listo (teoría 03, sección 4).

```bash
uv run pytest -q tests/test_health.py
```

```
7 passed, 14 errors in 4.82s
```

Los 7 son los de `Check` y `summary`. Los 14 errores son de `clean`, que llama a `contrato --guardar` y todavía no existe.

### 6. `contrato`

En `cli.py`, importa `json` y añade `release` y `health` a los imports de `observatorio.core`. Después de `equidad`, añade la superficie, la lectura del contrato y el comando:

```python
def surface() -> release.Surface:
    """La superficie pública de la CLI: cada comando con sus opciones y argumentos, y si
    son obligatorios. Las opciones generales (--version, -v) van con el nombre del programa."""
    group = typer.main.get_group(app)
    result: release.Surface = {}
    for name, command in {"observatorio": group, **group.commands}.items():
        params: dict[str, bool] = {}
        for param in command.params:
            if param.param_type_name == "option":
                # Cada forma cuenta: quitar -o rompe los scripts que usan -o, aunque quede --salida.
                for option in (*param.opts, *param.secondary_opts):
                    params[option] = param.required
            else:
                params[param.human_readable_name] = param.required
        result[name] = params
    return result


def read_contract(path: Path) -> tuple[release.Version, release.Surface]:
    """La versión y la superficie de un contrato guardado: OSError si no se puede leer y
    ValueError si no es un contrato."""
    data = json.loads(path.read_text(encoding="utf-8"))
    commands = data.get("comandos") if isinstance(data, dict) else None
    if not isinstance(commands, dict) or not all(
        isinstance(params, dict) for params in commands.values()
    ):
        raise ValueError("le falta la superficie, en comandos")
    return release.Version.parse(str(data.get("version"))), commands


@app.command()
def contrato(
    archivo: Annotated[
        Path, typer.Option("--archivo", help="El contrato: la superficie de la CLI y su versión.")
    ] = Path("contrato.json"),
    guardar: Annotated[
        bool, typer.Option("--guardar", help="Guarda la superficie y la versión de ahora.")
    ] = False,
) -> None:
    """Compara los comandos, opciones y argumentos de la CLI con los del contrato guardado.

    Sale con código 1 si han cambiado. Si la versión de ahora basta para esos cambios,
    guárdalos con --guardar; si no, súbela antes.
    """
    current = surface()
    commands = len(current) - 1  # sin "observatorio", el programa, que no es un comando
    if guardar:
        data = {"version": __version__, "comandos": current}
        try:
            archivo.write_text(
                json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
        except OSError as problem:
            raise fail(f"no se puede escribir {archivo}: {problem.strerror}", 2) from problem
        out.print(f"{archivo.name}: {commands} comandos, versión {__version__}")
        return
    try:
        saved, old = read_contract(archivo)
    except OSError as problem:
        raise fail(f"no se puede leer {archivo}: {problem.strerror}", 2) from problem
    except ValueError as problem:
        raise fail(f"{archivo.name} no es un contrato: {problem}", 2) from problem
    changes = release.compare(old, current)
    if not changes:
        out.print(f"{archivo.name}: al día, {commands} comandos, versión {saved}")
        return
    table = Table(title="Cambios")
    table.add_column("Comando o parámetro")
    table.add_column("Cambio")
    table.add_column("¿Rompe?")
    for change in changes:
        table.add_row(change.what, change.how, "sí" if change.breaking else "no")
    out.print(table)
    minimum = release.needed(saved, changes)
    if release.Version.parse(__version__) < minimum:
        raise fail(f"la versión debe ser al menos {minimum}, y es {__version__}: súbela", 1)
    raise fail(f"cambios sin guardar ({len(changes)}): guárdalos con `contrato --guardar`", 1)
```

- **`typer.main.get_group(app)`** da el grupo de Click que Typer construye: el mismo que ejecuta `observatorio`, con sus comandos y los parámetros de cada uno. La superficie sale del código, no de una lista que se te olvide actualizar.
- **Cada forma de una opción cuenta**: `revisar -o` y `revisar --salida` son dos entradas. Un script que usa `-o` falla si quitas `-o`, aunque quede `--salida`.
- **`"observatorio"` es el programa**: sus opciones (`--version`, `-v`) también son públicas.
- **`sort_keys=True`** escribe siempre los mismos bytes con la misma superficie: un `git diff` de `contrato.json` solo enseña lo que de verdad cambió.
- **Dos códigos distintos**: 1 si el contrato no está al día (es tu decisión arreglarlo), 2 si no se puede leer o no es un contrato (es un error de uso).

Actualiza el docstring del módulo: «treinta y nueve comandos», con `contrato` y `comprobar` antes de `borrar`.

```bash
uv run pytest -q tests/test_release.py
```

Quedan en rojo cinco: los dos del contrato del repositorio y los tres de `CHANGELOG.md`. Esos van en el paso 8.

### 7. `comprobar`

Saca de `read_settings` el mensaje de la configuración no válida, para que `comprobar` diga lo mismo que el resto de comandos:

```python
def read_settings() -> Settings:
    """La configuración de OBSERVATORIO_* y .env; si no es válida, sale con código 2."""
    try:
        return Settings()
    except ValidationError as problem:
        raise fail(f"configuración no válida: {settings_problem(problem)}", 2) from None


def settings_problem(problem: ValidationError) -> str:
    """La primera variable que no es válida y por qué, sin su valor (puede ser un secreto)."""
    first = problem.errors()[0]
    return f"OBSERVATORIO_{str(first['loc'][0]).upper()}: {first['msg']}"
```

Después de `contrato`, añade las comprobaciones y el comando:

```python
def database_check(settings: Settings) -> health.Check:
    """¿Responde PostgreSQL, y con qué migración? Sin la contraseña en el detalle."""
    if settings.database_url is None:
        return health.Check("PostgreSQL", None, "sin OBSERVATORIO_DATABASE_URL")
    url = settings.database_url.get_secret_value()
    try:
        where = make_url(url)
        where.get_dialect()
    except ArgumentError:
        return health.Check("PostgreSQL", False, "OBSERVATORIO_DATABASE_URL no es válida")
    from sqlalchemy import text

    engine = make_engine(url)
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


def mlflow_check(settings: Settings) -> health.Check:
    """¿Responde MLflow, y hay un modelo en producción para `servir` y POST /predict?"""
    if settings.mlflow_uri is None:
        return health.Check("MLflow", None, "sin OBSERVATORIO_MLFLOW_URI")
    # Importar aquí: MLflow solo se carga si hay un servidor que comprobar.
    from mlflow import MlflowClient
    from mlflow.exceptions import MlflowException

    from observatorio.core import mlops

    try:
        version = mlops.champion(MlflowClient(settings.mlflow_uri))
    except MlflowException:
        return health.Check("MLflow", False, f"no responde ({settings.mlflow_uri})")
    if version is None:
        return health.Check("MLflow", None, "sin modelo en producción: ejecuta `entrenar`")
    return health.Check("MLflow", True, f"{mlops.NAME} v{version.version} en producción")


def claude_check() -> health.Check:
    """¿Hay clave de la API? Sin ella, los comandos de Claude solo repiten grabaciones."""
    # Solo si está: nunca su valor, ni una llamada que gaste.
    if os.environ.get("ANTHROPIC_API_KEY"):
        return health.Check("Claude", True, "ANTHROPIC_API_KEY definida")
    return health.Check("Claude", None, "sin ANTHROPIC_API_KEY: solo con --grabacion")


def contract_check(path: Path) -> health.Check:
    """¿Está el contrato al día con la CLI?"""
    try:
        saved, old = read_contract(path)
    except OSError:
        return health.Check("contrato", False, f"falta {path.name}: `contrato --guardar`")
    except ValueError:
        return health.Check("contrato", False, f"{path.name} no es un contrato")
    changes = release.compare(old, surface())
    if changes:
        return health.Check("contrato", False, f"cambios sin guardar ({len(changes)}): `contrato`")
    return health.Check("contrato", True, f"al día, versión {saved}")


@app.command()
def comprobar() -> None:
    """Comprueba la configuración, PostgreSQL, MLflow, la clave de Claude y el contrato.

    Sale con código 1 si alguna sale mal; lo que falta y es opcional solo avisa.
    """
    checks = [claude_check(), contract_check(Path("contrato.json"))]
    try:
        settings = Settings()
    except ValidationError as problem:
        checks.insert(0, health.Check("configuración", False, settings_problem(problem)))
    else:
        checks[:0] = [
            health.Check("configuración", True, "las variables OBSERVATORIO_* son válidas"),
            database_check(settings),
            mlflow_check(settings),
        ]
    table = Table(title="Comprobaciones")
    table.add_column("Comprobación")
    table.add_column("Estado")
    table.add_column("Detalle")
    for check in checks:
        table.add_row(check.name, check.state, check.detail)
    out.print(table)
    ready, message = health.summary(checks)
    if not ready:
        raise fail(message, 1)
    out.print(message)
```

- **Nunca el secreto en el detalle**: `database_check` escribe el servidor y el puerto, no la URL entera, que lleva la contraseña; `claude_check` dice si la clave está, nunca su valor.
- **Nunca una llamada que gaste**: `comprobar` no llama a Claude. Una comprobación que cuesta dinero cada vez que alguien la ejecuta acaba sin ejecutarse.
- **Si la configuración está mal, no se prueban PostgreSQL ni MLflow**: sus URL salen de ella.
- **MLflow se importa dentro de `mlflow_check`**, solo si hay servidor que comprobar: `comprobar` sin `OBSERVATORIO_MLFLOW_URI` no espera a que se cargue.
- **`SELECT version_num FROM alembic_version`** prueba la conexión y, de paso, que las migraciones están aplicadas: sin tablas, `ProgrammingError` y el detalle dice qué ejecutar.

```bash
uv run pytest -q tests/test_health.py
```

```
FAILED tests/test_health.py::test_comprobar_with_nothing_configured
1 failed, 20 passed
```

Solo falta la versión: el paso 8.

### 8. La versión 1.0.0, el contrato y el registro de cambios

Ejecuta la suite entera:

```bash
uv run pytest -q
```

```
FAILED tests/test_delivery.py::test_app_builds_the_test_stage
FAILED tests/test_delivery.py::test_api_builds_the_runtime_stage
FAILED tests/test_health.py::test_comprobar_with_nothing_configured
FAILED tests/test_notebook.py::test_notebook_service
FAILED tests/test_package.py::test_version_is_1_0_0
FAILED tests/test_release.py::test_the_contract_of_the_repository_is_up_to_date
FAILED tests/test_release.py::test_the_contract_of_the_repository_is_from_this_major
FAILED tests/test_release.py::test_the_changelog_starts_with_this_version
FAILED tests/test_release.py::test_the_changelog_goes_from_the_newest_version_to_the_oldest
FAILED tests/test_release.py::test_the_changelog_uses_the_sections_of_keep_a_changelog
10 failed, 1821 passed, 1 warning
```

Primero, la versión y las imágenes. En `pyproject.toml`, `version = "1.0.0"`, y `uv lock`. En `compose.yaml`, cambia `week-41` por `week-42` en las cuatro imágenes (`app`, `api`, `mlflow` y `notebook`).

Después, el contrato. Con la versión ya en 1.0.0:

```bash
uv run observatorio contrato
uv run observatorio contrato --guardar
uv run observatorio contrato
```

```
error: no se puede leer contrato.json: No such file or directory
contrato.json: 39 comandos, versión 1.0.0
contrato.json: al día, 39 comandos, versión 1.0.0
```

Abre `contrato.json` y léelo: es lo que prometes. Si ves algo que no quieres prometer (un comando de prueba, una opción que vas a quitar), este es el momento de quitarlo, antes de la 1.0.0, y volver a guardar.

Por último, el registro de cambios. Crea `CHANGELOG.md` con la 1.0.0 arriba y, debajo, al menos las versiones de las dos últimas semanas, sacadas de tu historial (`git log --oneline` y tus *pull requests*):

```markdown
# Registro de cambios

Los cambios de cada versión del Observatorio que importan a quien lo usa. El formato sigue
[Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y las versiones, [SemVer](https://semver.org/lang/es/):
desde la 1.0.0, la superficie de `contrato.json` no se rompe sin subir la versión mayor.

## [Unreleased]

## [1.0.0] - AAAA-MM-DD

### Added

- `contrato`: compara los comandos, opciones y argumentos de la CLI con los de `contrato.json`, y dice qué versión piden los cambios.
- `comprobar`: dice si la configuración, PostgreSQL, MLflow, la clave de Claude y el contrato están listos.

### Changed

- La CLI es pública: sus 39 comandos, con sus opciones y argumentos, son el contrato de la versión 1.

## [0.41.0] - AAAA-MM-DD

### Added

- `revisar`: datos personales y frases sospechosas en las notas, antes de indexarlas.
- `equidad`: el acierto del modelo del nivel etiqueta por etiqueta, y la brecha entre la mejor y la peor.

### Security

- Las notas llegan a Claude sin datos personales y escapadas: `leer-notas`, `preguntar` y `buscar_notas`.

## [0.40.0] - AAAA-MM-DD

### Added

- `entrenar`, `deriva` y `POST /predict`: el modelo del nivel registrado en MLflow, servido y vigilado.
```

Pon las fechas de verdad: la de cada *pull request* fusionado y, en la 1.0.0, la de hoy. Escribe para quien usa tu Observatorio, no para ti: «`equidad` mide el modelo etiqueta por etiqueta», no «add fairness.py». Las secciones van en inglés (`Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security`): así las deja también la traducción oficial, y así las espera el test.

```bash
uv run pytest -q
```

```
1831 passed, 1 warning
```

### 9. El ciclo entero

Con tu entorno:

```bash
uv run observatorio --version
uv run observatorio contrato; echo $?
uv run observatorio comprobar; echo $?
```

```
$ uv run observatorio --version
observatorio 1.0.0

$ uv run observatorio contrato; echo $?
contrato.json: al día, 39 comandos, versión 1.0.0
0

$ uv run observatorio comprobar; echo $?
Comprobaciones
┏━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Comprobación  ┃ Estado ┃ Detalle                                     ┃
┡━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ configuración │ bien   │ las variables OBSERVATORIO_* son válidas    │
│ PostgreSQL    │ bien   │ 127.0.0.1:5432, migración 0002              │
│ MLflow        │ mal    │ no responde (http://127.0.0.1:5010)         │
│ Claude        │ aviso  │ sin ANTHROPIC_API_KEY: solo con --grabacion │
│ contrato      │ bien   │ al día, versión 1.0.0                       │
└───────────────┴────────┴─────────────────────────────────────────────┘
error: 1 de 5 comprobaciones mal
1
```

Esa salida es la de una máquina con PostgreSQL y sin MLflow. Levántalo con `docker compose up -d --wait mlflow`, entrena con `uv run observatorio entrenar entrenamiento.csv` y vuelve a ejecutar `comprobar`: MLflow pasa a `bien` y termina en `listo, con avisos (1)` y código 0. Sin `.env` ni variables, PostgreSQL y MLflow salen como `aviso`, y también está listo: los comandos que no los usan funcionan.

Ahora rompe el contrato a propósito, para verlo funcionar. En `equidad`, cambia `typer.Option(min=0.0, ...)` de `brecha` por `typer.Option("--tolerancia", min=0.0, ...)`:

```
$ uv run observatorio contrato
Cambios
┏━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━┓
┃ Comando o parámetro  ┃ Cambio  ┃ ¿Rompe? ┃
┡━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━┩
│ equidad --brecha     │ quitado │ sí      │
│ equidad --tolerancia │ nuevo   │ no      │
└──────────────────────┴─────────┴─────────┘
error: la versión debe ser al menos 2.0.0, y es 1.0.0: súbela
```

Renombrar es quitar y añadir. En vez de eso, deja `--brecha` y añade una forma corta, `typer.Option("--brecha", "-b", min=0.0, ...)`:

```
$ uv run observatorio contrato
Cambios
┏━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━┓
┃ Comando o parámetro ┃ Cambio ┃ ¿Rompe? ┃
┡━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━┩
│ equidad -b          │ nuevo  │ no      │
└─────────────────────┴────────┴─────────┘
error: la versión debe ser al menos 1.1.0, y es 1.0.0: súbela
```

Solo añade: basta una versión menor. Deshaz el cambio con `git restore src/observatorio/cli.py` y comprueba que `contrato` vuelve a decir `al día`.

### 10. La portada

Reescribe el `README.md` del repositorio como la portada de la 1.0.0, en el orden de la teoría 05, sección 3: qué es, una imagen, instalación, uso, qué es público, IA responsable, desarrollo y licencia. La instalación, en comandos que se puedan copiar:

```markdown
## Instalación

    git clone https://github.com/<usuario>/python-<nombre>-<apellido>.git
    cd python-<nombre>-<apellido>
    uv sync
    cp .env.example .env
    docker compose up -d --wait db mlflow
    uv run alembic upgrade head
    uv run observatorio comprobar

## Qué es público

Desde la 1.0.0, los 39 comandos de la CLI, con sus opciones y argumentos, están en
[contrato.json](contrato.json): no se quitan ni se vuelven obligatorios sin pasar a la 2.0.0.
Lo que cambia en cada versión, en el [CHANGELOG.md](CHANGELOG.md).
```

Conserva las secciones de las semanas anteriores que sigan valiendo ("IA responsable", "Datos", "MLOps"...), y quita lo que ya no sea verdad.

Escribe también `demo.sh`, con los comandos de tu demostración de cinco minutos (teoría 05, sección 2) en orden, usando las grabaciones en vez de la red. Ensáyala una vez entera con `bash demo.sh`.

Haz la prueba de la teoría 05: pídele a alguien que no conozca tu proyecto que llegue a `comprobar` siguiendo solo el `README.md`, y apunta cada pregunta que te haga.

### 11. Una prueba de mutación, y tus tests

Cinco mutantes a mano. Para cada uno, cámbialo, ejecuta los tests, apunta cuál falla y deshazlo:

| # | Archivo | Cambio | ¿Qué test falla? |
|---|---|---|---|
| 1 | `release.py` | En `parse`, `PATTERN.fullmatch(text)` → `PATTERN.match(text)` | |
| 2 | `release.py` | En `bump`, `Version(self.major, self.minor + 1, 0)` → `Version(self.major, self.minor + 1, self.patch)` | |
| 3 | `release.py` | En `compare`, `Change(f"{command} {name}", how, required)` → `Change(f"{command} {name}", how, False)` | |
| 4 | `health.py` | En `summary`, `check.ok is False` → `not check.ok` | |
| 5 | `cli.py` | En `surface`, `(*param.opts, *param.secondary_opts)` → `param.opts` | |

El bootcamp probó 29 mutantes en `release.py`, `health.py` y `cli.py`, y murieron todos.

Responde en el *pull request*:

1. El mutante 4 parece inofensivo: `not check.ok` también es `True` cuando `ok` es `False`. ¿Qué otro valor de `ok` lo hace `True`, y qué cambia entonces en lo que dice `comprobar` de una máquina sin `.env`?
2. El mutante 5 deja de contar `--no-grabar`. ¿Qué cambio en tu CLI dejaría pasar `contrato` sin avisar, y qué script de quien usa tu Observatorio rompería?

Después, escribe al menos **6 tests** en `tests/test_my_release.py` con tu CLI y tu dominio: un comando de tu dominio que desaparece, una opción corta que se queda sin su forma larga, un argumento que pasa a tener valor por defecto, la versión que pide cada caso desde una 1.x.y con parche, una comprobación que en tu máquina avisa... Mira cada uno fallar con un mutante antes de darlo por bueno.

### 12. Pull request y publicación

```bash
git add -A
git commit -m "feat!: release 1.0.0 with the CLI contract and environment checks"
git push -u origin week-42
gh pr create --base main --title "Semana 42: Observatorio 1.0.0" --body-file pr.md
```

El `!` de `feat!:` dice que este commit fija la superficie pública: es el paso a la versión mayor 1 (teoría 04, sección 2).

En `pr.md`: las salidas de la verificación, una salida de `contrato` y otra de `comprobar` con tu lectura, la tabla de mutantes con tus dos respuestas y las preguntas que te hizo quien probó tu `README.md`.

Con el *pull request* fusionado y la CI en verde, publica (teoría 04, sección 3):

```bash
git switch main && git pull
uv run observatorio contrato
uv run observatorio --version
git tag -a v1.0.0 -m "Observatorio 1.0.0"
git push origin v1.0.0
uv build
awk '/^## \[/{n++} n==2' CHANGELOG.md | tail -n +2 > notas.md
gh release create v1.0.0 dist/* --title "Observatorio 1.0.0" --notes-file notas.md
```

```
Building source distribution...
Building wheel from source distribution...
Successfully built dist/observatorio-1.0.0.tar.gz
Successfully built dist/observatorio-1.0.0-py3-none-any.whl
```

`uv build` deja en `dist/` su propio `.gitignore`, como en la semana 8, y `notas.md` es temporal: ninguno va a Git. Abre la página de la *release* en GitHub y comprueba que tiene las notas de la 1.0.0 y los dos archivos.

## 🧯 Si algo sale mal

| Síntoma | Qué hacer |
|---|---|
| `ModuleNotFoundError: No module named 'observatorio.core.release'` | Te falta `src/observatorio/core/release.py`, o lo has llamado de otra forma |
| `test_the_contract_of_the_repository_is_up_to_date` falla | Has cambiado la CLI después de guardar el contrato: ejecuta `contrato`, sube la versión si lo pide y guarda con `contrato --guardar` |
| `test_the_contract_of_the_repository_is_from_this_major` falla | Guardaste el contrato con la versión 0.41.0: sube a 1.0.0 en `pyproject.toml`, `uv lock`, y vuelve a guardar |
| `contrato` dice `la versión debe ser al menos 1.1.0, y es 1.0.0` sin que hayas cambiado nada | Tienes un comando nuevo de una rama vieja, o `contrato.json` es de otra copia del proyecto: `git diff contrato.json` |
| `contrato.json no es un contrato: Expecting value` | El archivo está vacío o a medias: bórralo y vuelve a guardar con `contrato --guardar` |
| `test_the_changelog_starts_with_this_version` falla | El primer encabezado de versión no es `## [1.0.0] - AAAA-MM-DD`: revisa los corchetes, los espacios y el guion |
| `test_the_changelog_uses_the_sections_of_keep_a_changelog` falla | Tienes una sección en español (`### Añadido`) o inventada: usa solo `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed` y `Security` |
| `comprobar` dice `PostgreSQL mal: sin tablas` | Falta `uv run alembic upgrade head` |
| `comprobar` escribe una línea `INFO mlflow.agent.hint: Load the ...` antes de la tabla | Es un aviso de MLflow al importarse, no de tu código. Quítalo con `export MLFLOW_DISABLE_AGENT_HINT=1` |
| `gh release create` dice `tag v1.0.0 exists` | Ya la creaste: no muevas una etiqueta publicada. Si la release está mal, edítala con `gh release edit`; si el código está mal, publica una 1.0.1 |

## Entrega

- [ ] Rama `week-42` con todos los tests en verde (al menos 1836), en tu máquina, en Docker y en la CI
- [ ] `core/release.py` y `core/health.py`, solo biblioteca estándar y sin reexportar
- [ ] `contrato` y `comprobar` con sus códigos de salida, sin secretos en la salida
- [ ] `contrato.json` al día, de la versión 1.0.0, y `CHANGELOG.md` con al menos tres versiones
- [ ] Al menos 6 tests en `tests/test_my_release.py`
- [ ] Imágenes `week-42` y versión `1.0.0`
- [ ] README como portada de la 1.0.0, y `demo.sh` ensayado
- [ ] Pull request con las salidas, tu lectura, la tabla de mutantes y las preguntas de tu prueba del README
- [ ] Etiqueta `v1.0.0` y *release* de GitHub con las notas y los artefactos

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Ejercicio 04 · Notas de versión](../2-practicas/ejercicio-04-notas-de-version/README.md) | **Proyecto · Observatorio, capa 41** | [Webgrafía](../4-recursos/webgrafia/README.md) |
