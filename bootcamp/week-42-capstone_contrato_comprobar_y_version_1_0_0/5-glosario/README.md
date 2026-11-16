# Glosario — Semana 42

| Término | Definición |
|---|---|
| **Artefacto** | Lo que alguien puede descargar de una versión: el sdist, la rueda, una imagen Docker |
| **Aviso** | En `comprobar`, el estado de algo que falta y es opcional: los comandos que no lo usan funcionan, y el código de salida sigue siendo 0 |
| **Compatible hacia atrás** | Un cambio con el que todo lo que funcionaba con la versión anterior sigue funcionando: los scripts de quien usa tu CLI no se enteran |
| **Comprobación del entorno** (*health check*) | Un comando que revisa, antes de usar el sistema, que la configuración y los servicios que necesita están y responden: `comprobar` |
| **Contrato** | En tu Observatorio, `contrato.json`: la superficie de la CLI y la versión con la que se guardó. Un test lo compara con el código |
| **Conventional Commits** | El formato de los mensajes de commit (`feat:`, `fix:`, `feat!:`) que dice qué tipo de cambio es, y por tanto qué versión pide |
| **Cambio que rompe** (*breaking change*) | Un cambio que hace fallar algo que funcionaba: quitar un comando o una opción, o volver obligatorio un parámetro. Pide una versión mayor |
| **Deprecar** | Avisar de que algo se quitará en una versión futura, sin quitarlo todavía: sigue funcionando y avisa |
| **Etiqueta anotada** | Una etiqueta de Git con autor, fecha y mensaje (`git tag -a`). Las versiones se marcan con ellas |
| **Keep a Changelog** | Un formato de `CHANGELOG.md` para personas: la versión más nueva arriba, `[Unreleased]` para lo que viene y secciones `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed` y `Security` |
| **Ley de Hyrum** | Con suficientes usuarios, alguien dependerá de cualquier comportamiento observable de tu sistema, aunque no lo prometieras |
| **Registro de cambios** (*changelog*) | El archivo que cuenta, versión a versión, lo que cambia para quien usa el proyecto. No es la lista de commits |
| ***Release*** | En GitHub, una página con una etiqueta, sus notas y sus artefactos |
| **Rueda** (*wheel*) | El archivo `.whl`: el paquete ya construido, listo para instalar sin compilar nada |
| **sdist** | La distribución de código fuente (`.tar.gz`): el código y lo necesario para construir la rueda |
| **Superficie pública** | Lo que quien usa tu sistema puede ver y de lo que puede depender. En tu CLI: los comandos, sus opciones y sus argumentos, y si son obligatorios |
| **Versión mayor** | La primera parte de MAYOR.MENOR.PARCHE: sube cuando un cambio rompe la superficie pública |
| **Versión menor** | La segunda: sube cuando se añade algo sin romper nada |
| **Versión de parche** | La tercera: sube cuando se arregla un fallo sin cambiar la superficie |
| **Versionado semántico** (SemVer) | Numerar las versiones como MAYOR.MENOR.PARCHE, de forma que el número diga qué tipo de cambio hubo. Desde la 1.0.0, la API pública es una promesa |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
| -------- | ------ | --------- |
| [Videografía](../4-recursos/videografia/README.md) | **Glosario** | [Rúbrica de evaluación](../rubrica-evaluacion.md) |
