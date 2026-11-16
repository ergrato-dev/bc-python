# Glosario — Semana 41

| Término | Definición |
|---|---|
| **Anonimato k** (*k-anonymity*) | Que cada combinación de cuasiidentificadores de una tabla aparezca al menos *k* veces: cada persona se confunde con al menos *k − 1* más |
| **Anonimizar** | Transformar los datos hasta que nadie pueda llegar a la persona, de forma irreversible. Lo anonimizado deja de ser dato personal |
| **Brecha de acierto** | En `equidad`, el acierto de la mejor etiqueta menos el de la peor, entre las que tienen medidas suficientes |
| **Calibración por grupo** | Que una puntuación signifique lo mismo en cada grupo: de los casos con 0.7, un 70 % positivos en todos |
| **Categoría especial de datos** | Los datos que el RGPD protege con más fuerza (art. 9): salud, origen étnico, religión, orientación sexual, biometría |
| **Combinación peligrosa** (*lethal trifecta*) | Acceso a datos privados, exposición a texto ajeno y una salida al exterior en el mismo sistema: con las tres, una inyección puede robar datos |
| **Cuasiidentificador** | Un dato que no identifica por sí solo, pero sí combinado con otros: edad, código postal, profesión |
| **Dato personal** | Cualquier información sobre una persona identificada o identificable, aunque no lleve su nombre |
| **Defensa en capas** | Apilar medidas que paran cosas distintas, porque ninguna lo para todo |
| **Desajuste** | En `equidad`, la mayor diferencia entre la parte real de un nivel en una etiqueta y la parte predicha. Mide cuánto exagera el modelo lo frecuente |
| **Escapar** | Cambiar los caracteres con significado (`<`, `>`, `&`) por su forma literal (`&lt;`, `&gt;`, `&amp;`) para que un texto no pueda cerrar una etiqueta |
| **Exfiltración** | Sacar datos de un sistema hacia fuera, por ejemplo en la dirección de una imagen que el navegador descarga |
| **Ficha del modelo** (*model card*) | Un documento que dice qué hace un modelo, para qué no sirve, con qué datos se entrenó y cómo le va en cada grupo |
| **HMAC** | Un resumen que mezcla el valor con una clave secreta: el mismo valor da el mismo resultado, y sin la clave no se puede probar nada |
| **Igualdad de oportunidades** | Que el TPR (la parte de positivos de verdad que el modelo acierta) sea igual en todos los grupos |
| **Inyección de prompts** | Un texto que se hace pasar por instrucciones para que el modelo haga algo que no debía |
| **Inyección indirecta** | La que escribe un tercero en algo que el sistema leerá después (una nota, una web, un correo), sin hablar con el modelo |
| **Mínimo privilegio** | Dar a cada pieza solo los permisos que necesita: un agente que solo lee no puede borrar, por mucho que se lo pidan |
| **Minimización** | El principio del RGPD de tratar solo los datos personales necesarios para la finalidad |
| **Modelo de amenazas** | Una tabla con lo que puede salir mal, quién podría hacerlo, qué lo para y qué queda sin cubrir |
| **NER** (*named entity recognition*) | Reconocer en un texto nombres de personas, lugares u organizaciones con un modelo, porque no tienen forma fija |
| **Normalizar** | En `safety`, pasar un texto a minúsculas, sin tildes y sin caracteres invisibles antes de buscar en él |
| **Paridad demográfica** | Que la parte de decisiones positivas sea igual en todos los grupos |
| **Privacidad diferencial** | Añadir ruido calculado a los resultados para que ninguno cambie mucho por una sola persona |
| **Probabilidades igualadas** (*equalized odds*) | Que el TPR y el FPR sean iguales en todos los grupos |
| **Proxy** | Una columna que delata otra: la distancia delata el barrio; el código postal, el origen |
| **Redactar** (*redact*) | Tapar un dato en un texto, cambiándolo por su tipo: `[telefono]` |
| **Regla del 80 %** | Un indicio práctico de discriminación: un grupo recibe menos del 80 % de las decisiones positivas que el que más recibe |
| **Reglamento de IA** (*AI Act*) | El Reglamento (UE) 2024/1689, que clasifica los sistemas de IA por riesgo y pide más cuanto mayor es |
| **Reponderar** | Dar a cada fila un peso al entrenar para que el grupo y la etiqueta pesen como si fueran independientes |
| **RGPD** | El Reglamento General de Protección de Datos (UE) 2016/679 |
| **Sesgo de representación** | Que un grupo tenga pocos datos: el modelo aprende peor de él y su métrica tiene más ruido |
| **Sesgo histórico** | Que las etiquetas recojan decisiones pasadas injustas, no la verdad |
| **Seudonimizar** | Cambiar un dato por un código estable que, con una clave, se puede deshacer. Sigue siendo dato personal |
| **Tasa base** | La parte de positivos de un grupo: un 30 % de urgentes en uno y un 10 % en otro |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Videografía](../4-recursos/videografia/README.md) | **Glosario** | [Rúbrica de evaluación](../rubrica-evaluacion.md) |
