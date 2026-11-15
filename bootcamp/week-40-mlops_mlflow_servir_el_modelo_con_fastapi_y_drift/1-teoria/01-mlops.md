# 01 · MLOps: la vida de un modelo después del notebook

⏱️ 50 min

## 🎯 Objetivos

- Saber qué le pasa a un modelo después de entrenarlo, y qué puede salir mal en cada paso.
- Distinguir el código, los datos y el modelo, que cambian por separado.
- Conocer las cuatro piezas que añades esta semana: seguimiento, registro, servicio y vigilancia.
- Saber qué deja fuera esta semana y cuándo hace falta.

## 1. El modelo no termina en `fit`

Desde la semana 31 entrenas modelos, los validas por pliegues y comparas su métrica con una referencia. Todo eso pasa en tu máquina, en un comando que termina. Un modelo **en producción** sigue vivo después:

- alguien lo carga, a veces semanas después, y tiene que ser **el mismo** que validaste;
- otros programas le piden predicciones, y cada respuesta tiene que llegar rápido;
- los datos que recibe cambian, y el modelo no se entera;
- alguien entrena una versión nueva, y hay que decidir si sustituye a la anterior.

**MLOps** es el nombre de las prácticas que se ocupan de esa vida: lo que DevOps es para el código, aplicado a modelos. No es una herramienta: es contestar bien a cuatro preguntas.

| Pregunta | Si no la contestas | Esta semana |
|---|---|---|
| ¿De dónde salió este modelo? | Nadie puede repetirlo ni explicar por qué predice lo que predice | Seguimiento de experimentos con MLflow |
| ¿Cuál es el modelo bueno ahora? | Se despliega el último que alguien entrenó, sea mejor o peor | Registro de modelos, versiones y un alias de producción |
| ¿Cómo lo usan los demás? | Cada programa copia un `.pkl` y lo carga a su manera | Una API con FastAPI que carga la versión de producción |
| ¿Sigue valiendo? | Las predicciones empeoran en silencio | Vigilar la deriva de los datos |

![El ciclo de vida de un modelo: datos, entrenar y validar, registrar, la puerta, producción, servir, vigilar la deriva y, si deriva, volver a entrenar](../0-assets/01-ciclo-de-vida.svg)

## 2. Tres cosas que cambian por separado

En un programa normal, el comportamiento depende del código, y Git guarda el código. Un modelo depende de tres cosas:

| Qué | Dónde lo guardas | Qué lo identifica |
|---|---|---|
| El código que entrena | Git | Un commit |
| Los datos con los que entrena | Tu instantánea (semana 29) | Su huella SHA-256 |
| El modelo entrenado | El registro de MLflow | Un nombre y un número de versión |

El mismo código con otros datos da otro modelo. Los mismos datos con otra `C` dan otro modelo. Por eso no basta con Git: cada modelo tiene que llevar apuntado con qué código, qué datos y qué parámetros salió. A eso se le llama **linaje**. En tu Observatorio, cada run de MLflow guarda la huella de la instantánea, los parámetros y las métricas, y cada versión del registro apunta a su run.

## 3. Lo que puede salir mal

| Fallo | Cómo se ve | Qué lo evita |
|---|---|---|
| Entrenar con unos datos y no saber cuáles | Nadie repite el resultado | La huella de la instantánea en el run |
| Probar diez configuraciones y quedarse con «la que iba bien» | Nadie recuerda cuál era | Un run por configuración, con sus parámetros y su métrica |
| Desplegar un modelo peor que el anterior | La métrica de producción baja de un día para otro | Una puerta antes de producción |
| Cargar un modelo con otras versiones de las bibliotecas | Errores raros, o predicciones distintas sin ningún error | Las dependencias guardadas con el modelo |
| Cargar un archivo de modelo de alguien que no conoces | Ejecuta su código en tu máquina | Un formato que no ejecuta código (teoría 03) |
| Que las entradas al predecir no sean como al entrenar | Una columna que falta o cambia de tipo | La firma del modelo |
| Que el mundo cambie | El modelo acierta cada vez menos | Vigilar la deriva (teoría 04) |

