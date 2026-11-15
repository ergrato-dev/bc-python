# Glosario — Semana 40

| Término | Definición |
|---|---|
| **Alias** | En el registro de MLflow, un nombre que apunta a una versión y se puede mover, como `produccion`. Moverlo es desplegar, y moverlo atrás, deshacer el despliegue |
| **Almacén de artefactos** | Donde MLflow guarda los archivos de cada run: modelos, perfiles, figuras. Un volumen con el servidor; `mlruns/` en local |
| **Almacén de runs** (*backend store*) | Donde MLflow guarda experimentos, runs, parámetros, métricas y el registro de modelos: PostgreSQL con el servidor, SQLite en local |
| **Artefacto** | Un archivo registrado en un run: lo que no es un número ni un texto corto |
| **Autolog** | La función de MLflow que registra sola lo que hace una biblioteca al entrenar: parámetros, métricas y el modelo |
| **Deriva** (*drift*) | Que los datos que recibe un modelo dejen de parecerse a los de su entrenamiento |
| **Deriva de concepto** | Que cambie la relación entre las entradas y la salida. No se ve en las entradas: hacen falta etiquetas nuevas |
| **Deriva de los datos** | Que cambie la distribución de las entradas, como la proporción de cada etiqueta o los valores |
| **Desfase entre entrenar y servir** (*training-serving skew*) | Que las entradas se preparen de una forma al entrenar y de otra al predecir |
| **Experimento** | En MLflow, un grupo de runs que se comparan entre sí |
| **Firma** (*signature*) | El esquema de las entradas y de la salida de un modelo guardado. El sabor `python_function` la comprueba antes de predecir |
| **Kolmogórov-Smirnov** | Un test que compara dos muestras numéricas por la mayor distancia entre sus distribuciones acumuladas. Con muchas medidas, todo sale significativo |
| **Linaje** | Lo que une un modelo con el código, los datos y los parámetros con los que se entrenó |
| **MLflow** | Una plataforma de código abierto para el ciclo de vida de los modelos: seguimiento, formato de modelo y registro |
| **`mlflow-skinny`** | El cliente de MLflow, sin servidor ni interfaz web: lo que usa tu Observatorio |
| **MLOps** | Las prácticas para llevar un modelo a producción y mantenerlo: repetirlo, elegirlo con una regla, servirlo y vigilarlo |
| **Perfil** | Lo que tu Observatorio guarda de los datos de entrenamiento para compararlos después: la proporción de cada etiqueta y los deciles del valor |
| **pickle** | El formato de serialización de Python. Cargar un pickle puede ejecutar código: nunca uno de una fuente en la que no confías |
| **PSI** (*Population Stability Index*) | Un índice que compara dos repartos de proporciones. Por debajo de 0.1, estable; de 0.25 en adelante, deriva grave |
| **Puerta** | La regla escrita que decide si una versión nueva pasa a producción. En tu Observatorio: gana a la referencia en todos los pliegues y no empeora la producción |
| **Registro de modelos** (*Model Registry*) | La parte de MLflow que da nombre a los modelos y numera sus versiones |
| **Run** | Una ejecución registrada en MLflow: sus parámetros, métricas, etiquetas, datos y artefactos |
| **Sabor** (*flavor*) | Una forma de cargar un modelo de MLflow: `sklearn` da el pipeline; `python_function`, un objeto genérico con `predict` |
| **skops** | Un formato para guardar modelos de scikit-learn que solo reconstruye tipos de confianza. MLflow 3 lo usa por defecto |
| **URI de seguimiento** | Dónde habla el cliente de MLflow: `sqlite:///mlflow.db` o la URL de un servidor |
| **Ventana** | El trozo de tiempo (un día, una semana, una carga) cuyos datos se comparan con la referencia |
| **Versión** | Un modelo guardado dentro de un modelo registrado, con su número: 1, 2, 3... |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Videografía](../4-recursos/videografia/README.md) | **Glosario** | [Rúbrica de evaluación](../rubrica-evaluacion.md) |
