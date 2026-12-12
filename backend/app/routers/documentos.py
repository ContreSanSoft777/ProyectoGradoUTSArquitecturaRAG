from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile

from app.db import conexion
from app.dependencias import empresa_actual
from app.services.indexacion import DocumentoDuplicado, indexar_documento, registrar_documento

router = APIRouter(prefix="/documentos", tags=["documentos"])

TAMANO_MAXIMO = 20 * 1024 * 1024  # 20 MB


@router.post("", status_code=202)
async def subir_documento(
    tareas: BackgroundTasks,
    archivo: UploadFile = File(...),
    titulo: str | None = Form(default=None),
    categoria: str | None = Form(default=None),
    empresa_id: str = Depends(empresa_actual),
):
    nombre = archivo.filename or "documento.pdf"
    if not nombre.lower().endswith(".pdf"):
        raise HTTPException(400, "Solo se aceptan archivos PDF")
    contenido = await archivo.read()
    if len(contenido) > TAMANO_MAXIMO:
        raise HTTPException(413, "El archivo supera 20 MB")
    if not contenido.startswith(b"%PDF"):
        raise HTTPException(400, "El archivo no parece ser un PDF válido")
    try:
        documento_id = registrar_documento(empresa_id, titulo or nombre.rsplit(".", 1)[0], nombre, categoria, contenido)
    except DocumentoDuplicado as dup:
        raise HTTPException(409, f"Este archivo ya fue cargado (id {dup.documento_id})")
    # La indexación corre en segundo plano; la interfaz consulta el estado.
    tareas.add_task(indexar_documento, documento_id, empresa_id, contenido)
    return {"id": documento_id, "estado": "pendiente"}


@router.get("")
def listar_documentos(empresa_id: str = Depends(empresa_actual)):
    with conexion() as conn:
        return conn.execute(
            """select d.id, d.titulo, d.nombre_archivo, d.categoria, d.num_paginas, d.estado,
                      d.mensaje_error, d.creado_en, count(f.id) as num_fragmentos
               from documentos d left join fragmentos f on f.documento_id = d.id
               where d.empresa_id = %s
               group by d.id order by d.creado_en desc""",
            (empresa_id,),
        ).fetchall()


@router.delete("/{documento_id}", status_code=204)
def eliminar_documento(documento_id: UUID, empresa_id: str = Depends(empresa_actual)):
    with conexion() as conn:
        eliminado = conn.execute(
            "delete from documentos where id = %s and empresa_id = %s returning id",
            (documento_id, empresa_id),
        ).fetchone()
    if not eliminado:
        raise HTTPException(404, "Documento no encontrado")
