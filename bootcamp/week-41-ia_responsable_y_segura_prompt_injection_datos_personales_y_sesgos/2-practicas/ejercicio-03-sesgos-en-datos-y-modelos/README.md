# Ejercicio 03 — Sesgos en los datos y en el modelo

⏱️ 1 h 30 min · Teoría previa: [04](../../1-teoria/04-sesgos-y-equidad.md)

## Objetivo

Medir si un modelo trata igual a dos grupos, con scikit-learn y pandas:

- las tasas de cada grupo en los datos;
- la paridad demográfica y la regla del 80 %;
- por qué quitar la columna del grupo no basta: los *proxies*;
- la igualdad de oportunidades, frente al historial y frente a la verdad;
- cuánto se puede fiar uno del acierto de un grupo pequeño.

Es un ejercicio **guiado**: descomentas cada paso de `main.py`, lo ejecutas y comparas la salida con la de este README. No se entrega.

## Antes de empezar

```bash
cd bootcamp/week-41-ia_responsable_y_segura_prompt_injection_datos_personales_y_sesgos/2-practicas/ejercicio-03-sesgos-en-datos-y-modelos/starter
uv run python main.py
```

```
Ejercicio 03 · Sesgos en los datos y en el modelo
3000 avisos: 2100 para entrenar, 900 para medir
```

`notices` genera avisos de vecinos de un barrio del centro o de la periferia, con cinco columnas:

| Columna | Qué es |
|---|---|
| `barrio` | `centro` (80 %) o `periferia` (20 %) |
| `gravedad` | Lo grave que es el aviso: la misma distribución en los dos barrios |
| `distancia` | Kilómetros a la estación más cercana: unos 2 en el centro, unos 8 en la periferia |
| `urgente` | Si de verdad era urgente: depende solo de la gravedad |
| `marcado` | Si quien lo atendió lo marcó urgente: con la misma gravedad, la periferia se marcaba menos |

Es un caso inventado, con el sesgo puesto a propósito en `marcado`: así sabes la respuesta y puedes ver si las medidas la encuentran. En la vida real solo tendrías `marcado`.

## Pasos

### 1. Las tasas de cada grupo

Descomenta el **PASO 1** y ejecuta:

```
--- PASO 1 ---
           avisos  gravedad  urgentes  marcados
barrio                                         
centro       2389    -0.006     0.306     0.311
periferia     611    -0.028     0.313     0.113
```

La periferia tiene una cuarta parte de avisos que el centro, la misma gravedad media y la misma parte de urgentes de verdad (0.31). Pero en el historial, solo el 11 % de sus avisos se marcaron urgentes, frente al 31 % del centro.

Es un **sesgo histórico**: las etiquetas recogen cómo se decidía, no cómo era el mundo. Un modelo entrenado con `marcado` aprende a decidir igual.

### 2. Paridad demográfica

Descomenta el **PASO 2** y ejecuta:

```
--- PASO 2 ---
marcados urgentes: centro 0.324 · periferia 0.120
diferencia 0.203 · cociente 0.37 (la regla del 80 %: False)
```

`fit` entrena una regresión logística con las etiquetas del historial y predice los avisos de prueba. `parity` cuenta qué parte de los avisos de cada barrio marca urgentes.

- La **paridad demográfica** pide que esa parte sea igual en los dos grupos. Aquí la diferencia es de 0.20.
- La **regla del 80 %** (de la selección de personal en EE. UU.) mira el cociente: si un grupo recibe menos del 80 % de lo que recibe el otro, hay indicio de discriminación. Aquí, 0.37.

La paridad demográfica no mira si cada decisión es correcta: solo cuántas salen de cada tipo. Aquí sirve porque sabes que la gravedad es igual en los dos barrios; si no lo fuera, una tasa distinta podría ser justa.

### 3. Quitar la columna no basta

Descomenta el **PASO 3** y ejecuta:

```
--- PASO 3 ---
sin barrio: cociente 0.55
solo gravedad: cociente 0.97
la distancia acierta el barrio en el 99.4% de los avisos
```

