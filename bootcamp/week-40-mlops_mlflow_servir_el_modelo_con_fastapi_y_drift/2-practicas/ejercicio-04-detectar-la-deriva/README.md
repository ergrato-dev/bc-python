# Ejercicio 04 — Detectar la deriva

⏱️ 1 h 30 min · Teoría previa: [04](../../1-teoria/04-deriva.md)

## Objetivo

Medir cuánto se parecen unos datos nuevos a los del entrenamiento, con NumPy y SciPy, sin MLflow:

- el PSI de una columna numérica, sobre los deciles de la referencia;
- el test de Kolmogórov-Smirnov, y por qué depende tanto del tamaño de la muestra;
- el PSI de una columna categórica, con etiquetas que aparecen y desaparecen;
- vigilar por semanas y dar la alarma;
- la deriva de concepto, que el PSI no ve.

Es un ejercicio **guiado**: descomentas cada paso de `main.py`, lo ejecutas y comparas la salida con la de este README. No se entrega.

## Antes de empezar

```bash
cd bootcamp/week-40-mlops_mlflow_servir_el_modelo_con_fastapi_y_drift/2-practicas/ejercicio-04-detectar-la-deriva/starter
uv run python main.py
```

```
Ejercicio 04 · Detectar la deriva
referencia: 2000 medidas, valor medio 29.3
```

`measurements` genera medidas como las de `entrenamiento.csv`, con tres mandos para cambiarlas:

| Argumento | Qué cambia | Tipo de deriva |
|---|---|---|
| `shift` | Suma un número a todos los valores | De los datos, en el valor |
| `weights` | Cuánto sale cada etiqueta (y etiquetas nuevas) | De los datos, en la etiqueta |
| `scale` | Los bordes de la escala: dónde empieza medio y dónde alto | De concepto |

`reference` son las medidas del «entrenamiento». `psi` es la función de tu Observatorio, y `level` traduce el PSI a estable, moderada o grave.

## Pasos

### 1. El PSI de un valor

Descomenta el **PASO 1** y ejecuta:

```
desplazados  0.0: PSI 0.019 · estable
desplazados  2.0: PSI 0.021 · estable
desplazados  5.0: PSI 0.138 · moderada
desplazados 10.0: PSI 0.347 · grave
```

`value_psi` reparte la referencia en sus **deciles**, diez intervalos con el 10 % de las medidas cada uno, y cuenta qué proporción de las medidas nuevas cae en cada uno. Lo que cae fuera del mínimo o del máximo de la referencia va al primero o al último (`np.clip`): un valor nunca visto es deriva, no un error.

Sin ningún cambio, el PSI no es 0: dos muestras del mismo proceso nunca tienen las mismas proporciones. Con 500 medidas, ese ruido es 0.019. Un desplazamiento de 2 en valores de 0 a 80 no se distingue del ruido; uno de 10, sí.

### 2. Kolmogórov-Smirnov y el tamaño

Descomenta el **PASO 2** y ejecuta:

```
   200 y    200 medidas, desplazadas 0.5: KS 0.090, p 0.3935 · PSI 0.140
  2000 y   2000 medidas, desplazadas 0.5: KS 0.040, p 0.0883 · PSI 0.010
 50000 y  50000 medidas, desplazadas 0.5: KS 0.015, p 0.0000 · PSI 0.003
```

Las tres filas comparan dos muestras con el mismo cambio, minúsculo: 0.5.

- **El test** (`ks_2samp`) mide la mayor distancia entre las dos distribuciones acumuladas, y su valor p dice si esa distancia sería rara sin ningún cambio. Con 50 000 medidas, detecta el desplazamiento: p = 0.0000. Tiene razón, y no sirve de nada: 0.5 no cambia ninguna predicción.
- **El PSI** mide cuánto cambian las proporciones: 0.003, estable. Pero con 200 medidas da 0.140, «moderada», por puro ruido de muestreo.

