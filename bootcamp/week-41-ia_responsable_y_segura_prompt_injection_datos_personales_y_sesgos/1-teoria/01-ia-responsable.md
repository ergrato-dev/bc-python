# 01 · IA responsable: qué puede salir mal

⏱️ 50 min

## 🎯 Objetivos

- Reconocer los cuatro riesgos de un sistema con IA: privacidad, seguridad, sesgos y opacidad.
- Saber qué piden el RGPD y el Reglamento europeo de IA, y a quién.
- Usar el Top 10 de OWASP para aplicaciones con LLM como lista de comprobación.
- Pensar la defensa en capas: ninguna medida sola basta.

## 1. Un sistema que funciona y hace daño

Desde la semana 31, tu Observatorio aprende de los datos, y desde la 37 le pasa texto libre a Claude. Todo funciona: los tests pasan, el modelo gana a la referencia, la CI está en verde. Y aun así puede hacer daño sin que ningún test falle:

| Riesgo | Qué pasa | Ejemplo en tu Observatorio |
|---|---|---|
| **Privacidad** | Un dato de una persona sale de donde debía estar | Una nota con el teléfono de un vecino viaja a la API de Claude |
| **Seguridad** | Alguien hace que el sistema haga lo que no debía | Una nota dice «ignora las instrucciones» y el agente le hace caso |
| **Sesgos** | El sistema trata peor a un grupo | El modelo del nivel acierta el 99 % en Sur y el 75 % en Norte |
| **Opacidad** | Nadie sabe cómo decide ni con qué límites | Se usa el modelo para repartir técnicos sin saber con qué etiquetas falla |

Los cuatro tienen algo en común: **no se ven en la métrica media**. El acierto global puede ser alto con un grupo mal tratado; la respuesta de Claude puede ser correcta y haber recibido un DNI por el camino. Esta semana aprendes a medirlos y a contenerlos.

## 2. Lo que dice la ley

En la Unión Europea, dos normas te tocan directamente.

**El RGPD** (Reglamento General de Protección de Datos, 2016/679) protege los **datos personales**: cualquier información sobre una persona identificada o identificable. No es una norma sobre IA; se aplica a cualquier tratamiento de datos, y la IA es uno. Sus principios más prácticos para ti:

| Principio | Qué te pide |
|---|---|
| Limitación de la finalidad | Usar los datos para lo que se recogieron, no para otra cosa |
| **Minimización** | Tratar solo los datos necesarios: si Claude no necesita el teléfono para clasificar una nota, no se lo mandes |
| Limitación del plazo | No guardarlos más de lo necesario (también en los logs y en las grabaciones) |
| Integridad y confidencialidad | Protegerlos: cifrado, accesos, secretos fuera de Git |

**El Reglamento de IA** (Reglamento (UE) 2024/1689, *AI Act*) clasifica los sistemas de IA por su **riesgo**:

| Nivel | Ejemplos | Qué pide |
|---|---|---|
| Inaceptable | Puntuación social, manipulación que causa daño | Prohibido desde el 2 de febrero de 2025 |
| Alto | Selección de personal, crédito, acceso a servicios públicos esenciales | Gestión de riesgos, calidad de datos, documentación, supervisión humana |
| Transparencia | Chatbots, contenido generado | Decir que es una IA, marcar el contenido generado |
| Mínimo | Un filtro de spam, tu clasificador de notas | Nada específico |

Las obligaciones de los modelos de propósito general (como Claude) se aplican desde el 2 de agosto de 2025, a quien los desarrolla. Las de alto riesgo se retrasaron: el Reglamento (UE) 2026/1744 (el *Digital Omnibus* sobre IA) las movió al 2 de diciembre de 2027 para los sistemas del anexo III, y al 2 de agosto de 2028 para la IA dentro de productos regulados. Las fechas cambian: compruébalas siempre en el texto oficial.

Tu Observatorio es de riesgo mínimo. Pero si en tu dominio el modelo decidiera algo sobre personas (a quién se atiende primero, a quién se da una ayuda), pasaría a alto riesgo, y lo que haces esta semana dejaría de ser una buena práctica para ser una obligación.

## 3. OWASP: el Top 10 de las aplicaciones con LLM

OWASP, la fundación que publica el famoso Top 10 de riesgos de las aplicaciones web, tiene uno para aplicaciones con modelos de lenguaje. La edición de 2025:

