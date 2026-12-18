"""Objetivo 2: pipeline de indexación (PDF -> texto -> fragmentos -> embeddings -> BD)."""
import hashlib
from uuid import UUID

from app.config import obtener_config
from app.db import conexion
from app.services.extraccion import extraer_paginas
from app.services.fragmentacion import fragmentar
from app.services.gemini import generar_embeddings


class DocumentoDuplicado(Exception):
    def __init__(self, documento_id: UUID):
        self.documento_id = documento_id


def registrar_documento(empresa_id: str, titulo: str, nombre_archivo: str,
                        categoria: str | None, contenido: bytes) -> UUID:
    """Crea el registro del documento en estado 'pendiente'."""
    hash_sha256 = hashlib.sha256(contenido).hexdigest()
    with conexion() as conn:
        existente = conn.execute(
            "select id from documentos where empresa_id = %s and hash_sha256 = %s",
            (empresa_id, hash_sha256),
        ).fetchone()
        if existente:
            raise DocumentoDuplicado(existente["id"])
        fila = conn.execute(
            """insert into documentos (empresa_id, titulo, nombre_archivo, categoria, hash_sha256)
               values (%s, %s, %s, %s, %s) returning id""",
            (empresa_id, titulo, nombre_archivo, categoria, hash_sha256),
        ).fetchone()
    return fila["id"]


def indexar_documento(documento_id: UUID, empresa_id: str, contenido: bytes) -> None:
    """Extrae, fragmenta, vectoriza y guarda. Deja el estado en 'indexado' o 'error'."""
    cfg = obtener_config()
    try:
        with conexion() as conn:
            conn.execute("update documentos set estado = 'procesando' where id = %s", (documento_id,))

        paginas = extraer_paginas(contenido)
        if not paginas:
            raise ValueError("El PDF no tiene texto extraíble (¿es un escaneo? requiere OCR)")
        fragmentos = fragmentar(paginas, cfg.tamano_fragmento, cfg.solapamiento_fragmento)
        vectores = generar_embeddings([f.contenido for f in fragmentos], "RETRIEVAL_DOCUMENT")

        with conexion() as conn:
            with conn.cursor() as cur:
                cur.executemany(
                    """insert into fragmentos
                       (documento_id, empresa_id, orden, pagina, contenido, num_tokens, embedding)
                       values (%s, %s, %s, %s, %s, %s, %s)""",
                    [
                        (documento_id, empresa_id, f.orden, f.pagina, f.contenido,
                         len(f.contenido.split()), v)
                        for f, v in zip(fragmentos, vectores)
                    ],
                )
            conn.execute(
                "update documentos set estado = 'indexado', num_paginas = %s, mensaje_error = null where id = %s",
                (len(paginas), documento_id),
            )
    except Exception as error:  # se registra el error para mostrarlo en la interfaz
        with conexion() as conn:
            conn.execute(
                "update documentos set estado = 'error', mensaje_error = %s where id = %s",
                (str(error)[:500], documento_id),
            )
