"""Si Gemini falla, la API debe responder JSON con cabeceras CORS (no 'Failed to fetch')."""
from fastapi.testclient import TestClient

import app.routers.consultas as consultas
from app.main import app
from app.services.gemini import ErrorGemini

ORIGEN = {"Origin": "http://localhost:3000"}


def test_error_gemini_lleva_cors(monkeypatch):
    def falla(*args, **kwargs):
        raise ErrorGemini("Se agotó la cuota gratuita de Gemini", 429)

    monkeypatch.setattr(consultas, "responder", falla)
    r = TestClient(app).post("/consultas", json={"pregunta": "¿hola?"}, headers=ORIGEN)
    assert r.status_code == 429
    assert "cuota" in r.json()["detail"]
    assert r.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_error_inesperado_lleva_cors(monkeypatch):
    def falla(*args, **kwargs):
        raise ValueError("algo raro")

    monkeypatch.setattr(consultas, "responder", falla)
    r = TestClient(app, raise_server_exceptions=False).post(
        "/consultas", json={"pregunta": "¿hola?"}, headers=ORIGEN
    )
    assert r.status_code == 500
    assert "ValueError" in r.json()["detail"]
    assert r.headers["access-control-allow-origin"] == "http://localhost:3000"
