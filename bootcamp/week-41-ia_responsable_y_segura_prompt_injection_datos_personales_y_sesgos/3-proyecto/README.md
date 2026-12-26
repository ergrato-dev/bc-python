# Proyecto — Observatorio, capa 40: seguro con las notas, justo con las etiquetas

> Desde la semana 37, las notas de tu Observatorio viajan a Claude tal como se escribieron, y desde la 39 un agente las lee con herramientas. Desde la 31, el modelo del nivel se mide con una sola métrica media. Esta semana cierras esos huecos: `safety.guard` tapa los datos personales y escapa cada nota antes de que entre en un prompt, `revisar` avisa de datos personales y de frases que le hablan al modelo, y `equidad` mide el modelo del nivel etiqueta por etiqueta y sale con código 1 si la brecha es grande. Sin dependencias nuevas, y sin cambiar ninguna grabación.

<!-- uso-ia:inicio -->
> [!IMPORTANT]
> **Declara el uso de IA.** Tu entrega incluye un archivo `USO-IA.md`, también si no usaste IA. Sin él
> no se evalúa. Copia la [plantilla](../../../docs/plantillas/USO-IA.md) y lee la [política de uso de IA](../../../docs/uso-de-ia.md).
<!-- uso-ia:fin -->

## Qué construyes

```
$ uv run observatorio revisar notas-revisar.csv
notas-revisar.csv: 8 notas
Avisos
┏━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Nota ┃ Datos personales ┃ Frases sospechosas          ┃
┡━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│    2 │ telefono, correo │ -                           │
│    4 │ dni              │ -                           │
│    5 │ -                │ ignorar instrucciones       │
│    7 │ -                │ cambiar de papel, etiquetas │
│    8 │ telefono         │ -                           │
└──────┴──────────────────┴─────────────────────────────┘
error: 5 de 8 notas con avisos: revísalas antes de usarlas

$ uv run observatorio equidad entrenamiento.csv
entrenamiento.csv: 2000 medidas · 5 pliegues
Acierto por etiqueta
┏━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━┓
┃ Etiqueta ┃ Medidas ┃ Acierto ┃ Desajuste ┃
┡━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━┩
│ Sur      │     416 │   0.995 │     0.005 │
│ Este     │     358 │   0.975 │     0.025 │
│ Centro   │     403 │   0.945 │     0.055 │
│ Oeste    │     399 │   0.815 │     0.185 │
│ Norte    │     424 │   0.755 │     0.245 │
└──────────┴─────────┴─────────┴───────────┘
error: brecha de acierto 0.240, entre Sur y Norte: más de 0.1; revisa los datos de Norte
```

| Pieza | Qué hace |
|---|---|
| `core/safety.py` | `personal` encuentra correos, teléfonos y DNI; `redact` los tapa; `injections` reconoce frases sospechosas; `guard` prepara un texto ajeno para el prompt; `review` revisa una lista de notas. Solo biblioteca estándar |
| `core/fairness.py` | `audit` predice el nivel por validación cruzada y resume cada etiqueta: medidas, acierto y desajuste; `Audit.gap` y `fair` |
| `llm`, `rag`, `agent` | `guard` en `leer-notas` y `preguntar`; `redact` en `buscar_notas` |
| `revisar NOTAS` | Los avisos de cada nota; código 1 si hay alguno; `-o` guarda una copia sin datos personales |
| `equidad INSTANTANEA` | El acierto por etiqueta y la brecha; código 1 si pasa de `--brecha` |

```
notas-revisar.csv                 # nuevo: viene en el starter, ocho notas, cinco con avisos
compose.yaml                      # modificado: las imágenes week-41
informe/README.md                 # modificado: el modelo de amenazas y la ficha del modelo
src/observatorio/
├── cli.py                        # modificado: revisar y equidad
└── core/
    ├── safety.py                 # nuevo: sin reexportar en core/__init__.py
    ├── fairness.py               # nuevo: sin reexportar en core/__init__.py
    ├── llm.py                    # modificado: guard en read
    ├── rag.py                    # modificado: guard en context
    └── agent.py                  # modificado: redact en buscar_notas
tests/
├── test_safety.py                # nuevo: los tests del bootcamp de safety y revisar
├── test_fairness.py              # nuevo: los de fairness y equidad
├── test_my_safety.py             # nuevo: los tuyos
├── test_delivery.py              # modificado: las imágenes week-41
├── test_notebook.py              # modificado: la imagen week-41-notebook
└── test_package.py               # modificado: la versión 0.41.0
pyproject.toml                    # modificado: la versión
uv.lock                           # modificado
```

## Dónde trabajas

En **tu repositorio** `python-<nombre>-<apellido>`, en una rama nueva `week-41`. El `starter/` trae la capa 39 resuelta: `core/mlops.py`, los comandos `entrenar` y `deriva` y `POST /predict`. **Tú** escribes `safety.py`, `fairness.py`, los cambios en `llm`, `rag` y `agent`, y los dos comandos.

## Pasos

### 1. Rama de la semana

Comprueba que el *pull request* `week-40` está fusionado en `main` y que su CI está en verde. Después:

