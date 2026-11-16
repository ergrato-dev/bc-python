# 04 · Sesgos y equidad

⏱️ 50 min

## 🎯 Objetivos

- Reconocer de dónde viene un sesgo: la historia, la representación, la medida o la agregación.
- Calcular la paridad demográfica, la igualdad de oportunidades y el acierto por grupo.
- Entender por qué no se pueden cumplir todas las medidas a la vez.
- Elegir dónde mitigar (datos, entrenamiento o decisión) y documentarlo en una ficha.

## 1. De dónde viene un sesgo

Un modelo aprende lo que hay en los datos, incluidas sus injusticias. Las fuentes más habituales:

| Sesgo | Qué pasa | Ejemplo |
|---|---|---|
| **Histórico** | Las etiquetas recogen decisiones pasadas, no la verdad | Avisos de la periferia marcados urgentes menos veces con la misma gravedad (ejercicio 03) |
| **De representación** | Un grupo tiene pocos datos | La periferia es el 20 % de los avisos: el modelo aprende peor de ella y tú mides peor cómo le va |
| **De medida** | La variable que mides no es la que te importa | Usar «llamadas a urgencias» como medida de la salud: quien llama menos no está más sano |
| **De agregación** | Un único modelo para grupos que funcionan distinto | Un umbral igual para estaciones con sensores de dos fabricantes |

Ninguno es un error de programación. Todos pasan con el código correcto, los tests en verde y una buena métrica media.

## 2. Medir por grupo

La primera herramienta es la más simple: **partir la métrica por grupo**. Una media de 0.90 puede ser 0.99 en un grupo grande y 0.75 en uno pequeño. Es exactamente lo que `equidad` hace con el modelo del nivel de tu Observatorio:

![Barras del acierto del modelo del nivel en cada etiqueta de entrenamiento.csv: Sur 0.995, Este 0.975, Centro 0.945, Oeste 0.815 y Norte 0.755; una línea marca la brecha de 0.240 entre la mejor y la peor, más del 0.1 que se tolera](../0-assets/03-acierto-por-grupo.svg)

Después, las medidas de equidad clásicas. Todas comparan grupos; cambian en **qué** comparan:

| Medida | Pide que sea igual en todos los grupos | Cuándo tiene sentido |
|---|---|---|
| **Paridad demográfica** | La parte de decisiones positivas | Cuando los grupos deberían recibir lo mismo, sea cual sea su etiqueta |
| **Igualdad de oportunidades** | El TPR: de los positivos de verdad, cuántos acierta | Cuando lo grave es perderse a alguien que lo merecía |
| **Probabilidades igualadas** | El TPR y el FPR | Cuando importan los dos errores |
| **Calibración por grupo** | Lo que significa una puntuación: de los de 0.7, un 70 % positivos | Cuando la puntuación se usa como probabilidad |
| Acierto por grupo | El acierto | Una primera mirada; no distingue tipos de error |

Para la paridad demográfica se usa a menudo la **regla del 80 %** (de las guías de selección de personal de EE. UU.): si un grupo recibe menos del 80 % de las decisiones positivas que recibe el que más, hay indicio de discriminación. Es un umbral práctico, no una prueba.

Dos cuidados al medir:

- **Necesitas el grupo.** Para saber si el modelo trata peor a un grupo, tienes que saber a qué grupo pertenece cada fila, aunque el modelo no lo use.
- **Con pocos datos, ruido.** Un grupo de 20 filas puede acertar 0.6 o 0.9 por puro azar. Tu Observatorio no compara etiquetas con menos de 30 medidas (`MIN_ROWS`), y el ejercicio 03 te enseña el intervalo de un grupo pequeño.

## 3. Los proxies

Quitar la columna del grupo **no** quita el sesgo, si otra columna lo delata. En el ejercicio 03, la distancia a la estación dice el barrio en el 99.4 % de los avisos: sin la columna `barrio`, el modelo sigue marcando menos la periferia. En datos de personas, el código postal, el nombre, el idioma o el colegio hacen de **proxy** del origen, el género o el nivel económico.

