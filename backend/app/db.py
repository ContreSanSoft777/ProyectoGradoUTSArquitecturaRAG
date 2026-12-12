"""Conexión a PostgreSQL (Supabase) con soporte para pgvector."""
from contextlib import contextmanager
from typing import Iterator

import psycopg
from pgvector.psycopg import register_vector
from psycopg.rows import dict_row

from app.config import obtener_config


@contextmanager
def conexion() -> Iterator[psycopg.Connection]:
    """Abre una conexión, la confirma (commit) al final o revierte si hay error."""
    cfg = obtener_config()
    if not cfg.database_url:
        raise RuntimeError("Falta DATABASE_URL en el archivo .env")
    # prepare_threshold=None: compatible con el pooler de Supabase
    with psycopg.connect(cfg.database_url, row_factory=dict_row, prepare_threshold=None) as conn:
        register_vector(conn)
        yield conn
