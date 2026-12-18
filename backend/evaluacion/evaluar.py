"""Ejecuta el banco de preguntas y calcula las métricas.

Uso (desde la carpeta backend):
    python -m evaluacion.evaluar evaluacion/preguntas_ejemplo.csv --k 5

El CSV debe tener las columnas:
    pregunta;documentos_relevantes;paginas_relevantes
- documentos_relevantes: títulos de documento separados por "|"
- paginas_relevantes (opcional): "Título:página" separados por "|". Si se llena, la
  relevancia se mide a nivel de página; si no, a nivel de documento.

Genera evaluacion/resultados_<fecha>.csv con una fila por pregunta y muestra los promedios.
Las columnas "fidelidad" y "cita_correcta" quedan vacías para calificarlas a mano.
"""
import argparse
import csv
from datetime import datetime
from pathlib import Path

from app.config import obtener_config
from app.services.rag import responder
from evaluacion.metricas import precision_en_k, promedio, rango_reciproco, recall_en_k


def _lista(valor: str) -> list[str]:
    return [v.strip() for v in (valor or "").split("|") if v.strip()]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_preguntas", type=Path)
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--empresa", default=obtener_config().empresa_demo_id)
    args = parser.parse_args()

    with args.csv_preguntas.open(encoding="utf-8-sig") as f:
        filas = list(csv.DictReader(f, delimiter=";"))

    resultados = []
    for i, fila in enumerate(filas, start=1):
        paginas = _lista(fila.get("paginas_relevantes", ""))
        por_pagina = bool(paginas)
        relevantes = set(paginas) if por_pagina else set(_lista(fila["documentos_relevantes"]))

        r = responder(args.empresa, fila["pregunta"], args.k)
        recuperados = [f"{f.titulo}:{f.pagina}" if por_pagina else f.titulo for f in r.fuentes]

        resultados.append({
            "pregunta": fila["pregunta"],
            "precision_k": round(precision_en_k(recuperados, relevantes, args.k), 4),
            "recall_k": round(recall_en_k(recuperados, relevantes, args.k), 4),
            "rr": round(rango_reciproco(recuperados, relevantes), 4),
            "tiempo_total_ms": r.tiempo_total_ms,
            "fuentes_citadas": "|".join(f"{f.titulo}:{f.pagina}" for f in r.fuentes if f.usada),
            "respuesta": r.respuesta.replace("\n", " "),
            "fidelidad": "",
            "cita_correcta": "",
        })
        print(f"[{i}/{len(filas)}] P@{args.k}={resultados[-1]['precision_k']} RR={resultados[-1]['rr']}")

    salida = args.csv_preguntas.parent / f"resultados_{datetime.now():%Y%m%d_%H%M}.csv"
    with salida.open("w", encoding="utf-8-sig", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=list(resultados[0].keys()), delimiter=";")
        escritor.writeheader()
        escritor.writerows(resultados)

    print(f"\nPreguntas: {len(resultados)}")
    print(f"P@{args.k} promedio: {promedio([r['precision_k'] for r in resultados]):.3f}")
    print(f"R@{args.k} promedio: {promedio([r['recall_k'] for r in resultados]):.3f}")
    print(f"MRR:            {promedio([r['rr'] for r in resultados]):.3f}")
    print(f"Tiempo promedio: {promedio([r['tiempo_total_ms'] for r in resultados]):.0f} ms")
    print(f"Resultados guardados en {salida}")


if __name__ == "__main__":
    main()