Sin la columna `barrio`, el cociente mejora, pero sigue lejos de 0.8: la `distancia` dice el barrio en el 99.4 % de los avisos. El modelo no necesita saber el barrio; le basta un **proxy**, una columna que lo delata. En datos de personas, un código postal, un nombre o un idioma hacen lo mismo con el origen o el género.

Solo con la gravedad, el cociente es 0.97: casi igual. Pero el modelo sigue entrenado con `marcado`, y lo pagará en el paso 4.

Quitar la columna sensible tiene otro coste: sin ella, **ya no puedes medir** el sesgo. Para auditar un modelo necesitas saber a qué grupo pertenece cada fila, aunque el modelo no lo use.

### 4. Igualdad de oportunidades

Descomenta el **PASO 4** y ejecuta:

```
--- PASO 4 ---
frente al historial (marcado):
           acierto    TPR    FPR
barrio                          
centro       0.918  0.835  0.038
periferia    0.913  0.900  0.086
frente a lo que de verdad era urgente:
           acierto    TPR    FPR
barrio                          
centro       0.916  0.861  0.057
periferia    0.825  0.500  0.008
```

`rates_by_group` mide el modelo sin barrio en cada grupo:

- **TPR** (tasa de verdaderos positivos): de los avisos urgentes, cuántos marca. La **igualdad de oportunidades** pide que sea igual en los dos grupos.
- **FPR** (tasa de falsos positivos): de los no urgentes, cuántos marca. Las **probabilidades igualadas** piden que TPR y FPR sean iguales.

Frente al historial, el modelo parece justo: acierta lo mismo en los dos barrios, y su TPR es incluso mayor en la periferia. Frente a lo que de verdad era urgente, deja sin marcar **la mitad** de los avisos urgentes de la periferia (TPR 0.500), y solo el 14 % de los del centro.

Es la lección más importante del ejercicio: **si mides con etiquetas sesgadas, el sesgo no se ve**. El modelo reproduce el historial a la perfección, y el historial era injusto.

### 5. Pocos datos, más error

Descomenta el **PASO 5** y ejecuta:

```
--- PASO 5 ---
centro: 717 avisos de prueba · acierto 0.911 [0.890, 0.930]
periferia: 183 avisos de prueba · acierto 0.918 [0.880, 0.956]
```

El modelo con solo la gravedad, frente a lo urgente de verdad, con un **intervalo del 95 %** por remuestreo (bootstrap, semana 28). Los dos aciertos se parecen, pero el intervalo de la periferia es casi el doble de ancho: con 183 avisos, el acierto de un grupo baila mucho más que con 717.

Por eso tu Observatorio no compara etiquetas con menos de 30 medidas (`fairness.MIN_ROWS`): una brecha entre grupos pequeños puede ser solo ruido. Y por eso un grupo con pocos datos (un **sesgo de representación**) es doblemente difícil: el modelo aprende peor de él, y tú mides peor cómo le va.

Para terminar, cambia `p=[0.8, 0.2]` por `p=[0.95, 0.05]` en `notices`. ¿Qué pasa con el intervalo de la periferia en el paso 5?

## 🧯 Si algo sale mal

| Síntoma | Qué hacer |
|---|---|
| `KeyError: 'periferia'` en `parity` | Ningún aviso de prueba de la periferia sale marcado, o el reparto no tiene periferia: deja `stratify=data["barrio"]` en `train_test_split` |
| `ValueError: The feature names should match those that were passed during fit` | Las columnas de prueba no son las de entrenamiento: `fit` las alinea con `reindex(columns=x.columns, fill_value=0)` |
| `TPR` o `FPR` salen `NaN` | Ese grupo no tiene ningún aviso urgente (o ninguno que no lo sea) en la prueba: la media de nada no existe. Pasa con grupos muy pequeños: sube `rows` |
| Números distintos a los del README | Has cambiado una semilla (`seed=41`, `random_state=41`, `seed=5`) o un tamaño: con los del archivo, sale exactamente esto |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Ejercicio 02 · Inyección de prompts](../ejercicio-02-inyeccion-de-prompts/README.md) | **Ejercicio 03 · Sesgos en los datos y en el modelo** | [Ejercicio 04 · Mitigar y documentar](../ejercicio-04-mitigar-y-documentar/README.md) |
