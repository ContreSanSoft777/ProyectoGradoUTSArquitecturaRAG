"""Configuración leída desde variables de entorno / archivo .env."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracion(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = ""
    gemini_api_key: str = ""
    gemini_modelo_embeddings: str = "gemini-embedding-001"
    gemini_modelo_generacion: str = "gemini-3.5-flash-lite"
    dimension_embeddings: int = 768

    tamano_fragmento: int = 1000
    solapamiento_fragmento: int = 200

    empresa_demo_id: str = "00000000-0000-0000-0000-000000000001"
    frontend_origen: str = "http://localhost:3000,http://127.0.0.1:3000"

    def origenes_permitidos(self) -> list[str]:
        origenes = {o.strip().rstrip("/") for o in self.frontend_origen.split(",") if o.strip()}
        # Agrega automáticamente la variante localhost <-> 127.0.0.1 de cada origen.
        for o in list(origenes):
            origenes.add(o.replace("localhost", "127.0.0.1"))
            origenes.add(o.replace("127.0.0.1", "localhost"))
        return sorted(origenes)


@lru_cache
def obtener_config() -> Configuracion:
    return Configuracion()
