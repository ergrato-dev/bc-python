# Semana 41 — IA responsable y segura: prompt injection, datos personales y sesgos

> Tu Observatorio entrena modelos, le pasa notas a Claude y deja que un agente use herramientas. Todo funciona, y aun así puede hacer daño sin que falle ningún test: un teléfono que viaja a una API, una nota que le da órdenes al modelo, un modelo que acierta mucho menos con una etiqueta que con otra. Esta semana aprendes a verlo y a contenerlo: tapas los datos personales antes de que salgan, impides que una nota cierre su etiqueta en el prompt, revisas las notas antes de indexarlas y mides el modelo etiqueta por etiqueta. Sin dependencias nuevas.

---

## 🎯 Objetivos de la Semana

Al finalizar esta semana serás capaz de:

- **Reconocer** los riesgos de un sistema con IA (privacidad, seguridad, sesgos y opacidad) y lo que piden el RGPD y el Reglamento de IA
- **Encontrar** datos personales en texto libre, **taparlos** y **seudonimizarlos** con una clave
- **Explicar** la inyección de prompts directa e indirecta, y **contenerla** con capas que no dependen del modelo
- **Medir** un modelo por grupo con la paridad demográfica, la igualdad de oportunidades y el acierto por etiqueta
- **Elegir** cómo mitigar un sesgo, y **documentarlo** en una ficha del modelo
- **Escribir** el modelo de amenazas de tu proyecto

---

## 📋 Prerrequisitos

- [Semana 37](../week-37-llms_por_api_prompting_salida_estructurada_y_tool_use/README.md): `leer-notas`, la salida estructurada y las grabaciones de las peticiones.
- [Semana 38](../week-38-rag_embeddings_pgvector_en_postgresql_y_evaluacion/README.md): `rag.context` y las citas de `preguntar`.
- [Semana 39](../week-39-agentes_y_mcp_en_python/README.md): el servidor MCP y sus dos herramientas de solo lectura.
- [Semana 32](../week-32-features_pipelines_validacion_cruzada_y_tuning/README.md): la validación anidada del modelo del nivel.
- El *pull request* `week-40` de tu proyecto fusionado en `main`, con la CI en verde.

---

## 🗂️ Estructura de la Semana

```
week-41-ia_responsable_y_segura_prompt_injection_datos_personales_y_sesgos/
├── README.md                    # este archivo
├── rubrica-evaluacion.md        # cómo se evalúa la semana
├── 0-assets/                    # 3 diagramas SVG
├── 1-teoria/                    # 5 archivos, un concepto cada uno
├── 2-practicas/                 # 4 ejercicios guiados (descomentar y ejecutar)
├── 3-proyecto/                  # la capa 40 de tu Observatorio: el entregable
├── 4-recursos/                  # webgrafía, ebooks, vídeos
└── 5-glosario/                  # los términos de la semana, A-Z
```

---

## 📝 Contenidos

### Teoría

| Archivo | Tema | Duración |
|---|---|---|
| [01 · IA responsable](1-teoria/01-ia-responsable.md) | Los cuatro riesgos, el RGPD y el Reglamento de IA, el Top 10 de OWASP para LLM, la defensa en capas y quién responde de qué | 50 min |
| [02 · Datos personales](1-teoria/02-datos-personales.md) | Identificadores y cuasiidentificadores, anonimizar y seudonimizar, el anonimato k, encontrarlos en el texto y qué sale de tu máquina | 45 min |
| [03 · Inyección de prompts](1-teoria/03-inyeccion-de-prompts.md) | Instrucciones y datos por el mismo canal, directa e indirecta, la combinación peligrosa, las defensas y la salida como texto ajeno | 50 min |
| [04 · Sesgos y equidad](1-teoria/04-sesgos-y-equidad.md) | De dónde vienen los sesgos, medir por grupo, los proxies, por qué no se puede todo a la vez, mitigar y la ficha del modelo | 50 min |
| [05 · Seguridad y equidad en tu Observatorio](1-teoria/05-seguridad-y-equidad-en-tu-observatorio.md) | `revisar` y `equidad`, `core/safety.py` y `core/fairness.py`, dónde entra `guard` y el modelo de amenazas | 45 min |

### Prácticas

| Ejercicio | Qué haces | Duración |
|---|---|---|
| [01 · Datos personales](2-practicas/ejercicio-01-datos-personales/README.md) | Correos, teléfonos y DNI con su letra, tapar en orden, seudonimizar con HMAC y el anonimato k | 1 h 30 min |
| [02 · Inyección de prompts](2-practicas/ejercicio-02-inyeccion-de-prompts/README.md) | Una nota que cierra su etiqueta, escapar, detectar y lo que se escapa, mínimo privilegio y validar la salida | 1 h 30 min |
| [03 · Sesgos en los datos y en el modelo](2-practicas/ejercicio-03-sesgos-en-datos-y-modelos/README.md) | Tasas por grupo, paridad y la regla del 80 %, proxies, igualdad de oportunidades y grupos pequeños | 1 h 30 min |
| [04 · Mitigar y documentar](2-practicas/ejercicio-04-mitigar-y-documentar/README.md) | Arreglar etiquetas, reponderar, un umbral por grupo, el límite de la equidad y la ficha del modelo | 1 h 30 min |