Ninguno de estos fallos lanza una excepción en tu código de entrenamiento. Por eso hacen falta herramientas aparte.

## 4. Entrenar y servir son dos programas

Un modelo se **entrena** de vez en cuando (un comando, un trabajo programado), y se **sirve** todo el tiempo (una API que contesta peticiones). Son dos programas distintos, que pueden correr en máquinas distintas y con meses de diferencia. Lo único que comparten es el modelo guardado, y por eso el modelo guardado tiene que llevar todo lo necesario para usarlo: el preprocesado dentro del pipeline (semana 32), la firma y las dependencias.

Esta separación tiene un fallo clásico: preparar las entradas de una forma al entrenar y de otra al predecir (por ejemplo, escalar con la media de los datos nuevos en vez de con la del entrenamiento). Si todo el preprocesado va dentro del `Pipeline` que guardas, el fallo no puede ocurrir: la API llama a `predict` y el pipeline hace lo mismo que hizo en `fit`.

## 5. Niveles de madurez

No todo el mundo necesita lo mismo. Una forma habitual de verlo:

| Nivel | Cómo es | Cuándo basta |
|---|---|---|
| 0 · A mano | Un notebook entrena y alguien copia el modelo | Un análisis que se hace una vez |
| 1 · Repetible | Un comando entrena, registra y despliega con una regla; la API carga el modelo de producción; algo vigila los datos | Un equipo pequeño, un modelo o pocos: **esta semana** |
| 2 · Automático | Un trabajo programado vuelve a entrenar al detectar deriva, con pruebas, en un pipeline de CI/CD | Muchos modelos, o modelos que caducan rápido |

Esta semana llegas al nivel 1. El 2 son las mismas piezas unidas por un orquestador: no cambia ninguna idea.

## 6. Lo que esta semana no hace

| Pieza | Para qué sirve | Por qué no ahora |
|---|---|---|
| Kubernetes, varias réplicas | Servir mucho tráfico | Tu API en un contenedor sirve cientos de predicciones por segundo |
| Un *feature store* | Compartir variables calculadas entre muchos modelos y equipos | Tienes un modelo y dos entradas |
| Pruebas A/B o *canary* | Comparar dos modelos con tráfico real | Necesitas usuarios de verdad |
| Volver a entrenar solo | Reaccionar a la deriva sin nadie | Primero hay que saber medirla; decidir sigue siendo de una persona |

Cuando tengas el problema, las herramientas existen. Añadirlas antes es complejidad que alguien tiene que mantener.

## ⚠️ Errores comunes

| Error | Por qué falla | Qué hacer |
|---|---|---|
| Guardar el modelo como `modelo_final_v2_bueno.pkl` | Nadie sabe con qué datos ni qué parámetros salió | Un registro de modelos con versiones |
| Desplegar el último modelo entrenado | El último no es el mejor | Una puerta con una regla escrita |
| Preparar las entradas fuera del pipeline | Al servir se preparan distinto | Todo el preprocesado dentro del `Pipeline` |
| Dar por bueno un modelo para siempre | Los datos cambian | Vigila la deriva |
| Montar la infraestructura del nivel 2 para un modelo | Mucho que mantener y nada que ganar | Empieza por el nivel 1 |

## ✅ Qué debes saber al terminar

- Un modelo en producción tiene que ser repetible, elegido con una regla, fácil de usar y vigilado.
- El código, los datos y el modelo cambian por separado: el linaje los une.
- Entrenar y servir son programas distintos que solo comparten el modelo guardado.
- El nivel 1 de madurez es un comando que entrena y registra, una API que sirve la versión de producción y algo que vigila los datos.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
|---|---|---|
| [Semana 40](../README.md) | **01 · MLOps** | [02 · Seguimiento de experimentos](02-seguimiento-de-experimentos.md) |