Las dos lecciones: significativo no es importante (semana 28), y el PSI necesita ventanas de cientos de medidas.

### 3. El PSI de una etiqueta

Descomenta el **PASO 3** y ejecuta:

```
             igual: PSI 0.013 · estable
el doble de Centro: PSI 0.163 · moderada
           sin Sur: PSI 1.571 · grave
        con Puerto: PSI 0.892 · grave
```

Para una etiqueta, cada término del PSI es una etiqueta: su proporción antes y ahora. `label_psi` usa la **unión** de las etiquetas de los dos lados, con 0 para la que falta. Con un 0, el logaritmo no existe, y `psi` lo cambia por `EPSILON` (0.0001): el término sale grande, y es lo que quieres. Una estación que deja de enviar datos (`sin Sur`) o una que el modelo nunca vio (`con Puerto`) son deriva grave, aunque todo lo demás siga igual.

### 4. Vigilar por semanas

Descomenta el **PASO 4** y ejecuta:

```
semana 1: PSI 0.029 · estable
semana 2: PSI 0.038 · estable
semana 3: PSI 0.016 · estable
semana 4: PSI 0.035 · estable
semana 5: PSI 0.146 · moderada
semana 6: PSI 0.188 · moderada
semana 7: PSI 0.392 · grave
semana 8: PSI 0.626 · grave
primera alarma: semana 7
```

Ocho semanas de 300 medidas, cada una frente a la **misma** referencia, la del entrenamiento. Desde la semana 5, los valores suben 3 cada semana. La deriva va entrando poco a poco: dos semanas de «moderada» avisan antes de la alarma.

Es lo que hace `observatorio deriva` con cada instantánea nueva: el código de salida 1 es la alarma, y un programador de tareas puede mirarlo cada semana.

### 5. Deriva de concepto

Descomenta el **PASO 5** y ejecuta:

```
la escala de siempre: PSI de la etiqueta 0.010, del valor 0.018 · exactitud equilibrada 0.881
la escala nueva: PSI de la etiqueta 0.010, del valor 0.018 · exactitud equilibrada 0.697
```

El modelo predice el nivel a partir de la etiqueta, entrenado con la escala de siempre (bajo hasta 10, alto desde 50). Después, la escala cambia (bajo hasta 20, alto desde 35). Las etiquetas y los valores son **los mismos**: los dos PSI siguen en 0.01. Lo que cambia es la relación entre la entrada y la salida, y el modelo acierta mucho menos.

Ningún PSI de las entradas detecta la deriva de concepto. Solo se ve comparando las predicciones con **etiquetas nuevas**, que en la vida real llegan tarde (alguien tiene que medir y clasificar). Por eso un sistema serio vigila las entradas, que son baratas, y además mide la métrica cuando llegan las etiquetas.

Para terminar, calcula el PSI de las **predicciones** del modelo en las dos escalas del paso 5. ¿Cambian? ¿Por qué?

## 🧯 Si algo sale mal

| Síntoma | Qué hacer |
|---|---|
| `RuntimeWarning: divide by zero encountered in log` | Has quitado el `np.clip(..., EPSILON, None)` de `psi`: una proporción de 0 hace infinito el logaritmo |
| El PSI de «con Puerto» sale bajo | `label_psi` solo mira las etiquetas de la referencia: usa la unión de los dos lados |
| `ValueError: bins must increase monotonically` | Hay valores repetidos en los deciles de una muestra pequeña: usa más medidas, o `np.unique` sobre los bordes, como tu Observatorio |
| Números distintos a los del README | Has cambiado una semilla (`seed=`) o un tamaño: con los del archivo, sale exactamente esto |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Ejercicio 03 · Servir un modelo con FastAPI](../ejercicio-03-servir-un-modelo-con-fastapi/README.md) | **Ejercicio 04 · Detectar la deriva** | [Proyecto · Observatorio, capa 39](../../3-proyecto/README.md) |
