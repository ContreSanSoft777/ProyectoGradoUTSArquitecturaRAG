"""Cliente de Gemini (Google AI Studio) para embeddings y generación."""
from functools import lru_cache

import numpy as np
from google import genai
from google.genai import types

from app.config import obtener_config

LOTE_EMBEDDINGS = 100  # máximo de textos por llamada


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
        respuesta = _cliente().models.embed_content(
            model=cfg.gemini_modelo_embeddings,
            contents=textos[i : i + LOTE_EMBEDDINGS],
            config=types.EmbedContentConfig(
                task_type=tipo, output_dimensionality=cfg.dimension_embeddings
            ),
        )
        resultado.extend(_normalizar(e.values) for e in respuesta.embeddings)
    return resultado


def generar_texto(instrucciones: str, prompt: str) -> str:
    cfg = obtener_config()
    respuesta = _cliente().models.generate_content(
        model=cfg.gemini_modelo_generacion,
        contents=prompt,
        config=types.GenerateContentConfig(system_instruction=instrucciones, temperature=0.2),
    )
    return (respuesta.text or "").strip()