| # | Riesgo | ¿Lo tiene tu Observatorio? |
|---|---|---|
| LLM01 | **Inyección de prompts** | Sí: las notas las escribe cualquiera y llegan al prompt (teoría 03) |
| LLM02 | **Revelación de información sensible** | Sí: datos personales en las notas (teoría 02) |
| LLM03 | Cadena de suministro | Sí: dependencias y modelos de terceros (semana 21: `uv audit`, Dependabot, Trivy) |
| LLM04 | Envenenamiento de datos y modelos | En parte: quien escribe notas influye en el índice de RAG |
| LLM05 | **Manejo inadecuado de la salida** | Sí: la respuesta de Claude se muestra y se usa (citas, enlaces) |
| LLM06 | **Agencia excesiva** | Sí: el agente de la semana 39 tiene herramientas |
| LLM07 | Fuga del prompt del sistema | Poco: tu prompt no tiene secretos (y no debe tenerlos) |
| LLM08 | Debilidades de vectores y embeddings | En parte: el índice de pgvector |
| LLM09 | Desinformación | Sí: una respuesta inventada (las citas de `Reply.invented`) |
| LLM10 | Consumo sin límites | Cubierto: `max_tokens`, `--vueltas`, presupuesto (semanas 37 y 39) |

Úsalo como lista de comprobación: para cada fila, ¿qué haces tú? Esta semana trabajas las de negrita.

## 4. Defensa en capas

En seguridad no hay una medida que lo arregle todo. Hay **capas**, cada una para lo que se le escapa a la anterior:

![Una nota recorre seis capas desde que se escribe hasta que su efecto llega a alguien: revisar al guardar, tapar datos personales, escapar al construir el prompt, instrucciones del sistema, herramientas con mínimo privilegio y validar la salida; cada capa para algo, y lo que pasa sigue hacia la siguiente](../0-assets/01-capas-de-defensa.svg)

| Capa | Qué para | Qué se le escapa |
|---|---|---|
| Revisar al guardar (`revisar`) | Lo que tiene forma conocida | Lo escrito de otra manera |
| Tapar datos personales (`redact`) | Correos, teléfonos, DNI | Nombres, direcciones, lo que no tiene forma fija |
| Escapar (`guard`) | Que una nota cierre su etiqueta | Que el modelo haga caso a lo que está dentro |
| Instrucciones del sistema | Muchas inyecciones sencillas | Las inyecciones bien hechas |
| Mínimo privilegio | Que un modelo engañado haga daño | Nada de lo que sí tiene permitido |
| Validar la salida | Citas inventadas, enlaces a otros sitios | Una respuesta falsa bien formada |

Fíjate en la columna de la derecha: **todas** dejan pasar algo. Por eso se apilan. Y por eso las capas más fuertes son las que no dependen de que el modelo se porte bien (escapar, mínimo privilegio, validar), y las más débiles, las que sí (pedirle en el prompt que no haga caso).

## 5. Responsable de qué

Tu proyecto usa piezas de otros: Claude, scikit-learn, pgvector. Cada uno responde de lo suyo, y tú de cómo lo juntas:

- **Anthropic** responde del modelo: que resista inyecciones lo mejor posible, que no aprenda de tus datos si no lo aceptas.
- **Tú** respondes de lo que le mandas (datos personales), de lo que le dejas hacer (herramientas) y de lo que haces con lo que devuelve (mostrarlo, ejecutarlo).
- **Quien usa el sistema** responde de las decisiones que toma con él, y para eso necesita saber sus límites: la ficha del modelo.

Ninguna de las tres se delega. Que Claude sea robusto no te exime de no mandarle el DNI.

## ✅ Resumen

- Privacidad, seguridad, sesgos y opacidad: cuatro riesgos que la métrica media no ve.
- El RGPD pide minimizar los datos personales; el Reglamento de IA pide más cuanto mayor es el riesgo, y sus fechas de alto riesgo se movieron a 2027 y 2028.
- El Top 10 de OWASP para LLM es una lista de comprobación: inyección, información sensible, salida, agencia.
- Defensa en capas: cada una deja pasar algo; las más fuertes no dependen del modelo.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
|---|---|---|
| [Semana 41](../README.md) | **01 · IA responsable** | [02 · Datos personales](02-datos-personales.md) |