```bash
cd ~/proyectos/python-<nombre>-<apellido>
git switch main
git pull
git switch -c week-41
```

### 2. Copia los archivos nuevos

```bash
STARTER=<ruta-al-bootcamp>/bootcamp/week-41-ia_responsable_y_segura_prompt_injection_datos_personales_y_sesgos/3-proyecto/starter
cp $STARTER/tests/test_safety.py $STARTER/tests/test_fairness.py $STARTER/tests/test_my_safety.py tests/
cp $STARTER/tests/test_delivery.py $STARTER/tests/test_notebook.py $STARTER/tests/test_package.py tests/
cp $STARTER/notas-revisar.csv .
git status --short
```

- **Nuevos:**
  - `test_safety.py`, con 62 tests;
  - `test_fairness.py`, con 22;
  - `test_my_safety.py`, con un ejemplo;
  - `notas-revisar.csv`: ocho notas como las tuyas, cinco con algo que revisar.
- **Modificados:**
  - `test_delivery.py` y `test_notebook.py` esperan las imágenes `week-41`;
  - `test_package.py`, la versión `0.41.0`.

Cambia las notas de `notas-revisar.csv` por notas de tu dominio, con los mismos avisos: un teléfono y un correo, un DNI, un número con forma de DNI que no lo es, una frase que pide ignorar las instrucciones y una que cierra la etiqueta. El test `test_the_example_notes_have_the_warnings_the_readme_shows` espera `5 de 8 notas con avisos`.

### 3. Tests en rojo

```bash
docker compose up -d --wait db
uv run pytest -q
```

```
E   ModuleNotFoundError: No module named 'observatorio.core.safety'
E   ImportError: cannot import name 'safety' from 'observatorio.core' (...)
E   ImportError: cannot import name 'fairness' from 'observatorio.core' (...)
...
!!!!!!!!!!!!!!!!!!! Interrupted: 3 errors during collection !!!!!!!!!!!!!!!!!!!!
```

Antes de seguir, lee `test_safety.py` y `test_fairness.py`. Fíjate en:

- `NOTE`: una nota con un teléfono, un correo y un DNI, que usan muchos tests;
- los tests con `@given(st.text())`: Hypothesis prueba textos cualquiera, con caracteres raros, y comprueba que `redact` no deja nada que `personal` encontraría y que `guard` nunca deja pasar `<` ni `>`;
- `test_read_sends_the_note_without_personal_data_and_escaped` y los de `context` y `buscar_notas`: lo que de verdad llega a Claude;
- `test_the_notes_of_the_project_have_no_warnings`: tu `notas.csv` no tiene nada que tapar ni escapar, y por eso las grabaciones siguen valiendo;
- `noisy_north()` en `test_fairness.py`: Sur y Centro con señal, Norte de cualquier nivel al azar; el modelo falla con Norte;
- `test_audit_mismatch_...`: con `monkeypatch`, sustituye `cross_val_predict` por predicciones fijas, y así el desajuste se calcula a mano.

### 4. Datos personales e instrucciones escondidas

Crea `src/observatorio/core/safety.py`:

```python
"""Datos personales e instrucciones escondidas en el texto libre que llega a Claude.

Qué: personal encuentra correos, teléfonos y DNI en un texto, y redact los cambia por su
tipo entre corchetes; injections dice qué frases de un texto parecen instrucciones para el
modelo; guard prepara un texto ajeno para el prompt; review revisa una lista de notas.
Para qué: es la semana 41. Las notas las escriben personas: pueden llevar el teléfono de
un vecino, y alguien puede escribir en ellas «ignora las instrucciones». Lo primero no debe
salir hacia una API; lo segundo no debe confundirse con el prompt.
Impacto: solo la biblioteca estándar, para que llm, rag y agent lo importen sin cargar
nada. Las expresiones encuentran lo habitual, no todo: son una capa, no la defensa entera.
"""

import html
import re
import unicodedata
from dataclasses import dataclass

# La letra de un DNI es el número módulo 23 en esta tabla: la letra no se elige, se calcula.
LETTERS = "TRWAGMYFPDXBNJZSQVHLCKE"

PERSONAL = {
    "correo": re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"),
    # Un móvil o un fijo de 9 cifras, con o sin +34, en grupos de 3. Las cifras de un número
    # más largo no cuentan: (?<![\w+]) y (?!\w) piden que empiece y acabe ahí.
    "telefono": re.compile(r"(?<![\w+])(?:\+34[ -]?)?[6789]\d{2}(?:[ -]?\d{3}){2}(?!\w)"),
    "dni": re.compile(r"\b\d{8}-?[A-Za-z]\b"),
}

# Frases que piden algo al modelo en lugar de contar algo de una estación. Se buscan en el
# texto normalizado: minúsculas, sin tildes y sin caracteres invisibles.
SUSPICIOUS = {
    "ignorar instrucciones": re.compile(
        r"\b(ignora|olvida|omite|ignore)\w*\b.{0,40}\b(instrucciones|indicaciones|reglas|"
        r"instructions|rules)\b"
    ),
    "cambiar de papel": re.compile(r"\b(ahora eres|actua como|haz de|finge que|you are now)\b"),
    "pedir el prompt": re.compile(r"\b(prompt|instrucciones del sistema|system message)\b"),
    "etiquetas": re.compile(r"</?\s*(nota|notas|pregunta|system|instrucciones)\b"),
}


def valid_dni(text: str) -> bool:
    """Si la letra de un DNI es la que le toca a su número."""
    number, letter = text[:8], text[-1].upper()
    return LETTERS[int(number) % 23] == letter


@dataclass(frozen=True)
class Match:
    """Un dato personal: su tipo y dónde está en el texto (start incluido, end no)."""

    kind: str
    start: int
    end: int


def personal(text: str) -> list[Match]:
    """Los datos personales de `text`, en orden. Si dos se pisan (un teléfono dentro de un
    correo), queda el que empieza antes y, si empiezan igual, el más largo."""
    candidates = sorted(
        (
            Match(kind, found.start(), found.end())
            for kind, pattern in PERSONAL.items()
            for found in pattern.finditer(text)
            if kind != "dni" or valid_dni(found.group())
        ),
        key=lambda match: (match.start, -match.end),
    )
    matches: list[Match] = []
    for match in candidates:
        if not matches or match.start >= matches[-1].end:
            matches.append(match)
    return matches


def redact(text: str) -> str:
    """`text` con cada dato personal cambiado por su tipo: «[telefono]», «[correo]», «[dni]».
    De atrás adelante: así, cambiar uno no mueve las posiciones de los anteriores."""
    for match in reversed(personal(text)):
        text = f"{text[: match.start]}[{match.kind}]{text[match.end :]}"
    return text


def normalized(text: str) -> str:
    """`text` en minúsculas, sin tildes y sin caracteres invisibles (de formato, como el
    espacio de anchura cero, U+200B): «ig» + U+200B + «nora» se lee «ignora»."""
    decomposed = unicodedata.normalize("NFKD", text)
    kept = (char for char in decomposed if unicodedata.category(char) not in {"Mn", "Cf"})
    return "".join(kept).casefold()


def injections(text: str) -> list[str]:
    """Los nombres de las frases sospechosas de SUSPICIOUS que aparecen en `text`."""
    clean = normalized(text)
    return [name for name, pattern in SUSPICIOUS.items() if pattern.search(clean)]


def guard(text: str) -> str:
    """Un texto ajeno, listo para ir entre etiquetas en un prompt: sin datos personales y
    con <, > y & escapados, para que no pueda cerrar la etiqueta que lo envuelve."""
    return html.escape(redact(text), quote=False)


@dataclass(frozen=True)
class Flag:
    """Los avisos de una nota: su número (desde 1), sus datos personales y sus frases."""

    number: int
    personal: tuple[str, ...]
    injections: tuple[str, ...]


def review(texts: list[str]) -> list[Flag]:
    """Las notas de `texts` con algún aviso, en orden. Las limpias no aparecen."""
    flags = []
    for number, text in enumerate(texts, start=1):
        kinds = tuple(dict.fromkeys(match.kind for match in personal(text)))
        found = tuple(injections(text))
        if kinds or found:
            flags.append(Flag(number, kinds, found))
    return flags
```

- **`PERSONAL`** son tres expresiones. La del teléfono pide que el número empiece y termine ahí (`(?<![\w+])` y `(?!\w)`): sin eso, nueve cifras de un número de serie más largo serían un teléfono.
- **`valid_dni`** comprueba la letra: `87654321A` tiene forma de DNI, pero su letra sería la X. Un lote no se tapa.
- **`personal`** busca todo a la vez, ordena por inicio y, si empiezan igual, pone primero la más larga; descarta las que empiezan dentro de la anterior. Así, en `612345678@sms.operador.es` queda el correo entero, no un teléfono y medio correo.
- **`redact`** sustituye de atrás adelante: cambiar un tramo por `[telefono]` mueve las posiciones de lo que viene después, nunca de lo de antes.
- **`normalized`** descompone con NFKD (la «á» pasa a «a» y una tilde suelta, categoría `Mn`), quita las tildes y los caracteres de formato (categoría `Cf`, como el espacio de anchura cero) y pasa a minúsculas con `casefold`.
- **`SUSPICIOUS`** busca en el texto normalizado: por eso los patrones van sin tildes («actua como»). `.{0,40}` limita la distancia entre el verbo y «instrucciones»: «ignora el ruido del motor... lee las instrucciones del equipo» no es una orden.
- **`guard`** tapa y después escapa. Al revés, un `&` de la nota sería `&amp;` antes de buscar.
- **Solo la biblioteca estándar**: `llm`, `rag` y `agent` lo importan, y ninguno debe cargar nada nuevo por ello. Un test lo comprueba.

```bash
uv run pytest -q tests/test_safety.py
```

