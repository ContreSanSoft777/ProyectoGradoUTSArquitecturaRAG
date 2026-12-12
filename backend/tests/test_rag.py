from uuid import uuid4

from app.services.rag import Fuente, construir_prompt, marcadores_citados


def test_marcadores_citados():
    texto = "El horario es de 8 a 5 [1]. Los sábados no se atiende [2][4]. Ver también [3, 5]."
    assert marcadores_citados(texto) == {1, 2, 3, 4, 5}


def test_prompt_incluye_fuente_y_pagina():
    f = Fuente(1, uuid4(), uuid4(), "Reglamento", 7, "Texto de prueba", 0.9)
    prompt = construir_prompt("¿Horario?", [f])
    assert "[1] (Documento: Reglamento, página 7)" in prompt and "Pregunta: ¿Horario?" in prompt
