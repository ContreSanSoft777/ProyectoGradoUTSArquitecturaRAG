"""Ejecuta el banco de preguntas contra la plataforma y calcula las métricas (objetivo 5).

Uso (desde la carpeta backend, con el entorno virtual activado):
    python -m evaluacion.evaluar evaluacion/banco_preguntas.csv --k 5

El CSV va separado por ";" y debe tener al menos las columnas:
    pregunta;documentos_relevantes;paginas_relevantes
Columnas opcionales que se copian al resultado: id, tipo, respuesta_esperada, muestra_manual.
- documentos_relevantes: títulos de documento separados por "|".
- paginas_relevantes: "Título:página" separados por "|". Si se llena, la relevancia se mide a
  nivel de página; si no, a nivel de documento.
- Si documentos_relevantes y paginas_relevantes están vacías, la pregunta NO tiene respuesta en
  los documentos: no entra en P@k, R@k ni MRR; se revisa si el sistema se abstuvo de responder.

Genera en la carpeta resultados/:
- resultados_<fecha>.xlsx: una fila por pregunta, con listas desplegables para calificar a mano
  las columnas "respuesta_correcta", "fidelidad" y "cita_correcta" (ver hoja "Rúbrica").
- resultados_<fecha>.csv: lo mismo en CSV.
"""
import argparse
import csv
import time
from datetime import datetime
from pathlib import Path

from app.config import obtener_config
from app.services.gemini import ErrorGemini
from app.services.rag import responder
from evaluacion.metricas import acierto_en_k, precision_en_k, promedio, rango_reciproco, recall_en_k

CARPETA_RESULTADOS = Path(__file__).parent / "resultados"

RUBRICA = [
    ("respuesta_correcta", "Sí", "La respuesta coincide con la respuesta esperada (puede estar redactada distinto)."),
    ("respuesta_correcta", "Parcial", "Da parte de la respuesta esperada u omite un dato importante."),
    ("respuesta_correcta", "No", "La respuesta es incorrecta o dice que no encontró la información cuando sí estaba."),
    ("fidelidad", "Fiel", "Todo lo que afirma está respaldado por los fragmentos recuperados (no inventa)."),
    ("fidelidad", "Parcial", "La mayor parte está respaldada, pero agrega algún dato que no está en los fragmentos."),
    ("fidelidad", "No fiel", "Afirma datos que no están en los fragmentos (alucinación)."),
    ("cita_correcta", "Sí", "Las citas [n] apuntan a fragmentos (documento y página) que contienen lo afirmado."),
    ("cita_correcta", "Parcial", "Alguna cita es correcta y otra no, o falta citar una afirmación."),
    ("cita_correcta", "No", "Las citas no corresponden a lo afirmado, o no hay citas."),
    ("(todas)", "N/A", "Para preguntas sin respuesta en los documentos: se califica la columna 'abstencion' (automática)."),
]


def _lista(valor: str) -> list[str]:
    return [v.strip() for v in (valor or "").split("|") if v.strip()]


def se_abstuvo(respuesta: str) -> bool:
    """True si el sistema dijo que no encontró la información."""
    return "no encontré" in respuesta.lower() or "no encontre" in respuesta.lower()


def _responder_con_espera(empresa: str, pregunta: str, k: int):
    """Llama al motor RAG; si se agota la cuota de Gemini (429) espera un minuto y reintenta."""
    for intento in range(3):
        try:
            return responder(empresa, pregunta, k), ""
        except ErrorGemini as error:
            if error.codigo == 429 and intento < 2:
                print("   Cuota de Gemini agotada; esperando 60 s para reintentar...")
                time.sleep(60)
                continue
            return None, str(error)
    return None, "Sin respuesta de Gemini"