A esto se le llama a veces «equidad por desconocimiento» (*fairness through unawareness*), y no funciona: el modelo no necesita saber el grupo para tratarlo distinto, y tú pierdes la forma de medirlo.

## 4. No se puede todo a la vez

Hay un resultado matemático incómodo (Kleinberg, Mullainathan y Raghavan, 2016; Chouldechova, 2017): si dos grupos tienen **tasas base distintas** (un 30 % y un 10 % de positivos), una puntuación **no puede** estar calibrada en los dos y tener a la vez el mismo TPR y el mismo FPR, salvo que sea perfecta.

En el ejercicio 04 lo ves con números: una puntuación calibrada en los dos grupos da TPR 0.382 y 0.133 con el mismo umbral. No es un fallo del modelo: es aritmética.

La consecuencia práctica es que **elegir la medida es una decisión**, no un detalle técnico, y depende del daño de cada error en tu dominio. En avisos urgentes, perderse uno (falso negativo) suele ser peor que atender uno que no lo era. En una ayuda económica, quizás importe más que la parte concedida a cada grupo sea parecida. Decídelo con quien conoce el dominio, y escríbelo.

## 5. Mitigar y documentar

Se puede actuar en tres momentos:

| Momento | Técnica | Ventaja | Precio |
|---|---|---|---|
| **Antes** (datos) | Revisar las etiquetas, recoger más datos del grupo pequeño | Arregla la causa; mejora el acierto y la equidad a la vez | Caro: hay que revisar o recoger |
| **Antes** (datos) | Reponderar (Kamiran y Calders, 2012): cada grupo y etiqueta pesa como si fueran independientes | Barato: un `sample_weight` | Corrige cuántos, no cuáles |
| **Durante** (entrenamiento) | Restricciones de equidad en el ajuste (`fairlearn.reductions`) | Elige el equilibrio que pides | Más complejo; otra dependencia |
| **Después** (decisión) | Un umbral por grupo | Sin reentrenar | Hace falta el grupo al decidir, que puede estar prohibido |

**fairlearn** es la biblioteca de referencia en Python: `MetricFrame` parte cualquier métrica de scikit-learn por grupos, y trae las medidas de la tabla del apartado 2 y varias técnicas de mitigación. Tu Observatorio no la añade como dependencia: con `groupby` basta para lo que mide. Si tu dominio decide sobre personas, úsala.

Y siempre, **documentar**. Una **ficha del modelo** (*model card*, Mitchell y otros, 2019) dice:

- qué hace el modelo y para qué **no** sirve;
- con qué datos se entrenó, y cuándo;
- cómo le va **en cada grupo**, con las cifras;
- qué límites tiene y qué se ha hecho para mitigarlos.

Las cifras de la ficha deben salir del código, como en el ejercicio 04, no escribirse a mano: si reentrenas, la ficha cambia con el modelo. Para los datos existe lo mismo, la **hoja de datos** (*datasheet for datasets*, Gebru y otros, 2018): de dónde salen, quién los etiquetó y qué falta.

## ✅ Resumen

- Los sesgos vienen de la historia, la representación, la medida o la agregación: el código correcto no los evita.
- Mide por grupo: paridad demográfica, igualdad de oportunidades, probabilidades igualadas, calibración.
- Quitar la columna del grupo no basta: los proxies la delatan, y pierdes la forma de medir.
- Con tasas base distintas, no se puede cumplir todo: elegir la medida es una decisión.
- Mitiga en los datos si puedes; documenta siempre en una ficha del modelo.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
|---|---|---|
| [03 · Inyección de prompts](03-inyeccion-de-prompts.md) | **04 · Sesgos y equidad** | [05 · Seguridad y equidad en tu Observatorio](05-seguridad-y-equidad-en-tu-observatorio.md) |