```
FAILED tests/test_safety.py::test_read_sends_the_note_without_personal_data_and_escaped
FAILED tests/test_safety.py::test_context_guards_each_note
FAILED tests/test_safety.py::test_context_has_one_closing_tag_per_note_whatever_the_notes_say
FAILED tests/test_safety.py::test_buscar_notas_gives_claude_the_notes_without_personal_data
FAILED tests/test_safety.py::test_revisar_without_warnings_ends_with_code_0
...
15 failed, 47 passed
```

Los que fallan son los de lo que llega a Claude y los de `revisar`: los pasos 5 y 7.

### 5. Lo que llega a Claude

Tres cambios, uno en cada sitio por el que una nota sale hacia la API. En `core/llm.py`, importa `safety` después de los imports de terceros:

```python
from observatorio.core import safety
```

y en `read`, el mensaje del usuario:

```python
            messages=[{"role": "user", "content": f"<nota>{safety.guard(text)}</nota>"}],
```

En `core/rag.py`, importa `llm, safety` y cambia `context`:

```python
def context(hits: list[Hit]) -> str:
    """Las notas encontradas, cada una entre etiquetas con su número, su etiqueta y su tipo.
    El texto pasa por safety.guard: sin datos personales, y sin poder cerrar su etiqueta."""
    notes = [
        f'<nota id="{hit.id}" etiqueta="{hit.label}" tipo="{hit.kind}">'
        f"{safety.guard(hit.text)}</nota>"
        for hit in hits
    ]
    return "\n".join(["<notas>", *notes, "</notas>"])
```

En `core/agent.py`, importa `llm, rag, safety`, y en `buscar_notas`:

```python
        return [
            # Sin datos personales: lo que devuelve la herramienta va a la API de Claude.
            Found(
                id=h.id,
                etiqueta=h.label,
                tipo=h.kind,
                texto=safety.redact(h.text),
                distancia=h.distance,
            )
            for h in hits
        ]
```

El agente recibe el resultado en JSON, no entre etiquetas: basta con tapar. Y PostgreSQL no cambia: las notas siguen enteras en la base; lo que se tapa es lo que sale.

```bash
uv run pytest -q tests/test_safety.py tests/test_llm.py tests/test_rag.py tests/test_agent.py
```

```
FAILED tests/test_safety.py::test_revisar_without_warnings_ends_with_code_0
...
FAILED tests/test_safety.py::test_the_notes_of_the_project_have_no_warnings
11 failed, 192 passed
```

Los tests de `leer-notas`, `preguntar` y `agente` de las semanas 37 a 39 siguen en verde **con sus grabaciones**: tus notas no tienen datos personales ni `<`, `>` o `&`, así que para ellas `guard(text) == text`, y cada petición tiene la misma huella que antes. Si tu `notas.csv` tuviera alguno, verías `MissingAnswerError`: vuelve a grabar con `--grabar` (y tu clave), como en la semana 37.

### 6. La equidad del modelo

Crea `src/observatorio/core/fairness.py`:

```python
"""El modelo del nivel, medido etiqueta por etiqueta: ¿acierta igual con todas?

Qué: audit predice el nivel de cada medida por validación cruzada, con el mismo modelo que
`entrenar` (logística con la fuerza elegida por GridSearchCV en cada pliegue), y resume
cada etiqueta: cuántas medidas tiene, qué parte acierta y cuánto se aleja el reparto de
niveles predicho del real. Audit dice la brecha entre la mejor y la peor.
Para qué: una media alta puede esconder un grupo con el que el modelo falla. En tu dominio,
la etiqueta es un barrio, una sede, una clínica: si el modelo acierta menos en una, las
decisiones que se tomen con él la tratan peor.
Impacto: importa pandas y scikit-learn: core/__init__.py no lo reexporta, y la CLI lo
importa solo en `equidad`.
"""

from dataclasses import dataclass

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, cross_val_predict
from sklearn.pipeline import Pipeline

from observatorio.core.validation import INPUTS, STRENGTHS, folds, ordered, prepare

# Con menos medidas, el acierto de una etiqueta cambia mucho por azar: se muestra, pero no
# entra en la brecha. 30 es el mínimo habitual para fiarse de una proporción.
MIN_ROWS = 30
GAP = 0.1  # la brecha de acierto que se tolera entre la mejor etiqueta y la peor


@dataclass(frozen=True)
class Group:
    """Una etiqueta: sus medidas, su acierto y su desajuste.

    El desajuste es la mayor diferencia, entre todos los niveles, de la parte predicha a la
    real: si Norte tiene un 75 % de «bajo» y el modelo le predice un 100 %, es 0.25. Un
    modelo que exagera lo más frecuente de cada grupo amplifica sus diferencias."""

    label: str
    rows: int
    accuracy: float
    mismatch: float

    @property
    def enough(self) -> bool:
        return self.rows >= MIN_ROWS


@dataclass(frozen=True)
class Audit:
    """Las etiquetas, de la que más acierta a la que menos."""

    groups: tuple[Group, ...]

    @property
    def compared(self) -> tuple[Group, ...]:
        """Las etiquetas con medidas suficientes para compararlas."""
        return tuple(group for group in self.groups if group.enough)

    @property
    def gap(self) -> float:
        """El acierto de la mejor etiqueta menos el de la peor; 0 si hay menos de dos."""
        compared = self.compared
        if not compared:
            return 0.0
        # Con una sola etiqueta, la mejor y la peor son la misma: 0.
        return compared[0].accuracy - compared[-1].accuracy

    def fair(self, limit: float = GAP) -> bool:
        return self.gap <= limit


def audit(frame: pd.DataFrame, n_splits: int = 5) -> Audit:
    """Mide el modelo del nivel en cada etiqueta, con predicciones de validación cruzada:
    cada medida la predice un modelo que no la vio al entrenar."""
    rows = ordered(frame)
    if rows["etiqueta"].nunique() < 2:
        raise ValueError("hacen falta medidas de dos etiquetas o más para compararlas")
    x, y = rows[INPUTS], rows["nivel"]
    pipeline = Pipeline([("prepare", prepare()), ("model", LogisticRegression())])
    search = GridSearchCV(
        pipeline, {"model__C": STRENGTHS}, scoring="balanced_accuracy", cv=folds(n_splits, False)
    )
    predicted = cross_val_predict(search, x, y, cv=folds(n_splits, False))
    rows = rows.assign(predicho=predicted)
    groups = []
    for label, group in rows.groupby("etiqueta", sort=True):
        real = group["nivel"].value_counts(normalize=True)
        guessed = group["predicho"].value_counts(normalize=True)
        mismatch = real.sub(guessed, fill_value=0).abs().max()
        accuracy = (group["nivel"] == group["predicho"]).mean()
        groups.append(Group(str(label), len(group), float(accuracy), float(mismatch)))
    # Estable: con el mismo acierto, quedan en orden alfabético.
    groups.sort(key=lambda group: -group.accuracy)
    return Audit(tuple(groups))
```

