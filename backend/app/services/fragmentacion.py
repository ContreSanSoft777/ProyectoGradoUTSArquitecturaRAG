"""Fragmentación (chunking) del texto con solapamiento, conservando la página."""
from dataclasses import dataclass

from app.services.extraccion import Pagina


@dataclass
class Fragmento:
    orden: int
    pagina: int
    contenido: str


def _cortar(texto: str, tamano: int, solapamiento: int) -> list[str]:
    """Corta el texto en trozos de ~`tamano` caracteres, intentando no partir palabras."""
    if solapamiento >= tamano:
        raise ValueError("El solapamiento debe ser menor que el tamaño del fragmento")
    trozos, inicio = [], 0
    while inicio < len(texto):
        fin = min(inicio + tamano, len(texto))
        if fin < len(texto):
            # retrocede hasta el último salto de línea, punto o espacio
            corte = max(texto.rfind("\n", inicio, fin), texto.rfind(". ", inicio, fin), texto.rfind(" ", inicio, fin))
            if corte > inicio + tamano // 2:
                fin = corte + 1
        trozo = texto[inicio:fin].strip()
        if trozo:
            trozos.append(trozo)
        if fin >= len(texto):
            break
        inicio = max(fin - solapamiento, inicio + 1)
    return trozos


def fragmentar(paginas: list[Pagina], tamano: int = 1000, solapamiento: int = 200) -> list[Fragmento]:
    fragmentos: list[Fragmento] = []
    for pagina in paginas:
        for trozo in _cortar(pagina.texto, tamano, solapamiento):
            fragmentos.append(Fragmento(orden=len(fragmentos), pagina=pagina.numero, contenido=trozo))
    return fragmentos
