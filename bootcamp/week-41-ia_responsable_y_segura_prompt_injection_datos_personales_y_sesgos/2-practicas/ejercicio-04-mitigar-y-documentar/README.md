# Ejercicio 04 — Mitigar y documentar

⏱️ 1 h 30 min · Teoría previa: [04](../../1-teoria/04-sesgos-y-equidad.md)

## Objetivo

Probar las tres formas de corregir un sesgo y escribir lo que sabes del modelo, con los avisos del ejercicio 03:

- antes de entrenar: arreglar las etiquetas;
- antes de entrenar: reponderar las filas;
- después de entrenar: un umbral por grupo;
- por qué no se pueden cumplir todas las medidas de equidad a la vez;
- la ficha del modelo.

Es un ejercicio **guiado**: descomentas cada paso de `main.py`, lo ejecutas y comparas la salida con la de este README. No se entrega.

## Antes de empezar

```bash
cd bootcamp/week-41-ia_responsable_y_segura_prompt_injection_datos_personales_y_sesgos/2-practicas/ejercicio-04-mitigar-y-documentar/starter
uv run python main.py
```

```
Ejercicio 04 · Mitigar y documentar
historial              acierto 0.898 · cociente 0.555 · TPR centro 0.861 · TPR periferia 0.500
```

`notices` es la del ejercicio 03. El modelo de partida usa la gravedad y la distancia (sin barrio) y aprende de `marcado`, el historial sesgado. `report` lo mide siempre frente a **lo que de verdad era urgente**: el acierto, el cociente de marcados (periferia entre centro) y el TPR de cada barrio. La periferia pierde la mitad de sus urgencias.

## Pasos

### 1. Arreglar las etiquetas

Descomenta el **PASO 1** y ejecuta:

```
--- PASO 1 ---
300 revisados          acierto 0.914 · cociente 0.774 · TPR centro 0.878 · TPR periferia 0.726
todos revisados        acierto 0.920 · cociente 0.902 · TPR centro 0.896 · TPR periferia 0.823
```

El sesgo está en las etiquetas, así que lo primero es arreglarlas: alguien revisa avisos y dice si de verdad eran urgentes.

- Con **300 revisados**, el TPR de la periferia pasa de 0.500 a 0.726, y el acierto sube.
- Con **todos revisados**, el cociente llega a 0.90 y el acierto es el mejor de la tabla.

Arreglar los datos es lo que más mejora y lo único que mejora a la vez la equidad **y** el acierto: los demás pasos cambian un poco de uno por un poco de otro. También es lo más caro: alguien tiene que revisar.

La diferencia que queda (0.896 frente a 0.823) viene de la distancia: el modelo la sigue usando aunque ya no ayude a acertar.

### 2. Reponderar

Descomenta el **PASO 2** y ejecuta:

```
--- PASO 2 ---
barrio     marcado
centro     False      1.05
           True       0.88
periferia  False      0.84
           True       2.26
reponderado            acierto 0.906 · cociente 0.680 · TPR centro 0.848 · TPR periferia 0.597
```

Cuando no puedes revisar etiquetas, puedes cambiar cuánto pesa cada fila al entrenar. **Reponderar** (Kamiran y Calders, 2012) da a cada combinación de grupo y etiqueta el peso que tendría si fueran independientes:

> peso = P(grupo) · P(etiqueta) / P(grupo, etiqueta)

Los avisos marcados urgentes de la periferia, que el historial tiene de menos, pesan 2.26; los del centro, 0.88. `LogisticRegression` los recibe en `sample_weight`.

El TPR de la periferia sube de 0.500 a 0.597: ayuda, pero mucho menos que revisar 300 avisos. Reponderar corrige **cuántos** marcados hay en cada grupo, no **cuáles**: sigue aprendiendo de unas etiquetas que se equivocaban.

### 3. Un umbral por grupo

Descomenta el **PASO 3** y ejecuta:

```
--- PASO 3 ---
umbral del centro 0.500 · de la periferia 0.031
umbral por barrio      acierto 0.911 · cociente 1.006 · TPR centro 0.861 · TPR periferia 0.806
```

