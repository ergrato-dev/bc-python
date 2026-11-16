"""Ejercicio 03 · Comprobar el entorno: Python, módulos, programas, secretos y servicios.

Ejecuta `uv run python main.py` después de cada paso y compara con el README.
"""

import shutil
import socket
import sys
from dataclasses import dataclass
from importlib.util import find_spec


@dataclass(frozen=True)
class Check:
    """Una comprobación: ok es None cuando falta algo opcional (avisa, pero no falla)."""

    name: str
    ok: bool | None
    detail: str


CHECKS: list[Check] = []
STATES = {True: "bien", None: "aviso", False: "mal"}

print("Ejercicio 03 · Comprobar el entorno")

# ============================================
# PASO 1: Python y los módulos
# ============================================
# Descomenta las siguientes líneas:

# print("\n--- PASO 1 ---")
# modern = sys.version_info >= (3, 14)
# print(f"Python 3.14 o más: {modern}")
# CHECKS.append(Check("Python", modern, "3.14 o más" if modern else "hace falta 3.14"))
# for module, required in [("json", True), ("sqlite3", True), ("numpy", False)]:
#     found = find_spec(module) is not None
#     print(f"módulo {module}: {'está' if found else 'no está'}")
#     if not found:
#         CHECKS.append(Check(module, False if required else None, f"falta {module}"))

# ============================================
# PASO 2: Los programas
# ============================================
# Descomenta las siguientes líneas:

# print("\n--- PASO 2 ---")
# for program in ["uv", "programa-que-no-existe"]:
#     path = shutil.which(program)
#     print(f"{program}: {'en el PATH' if path else 'no está en el PATH'}")
# found = shutil.which("uv") is not None
# CHECKS.append(Check("uv", found, "en el PATH" if found else "no está: instálalo"))

# ============================================
# PASO 3: Los secretos, sin enseñarlos
# ============================================
# Descomenta las siguientes líneas:

# # Un entorno inventado, para que la salida sea la misma en todas las máquinas; en un
# # programa de verdad, os.environ.
# ENVIRONMENT = {"ANTHROPIC_API_KEY": "sk-ant-api03-no-la-copies", "OBSERVATORIO_TOKEN": ""}


# def secret(name: str) -> Check:
#     value = ENVIRONMENT.get(name)
#     if value is None:
#         return Check(name, None, "no está definida")
#     if not value:
#         return Check(name, None, "está vacía")
#     return Check(name, True, "definida")


# print("\n--- PASO 3 ---")
# for name in ["ANTHROPIC_API_KEY", "OBSERVATORIO_TOKEN", "OBSERVATORIO_DATABASE_URL"]:
#     check = secret(name)
#     print(f"{name}: {check.detail}")
#     CHECKS.append(check)

# ============================================
# PASO 4: ¿Responde un servicio?
# ============================================
# Descomenta las siguientes líneas:


# def answers(port: int) -> bool:
#     try:
#         with socket.create_connection(("127.0.0.1", port), timeout=1):
#             return True
#     except OSError:
#         return False


# print("\n--- PASO 4 ---")
# server = socket.create_server(("127.0.0.1", 0))  # 0: un puerto libre cualquiera
# listening = server.getsockname()[1]
# closed = socket.create_server(("127.0.0.1", 0))
# nobody = closed.getsockname()[1]
# closed.close()  # ya nadie escucha en este
# print(f"un puerto con servidor: {answers(listening)}")
# print(f"un puerto sin servidor: {answers(nobody)}")
# for name, port in [("servidor", listening), ("PostgreSQL", nobody)]:
#     ok = answers(port)
#     CHECKS.append(Check(name, ok, "responde" if ok else "no responde"))
# server.close()

# ============================================
# PASO 5: El resumen y el código de salida
# ============================================
# Descomenta las siguientes líneas:

# print("\n--- PASO 5 ---")
# for check in CHECKS:
#     print(f"{check.name:<26} {STATES[check.ok]:<5} {check.detail}")
# bad = sum(check.ok is False for check in CHECKS)
# warned = sum(check.ok is None for check in CHECKS)
# code = 1 if bad else 0
# print(f"{bad} mal, {warned} avisos: código de salida {code}")
# sys.exit(code)
