"""Cliente de Gemini (Google AI Studio) para embeddings y generación."""
import logging
import time
from functools import lru_cache

import numpy as np
from google import genai
from google.genai import errors, types

from app.config import obtener_config

LOTE_EMBEDDINGS = 100  # máximo de textos por llamada
REINTENTOS = 3
log = logging.getLogger(__name__)


class ErrorGemini(Exception):
    """Error de la API de Gemini con un mensaje entendible para el usuario."""

    def __init__(self, mensaje: str, codigo: int | None = None):
        super().__init__(mensaje)
        self.codigo = codigo


def _explicar(error: errors.APIError, modelo: str) -> str:
    codigo = getattr(error, "code", None)
    if codigo == 404:
        return (f"Gemini no encontró el modelo '{modelo}'. Revisa en Google AI Studio el nombre "
                "vigente y cámbialo en el archivo .env.")
    if codigo == 429:
        return ("Se agotó la cuota gratuita de Gemini (demasiadas solicitudes). "
                "Espera un minuto e intenta de nuevo, o usa otro modelo en el .env.")
    if codigo in (401, 403):
        return "Gemini rechazó la clave (GEMINI_API_KEY). Revisa que esté bien copiada en el .env."
    if codigo == 400:
        return f"Gemini rechazó la solicitud: {getattr(error, 'message', error)}"
    return f"Gemini no respondió correctamente (código {codigo}). Intenta de nuevo en unos segundos."


def _con_reintentos(funcion, modelo: str):
    """Reintenta en errores temporales (429, 500, 503) con espera creciente."""
    for intento in range(1, REINTENTOS + 1):
        try:
            return funcion()
        except errors.APIError as error:
            codigo = getattr(error, "code", None)
            log.warning("Gemini (%s) falló, intento %s/%s: %s", modelo, intento, REINTENTOS, error)
            if codigo in (429, 500, 502, 503, 504) and intento < REINTENTOS:
                time.sleep(2 * intento)
                continue
            raise ErrorGemini(_explicar(error, modelo), codigo) from error


@lru_cache
def _cliente() -> genai.Client:
    cfg = obtener_config()
    if not cfg.gemini_api_key:
        raise RuntimeError("Falta GEMINI_API_KEY en el archivo .env")
    return genai.Client(api_key=cfg.gemini_api_key)


def _normalizar(vector: list[float]) -> np.ndarray:
    # Con dimensiones reducidas (768) Google recomienda normalizar el vector.
    v = np.asarray(vector, dtype=np.float32)
    norma = np.linalg.norm(v)
    return v / norma if norma else v


def generar_embeddings(textos: list[str], tipo: str) -> list[np.ndarray]:
    """tipo: 'RETRIEVAL_DOCUMENT' para fragmentos, 'RETRIEVAL_QUERY' para preguntas."""
    cfg = obtener_config()
    resultado: list[np.ndarray] = []
    for i in range(0, len(textos), LOTE_EMBEDDINGS):
        lote = textos[i : i + LOTE_EMBEDDINGS]
        respuesta = _con_reintentos(
            lambda: _cliente().models.embed_content(
                model=cfg.gemini_modelo_embeddings,
                contents=lote,
                config=types.EmbedContentConfig(
                    task_type=tipo, output_dimensionality=cfg.dimension_embeddings
                ),
            ),
            cfg.gemini_modelo_embeddings,
        )
        resultado.extend(_normalizar(e.values) for e in respuesta.embeddings)
    return resultado


def generar_texto(instrucciones: str, prompt: str) -> str:
    cfg = obtener_config()
    respuesta = _con_reintentos(
        lambda: _cliente().models.generate_content(
            model=cfg.gemini_modelo_generacion,
            contents=prompt,
            config=types.GenerateContentConfig(system_instruction=instrucciones, temperature=0.2),
        ),
        cfg.gemini_modelo_generacion,
    )
    texto = (respuesta.text or "").strip()
    if not texto:
        # Puede pasar si Gemini bloquea la respuesta por filtros de seguridad.
        log.warning("Gemini devolvió una respuesta vacía: %s", respuesta)
        raise ErrorGemini("Gemini devolvió una respuesta vacía. Intenta reformular la pregunta.")
    return texto
