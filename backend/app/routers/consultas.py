import logging

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.db import conexion
from app.dependencias import empresa_actual
from app.services.gemini import ErrorGemini
from app.services.rag import responder

log = logging.getLogger(__name__)

router = APIRouter(prefix="/consultas", tags=["consultas"])


class Pregunta(BaseModel):
    pregunta: str = Field(min_length=3, max_length=2000)
    k: int = Field(default=5, ge=1, le=20)


@router.post("")
def preguntar(datos: Pregunta, empresa_id: str = Depends(empresa_actual)):
    # Todos los errores se convierten en HTTPException para que la respuesta lleve las
    # cabeceras CORS y la interfaz muestre el mensaje (si no, el navegador dice "Failed to fetch").
    try:
        r = responder(empresa_id, datos.pregunta, datos.k)
    except ErrorGemini as error:
        raise HTTPException(429 if error.codigo == 429 else 502, str(error))
    except RuntimeError as error:
        raise HTTPException(500, str(error))
    except Exception as error:
        log.exception("Error inesperado al responder la consulta")
        raise HTTPException(500, f"Error interno: {type(error).__name__}: {error}")
    return {
        "consulta_id": r.consulta_id,
        "respuesta": r.respuesta,
        "fuentes": [
            {
                "marcador": f.marcador, "documento_id": f.documento_id, "titulo": f.titulo,
                "pagina": f.pagina, "fragmento": f.contenido, "similitud": round(f.similitud, 4),
                "usada": f.usada,
            }
            for f in r.fuentes
        ],
        "tiempos_ms": {
            "recuperacion": r.tiempo_recuperacion_ms,
            "generacion": r.tiempo_generacion_ms,
            "total": r.tiempo_total_ms,
        },
    }


@router.get("")
def historial(empresa_id: str = Depends(empresa_actual), limite: int = 20):
    with conexion() as conn:
        return conn.execute(
            """select c.id, c.pregunta, c.creado_en, r.texto as respuesta, r.tiempo_total_ms
               from consultas c left join respuestas r on r.consulta_id = c.id
               where c.empresa_id = %s order by c.creado_en desc limit %s""",
            (empresa_id, min(limite, 100)),
        ).fetchall()
