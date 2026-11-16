"""Ejercicio 01 · Versiones semánticas: leerlas, ordenarlas, subirlas y prometer con ellas.

Ejecuta `uv run python main.py` después de cada paso y compara con el README.
"""

import re

TAGS = ["1.0.0", "0.41.0", "1.10.0", "1.9.2", "v1.2.0", "1.2", "01.4.0", "1.0.0-rc1", "2.0.0"]

print("Ejercicio 01 · Versiones semánticas")
print(f"{len(TAGS)} etiquetas: {', '.join(TAGS)}")

# ============================================
# PASO 1: Leer una versión
# ============================================
# Descomenta las siguientes líneas:

# PATTERN = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")


# def parse(text: str) -> tuple[int, int, int] | None:
#     found = PATTERN.fullmatch(text)
#     if found is None:
#         return None
#     major, minor, patch = map(int, found.groups())
#     return major, minor, patch


# print("\n--- PASO 1 ---")
# VERSIONS = []
# for tag in TAGS:
#     version = parse(tag)
#     print(f"{tag:>10} -> {version if version else 'no es MAYOR.MENOR.PARCHE'}")
#     if version:
#         VERSIONS.append(version)

# ============================================
# PASO 2: Ordenar como números, no como texto
# ============================================
# Descomenta las siguientes líneas:


# def text(version: tuple[int, int, int]) -> str:
#     return ".".join(map(str, version))


# print("\n--- PASO 2 ---")
# as_text = sorted(text(version) for version in VERSIONS)
# print(f"como texto:   {', '.join(as_text)}")
# print(f"como números: {', '.join(text(version) for version in sorted(VERSIONS))}")
# ones = [version for version in VERSIONS if version[0] == 1]
# print(f"la última 1.x como texto: {max(text(version) for version in ones)}")
# print(f"la última 1.x como números: {text(max(ones))}")

# ============================================
# PASO 3: Subir la versión
# ============================================
# Descomenta las siguientes líneas:


# def bump(version: tuple[int, int, int], kind: str) -> tuple[int, int, int]:
#     major, minor, patch = version
#     if kind == "major":
#         return major + 1, 0, 0
#     if kind == "minor":
#         return major, minor + 1, 0
#     return major, minor, patch + 1


# print("\n--- PASO 3 ---")
# for kind in ["patch", "minor", "major"]:
#     print(f"1.9.2 + {kind:<5} -> {text(bump((1, 9, 2), kind))}")

# ============================================
# PASO 4: Qué subir por cada cambio
# ============================================
# Descomenta las siguientes líneas:

# CHANGES = [
#     ("arreglas que `resumir` contaba mal las medidas vacías", "patch"),
#     ("añades la opción --desde a `resumir`", "minor"),
#     ("añades el comando `comprobar`", "minor"),
#     ("renombras --salida a --destino en `exportar`", "major"),
#     ("`equidad` pasa a pedir la etiqueta como argumento obligatorio", "major"),
#     ("cambias el formato del registro DEBUG", "patch"),
# ]
# ORDER = ["patch", "minor", "major"]

# print("\n--- PASO 4 ---")
# for change, kind in CHANGES:
#     print(f"{kind:<5} · {change}")
# release = max((kind for _, kind in CHANGES), key=ORDER.index)
# print(f"la versión siguiente a 1.9.2 con todo junto: {text(bump((1, 9, 2), release))}")

# ============================================
# PASO 5: Lo que promete un rango
# ============================================
# Descomenta las siguientes líneas:


# def admits(version: tuple[int, int, int], low: tuple[int, int, int]) -> bool:
#     """>=low,<siguiente mayor: lo que pone quien confía en SemVer."""
#     return low <= version < (low[0] + 1, 0, 0)


# print("\n--- PASO 5 ---")
# LOW = (1, 2, 0)
# print(f"observatorio>={text(LOW)},<{LOW[0] + 1}.0.0 admite:")
# for version in sorted(VERSIONS):
#     print(f"  {text(version):>7} {'sí' if admits(version, LOW) else 'no'}")
