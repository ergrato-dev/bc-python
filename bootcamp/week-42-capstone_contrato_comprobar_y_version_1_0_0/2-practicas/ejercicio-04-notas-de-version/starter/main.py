"""Ejercicio 04 · Notas de versión: de los commits al CHANGELOG, con la versión que piden.

Ejecuta `uv run python main.py` después de cada paso y compara con el README.
"""

import re

# Los commits desde la etiqueta v1.0.0, como los da `git log v1.0.0..HEAD --format=%B%x00`.
COMMITS = [
    "feat(cli): add --desde to resumir",
    "fix: count empty readings in resumir",
    "docs: explain contrato in the README",
    "feat(cli)!: rename --salida to --destino in exportar",
    "fix(safety): redact phone numbers with dots\n\nSecurity: 612.345.678 reached the API.",
    "refactor: split cli.py into commands",
    "added some stuff",
    "feat: add comprobar\n\nBREAKING CHANGE: the api service needs contrato.json",
]
TODAY = "2026-11-16"
CHANGELOG = """# Registro de cambios

Los cambios de cada versión que importan a quien usa el Observatorio.

## [1.0.0] - 2026-11-09

### Added

- `contrato` y `comprobar`.
"""

print("Ejercicio 04 · Notas de versión")
print(f"{len(COMMITS)} commits desde v1.0.0")

# ============================================
# PASO 1: Leer un commit convencional
# ============================================
# Descomenta las siguientes líneas:

# HEADER = re.compile(r"(?P<type>[a-z]+)(?:\((?P<scope>[^)]+)\))?(?P<bang>!)?: (?P<subject>.+)")


# def parse(message: str) -> dict[str, str | bool] | None:
#     header, _, body = message.partition("\n")
#     found = HEADER.fullmatch(header)
#     if found is None:
#         return None
#     return {
#         "type": found["type"],
#         "subject": found["subject"],
#         "breaking": bool(found["bang"]) or "BREAKING CHANGE:" in body,
#         "security": "Security:" in body,
#     }


# print("\n--- PASO 1 ---")
# PARSED = []
# for message in COMMITS:
#     commit = parse(message)
#     header = message.partition("\n")[0]
#     if commit is None:
#         print(f"no convencional: {header}")
#         continue
#     PARSED.append(commit)
#     mark = " (rompe)" if commit["breaking"] else ""
#     print(f"{commit['type']:<8} {commit['subject']}{mark}")

# ============================================
# PASO 2: La versión que piden
# ============================================
# Descomenta las siguientes líneas:


# def kind(commit: dict[str, str | bool]) -> str | None:
#     if commit["breaking"]:
#         return "major"
#     return {"feat": "minor", "fix": "patch"}.get(str(commit["type"]))


# ORDER = [None, "patch", "minor", "major"]


# def bump(version: tuple[int, int, int], step: str | None) -> str:
#     major, minor, patch = version
#     if step == "major":
#         return f"{major + 1}.0.0"
#     if step == "minor":
#         return f"{major}.{minor + 1}.0"
#     if step == "patch":
#         return f"{major}.{minor}.{patch + 1}"
#     return f"{major}.{minor}.{patch}"


# print("\n--- PASO 2 ---")
# step = max((kind(commit) for commit in PARSED), key=ORDER.index)
# VERSION = bump((1, 0, 0), step)
# print(f"el mayor cambio: {step}")
# print(f"la versión siguiente a 1.0.0: {VERSION}")

# ============================================
# PASO 3: Las secciones de Keep a Changelog
# ============================================
# Descomenta las siguientes líneas:


# def section(commit: dict[str, str | bool]) -> str | None:
#     """Solo lo que le importa a quien usa la CLI: docs y refactor no salen."""
#     if commit["security"]:
#         return "Security"
#     if commit["breaking"]:
#         return "Changed"
#     return {"feat": "Added", "fix": "Fixed"}.get(str(commit["type"]))


# print("\n--- PASO 3 ---")
# SECTIONS: dict[str, list[str]] = {}
# for commit in PARSED:
#     name = section(commit)
#     if name is None:
#         print(f"fuera: {commit['type']}: {commit['subject']}")
#         continue
#     subject = str(commit["subject"])
#     SECTIONS.setdefault(name, []).append(f"**Rompe:** {subject}" if commit["breaking"] else subject)
# for name, items in SECTIONS.items():
#     print(f"{name}: {len(items)}")

# ============================================
# PASO 4: La entrada del CHANGELOG
# ============================================
# Descomenta las siguientes líneas:

# ORDER_OF_SECTIONS = ["Changed", "Added", "Fixed", "Security"]

# entry = [f"## [{VERSION}] - {TODAY}"]
# for name in ORDER_OF_SECTIONS:
#     if name in SECTIONS:
#         entry += ["", f"### {name}", ""] + [f"- {item}" for item in SECTIONS[name]]
# ENTRY = "\n".join(entry) + "\n"

# print("\n--- PASO 4 ---")
# print(ENTRY, end="")

# ============================================
# PASO 5: Ponerla en su sitio
# ============================================
# Descomenta las siguientes líneas:

# print("\n--- PASO 5 ---")
# first = CHANGELOG.index("\n## [") + 1
# updated = CHANGELOG[:first] + ENTRY + "\n" + CHANGELOG[first:]
# versions = re.findall(r"^## \[(\d+)\.(\d+)\.(\d+)\]", updated, re.MULTILINE)
# numbers = [tuple(map(int, version)) for version in versions]
# print(f"versiones: {', '.join('.'.join(version) for version in versions)}")
# print(f"de la más nueva a la más vieja: {numbers == sorted(numbers, reverse=True)}")
# print("\n".join(updated.splitlines()[:6]))