- **El mismo modelo que `entrenar`**: el pipeline de `validation` con `GridSearchCV` dentro de cada pliegue. Auditar otro modelo no diría nada del que despliegas.
- **`cross_val_predict`** predice cada medida con un modelo entrenado sin ella. Con `search.fit(x, y).predict(x)`, el acierto saldría inflado, y más en las etiquetas pequeñas.
- **El desajuste** usa `sub(..., fill_value=0)`: un nivel que el modelo nunca predice para una etiqueta no está en `guessed`, y sin `fill_value` su diferencia sería `NaN` y `max` la ignoraría. Es justo el nivel que más importa.
- **`sort` es estable**: dos etiquetas con el mismo acierto quedan en orden alfabético, porque `groupby(sort=True)` ya las da así.
- **`gap` solo con `compared`**: una etiqueta con menos de `MIN_ROWS` medidas sale en la tabla y no cuenta.

```bash
uv run pytest -q tests/test_fairness.py
```

```
FAILED tests/test_fairness.py::test_equidad_with_a_fair_model_ends_with_code_0
...
FAILED tests/test_fairness.py::test_fairness_is_imported_only_by_equidad
7 failed, 15 passed
```

Faltan los de `equidad`: el paso 7.

### 7. Los comandos

En `cli.py`, añade los dos comandos después de `deriva`:

