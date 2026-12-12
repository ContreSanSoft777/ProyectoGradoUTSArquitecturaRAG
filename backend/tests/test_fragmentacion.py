from app.services.extraccion import Pagina, limpiar_texto
from app.services.fragmentacion import fragmentar


def test_conserva_pagina_y_orden():
    paginas = [Pagina(1, "a " * 800), Pagina(2, "b " * 800)]
    frags = fragmentar(paginas, tamano=500, solapamiento=100)
    assert [f.orden for f in frags] == list(range(len(frags)))
    assert {f.pagina for f in frags} == {1, 2}
    assert all(len(f.contenido) <= 500 for f in frags)


def test_texto_corto_un_fragmento():
    frags = fragmentar([Pagina(3, "Hola mundo.")], tamano=1000, solapamiento=200)
    assert len(frags) == 1 and frags[0].pagina == 3


def test_hay_solapamiento():
    texto = " ".join(f"palabra{i}" for i in range(300))
    frags = fragmentar([Pagina(1, texto)], tamano=400, solapamiento=100)
    assert len(frags) > 1
    fin_primero = frags[0].contenido.split()[-1]
    assert fin_primero in frags[1].contenido


def test_limpiar_texto_une_guiones():
    assert limpiar_texto("docu-\nmento   con\n\n\n\nespacios") == "documento con\n\nespacios"
