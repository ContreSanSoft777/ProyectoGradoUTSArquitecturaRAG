"""Objetivo 5: métricas de recuperación (P@k, R@k, MRR, Acierto@k)."""
from collections.abc import Sequence


def precision_en_k(recuperados: Sequence[str], relevantes: set[str], k: int) -> float:
    """Fracción de los k primeros resultados que son relevantes."""
    if k <= 0:
        return 0.0
    top = recuperados[:k]
    return sum(1 for r in top if r in relevantes) / k


def recall_en_k(recuperados: Sequence[str], relevantes: set[str], k: int) -> float:
    """Fracción de los elementos relevantes que aparecen en los k primeros (sin repetir)."""
    if not relevantes:
        return 0.0
    return len(set(recuperados[:k]) & relevantes) / len(relevantes)


def rango_reciproco(recuperados: Sequence[str], relevantes: set[str]) -> float:
    """1/posición del primer resultado relevante (0 si no hay). El promedio es el MRR."""
    for posicion, r in enumerate(recuperados, start=1):
        if r in relevantes:
            return 1.0 / posicion
    return 0.0


def acierto_en_k(recuperados: Sequence[str], relevantes: set[str], k: int) -> int:
    """1 si al menos un relevante aparece en los k primeros, 0 si no (Hit@k)."""
    return int(any(r in relevantes for r in recuperados[:k]))


def promedio(valores: Sequence[float]) -> float:
    return sum(valores) / len(valores) if valores else 0.0