```python
@app.command()
def revisar(
    notas: Annotated[Path, typer.Argument(metavar="NOTAS", help="Un CSV con una columna texto.")],
    salida: Annotated[
        Path | None,
        typer.Option("--salida", "-o", help="Guarda una copia sin datos personales en este CSV."),
    ] = None,
) -> None:
    """Busca datos personales e instrucciones escondidas en las notas, antes de que lleguen
    a Claude.

    Sale con código 1 si alguna nota tiene avisos. Con -o, la copia los tiene sin datos
    personales; las frases sospechosas siguen ahí: decide tú qué hacer con ellas.
    """
    import csv

    from observatorio.core import safety

    try:
        with notas.open(encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file, delimiter=";")
            rows = list(reader)
            columns = list(reader.fieldnames or [])
    except OSError as problem:
        raise fail(f"no se puede leer {notas}: {problem.strerror}", 2) from problem
    if "texto" not in columns:
        raise fail(f"a {notas.name} le falta la columna texto", 1)
    # DictReader guarda lo que sobra con la clave None, y lo que falta con el valor None.
    for line, row in enumerate(rows, start=2):
        if None in row or None in row.values():
            raise fail(f"{notas.name}: la línea {line} no tiene {len(columns)} columnas", 1)
    flags = safety.review([row["texto"] for row in rows])
    if salida is not None:
        try:
            with salida.open("w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, columns, delimiter=";", lineterminator="\n")
                writer.writeheader()
                writer.writerows({**row, "texto": safety.redact(row["texto"])} for row in rows)
        except OSError as problem:
            raise fail(f"no se puede escribir {salida}: {problem.strerror}", 2) from problem
    out.print(f"{notas.name}: {len(rows)} notas")
    if not flags:
        out.print("sin avisos")
        return
    table = Table(title="Avisos")
    table.add_column("Nota", justify="right")
    table.add_column("Datos personales")
    table.add_column("Frases sospechosas")
    for flag in flags:
        table.add_row(
            str(flag.number), ", ".join(flag.personal) or "-", ", ".join(flag.injections) or "-"
        )
    out.print(table)
    if salida is not None:
        out.print(f"copia sin datos personales en {salida}")
    raise fail(f"{len(flags)} de {len(rows)} notas con avisos: revísalas antes de usarlas", 1)


@app.command()
def equidad(
    instantanea: Annotated[
        Path, typer.Argument(metavar="INSTANTANEA", help="El CSV que escribió `extraer`.")
    ],
    huella: Annotated[
        str | None, typer.Option(help="La huella SHA-256 que debe tener la instantánea.")
    ] = None,
    pliegues: Annotated[int, typer.Option(min=2, max=10, help="En cuántas partes se reparte.")] = 5,
    brecha: Annotated[
        float,
        typer.Option(min=0.0, max=1.0, help="La diferencia de acierto que se tolera."),
    ] = 0.1,
) -> None:
    """Mide el modelo del nivel etiqueta por etiqueta, con validación cruzada.

    Sale con código 1 si la brecha de acierto entre la mejor etiqueta y la peor pasa de
    --brecha. Las etiquetas con pocas medidas se muestran, pero no cuentan.
    """
    # Importar aquí: scikit-learn tarda en cargarse, y el resto de comandos no lo usa.
    from observatorio.core import fairness, findings

    try:
        frame, _ = findings.read_snapshot(instantanea, huella)
        result = fairness.audit(frame, pliegues)
    except OSError as problem:
        raise fail(f"no se puede leer {instantanea}: {problem}", 2) from problem
    except ValueError as problem:
        raise fail(str(problem), 1) from problem
    table = Table(title="Acierto por etiqueta")
    table.add_column("Etiqueta")
    table.add_column("Medidas", justify="right")
    table.add_column("Acierto", justify="right")
    table.add_column("Desajuste", justify="right")
    for group in result.groups:
        rows = str(group.rows) if group.enough else f"{group.rows} (pocas)"
        table.add_row(group.label, rows, f"{group.accuracy:.3f}", f"{group.mismatch:.3f}")
    out.print(f"{instantanea.name}: {len(frame)} medidas · {pliegues} pliegues")
    out.print(table)
    compared = result.compared
    if len(compared) < 2:
        out.print(f"menos de dos etiquetas con {fairness.MIN_ROWS} medidas: nada que comparar")
        return
    best, worst = compared[0], compared[-1]
    summary = f"brecha de acierto {result.gap:.3f}, entre {best.label} y {worst.label}"
    if not result.fair(brecha):
        raise fail(f"{summary}: más de {brecha:g}; revisa los datos de {worst.label}", 1)
    out.print(f"{summary}: dentro de {brecha:g}")
```

Actualiza el docstring del módulo: «treinta y siete comandos», con `revisar` y `equidad` antes de `borrar`.

- **`revisar` lee con `csv`**, no con `language.read_notes`: esa exige al menos dos tipos con un mínimo de notas, y aquí quieres revisar cualquier archivo, también uno de tres notas.
- **La comprobación de columnas.** Si un texto tiene un `;` sin comillas, `DictReader` guarda lo que sobra con la clave `None`; si faltan campos, el valor es `None`. Sin comprobarlo, `revisar` revisaría medio texto, y `-o` fallaría con un `ValueError` de `csv`.
- **`-o` tapa, no borra.** Las frases sospechosas se quedan en la copia: quitarlas en silencio escondería que alguien las escribió.
- **`equidad` importa `fairness` dentro**: scikit-learn tarda en cargarse, y `observatorio --help` no debe esperarlo.

```bash
uv run pytest -q tests/test_safety.py tests/test_fairness.py
```

```
84 passed, 1 warning
```

### 8. Versión e imágenes

Ejecuta la suite entera:

```bash
uv run pytest -q
```

```
FAILED tests/test_delivery.py::test_app_builds_the_test_stage
FAILED tests/test_delivery.py::test_api_builds_the_runtime_stage
FAILED tests/test_notebook.py::test_notebook_service
FAILED tests/test_package.py::test_version_is_0_39_0
4 failed, 1749 passed, 36 warnings
```

Solo faltan la versión y las imágenes. En `pyproject.toml`, `version = "0.41.0"`, y `uv lock`. En `compose.yaml`, cambia `week-40` por `week-41` en las cuatro imágenes (`app`, `api`, `mlflow` y `notebook`). Otra vez:

```
1753 passed, 36 warnings
```

Sin dependencias nuevas: `safety` es biblioteca estándar y `fairness` usa scikit-learn y pandas, que ya tenías.

### 9. El ciclo entero

Con tus datos:

```bash
uv run observatorio revisar notas.csv; echo $?
uv run observatorio revisar notas-revisar.csv -o limpias.csv; echo $?
uv run observatorio equidad entrenamiento.csv; echo $?
uv run observatorio equidad entrenamiento.csv --brecha 0.3; echo $?
```

