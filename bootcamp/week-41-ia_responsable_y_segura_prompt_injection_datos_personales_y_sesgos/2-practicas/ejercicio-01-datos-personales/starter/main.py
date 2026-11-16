"""Ejercicio 01 · Datos personales: encontrarlos, taparlos, seudonimizarlos y agruparlos.

Ejecuta `uv run python main.py` después de cada paso y compara con el README.
"""

import hashlib
import hmac
import re
from collections import Counter

NOTES = [
    "Visita a Norte: se cambió el cable del sensor.",
    "Calibrado en Centro. Dudas a Marta Gil, 612 345 678 o marta.gil@correo.es.",
    "Avisó el vecino del 3.º, DNI 12345678Z: la caja de Este estaba abierta.",
    "Calibrado en Sur con el patrón del lote 87654321A.",
    "Fallo de energía en Oeste: llamar al técnico de guardia, +34 698 765 432.",
    "Respuesta enviada a 612345678@sms.operador.es.",
]

print("Ejercicio 01 · Datos personales")
print(f"{len(NOTES)} notas")

# ============================================
# PASO 1: Buscar con expresiones regulares
# ============================================
# Descomenta las siguientes líneas:

# EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# PHONE = re.compile(r"(?<![\w+])(?:\+34[ -]?)?[6789]\d{2}(?:[ -]?\d{3}){2}(?!\w)")

# print("\n--- PASO 1 ---")
# for number, note in enumerate(NOTES, start=1):
#     emails = EMAIL.findall(note)
#     phones = PHONE.findall(note)
#     print(f"nota {number}: correos {emails} · teléfonos {phones}")

# ============================================
# PASO 2: La letra del DNI
# ============================================
# Descomenta las siguientes líneas:

# DNI = re.compile(r"\b\d{8}-?[A-Za-z]\b")
# LETTERS = "TRWAGMYFPDXBNJZSQVHLCKE"


# def valid_dni(text: str) -> bool:
#     """La letra de un DNI es su número módulo 23 en LETTERS: no se elige, se calcula."""
#     return LETTERS[int(text[:8]) % 23] == text[-1].upper()


# print("\n--- PASO 2 ---")
# for candidate in ["12345678Z", "12345678A", "87654321X", "87654321A"]:
#     print(f"{candidate}: {'válido' if valid_dni(candidate) else 'no es un DNI'}")
# found = [match for note in NOTES for match in DNI.findall(note)]
# print(f"parecen DNI: {found} · lo son: {[text for text in found if valid_dni(text)]}")

# ============================================
# PASO 3: Tapar, y en qué orden
# ============================================
# Descomenta las siguientes líneas:

# print("\n--- PASO 3 ---")
# last = NOTES[-1]
# phone_first = EMAIL.sub("[correo]", PHONE.sub("[telefono]", last))
# email_first = PHONE.sub("[telefono]", EMAIL.sub("[correo]", last))
# print(f"primero teléfonos: {phone_first}")
# print(f"primero correos:   {email_first}")


# def redact(text: str) -> str:
#     """Correos primero: un correo puede llevar un teléfono dentro, nunca al revés."""
#     text = EMAIL.sub("[correo]", text)
#     text = PHONE.sub("[telefono]", text)
#     return DNI.sub(lambda m: "[dni]" if valid_dni(m.group()) else m.group(), text)


# for note in NOTES[1:4]:
#     print(redact(note))

# ============================================
# PASO 4: Seudonimizar con una clave
# ============================================
# Descomenta las siguientes líneas:

# print("\n--- PASO 4 ---")
# phone = "612345678"
# plain = hashlib.sha256(phone.encode()).hexdigest()[:12]
# print(f"sha256 sin clave: {plain}")
# # Sin clave, cualquiera puede probar teléfonos hasta dar con el mismo resumen.
# for attempt, tail in enumerate(range(1000), start=1):
#     guess = f"612345{tail:03d}"
#     if hashlib.sha256(guess.encode()).hexdigest()[:12] == plain:
#         print(f"recuperado probando 612345000-612345999: {guess}, en {attempt} intentos")
#         break

# KEY = b"una-clave-larga-que-vive-en-.env-y-no-en-git"


# def pseudonym(value: str, key: bytes = KEY) -> str:
#     """El mismo valor da siempre el mismo seudónimo; sin la clave, no se puede deshacer."""
#     return "persona-" + hmac.new(key, value.encode(), hashlib.sha256).hexdigest()[:8]


# print(f"HMAC: {pseudonym(phone)} · otra vez: {pseudonym(phone)}")
# print(f"otro teléfono: {pseudonym('698765432')}")
# print(f"con otra clave: {pseudonym(phone, b'otra-clave')}")

# ============================================
# PASO 5: Anonimato k
# ============================================
# Descomenta las siguientes líneas:

# # Avisos de vecinos sin nombre ni teléfono: edad, código postal y motivo.
# NOTICES = [
#     (34, "28013", "ruido"),
#     (36, "28014", "olor"),
#     (31, "28012", "ruido"),
#     (52, "28045", "polvo"),
#     (58, "28041", "ruido"),
#     (55, "28047", "polvo"),
#     (67, "28045", "olor"),
#     (63, "28041", "ruido"),
# ]


# def k_of(rows: list[tuple[str, str]]) -> int:
#     """El tamaño del grupo más pequeño con los mismos cuasiidentificadores."""
#     return min(Counter(rows).values())


# print("\n--- PASO 5 ---")
# exact = [(str(age), code) for age, code, _ in NOTICES]
# general = [(f"{age // 10 * 10}-{age // 10 * 10 + 9}", code[:3] + "**") for age, code, _ in NOTICES]
# print(f"edad y código postal exactos: k = {k_of(exact)}")
# print(f"década y tres cifras del código: k = {k_of(general)}")
# for (ages, code), size in sorted(Counter(general).items()):
#     print(f"  {ages} años, {code}: {size} avisos")
