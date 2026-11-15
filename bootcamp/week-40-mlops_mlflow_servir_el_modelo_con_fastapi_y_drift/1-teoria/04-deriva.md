# 04 · Deriva: cuando los datos dejan de parecerse

⏱️ 50 min

## 🎯 Objetivos

- Distinguir la deriva de los datos, la de las etiquetas y la de concepto.
- Calcular el PSI de una columna numérica y de una categórica, y leer sus umbrales.
- Saber qué dice el test de Kolmogórov-Smirnov, y por qué depende tanto del tamaño.
- Vigilar por ventanas de tiempo y decidir qué hacer con una alarma.

## 1. El mundo cambia y el modelo no

Un modelo aprende la relación entre sus entradas y su salida **en los datos de entrenamiento**. Si los datos que recibe después son distintos, sus predicciones pueden empeorar sin ningún error en el código: nada falla, solo acierta menos. Eso es la **deriva** (*drift*).

| Tipo | Qué cambia | Ejemplo en tus estaciones | ¿Se ve sin etiquetas? |
|---|---|---|---|
| De los datos (*data drift*, *covariate shift*) | Las entradas: P(x) | Llegan el triple de medidas de Centro | Sí |
| De las etiquetas (*prior shift*) | Cuánto sale cada clase: P(y) | Un verano con muchos más niveles altos | En las predicciones, a medias |
| De concepto (*concept drift*) | La relación entre entradas y salida: P(y \| x) | La escala cambia y «bajo» pasa a ser por debajo de 20 | **No**: hacen falta etiquetas nuevas |

Y un caso que se parece: el **desfase entre entrenar y servir** (*training-serving skew*). No cambia el mundo: cambia cómo se preparan los datos (una unidad distinta, una columna en otro orden). Se ve como una deriva enorme desde el primer día.

## 2. El PSI

El **índice de estabilidad de la población** (*Population Stability Index*, PSI) compara dos repartos de proporciones: los del entrenamiento (*e*) y los nuevos (*a*):

> PSI = Σ (aᵢ − eᵢ) · ln(aᵢ / eᵢ)

Cada término es positivo cuando *a* y *e* difieren, y cero cuando coinciden. Los umbrales habituales:

| PSI | Lectura |
|---|---|
| Menos de 0.1 | Estable |
| De 0.1 a 0.25 | Deriva moderada: mírala |
| 0.25 o más | Deriva grave: actúa |

Son una convención de la industria, no un teorema: ajústalos a tu dominio.

**Para una columna categórica**, cada etiqueta es un término: su proporción antes y ahora. Una etiqueta que no estaba (o que desaparece) tiene proporción 0 en un lado, y ln(0) no existe: se cuenta como casi 0 (`EPSILON = 1e-4`), y el término sale grande. Es lo que quieres: una etiqueta nueva es deriva.

**Para una columna numérica**, primero se reparte en intervalos. Los de tu Observatorio son los **deciles de los datos de entrenamiento**: diez intervalos con el 10 % de las medidas cada uno. Los datos nuevos se cuentan en los mismos intervalos; los que caen fuera del mínimo o del máximo, en el primero o el último.

![Dos histogramas sobre los deciles del entrenamiento: las proporciones del entrenamiento son todas del 10 %; las de las medidas nuevas se acumulan en los últimos deciles, y cada diferencia suma al PSI](../0-assets/04-psi.svg)

El perfil que guardas al entrenar (`referencia.json`) son justamente esas proporciones y esos bordes: con él, comparas datos nuevos sin volver a leer los de entrenamiento.

## 3. El ruido de muestreo

Dos muestras del **mismo** proceso nunca tienen exactamente las mismas proporciones. En el ejercicio 04, 500 medidas sin ningún cambio dan PSI 0.019, y 200 medidas desplazadas solo 0.5 (en valores de 0 a 80) dan 0.14: «moderada» casi por casualidad. Con pocas medidas, el PSI tiene ruido; compara ventanas de un tamaño parecido, y no lo calcules con unas decenas.

## 4. Kolmogórov-Smirnov

