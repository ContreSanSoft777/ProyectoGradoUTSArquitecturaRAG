"""Dependencias comunes de los endpoints."""
from fastapi import Header

from app.config import obtener_config


def empresa_actual(x_empresa_id: str | None = Header(default=None)) -> str:
    """Empresa de la petición. Por ahora usa la empresa demo; luego vendrá del inicio de sesión."""
    return x_empresa_id or obtener_config().empresa_demo_id