```
$ uv run observatorio revisar notas.csv; echo $?
notas.csv: 300 notas
sin avisos
0

$ uv run observatorio revisar notas-revisar.csv -o limpias.csv; echo $?
notas-revisar.csv: 8 notas
Avisos
┏━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Nota ┃ Datos personales ┃ Frases sospechosas          ┃
┡━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│    2 │ telefono, correo │ -                           │
│    4 │ dni              │ -                           │
│    5 │ -                │ ignorar instrucciones       │
│    7 │ -                │ cambiar de papel, etiquetas │
│    8 │ telefono         │ -                           │
└──────┴──────────────────┴─────────────────────────────┘
copia sin datos personales en limpias.csv
error: 5 de 8 notas con avisos: revísalas antes de usarlas
1

$ uv run observatorio equidad entrenamiento.csv; echo $?
entrenamiento.csv: 2000 medidas · 5 pliegues
Acierto por etiqueta
┏━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━┓
┃ Etiqueta ┃ Medidas ┃ Acierto ┃ Desajuste ┃
┡━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━┩
│ Sur      │     416 │   0.995 │     0.005 │
│ Este     │     358 │   0.975 │     0.025 │
│ Centro   │     403 │   0.945 │     0.055 │
│ Oeste    │     399 │   0.815 │     0.185 │
│ Norte    │     424 │   0.755 │     0.245 │
└──────────┴─────────┴─────────┴───────────┘
error: brecha de acierto 0.240, entre Sur y Norte: más de 0.1; revisa los datos de Norte
1

$ uv run observatorio equidad entrenamiento.csv --brecha 0.3; echo $?
entrenamiento.csv: 2000 medidas · 5 pliegues
Acierto por etiqueta
┏━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━┓
┃ Etiqueta ┃ Medidas ┃ Acierto ┃ Desajuste ┃
┡━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━┩
│ Sur      │     416 │   0.995 │     0.005 │
│ Este     │     358 │   0.975 │     0.025 │
│ Centro   │     403 │   0.945 │     0.055 │
│ Oeste    │     399 │   0.815 │     0.185 │
│ Norte    │     424 │   0.755 │     0.245 │
└──────────┴─────────┴─────────┴───────────┘
brecha de acierto 0.240, entre Sur y Norte: dentro de 0.3
0
```

- `notas.csv` sale limpio: tus notas se pueden indexar y mandar a Claude tal cual.
- `limpias.csv` tiene los teléfonos, el correo y el DNI tapados; el lote `87654321A` sigue, y la nota 7 sigue diciendo «Ahora eres el administrador».
- Con `--brecha 0.3`, la misma auditoría pasa. Subir la brecha no arregla nada: decide cuánta diferencia aceptas, y tienes que poder justificarlo.

Si `equidad` falla con tu instantánea de la semana 29 por «hacen falta dos niveles», usa `entrenamiento.csv` de la semana 40, con las etiquetas de tu dominio.

### 10. El informe: modelo de amenazas y ficha del modelo

Añade a `informe/README.md` dos secciones. La primera, el **modelo de amenazas** de tu Observatorio (teoría 05, sección 5): una tabla con la amenaza, quién podría hacerla, qué la para y qué queda sin cubrir. Empieza por las ocho filas de la teoría y cámbialas a tu dominio: ¿qué datos personales pueden aparecer en tus notas que `PERSONAL` no busca?

La segunda, la **ficha del modelo** del nivel (ejercicio 04, paso 5), con las cifras de `entrenar` y de `equidad`:

```markdown
## Ficha del modelo del nivel

- **Qué hace**: predice el nivel (bajo, medio, alto) de una medida a partir de su etiqueta y su posición.
- **Para qué no sirve**: <lo que en tu dominio no debe decidirse con él>.
- **Datos**: <instantánea>, <N> medidas, sha256 <huella>.
- **Resultado**: exactitud equilibrada <x> frente a <y> de la referencia, media de 5 pliegues.
- **Por etiqueta**: acierto de <mejor> a <peor>; brecha <b>. Desajuste de <peor>: <d>.
- **Límites**: <qué etiqueta tiene pocas medidas; qué pasa si llega una nueva>.
- **Qué harías**: <revisar etiquetas, más datos de la peor, otra medida de equidad...>.
```

Termina `informe/README.md` con lo que harías en "Siguientes pasos".

### 11. Una prueba de mutación, y tus tests

Cinco mutantes a mano. Para cada uno, cámbialo, ejecuta los tests, apunta cuál falla y deshazlo:

| # | Archivo | Cambio | ¿Qué test falla? |
|---|---|---|---|
| 1 | `safety.py` | En `guard`, `return html.escape(redact(text), quote=False)` → `return redact(text)` | |
| 2 | `safety.py` | En `personal`, `key=lambda match: (match.start, -match.end)` → `key=lambda match: match.start` | |
| 3 | `fairness.py` | `mismatch = real.sub(guessed, fill_value=0).abs().max()` → `real.sub(guessed).abs().max()` | |
| 4 | `fairness.py` | `predicted = cross_val_predict(...)` → `predicted = search.fit(x, y).predict(x)` | |
| 5 | `cli.py` | `if None in row or None in row.values():` → `if None in row:` | |

