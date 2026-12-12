"""Pruebas del banco de preguntas, el corpus y el flujo de evaluación (sin llamar a Gemini)."""
import csv
from pathlib import Path
from uuid import uuid4

from pypdf import PdfReader

from app.services.rag import Fuente, ResultadoRAG
from evaluacion import evaluar
from evaluacion.metricas import acierto_en_k

CARPETA = Path(__file__).parent.parent / "evaluacion"


def _banco():
    with (CARPETA / "banco_preguntas.csv").open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=";"))


def test_banco_tiene_50_o_mas_preguntas_y_algunas_sin_respuesta():
    filas = _banco()
    assert len(filas) >= 50
    assert sum(f["tipo"] == "sin_respuesta" for f in filas) >= 5
    assert len({f["id"] for f in filas}) == len(filas)


def test_paginas_relevantes_existen_en_los_pdf():
    paginas_por_doc = {p.stem: len(PdfReader(p).pages) for p in (CARPETA / "corpus" / "pdf").glob("*.pdf")}
    for fila in _banco():
        for ref in filter(None, fila["paginas_relevantes"].split("|")):
            titulo, pagina = ref.rsplit(":", 1)
            assert titulo in paginas_por_doc, f"{fila['id']}: no existe el PDF '{titulo}'"
            assert 1 <= int(pagina) <= paginas_por_doc[titulo], f"{fila['id']}: página fuera de rango"


def test_acierto_en_k():
    assert acierto_en_k(["A", "B"], {"B"}, 2) == 1
    assert acierto_en_k(["A", "B"], {"B"}, 1) == 0


def test_abstencion():
    assert evaluar.se_abstuvo("No encontré esa información en los documentos cargados.")
    assert not evaluar.se_abstuvo("El horario es de 8 a 5 [1].")


def _falso(texto, titulo="Doc", pagina=1):
    f = Fuente(1, uuid4(), uuid4(), titulo, pagina, "x", 0.9, usada=True)
    return ResultadoRAG(None, texto, [f], 10, 20, 30)


def test_evaluar_fila_con_y_sin_respuesta(monkeypatch):
    monkeypatch.setattr(evaluar, "responder", lambda *a, **k: _falso("Dos meses [1].", "Doc", 2))
    r = evaluar.evaluar_fila({"pregunta": "?", "documentos_relevantes": "Doc", "paginas_relevantes": "Doc:2"}, "e", 5)
    assert r["rr"] == 1.0 and r["acierto_k"] == 1 and r["abstencion"] == "No"

    monkeypatch.setattr(evaluar, "responder", lambda *a, **k: _falso(evaluar_sin()))
    r = evaluar.evaluar_fila({"pregunta": "?", "documentos_relevantes": "", "paginas_relevantes": ""}, "e", 5)
    assert "rr" not in r and r["abstencion"] == "Sí" and r["fidelidad"] == "N/A"


def evaluar_sin():
    return "No encontré esa información en los documentos cargados."
