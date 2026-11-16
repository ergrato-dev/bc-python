# 01 · Del proyecto al producto

⏱️ 45 min

## 🎯 Objetivos

- Saber qué cambia cuando un proyecto pasa a ser un producto que usan otras personas.
- Entender las versiones semánticas y qué promete la versión 1.0.0.
- Decidir qué es público en tu Observatorio y qué es un detalle interno.
- Conocer lo que la 1.0.0 no promete.

## 1. Una semana sin tema nuevo

Llevas cuarenta y una semanas añadiendo capas a tu Observatorio. Esta semana no aprendes una biblioteca nueva: **cierras**. Tu proyecto deja de ser algo que funciona en tu máquina y pasa a ser algo que otra persona puede instalar, usar y en lo que puede confiar.

Una forma práctica de decir que un proyecto está **terminado**: alguien que no eres tú puede

1. **instalarlo** sin preguntarte nada: `README.md`, `uv.lock`, `compose.yaml`, `.env.example`;
2. **saber si su máquina está lista** antes de que falle un comando: `observatorio comprobar`;
3. **usarlo en sus scripts** sabiendo que no se romperán con la próxima versión: el contrato y las versiones semánticas;
4. **saber qué ha cambiado** entre una versión y otra: `CHANGELOG.md` y las *releases* de GitHub;
5. **confiar en él**: la CI en verde, los tests, la imagen Docker escaneada y el modelo de amenazas.

Casi todo eso ya lo tienes, repartido por cuarenta y una semanas. Esta semana añades lo que falta (los puntos 2, 3 y 4) y publicas la versión **1.0.0**.

## 2. Las versiones semánticas

Desde la semana 8, tu `pyproject.toml` tiene una versión: `0.8.0`, `0.9.0`… hasta `0.41.0`. Allí viste que sigue el **versionado semántico** (*Semantic Versioning*, SemVer); ahora te toca usarlo de verdad. Una versión son tres números, `MAYOR.MENOR.PARCHE`, y cada uno dice algo:

| Sube… | Cuando… | Ejemplo |
|---|---|---|
| **PARCHE** | arreglas un fallo sin cambiar cómo se usa | `1.4.2` → `1.4.3` |
| **MENOR** | añades algo y todo lo de antes sigue funcionando | `1.4.3` → `1.5.0` |
| **MAYOR** | cambias algo de forma que quien lo usaba tiene que cambiar también | `1.5.0` → `2.0.0` |

Al subir un número, los de su derecha vuelven a cero: después de `1.9.2` viene `1.10.0`, no `1.10.2`. Y las versiones se comparan **como números**: `1.10.0` es mayor que `1.9.2`, aunque como texto `"1.10.0" < "1.9.2"`. Lo verás en el ejercicio 01.

La especificación tiene dos reglas que importan esta semana:

- **La versión 0.y.z es de desarrollo**: cualquier cosa puede cambiar en cualquier momento. Por eso has podido renombrar comandos y opciones durante cuarenta semanas sin romper ninguna promesa.
- **La versión 1.0.0 define la API pública.** A partir de ahí, romperla obliga a subir la versión mayor.

> 💡 SemVer también admite versiones previas como `1.0.0-rc.1` y metadatos como `1.0.0+build.5`. Tu Observatorio no los usa, así que `release.Version` los rechaza: una etiqueta que no entiendes es mejor rechazarla que leerla mal.

## 3. Qué es público en tu Observatorio

«API pública» suena a HTTP, pero es más amplio: es **todo aquello de lo que alguien puede depender**. Para tu Observatorio:

| Pieza | ¿Pública? | Por qué |
|---|---|---|
| Los comandos de la CLI, sus opciones y sus argumentos | Sí | Alguien los escribe en un script o en un `cron` |
| Los códigos de salida (0, 1, 2) | Sí | `revisar notas.csv && indexar notas.csv` depende de ellos |
| La API HTTP: rutas, parámetros y esquemas | Sí | Otro programa la llama |
| Los formatos de los archivos que lees: CSV de medidas, `escala.json` | Sí | Alguien los genera con su propio programa |
| Las variables `OBSERVATORIO_*` | Sí | Están en el `.env` de otra máquina |
| Las tablas de Rich que escribe la CLI | No | Son para personas; un script no debería analizarlas |
| Las funciones de `observatorio.core` | No | Son la cocina: pueden cambiar en cualquier versión |
| El esquema de PostgreSQL | No | Lo cambian las migraciones de Alembic, no quien usa la CLI |

La tabla no es la única correcta: es una **decisión**, y tienes que escribirla. Si no dices que `core` es interno, alguien lo importará en su notebook y, cuando lo cambies, para esa persona habrás roto la 1.0.0. En el proyecto escribirás tu tabla en el `README.md` de tu repositorio.

Esta semana proteges con un test la primera fila, la superficie de la CLI: es la que más se usa y la más fácil de romper sin darte cuenta. Las demás se protegen con los tests que ya tienes: `test_api.py` comprueba las rutas, `test_cli.py` los códigos de salida y `test_sources.py` los formatos.

## 4. Lo que la 1.0.0 no promete

La 1.0.0 no significa:

- **Que no tenga fallos.** Significa que, cuando los arregles, sale la 1.0.1 y nada de lo que funcionaba deja de funcionar.
- **Que no cambie.** Puedes añadir comandos durante años con versiones 1.x. Lo que no puedes es quitarlos sin pasar a la 2.0.0.
- **Que sea para siempre.** Una versión mayor nueva es legítima: se anuncia, se explica en el `CHANGELOG.md` y, si puedes, se avisa antes (lo verás en la teoría 02).

Y una regla que no tiene excepciones: **una versión publicada no se cambia.** Si la etiqueta `v1.0.0` tiene un fallo, publicas la `v1.0.1`; no mueves la etiqueta. Quien descargó la 1.0.0 tiene que poder volver a descargar exactamente lo mismo.

## ✅ Resumen

- Un proyecto está terminado cuando otra persona puede instalarlo, comprobarlo, usarlo en sus scripts y saber qué cambió.
- SemVer: PARCHE arregla, MENOR añade, MAYOR rompe. La 0.x es de desarrollo; la 1.0.0 define la API pública.
- La API pública es todo aquello de lo que alguien puede depender: decide qué lo es y escríbelo.
- La 1.0.0 no promete que no haya fallos ni cambios, sino que nada se rompe sin subir la versión mayor.
- Una versión publicada no se cambia nunca.

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
|---|---|---|
| [Semana 42](../README.md) | **01 · Del proyecto al producto** | [02 · El contrato de tu CLI](02-el-contrato-de-tu-cli.md) |
