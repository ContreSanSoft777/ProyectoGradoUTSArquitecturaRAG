"""Extracción de texto de archivos PDF, página por página."""
import io
import re
from dataclasses import dataclass

from pypdf import PdfReader


@dataclass
class Pagina:
    numero: int  # empieza en 1
    texto: str


def limpiar_texto(texto: str) -> str:
    texto = texto.replace("\x00", " ")
    texto = re.sub(r"-\n(\w)", r"\1", texto)       # une palabras cortadas con guion
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto.strip()


def extraer_paginas(contenido_pdf: bytes) -> list[Pagina]:
    lector = PdfReader(io.BytesIO(contenido_pdf))
    paginas = []
    for i, pagina in enumerate(lector.pages, start=1):
        texto = limpiar_texto(pagina.extract_text() or "")
        if texto:
            paginas.append(Pagina(numero=i, texto=texto))
    return paginas
