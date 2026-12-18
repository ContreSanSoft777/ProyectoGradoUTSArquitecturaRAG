"""API de la plataforma de gestión documental con RAG."""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import obtener_config
from app.db import conexion
from app.routers import consultas, documentos

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

app = FastAPI(title="Gestión documental RAG - Microempresas", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    # Se aceptan localhost y 127.0.0.1 (en Windows no siempre son equivalentes).
    allow_origins=obtener_config().origenes_permitidos(),
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documentos.router)
app.include_router(consultas.router)


@app.get("/salud")
def salud():
    """Verifica que la API y la base de datos respondan."""
    try:
        with conexion() as conn:
            conn.execute("select 1")
        bd = "ok"
    except Exception as error:
        bd = f"error: {error}"
    return {"api": "ok", "base_de_datos": bd}
