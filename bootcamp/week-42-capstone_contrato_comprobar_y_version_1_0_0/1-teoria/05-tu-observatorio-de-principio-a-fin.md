# 05 · Tu Observatorio, de principio a fin

⏱️ 45 min

## 🎯 Objetivos

- Ver tu Observatorio entero: qué añadió cada fase y cómo se apoya en las anteriores.
- Preparar una demostración de cinco minutos que no dependa de la suerte.
- Convertir el `README.md` de tu repositorio en su portada.
- Saber qué no cubre el bootcamp y por dónde seguir.

## 1. Cuarenta y dos semanas

![Cuarenta y dos semanas, un solo Observatorio](../0-assets/03-cuarenta-y-dos-semanas.svg)

Empezaste con un script que leía medidas de un archivo de texto. Hoy tu Observatorio:

- lee medidas de archivos, de HTTP y de PostgreSQL, y las valida con Pydantic;
- tiene 39 comandos con tipos comprobados por mypy, y una API HTTP;
- analiza con NumPy, pandas, Polars y DuckDB, dibuja gráficos y publica un informe reproducible;
- entrena modelos con scikit-learn y PyTorch, los valida con validación cruzada anidada y los registra en MLflow;
- entiende texto, responde preguntas sobre tus notas con citas y deja que un agente use herramientas;
- vigila la deriva de los datos y la equidad del modelo, y no deja que los datos personales salgan hacia una API;
- tiene más de 1800 tests, ganchos de pre-commit, CI, una imagen Docker escaneada, un modelo de amenazas y, desde esta semana, un contrato y una versión 1.0.0.

Nada de lo que hiciste se tiró: la `Measurement` de la semana 9 sigue siendo la que lee `extraer`, y la CLI de la semana 15 es la que ahora protege `contrato`. Así crecen los sistemas de verdad: por capas, cada una con sus tests, sin reescribir desde cero.

## 2. La demostración de cinco minutos

Vas a tener que enseñar tu Observatorio: en una entrevista, a tu equipo o en el *pull request* final. Cinco minutos bien preparados valen más que una hora improvisada. Un guion que funciona:

| Minuto | Qué enseñas | Comando |
|---|---|---|
| 0:00 | El problema de tu dominio, en una frase, y quién lo tiene | — |
| 0:30 | Que todo está listo | `observatorio comprobar` |
| 1:00 | Los datos y lo que dicen | `observatorio hallazgos ...` y una figura del informe |
| 2:00 | El modelo, y con qué etiqueta falla | `observatorio entrenar ...` y `observatorio equidad ...` |
| 3:00 | Una pregunta sobre tus notas, con sus citas | `observatorio preguntar ... --grabacion ...` |
| 4:00 | Lo que no hace y por qué | El modelo de amenazas de tu informe |
| 4:30 | Preguntas | — |

Tres reglas para que no dependa de la suerte:

- **Sin red si puedes.** Las grabaciones de las semanas 37 a 39 existen para esto: `--grabacion` repite las respuestas de Claude sin conexión, sin coste y siempre igual.
- **Ensaya con `comprobar`.** Cinco minutos antes, en la máquina de la demostración. Si algo sale mal, lo sabes antes que tu público.
- **Escribe los comandos en un archivo.** Un `demo.sh` con los comandos en orden, que puedes copiar y pegar. Nadie quiere verte escribir una ruta larga con prisa.

La parte que más se olvida es el minuto 4: **lo que no hace**. Decir «no detecta nombres de personas, solo teléfonos, correos y DNI» da más confianza que callarlo. Tu modelo de amenazas de la semana 41 ya tiene esa columna.

## 3. El README como portada

El `README.md` de tu repositorio es lo primero que ve quien llega a él, y muchas veces lo único. Para una 1.0.0, este orden funciona:

1. **Qué es**, en dos frases y para tu dominio: «Observatorio de la calidad del aire de los colegios de Valencia: ...».
2. **Una imagen**: una figura del informe o una captura de la terminal.
3. **Instalación**, en cinco comandos que se pueden copiar: `git clone`, `uv sync`, `cp .env.example .env`, `docker compose up -d --wait db mlflow`, `uv run alembic upgrade head`. Y el sexto: `uv run observatorio comprobar`.
4. **Uso**: los cinco comandos más útiles, con lo que escriben.
5. **Qué es público**: la tabla de la teoría 01, y el enlace al `CHANGELOG.md`.
6. **IA responsable**: lo de la semana 41, en resumen, y el enlace a `informe/README.md`.
7. **Desarrollo**: cómo ejecutar los tests, los ganchos y la CI.
8. **Licencia**.

Una prueba sencilla: dale el enlace a alguien que no conozca el proyecto y pídele que llegue a `comprobar` en verde sin preguntarte nada. Cada pregunta que te haga es una línea que le falta al `README.md`.

## 4. Lo que el bootcamp no cubre

Ser honesto con lo que no sabes es parte de saber. Algunos temas que se quedaron fuera, y por dónde empezar si los necesitas:

| Tema | Por qué importa | Por dónde empezar |
|---|---|---|
| Orquestar trabajos | `entrenar` cada noche, `deriva` cada hora, con reintentos | Prefect, Dagster o Airflow |
| Desplegar en la nube | Tu API y tu MLflow fuera de tu máquina | Un servicio de contenedores gestionado; luego, Kubernetes |
| Ajustar un modelo de lenguaje | Cuando el *prompting* y el RAG no bastan | Hugging Face PEFT y LoRA |
| Evaluar LLMs a escala | Cientos de preguntas, no diez | Conjuntos de evaluación versionados y un juez automático revisado por personas |
| Datos en flujo | Medidas que llegan cada segundo | Kafka o Redpanda, y procesamiento por ventanas |
| Datos más grandes que tu máquina | Cuando Polars y DuckDB ya no llegan | Spark, o DuckDB sobre Parquet en almacenamiento de objetos |

Ninguno exige empezar de cero: todos se apoyan en lo que ya sabes. Prefect orquesta funciones de Python; Kubernetes ejecuta tus mismas imágenes Docker; LoRA entrena con PyTorch.

## 5. Mantener lo que has hecho

Una 1.0.0 publicada no se abandona. Lo mínimo para que siga funcionando dentro de un año:

- **Dependabot** sigue abriendo *pull requests* con las versiones nuevas: revísalos con la CI, no los fusiones a ciegas.
- **`uv audit`** y Trivy avisan de vulnerabilidades nuevas en lo que ya usas: una vulnerabilidad corregida es una `1.0.x`.
- **`comprobar`** te dice qué se ha roto en tu máquina cuando vuelvas al proyecto dentro de seis meses.
- **`contrato`** te frena si, al volver, cambias la CLI sin darte cuenta de que rompe algo.

## ✅ Resumen

- Tu Observatorio creció por capas durante 42 semanas, y cada capa sigue en uso en la 1.0.0.
- Una demostración de cinco minutos lleva guion, grabaciones en vez de red, `comprobar` antes de empezar y un minuto para lo que no hace.
- El `README.md` es la portada: qué es, cómo instalarlo en cinco comandos, cómo usarlo, qué es público y qué limitaciones tiene.
- Lo que el bootcamp no cubre se apoya en lo que ya sabes.
- Mantener una versión publicada es revisar dependencias, vulnerabilidades, el entorno y el contrato.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
|---|---|---|
| [04 · Publicar una versión](04-publicar-una-version.md) | **05 · Tu Observatorio, de principio a fin** | [Ejercicio 01 · Versiones semánticas](../2-practicas/ejercicio-01-versiones-semanticas/README.md) |
