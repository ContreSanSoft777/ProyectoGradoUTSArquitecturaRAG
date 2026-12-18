from evaluacion.metricas import precision_en_k, rango_reciproco, recall_en_k


def test_metricas_basicas():
    recuperados = ["A", "B", "C", "D", "E"]
    relevantes = {"B", "E", "Z"}
    assert precision_en_k(recuperados, relevantes, 5) == 0.4
    assert recall_en_k(recuperados, relevantes, 5) == 2 / 3
    assert rango_reciproco(recuperados, relevantes) == 0.5


def test_sin_relevantes():
    assert rango_reciproco(["A"], {"B"}) == 0.0
    assert recall_en_k(["A"], set(), 1) == 0.0