El **test de Kolmogórov-Smirnov** (`scipy.stats.ks_2samp`) compara dos muestras numéricas: su estadístico es la mayor distancia entre sus distribuciones acumuladas, y su valor p dice cómo de raro sería verla si las dos vinieran de la misma distribución.

Tiene un problema práctico: **con muchas medidas, todo es significativo**. En el ejercicio 04, un desplazamiento de 0.5 en valores de 0 a 80:

| Medidas en cada muestra | p | PSI |
|---|---|---|
| 200 | 0.39 | 0.140 |
| 2000 | 0.088 | 0.010 |
| 50 000 | 0.0000 | 0.003 |

Con 50 000 medidas, el test dice que la diferencia es real, y lo es; pero es tan pequeña que no cambia ninguna predicción. Significativo no es importante (semana 28). El PSI mide **cuánto** cambia, y por eso tu Observatorio usa el PSI. Kolmogórov-Smirnov sirve para muestras pequeñas, o como segunda opinión.

## 5. Vigilar por ventanas

La deriva es un proceso: rara vez llega de golpe. Se vigila por **ventanas** (un día, una semana, una carga), cada una frente a la referencia del entrenamiento:

```
semana 4: PSI 0.035 · estable
semana 5: PSI 0.146 · moderada
semana 6: PSI 0.188 · moderada
semana 7: PSI 0.392 · grave
```

Y se vigila más de una cosa:

| Qué | Qué dice | ¿Necesita etiquetas? |
|---|---|---|
| Las entradas, una por una | Los datos cambian | No |
| La distribución de las predicciones | El modelo responde distinto | No |
| La métrica en datos nuevos etiquetados | El modelo acierta menos: incluye la deriva de concepto | Sí, y suelen llegar tarde |

La deriva de concepto no se ve en las entradas: en el ejercicio 04, la escala cambia, el PSI de todo sigue en 0.01, y la exactitud equilibrada baja de 0.881 a 0.697. Solo se ve comparando las predicciones con etiquetas nuevas.

## 6. Qué hacer con una alarma

`deriva` sale con código 1 si alguna columna tiene deriva grave: un programador de tareas o una CI lo detecta. Pero la alarma no decide sola:

1. **Mira los datos.** Muchas alarmas son un error de los datos, no un cambio del mundo: un sensor nuevo en otra unidad, una etiqueta mal escrita, una carga a medias. Eso se arregla en la fuente, no reentrenando.
2. **Si el cambio es real**, extrae una instantánea nueva (semana 29) y entrena: `entrenar` pasa la versión por la puerta.
3. **Después**, el perfil de la versión nueva es la referencia: la próxima `deriva` compara con él.

Reentrenar solo, cada vez que salta la alarma, también reentrena con los datos rotos. Por eso, en el nivel 1, la decisión es de una persona.

## ⚠️ Errores comunes

| Error | Por qué falla | Qué hacer |
|---|---|---|
| Calcular los intervalos con los datos nuevos | Cada ventana tendría sus propios bordes | Los deciles del entrenamiento, guardados en el perfil |
| Dejar fuera las etiquetas nuevas | Una etiqueta que el modelo nunca vio no cuenta | La unión de las etiquetas de los dos lados |
| Dividir por una proporción de 0 | PSI infinito | Un mínimo, `EPSILON` |
| Fiarse del valor p con muchas medidas | Todo es significativo | Mira el tamaño del cambio: el PSI |
| PSI con 30 medidas | Ruido | Ventanas de cientos |
| Reentrenar en cada alarma | Aprende de datos rotos | Mira primero los datos |

## ✅ Qué debes saber al terminar

- La deriva de los datos cambia las entradas; la de concepto, la relación con la salida, y solo se ve con etiquetas.
- El PSI compara proporciones: por debajo de 0.1, estable; de 0.25 en adelante, grave.
- Una columna numérica se reparte en los deciles del entrenamiento; una etiqueta nueva cuenta como deriva.
- Kolmogórov-Smirnov dice si hay diferencia; con muchas medidas, siempre la hay.
- Una alarma se mira antes de reentrenar.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
|---|---|---|
| [03 · Registro y despliegue](03-registro-y-despliegue.md) | **04 · Deriva** | [05 · MLOps en tu Observatorio](05-mlops-en-tu-observatorio.md) |