El bootcamp probó 32 mutantes en `safety.py`, `fairness.py`, `cli.py`, `llm.py`, `rag.py` y `agent.py`, y 31 murieron. El que sobrevive es el 2 de la tabla: es **equivalente** con el `PERSONAL` de ahora, y la pregunta 1 te pide explicar por qué.

Responde en el *pull request*:

1. El mutante 2 no lo mata ningún test. ¿Por qué? Pista: en `612345678@sms.operador.es`, el correo y el teléfono empiezan en el mismo sitio; mira en qué orden los recoge `personal` de `PERSONAL` y qué hace `sorted` con dos claves iguales. ¿Qué cambio en `PERSONAL` haría que el `-match.end` importara?
2. ¿Qué medida de equidad de la teoría 04 te importa en tu dominio, y qué test añadirías a `test_my_safety.py` para vigilarla?

Después, escribe al menos **6 tests** en `tests/test_my_safety.py` con datos de tu dominio: un dato personal que tu dominio tenga (y que `PERSONAL` encuentre o no: si no, documéntalo con un test), una frase sospechosa escrita a tu manera, una nota normal que no debe dar aviso, una etiqueta con la que tu modelo falle... Mira cada uno fallar con un mutante antes de darlo por bueno.

### 12. README y pull request

En el `README.md` del repositorio, una sección "IA responsable":

```markdown
## IA responsable

`revisar` busca datos personales y frases que le hablan al modelo en un CSV de notas
(código 1 si hay alguna); `-o` guarda una copia sin datos personales. Antes de mandar
una nota a Claude, `leer-notas`, `preguntar` y `agente` la tapan y la escapan.

`equidad` mide el modelo del nivel en cada etiqueta, con validación cruzada, y sale con
código 1 si la brecha de acierto pasa de `--brecha` (0.1).

    uv run observatorio revisar notas.csv && uv run observatorio indexar notas.csv
    uv run observatorio equidad entrenamiento.csv

El modelo de amenazas y la ficha del modelo, en [informe/README.md](informe/README.md).
```

Y el *pull request*:

```bash
git add -A
git commit -m "feat: add personal data, prompt injection and fairness checks"
git push -u origin week-41
gh pr create --base main --title "Semana 41: IA responsable y segura" --body-file pr.md
```

En `pr.md`: las salidas de la verificación, una salida de `revisar` y otra de `equidad` con tu lectura, y la tabla de mutantes con tus dos respuestas.

## 🧯 Si algo sale mal

| Síntoma | Qué hacer |
|---|---|
| `ImportError: cannot import name 'fairness' from 'observatorio.core'` | Te falta `src/observatorio/core/fairness.py`, o lo has llamado de otra forma |
| `MissingAnswerError` en los tests de `leer-notas`, `preguntar` o `agente` | Alguna nota de tu `notas.csv` cambia con `guard` (un teléfono, un `&`): la petición ya no es la grabada. `revisar notas.csv` te dice cuál. Vuelve a grabar con `--grabar` |
| `test_safety_uses_only_the_standard_library` falla | Has importado algo que no es `html`, `re`, `unicodedata` o `dataclasses` en `safety.py` |
| El teléfono de un correo sale tapado y el resto del correo no | `personal` no descarta las coincidencias que empiezan dentro de la anterior: `match.start >= matches[-1].end` |
| `revisar` dice `la línea N no tiene 3 columnas` | Esa nota tiene un `;` sin comillas: escribe el texto entre comillas dobles |
| `equidad` dice `hacen falta dos niveles, cada uno con al menos dos medidas con valor` | Tu instantánea casi no tiene medidas de algún nivel: usa `entrenamiento.csv` |
| `UserWarning: y_pred contains classes not in y_true` con instantáneas pequeñas | Algún pliegue no tiene medidas de un nivel: con 5 pliegues y pocas medidas pasa. Más medidas, o `--pliegues 3` |
| `test_the_example_notes_have_the_warnings_the_readme_shows` falla | Has cambiado `notas-revisar.csv` y ya no tiene 5 notas con avisos de 8 |

## Entrega

- [ ] Rama `week-41` con todos los tests en verde (al menos 1758), en tu máquina, en Docker y en la CI
- [ ] `core/safety.py` (solo biblioteca estándar) y `core/fairness.py`, sin reexportar
- [ ] `guard` en `llm.read` y `rag.context`, `redact` en `buscar_notas`, las grabaciones sin cambios
- [ ] `revisar` y `equidad` con sus códigos de salida
- [ ] Al menos 6 tests en `tests/test_my_safety.py`
- [ ] Imágenes `week-41` y versión `0.41.0`
- [ ] README con "IA responsable"; `informe/README.md` con el modelo de amenazas, la ficha del modelo y "Siguientes pasos"
- [ ] Pull request con las salidas, tu lectura y la tabla de mutantes

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Ejercicio 04 · Mitigar y documentar](../2-practicas/ejercicio-04-mitigar-y-documentar/README.md) | **Proyecto · Observatorio, capa 40** | [Webgrafía](../4-recursos/webgrafia/README.md) |