def evaluar_fila(fila: dict, empresa: str, k: int) -> dict:
    paginas = _lista(fila.get("paginas_relevantes", ""))
    documentos = _lista(fila.get("documentos_relevantes", ""))
    por_pagina = bool(paginas)
    relevantes = set(paginas) if por_pagina else set(documentos)
    con_respuesta = bool(relevantes)

    r, error = _responder_con_espera(empresa, fila["pregunta"], k)
    base = {
        "id": fila.get("id", ""),
        "tipo": fila.get("tipo", "") or ("con_respuesta" if con_respuesta else "sin_respuesta"),
        "muestra_manual": fila.get("muestra_manual", ""),
        "pregunta": fila["pregunta"],
        "paginas_relevantes": "|".join(paginas) or "|".join(documentos),
        "respuesta_esperada": fila.get("respuesta_esperada", ""),
    }
    if r is None:
        return {**base, "error": error}

    recuperados = [f"{f.titulo}:{f.pagina}" if por_pagina else f.titulo for f in r.fuentes]
    abstuvo = se_abstuvo(r.respuesta)
    metricas = {}
    if con_respuesta:
        metricas = {
            "precision_k": round(precision_en_k(recuperados, relevantes, k), 4),
            "recall_k": round(recall_en_k(recuperados, relevantes, k), 4),
            "rr": round(rango_reciproco(recuperados, relevantes), 4),
            "acierto_k": acierto_en_k(recuperados, relevantes, k),
        }
    return {
        **base,
        **metricas,
        "abstencion": "Sí" if abstuvo else "No",
        "tiempo_recuperacion_ms": r.tiempo_recuperacion_ms,
        "tiempo_generacion_ms": r.tiempo_generacion_ms,
        "tiempo_total_ms": r.tiempo_total_ms,
        "fuentes_recuperadas": "|".join(f"{f.titulo}:{f.pagina}" for f in r.fuentes),
        "fuentes_citadas": "|".join(f"{f.titulo}:{f.pagina}" for f in r.fuentes if f.usada),
        "respuesta": r.respuesta.replace("\n", " "),
        "respuesta_correcta": "" if con_respuesta else "N/A",
        "fidelidad": "" if con_respuesta else "N/A",
        "cita_correcta": "" if con_respuesta else "N/A",
        "observaciones": "",
        "error": "",
    }


COLUMNAS = ["id", "tipo", "muestra_manual", "pregunta", "paginas_relevantes", "precision_k", "recall_k", "rr",
            "acierto_k", "abstencion", "tiempo_recuperacion_ms", "tiempo_generacion_ms", "tiempo_total_ms",
            "fuentes_recuperadas", "fuentes_citadas", "respuesta_esperada", "respuesta", "respuesta_correcta",
            "fidelidad", "cita_correcta", "observaciones", "error"]


