# Ejercicio 03 — Comprobar el entorno

⏱️ 1 h 30 min · Teoría previa: [03](../../1-teoria/03-comprobar-el-entorno.md)

## Objetivo

Escribir, solo con la biblioteca estándar, un `comprobar` pequeño como el de tu Observatorio:

- la versión de Python y los módulos instalados;
- los programas del `PATH`;
- los secretos, sin enseñar su valor;
- si un servicio responde en un puerto;
- un resumen con tres estados y el código de salida.

Es un ejercicio **guiado**: descomentas cada paso de `main.py`, lo ejecutas y comparas la salida con la de este README. No se entrega.

## Antes de empezar

```bash
cd bootcamp/week-42-capstone_contrato_comprobar_y_version_1_0_0/2-practicas/ejercicio-03-comprobar-el-entorno/starter
uv run python main.py
```

```
Ejercicio 03 · Comprobar el entorno
```

`Check` es el mismo de `core/health.py`: un nombre, un estado (`True`, `None` o `False`) y un detalle. Cada paso añade comprobaciones a `CHECKS`, y el paso 5 las resume.

## Pasos

### 1. Python y los módulos

Descomenta el **PASO 1** y ejecuta:

```
--- PASO 1 ---
Python 3.14 o más: True
módulo json: está
módulo sqlite3: está
módulo numpy: no está
```

- `sys.version_info` es una tupla con nombre: se compara con `(3, 14)` como cualquier tupla, igual que las versiones del ejercicio 01.
- `find_spec(module)` busca un módulo **sin importarlo**. Importar puede ser lento (pandas) o tener efectos; buscarlo, no.
- `json` y `sqlite3` son obligatorios; `numpy` es opcional y no está en este entorno, así que es un **aviso** (`None`), no un fallo.

> Si tu Python no trae `sqlite3` (pasa con algunos Python compilados a mano), el paso 5 dirá `mal` para él: es justo lo que debe detectar.

### 2. Los programas

Descomenta el **PASO 2** y ejecuta:

```
--- PASO 2 ---
uv: en el PATH
programa-que-no-existe: no está en el PATH
```

`shutil.which` busca un programa en el `PATH` como lo haría la terminal, y devuelve su ruta o `None`. Es la forma de saber si hay `uv`, `docker` o `git` antes de llamarlos con `subprocess` y recibir un `FileNotFoundError`.

### 3. Los secretos, sin enseñarlos

Descomenta el **PASO 3** y ejecuta:

```
--- PASO 3 ---
ANTHROPIC_API_KEY: definida
OBSERVATORIO_TOKEN: está vacía
OBSERVATORIO_DATABASE_URL: no está definida
```

- `ENVIRONMENT` es un entorno inventado para que la salida sea igual en todas las máquinas; en tu Observatorio es `os.environ`.
- Una variable puede **no estar** o estar **vacía** (`OBSERVATORIO_TOKEN=` en el `.env`). Las dos son avisos, pero el detalle las distingue, porque se arreglan distinto.
- El detalle dice `definida`, **nunca el valor**. La salida de `comprobar` se pega en issues y chats: si dijera `sk-ant-api03-...`, tu clave acabaría publicada.

### 4. ¿Responde un servicio?

Descomenta el **PASO 4** y ejecuta:

```
--- PASO 4 ---
un puerto con servidor: True
un puerto sin servidor: False
```

- `socket.create_connection` intenta abrir una conexión TCP. Si nadie escucha, lanza `ConnectionRefusedError`, que es un `OSError`; si la red no responde, `TimeoutError`, también `OSError`. Un solo `except OSError` cubre los dos.
- `timeout=1` es importante: sin él, un servicio que no contesta deja `comprobar` colgado.
- Para que la salida sea la misma en todas partes, el paso abre su propio servidor en un puerto libre (`0` pide uno cualquiera al sistema) y cierra otro para tener un puerto seguro **sin** servidor.

Que un puerto responda no quiere decir que el servicio funcione: tu `database_check` va más allá y pregunta a PostgreSQL por la migración. Pero es el primer paso, y el más barato.

### 5. El resumen y el código de salida

Descomenta el **PASO 5** y ejecuta:

```
--- PASO 5 ---
Python                     bien  3.14 o más
numpy                      aviso falta numpy
uv                         bien  en el PATH
ANTHROPIC_API_KEY          bien  definida
OBSERVATORIO_TOKEN         aviso está vacía
OBSERVATORIO_DATABASE_URL  aviso no está definida
servidor                   bien  responde
PostgreSQL                 mal   no responde
1 mal, 3 avisos: código de salida 1
```

Comprueba el código de salida:

```bash
uv run python main.py > /dev/null; echo $?
```

```
1
```

- Solo los `mal` hacen que el código sea 1. Los avisos se cuentan, pero no paran: con `numpy` ausente y sin token, todo lo demás funciona.
- `check.ok is False` y no `not check.ok`: `not None` es `True`, y cada aviso contaría como fallo.
- El código de salida es lo que lee la CI o un script (`uv run python main.py && siguiente-paso`). El texto es para personas; el código, para máquinas.

Para terminar, cambia `PostgreSQL` por un puerto donde de verdad tengas PostgreSQL (con `docker compose up -d db`, el 5432 de tu Observatorio) y vuelve a ejecutar. ¿Qué código de salida da ahora?

## 🧯 Si algo sale mal

| Síntoma | Qué hacer |
|---|---|
| `módulo numpy: está` | Lo has ejecutado con otro entorno que sí tiene numpy: ejecútalo con `uv run` desde `starter/` |
| `uv: no está en el PATH` | Lo ejecutas con un Python que no ve tu `PATH`: abre una terminal nueva y comprueba `which uv` |
| El paso 4 tarda varios segundos | Falta `timeout=1` en `create_connection` |
| `un puerto sin servidor: True` | Has quitado `closed.close()`: ese puerto sigue escuchando |
| El código de salida es 0 con un `mal` | El `sys.exit(code)` no se ejecuta: comprueba que descomentaste todo el paso 5 |
| Los avisos dan código 1 | Has escrito `not check.ok` en lugar de `check.ok is False` |

---

## 🔗 Navegación

| Anterior | Actual | Siguiente |
|---|---|---|
| [Ejercicio 02 · El contrato de una CLI](../ejercicio-02-contrato-de-una-cli/README.md) | **Ejercicio 03 · Comprobar el entorno** | [Ejercicio 04 · Notas de versión](../ejercicio-04-notas-de-version/README.md) |