La tercera forma no toca el entrenamiento: cambia el **umbral** de decisión de un grupo. El modelo da una probabilidad, y por defecto se marca urgente desde 0.5. Aquí, la periferia se marca desde 0.031: el umbral que hace que marque la misma parte de avisos que el centro.

El cociente llega a 1.006 y el TPR de la periferia a 0.806, sin revisar nada. Dos precios:

- **Necesitas el grupo al decidir**, no solo al medir. En muchos contextos, tratar distinto a una persona por su grupo está prohibido, aunque sea para compensar.
- El umbral de 0.031 dice lo mal calibrado que está el modelo en la periferia: sus probabilidades no significan lo mismo que en el centro.

### 4. No se puede todo a la vez

Descomenta el **PASO 4** y ejecuta:

```
--- PASO 4 ---
grupo A: urgentes 0.301 · de los de puntuación 0.6-0.7, urgentes 0.638 · TPR 0.382 · FPR 0.096
grupo B: urgentes 0.101 · de los de puntuación 0.6-0.7, urgentes 0.639 · TPR 0.133 · FPR 0.010
```

Dos grupos con una puntuación **calibrada**: de los avisos con puntuación entre 0.6 y 0.7, un 64 % son urgentes en los dos. La puntuación significa lo mismo para todos. Y aun así, con el mismo umbral (0.5), el grupo A tiene TPR 0.382 y el B 0.133; FPR 0.096 y 0.010.

No es un error del modelo: es aritmética. Si dos grupos tienen **tasas base distintas** (30 % y 10 % de urgentes), una puntuación no puede estar calibrada en los dos y tener a la vez el mismo TPR y el mismo FPR, salvo que sea perfecta (Kleinberg, Mullainathan y Raghavan, 2016; Chouldechova, 2017).

Tienes que **elegir** qué medida importa en tu caso, y decirlo. En avisos urgentes, perder uno de verdad (TPR) suele ser peor que atender uno que no lo era (FPR).

### 5. La ficha del modelo

Descomenta el **PASO 5** y ejecuta:

```
--- PASO 5 ---
modelo de la ficha     acierto 0.920 · cociente 0.902 · TPR centro 0.896 · TPR periferia 0.823
salida/ficha.md: 9 líneas
```

Abre `salida/ficha.md`. Es una **ficha del modelo** (*model card*, Mitchell y otros, 2019) mínima: qué hace, para qué no sirve, con qué datos se entrenó, cómo le va **en cada grupo** y qué límites tiene. Las cifras salen de `report`, no se escriben a mano: si reentrenas, la ficha cambia con el modelo.

Una ficha no hace justo a un modelo; hace visible cómo es, para que quien lo use decida con esa información. Es lo que vas a escribir para el modelo del nivel de tu Observatorio en el proyecto.

Para terminar, combina los pasos 1 y 3: el modelo con 300 revisados y un umbral por grupo. ¿Mejora a los dos por separado?

## 🧯 Si algo sale mal

| Síntoma | Qué hacer |
|---|---|
| `KeyError: ('periferia', True)` en el paso 2 | Ningún aviso de entrenamiento de la periferia está marcado urgente: con una muestra tan pequeña, sube `rows` en `notices` |
| `TypeError: LogisticRegression.fit() got an unexpected keyword argument 'weights'` | El argumento se llama `sample_weight` |
| En el paso 3, el umbral de la periferia sale 0.5 | Has calculado `target` con las puntuaciones de la periferia: es la parte del **centro** la que hay que igualar |
| No encuentras `salida/ficha.md` en `starter/` | Has ejecutado desde otra carpeta: `salida` se crea donde estás. Ejecuta desde `starter/` |
| Números distintos a los del README | Has cambiado una semilla (`seed=41`, `random_state=41`, `random_state=1`, `seed=4`) o un tamaño: con los del archivo, sale exactamente esto |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Ejercicio 03 · Sesgos en los datos y en el modelo](../ejercicio-03-sesgos-en-datos-y-modelos/README.md) | **Ejercicio 04 · Mitigar y documentar** | [Proyecto · Observatorio, capa 40](../../3-proyecto/README.md) |