def guardar_excel(resultados: list[dict], ruta: Path, k: int) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation

    libro = Workbook()
    hoja = libro.active
    hoja.title = "Resultados"
    encabezados = [c.replace("_k", f"_{k}") if c.endswith("_k") else c for c in COLUMNAS]
    hoja.append(encabezados)
    for r in resultados:
        hoja.append([r.get(c, "") for c in COLUMNAS])

    amarillo = PatternFill("solid", fgColor="FFF2CC")
    for celda in hoja[1]:
        celda.font = Font(bold=True)
    anchos = {"pregunta": 45, "respuesta": 60, "respuesta_esperada": 40, "fuentes_citadas": 35,
              "fuentes_recuperadas": 35, "paginas_relevantes": 35, "observaciones": 30}
    for i, col in enumerate(COLUMNAS, start=1):
        letra = hoja.cell(row=1, column=i).column_letter
        hoja.column_dimensions[letra].width = anchos.get(col, 14)
        if col in ("respuesta_correcta", "fidelidad", "cita_correcta", "observaciones"):
            hoja.cell(row=1, column=i).fill = amarillo
    for fila in hoja.iter_rows(min_row=2):
        for celda in fila:
            celda.alignment = Alignment(wrap_text=True, vertical="top")

    ultima = len(resultados) + 1
    opciones = {"respuesta_correcta": '"Sí,Parcial,No,N/A"', "fidelidad": '"Fiel,Parcial,No fiel,N/A"',
                "cita_correcta": '"Sí,Parcial,No,N/A"'}
    for col, lista in opciones.items():
        letra = hoja.cell(row=1, column=COLUMNAS.index(col) + 1).column_letter
        validacion = DataValidation(type="list", formula1=lista, allow_blank=True)
        hoja.add_data_validation(validacion)
        validacion.add(f"{letra}2:{letra}{ultima}")
    hoja.freeze_panes = "E2"
    hoja.auto_filter.ref = hoja.dimensions

    rubrica = libro.create_sheet("Rúbrica")
    rubrica.append(["Columna", "Valor", "Cuándo usarlo"])
    for fila in RUBRICA:
        rubrica.append(list(fila))
    for celda in rubrica[1]:
        celda.font = Font(bold=True)
    rubrica.column_dimensions["A"].width = 20
    rubrica.column_dimensions["C"].width = 100
    libro.save(ruta)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_preguntas", type=Path)
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--empresa", default=obtener_config().empresa_demo_id)
    parser.add_argument("--pausa", type=float, default=4.0,
                        help="Segundos de espera entre preguntas para no agotar la cuota gratuita de Gemini")
    parser.add_argument("--limite", type=int, default=0, help="Evaluar solo las primeras N preguntas (para probar)")
    args = parser.parse_args()

    with args.csv_preguntas.open(encoding="utf-8-sig") as f:
        filas = list(csv.DictReader(f, delimiter=";"))
    if args.limite:
        filas = filas[: args.limite]

    resultados = []
    for i, fila in enumerate(filas, start=1):
        resultado = evaluar_fila(fila, args.empresa, args.k)
        resultados.append(resultado)
        if resultado.get("error"):
            print(f"[{i}/{len(filas)}] {resultado['id']} ERROR: {resultado['error']}")
        elif "rr" in resultado:
            print(f"[{i}/{len(filas)}] {resultado['id']} P@{args.k}={resultado['precision_k']} RR={resultado['rr']}")
        else:
            print(f"[{i}/{len(filas)}] {resultado['id']} (sin respuesta) abstención={resultado['abstencion']}")
        if i < len(filas):
            time.sleep(args.pausa)

    CARPETA_RESULTADOS.mkdir(exist_ok=True)
    nombre = f"resultados_{datetime.now():%Y%m%d_%H%M}"
    with (CARPETA_RESULTADOS / f"{nombre}.csv").open("w", encoding="utf-8-sig", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=COLUMNAS, delimiter=";", extrasaction="ignore")
        escritor.writeheader()
        escritor.writerows(resultados)
    guardar_excel(resultados, CARPETA_RESULTADOS / f"{nombre}.xlsx", args.k)

    ok = [r for r in resultados if not r.get("error")]
    con = [r for r in ok if "rr" in r]
    sin = [r for r in ok if "rr" not in r]
    print(f"\nPreguntas evaluadas: {len(ok)} de {len(resultados)} ({len(con)} con respuesta, {len(sin)} sin respuesta)")
    print(f"P@{args.k} promedio:     {promedio([r['precision_k'] for r in con]):.3f}")
    print(f"R@{args.k} promedio:     {promedio([r['recall_k'] for r in con]):.3f}")
    print(f"MRR:               {promedio([r['rr'] for r in con]):.3f}")
    print(f"Acierto@{args.k}:        {promedio([r['acierto_k'] for r in con]):.3f}")
    if sin:
        print(f"Abstención correcta: {sum(r['abstencion'] == 'Sí' for r in sin)} de {len(sin)} preguntas sin respuesta")
    print(f"Tiempo promedio:    {promedio([r['tiempo_total_ms'] for r in ok]):.0f} ms")
    print(f"\nResultados guardados en {CARPETA_RESULTADOS / nombre}.xlsx (y .csv)")
    print("Siguiente paso: abre el .xlsx y califica las columnas amarillas.")


if __name__ == "__main__":
    main()
