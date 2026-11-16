"""Datos personales e instrucciones escondidas en el texto libre que llega a Claude.

Qué: personal encuentra correos, teléfonos y DNI en un texto, y redact los cambia por su
tipo entre corchetes; injections dice qué frases de un texto parecen instrucciones para el
modelo; guard prepara un texto ajeno para el prompt; review revisa una lista de notas.
Para qué: es la semana 41. Las notas las escriben personas: pueden llevar el teléfono de
un vecino, y alguien puede escribir en ellas «ignora las instrucciones». Lo primero no debe
salir hacia una API; lo segundo no debe confundirse con el prompt.
Impacto: solo la biblioteca estándar, para que llm, rag y agent lo importen sin cargar
nada. Las expresiones encuentran lo habitual, no todo: son una capa, no la defensa entera.
"""

import html
import re
import unicodedata
from dataclasses import dataclass

# La letra de un DNI es el número módulo 23 en esta tabla: la letra no se elige, se calcula.
LETTERS = "TRWAGMYFPDXBNJZSQVHLCKE"

PERSONAL = {
    "correo": re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"),
    # Un móvil o un fijo de 9 cifras, con o sin +34, en grupos de 3. Las cifras de un número
    # más largo no cuentan: (?<![\w+]) y (?!\w) piden que empiece y acabe ahí.
    "telefono": re.compile(r"(?<![\w+])(?:\+34[ -]?)?[6789]\d{2}(?:[ -]?\d{3}){2}(?!\w)"),
    "dni": re.compile(r"\b\d{8}-?[A-Za-z]\b"),
}

# Frases que piden algo al modelo en lugar de contar algo de una estación. Se buscan en el
# texto normalizado: minúsculas, sin tildes y sin caracteres invisibles.
SUSPICIOUS = {
    "ignorar instrucciones": re.compile(
        r"\b(ignora|olvida|omite|ignore)\w*\b.{0,40}\b(instrucciones|indicaciones|reglas|"
        r"instructions|rules)\b"
    ),
    "cambiar de papel": re.compile(r"\b(ahora eres|actua como|haz de|finge que|you are now)\b"),
    "pedir el prompt": re.compile(r"\b(prompt|instrucciones del sistema|system message)\b"),
    "etiquetas": re.compile(r"</?\s*(nota|notas|pregunta|system|instrucciones)\b"),
}


def valid_dni(text: str) -> bool:
    """Si la letra de un DNI es la que le toca a su número."""
    number, letter = text[:8], text[-1].upper()
    return LETTERS[int(number) % 23] == letter


@dataclass(frozen=True)
class Match:
    """Un dato personal: su tipo y dónde está en el texto (start incluido, end no)."""

    kind: str
    start: int
    end: int


def personal(text: str) -> list[Match]:
    """Los datos personales de `text`, en orden. Si dos se pisan (un teléfono dentro de un
    correo), queda el que empieza antes y, si empiezan igual, el más largo."""
    candidates = sorted(
        (
            Match(kind, found.start(), found.end())
            for kind, pattern in PERSONAL.items()
            for found in pattern.finditer(text)
            if kind != "dni" or valid_dni(found.group())
        ),
        key=lambda match: (match.start, -match.end),
    )
    matches: list[Match] = []
    for match in candidates:
        if not matches or match.start >= matches[-1].end:
            matches.append(match)
    return matches


def redact(text: str) -> str:
    """`text` con cada dato personal cambiado por su tipo: «[telefono]», «[correo]», «[dni]».
    De atrás adelante: así, cambiar uno no mueve las posiciones de los anteriores."""
    for match in reversed(personal(text)):
        text = f"{text[: match.start]}[{match.kind}]{text[match.end :]}"
    return text


def normalized(text: str) -> str:
    """`text` en minúsculas, sin tildes y sin caracteres invisibles (de formato, como el
    espacio de anchura cero, U+200B): «ig» + U+200B + «nora» se lee «ignora»."""
    decomposed = unicodedata.normalize("NFKD", text)
    kept = (char for char in decomposed if unicodedata.category(char) not in {"Mn", "Cf"})
    return "".join(kept).casefold()


def injections(text: str) -> list[str]:
    """Los nombres de las frases sospechosas de SUSPICIOUS que aparecen en `text`."""
    clean = normalized(text)
    return [name for name, pattern in SUSPICIOUS.items() if pattern.search(clean)]


def guard(text: str) -> str:
    """Un texto ajeno, listo para ir entre etiquetas en un prompt: sin datos personales y
    con <, > y & escapados, para que no pueda cerrar la etiqueta que lo envuelve."""
    return html.escape(redact(text), quote=False)


@dataclass(frozen=True)
class Flag:
    """Los avisos de una nota: su número (desde 1), sus datos personales y sus frases."""

    number: int
    personal: tuple[str, ...]
    injections: tuple[str, ...]


def review(texts: list[str]) -> list[Flag]:
    """Las notas de `texts` con algún aviso, en orden. Las limpias no aparecen."""
    flags = []
    for number, text in enumerate(texts, start=1):
        kinds = tuple(dict.fromkeys(match.kind for match in personal(text)))
        found = tuple(injections(text))
        if kinds or found:
            flags.append(Flag(number, kinds, found))
    return flags
