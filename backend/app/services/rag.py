"""Objetivo 3: motor RAG con citación de fuentes."""
import re
import time
from dataclasses import dataclass, field
from uuid import UUID

from app.config import obtener_config
from app.db import conexion
from app.services.gemini import generar_embeddings, generar_texto

INSTRUCCIONES = """Eres un asistente que responde preguntas sobre los documentos internos de una microempresa.
Reglas:
1. Responde SOLO con la información de los fragmentos entregados. No inventes datos.
2. Después de cada afirmación, cita la fuente con su número entre corchetes, por ejemplo [1] o [2][3].
3. Si los fragmentos no contienen la respuesta, di exactamente: "No encontré esa información en los documentos cargados."
4. Responde en español, de forma clara y breve."""

SIN_RESPUESTA = "No encontré esa información en los documentos cargados."


@dataclass
class Fuente:
    marcador: int
    fragmento_id: UUID
    documento_id: UUID
    titulo: str
    pagina: int
    contenido: str
    similitud: float
    usada: bool = False


@dataclass
class ResultadoRAG:
    consulta_id: UUID | None
    respuesta: str
    fuentes: list[Fuente] = field(default_factory=list)
    tiempo_recuperacion_ms: int = 0
    tiempo_generacion_ms: int = 0
    tiempo_total_ms: int = 0


def construir_prompt(pregunta: str, fuentes: list[Fuente]) -> str:
    bloques = [
        f"[{f.marcador}] (Documento: {f.titulo}, página {f.pagina})\n{f.contenido}" for f in fuentes
    ]
    return "Fragmentos:\n\n" + "\n\n---\n\n".join(bloques) + f"\n\nPregunta: {pregunta}"


def marcadores_citados(texto: str) -> set[int]:
    """Extrae los números citados: [1], [2][3], [1, 2]."""
    numeros: set[int] = set()
    for grupo in re.findall(r"\[(\d+(?:\s*,\s*\d+)*)\]", texto):
        numeros.update(int(n) for n in grupo.split(","))
    return numeros


def recuperar(empresa_id: str, pregunta: str, k: int) -> list[Fuente]:
    [vector] = generar_embeddings([pregunta], "RETRIEVAL_QUERY")
    with conexion() as conn:
        filas = conn.execute(
            "select * from buscar_fragmentos(%s, %s, %s)", (empresa_id, vector, k)
        ).fetchall()
    return [
        Fuente(marcador=i, fragmento_id=f["fragmento_id"], documento_id=f["documento_id"],
               titulo=f["titulo"], pagina=f["pagina"], contenido=f["contenido"],
               similitud=float(f["similitud"]))
        for i, f in enumerate(filas, start=1)
    ]


def responder(empresa_id: str, pregunta: str, k: int = 5, usuario_id: str | None = None,
              guardar: bool = True) -> ResultadoRAG:
    cfg = obtener_config()
    t0 = time.perf_counter()
    fuentes = recuperar(empresa_id, pregunta, k)
    t1 = time.perf_counter()

    if fuentes:
        texto = generar_texto(INSTRUCCIONES, construir_prompt(pregunta, fuentes))
    else:
        texto = SIN_RESPUESTA
    t2 = time.perf_counter()

    citados = marcadores_citados(texto)
    for f in fuentes:
        f.usada = f.marcador in citados

    resultado = ResultadoRAG(
        consulta_id=None, respuesta=texto, fuentes=fuentes,
        tiempo_recuperacion_ms=int((t1 - t0) * 1000),
        tiempo_generacion_ms=int((t2 - t1) * 1000),
        tiempo_total_ms=int((t2 - t0) * 1000),
    )
    if guardar:
        resultado.consulta_id = _guardar(empresa_id, usuario_id, pregunta, k, resultado, cfg.gemini_modelo_generacion)
    return resultado


def _guardar(empresa_id, usuario_id, pregunta, k, r: ResultadoRAG, modelo: str) -> UUID:
    with conexion() as conn:
        consulta_id = conn.execute(
            "insert into consultas (empresa_id, usuario_id, pregunta, top_k) values (%s, %s, %s, %s) returning id",
            (empresa_id, usuario_id, pregunta, k),
        ).fetchone()["id"]
        respuesta_id = conn.execute(
            """insert into respuestas (consulta_id, texto, modelo, tiempo_recuperacion_ms,
                                       tiempo_generacion_ms, tiempo_total_ms)
               values (%s, %s, %s, %s, %s, %s) returning id""",
            (consulta_id, r.respuesta, modelo, r.tiempo_recuperacion_ms,
             r.tiempo_generacion_ms, r.tiempo_total_ms),
        ).fetchone()["id"]
        with conn.cursor() as cur:
            cur.executemany(
                """insert into citas (respuesta_id, fragmento_id, marcador, similitud, posicion, usada)
                   values (%s, %s, %s, %s, %s, %s)""",
                [(respuesta_id, f.fragmento_id, f.marcador, f.similitud, f.marcador, f.usada) for f in r.fuentes],
            )
    return consulta_id