### Proyecto

Añades a tu Observatorio:

- `core/safety.py`: encontrar y tapar datos personales, reconocer frases sospechosas y preparar un texto ajeno para el prompt;
- `core/fairness.py`: el acierto y el desajuste del modelo del nivel en cada etiqueta, y la brecha;
- `safety.guard` en `leer-notas` y `preguntar`, y `safety.redact` en `buscar_notas`;
- los comandos `revisar NOTAS` y `equidad INSTANTANEA`;
- el modelo de amenazas y la ficha del modelo en `informe/README.md`.

85 tests nuevos: 84 de los datos personales, las inyecciones, la equidad y sus comandos, y un ejemplo tuyo. La versión sube a `0.41.0`. **Es el único entregable de la semana.**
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
| Revisar antes de indexar | `uv run observatorio revisar notas.csv && uv run observatorio indexar notas.csv` |
| Una copia sin datos personales | `uv run observatorio revisar notas.csv -o limpias.csv` |
| Ver lo que llega a Claude | `uv run python -c "from observatorio.core.safety import guard; print(guard('...'))"` |
| Ver un carácter invisible | `python -c "print([hex(ord(c)) for c in 'texto'])"`: U+200B es `0x200b` |
| La letra de un DNI | `"TRWAGMYFPDXBNJZSQVHLCKE"[número % 23]` |
| Seudonimizar | `hmac.new(clave, valor.encode(), hashlib.sha256).hexdigest()` |
| La auditoría en un script | `uv run observatorio equidad entrenamiento.csv \|\| echo "¡brecha!"` |
| Una métrica por grupo | `frame.groupby("grupo").apply(lambda g: (g["y"] == g["p"]).mean())` |
| Más medidas de equidad | `fairlearn.metrics.MetricFrame` (no es dependencia del proyecto) |

---

## 📌 Entregable

El único entregable es el **proyecto**, en tu dominio asignado:

1. ✅ Rama `week-41` de `python-<nombre>-<apellido>` con:
   - `core/safety.py` y `core/fairness.py` sin reexportar en `core/__init__.py`, y `safety` solo con la biblioteca estándar;
   - `guard` en `llm.read` y `rag.context`, `redact` en `buscar_notas`, y las grabaciones sin cambios;
   - los comandos `revisar` y `equidad`, con scikit-learn importado solo dentro de `equidad`;
   - las imágenes `week-41` y la versión `0.41.0`;
   - al menos 6 tests propios en `tests/test_my_safety.py`.

   Todo en verde en tu máquina, en Docker y en GitHub Actions.
2. ✅ `README.md` del repositorio con la sección "IA responsable", e `informe/README.md` con el modelo de amenazas y la ficha del modelo
3. ✅ Pull request `week-41` → `main` con:
   - las salidas de los ganchos, la cobertura, `alembic check` y la CI en verde;
   - una salida de `revisar` y otra de `equidad`, con tu lectura;
   - la tabla de mutantes con las dos respuestas del paso 11.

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
uv run observatorio revisar notas.csv; echo $?
uv run observatorio revisar notas-revisar.csv -o limpias.csv; echo $?
uv run observatorio equidad entrenamiento.csv; echo $?
uv run python -c "import sys, observatorio.cli; print('sklearn' in sys.modules)"
docker compose build app && docker compose run --rm app
gh pr checks
```

Lo que debes ver:

- todos los ganchos en `Passed` (o `Skipped`);
- los tests terminan en `passed` sin `failed`, al menos 1753;
- `coverage report` termina sin `Coverage failure`;
- `alembic check` dice `No new upgrade operations detected.`;
- `--version` escribe `observatorio 0.41.0`;
- `revisar notas.csv` dice `sin avisos` y código 0; con `notas-revisar.csv`, `5 de 8 notas con avisos` y código 1;
- `equidad` termina en `brecha de acierto 0.240, entre Sur y Norte` y código 1;
- la comprobación de `sys.modules` escribe `False`;
- `gh pr checks` con `quality`, `tests` e `image` en `pass`.

En los ejercicios, cada paso descomentado da la salida que muestra su README.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Semana 40](../week-40-mlops_mlflow_servir_el_modelo_con_fastapi_y_drift/README.md) | **Semana 41** | [Semana 42](../week-42-capstone_contrato_comprobar_y_version_1_0_0/README.md) |
