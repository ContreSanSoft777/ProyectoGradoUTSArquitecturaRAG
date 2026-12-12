"""Resume los resultados calificados en las tablas del capítulo 5 (Resultados) del informe.

Uso (desde la carpeta backend):
    python -m evaluacion.resumen evaluacion/resultados/resultados_AAAAMMDD_HHMM.xlsx --tiempos evaluacion/plantilla_tiempos_manual.xlsx

- El primer archivo es el que generó evaluacion.evaluar, ya calificado a mano.
- --tiempos (opcional) es la plantilla de búsqueda manual ya llena.
Muestra las tablas en pantalla y las guarda en evaluacion/resultados/resumen_cap5.xlsx,
listas para copiar y pegar en Word.
"""
import argparse
import statistics
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font

PUNTAJE = {"sí": 1.0, "si": 1.0, "fiel": 1.0, "parcial": 0.5, "no": 0.0, "no fiel": 0.0}


def leer_hoja(ruta: Path, hoja: str) -> list[dict]:
    libro = load_workbook(ruta, data_only=True)
    if hoja not in libro.sheetnames:
        return []
    filas = list(libro[hoja].iter_rows(values_only=True))
    encabezados = [str(h) for h in filas[0]]
    return [dict(zip(encabezados, f)) for f in filas[1:] if any(v not in (None, "") for v in f)]


def columna(fila: dict, prefijo: str):
    """Busca una columna por prefijo (precision_5, recall_5...)."""
    for clave, valor in fila.items():
        if clave == prefijo or clave.startswith(prefijo + "_"):
            return valor
    return None


def num(valor) -> float | None:
    try:
        return float(str(valor).replace(",", "."))
    except (TypeError, ValueError):
        return None


def media(valores):
    valores = [v for v in valores if v is not None]
    return statistics.mean(valores) if valores else None


def fmt(valor, decimales=3):
    return "–" if valor is None else f"{valor:.{decimales}f}".replace(".", ",")  # coma decimal


def pct(parte, total):
    return "–" if not total else f"{100 * parte / total:.1f} %".replace(".", ",")


def descriptivos(nombre, segundos):
    s = [v for v in segundos if v is not None]
    if not s:
        return [nombre, 0, "–", "–", "–", "–", "–"]
    de = statistics.stdev(s) if len(s) > 1 else 0.0
    return [nombre, len(s), fmt(statistics.mean(s), 2), fmt(statistics.median(s), 2), fmt(de, 2),
            fmt(min(s), 2), fmt(max(s), 2)]


def tabla_recuperacion(filas, k):
    con = [f for f in filas if columna(f, "rr") not in (None, "") and not f.get("error")]
    salida = [["Tipo de pregunta", "n", f"P@{k}", f"R@{k}", "MRR", f"Acierto@{k}"]]
    grupos = [("Todas con respuesta", con)] + [
        (t, [f for f in con if f.get("tipo") == t]) for t in sorted({f.get("tipo") for f in con if f.get("tipo")})
    ]
    for nombre, grupo in grupos:
        if grupo:
            salida.append([nombre, len(grupo)] + [fmt(media([num(columna(f, c)) for f in grupo]))
                                                  for c in ("precision", "recall", "rr", "acierto")])
    return salida


def tabla_calidad(filas):
    con = [f for f in filas if columna(f, "rr") not in (None, "") and not f.get("error")]
    sin = [f for f in filas if columna(f, "rr") in (None, "") and not f.get("error")]
    salida = [["Indicador", "Resultado", "Base"]]
    for col, etiqueta in (("respuesta_correcta", "Respuesta correcta"), ("fidelidad", "Fidelidad"),
                          ("cita_correcta", "Cita correcta")):
        valores = [str(f.get(col) or "").strip().lower() for f in con]
        calificadas = [v for v in valores if v in PUNTAJE]
        completas = sum(v in ("sí", "si", "fiel") for v in calificadas)
        parciales = sum(v == "parcial" for v in calificadas)
        puntaje = media([PUNTAJE[v] for v in calificadas])
        salida.append([f"{etiqueta}: totalmente", pct(completas, len(calificadas)), f"{len(calificadas)} calificadas"])
        salida.append([f"{etiqueta}: parcialmente", pct(parciales, len(calificadas)), f"{len(calificadas)} calificadas"])
        salida.append([f"{etiqueta}: puntaje promedio (1 = sí, 0,5 = parcial, 0 = no)", fmt(puntaje), ""])
    if sin:
        bien = sum(str(f.get("abstencion")) == "Sí" for f in sin)
        salida.append(["Abstención correcta (dijo que no encontró la información)",
                       f"{bien} de {len(sin)} ({pct(bien, len(sin))})", "preguntas sin respuesta"])
    indebidas = sum(str(f.get("abstencion")) == "Sí" for f in con)
    salida.append(["Abstención indebida (dijo que no encontró, pero sí estaba)",
                   f"{indebidas} de {len(con)} ({pct(indebidas, len(con))})", "preguntas con respuesta"])
    return salida


def tabla_tiempos(filas, manual, plataforma):
    ok = [f for f in filas if not f.get("error")]
    salida = [["Condición", "n", "Media (s)", "Mediana (s)", "Desv. estándar (s)", "Mínimo (s)", "Máximo (s)"]]
    salida.append(descriptivos("Plataforma: tiempo del sistema, todas las preguntas",
                               [num(f.get("tiempo_total_ms")) / 1000 for f in ok if num(f.get("tiempo_total_ms"))]))
    salida.append(descriptivos("   de ese tiempo, recuperación",
                               [num(f.get("tiempo_recuperacion_ms")) / 1000 for f in ok if num(f.get("tiempo_recuperacion_ms"))]))
    salida.append(descriptivos("   de ese tiempo, generación",
                               [num(f.get("tiempo_generacion_ms")) / 1000 for f in ok if num(f.get("tiempo_generacion_ms"))]))
    if manual:
        salida.append(descriptivos("Búsqueda manual (personas)", [num(f.get("tiempo_segundos")) for f in manual]))
    if plataforma:
        salida.append(descriptivos("Plataforma (personas)", [num(f.get("tiempo_segundos")) for f in plataforma]))
    return salida


def tabla_comparacion(manual, plataforma):
    salida = [["Indicador", "Búsqueda manual", "Plataforma (personas)", "Diferencia"]]
    tm = media([num(f.get("tiempo_segundos")) for f in manual])
    tp = media([num(f.get("tiempo_segundos")) for f in plataforma])
    reduccion = f"{fmt(100 * (tm - tp) / tm, 1)} % menos tiempo" if tm and tp is not None else "–"
    salida.append(["Tiempo medio por pregunta (s)", fmt(tm, 2), fmt(tp, 2), reduccion])

    def exactitud(grupo):
        v = [str(f.get("respuesta_correcta") or "").strip().lower() for f in grupo]
        v = [x for x in v if x in PUNTAJE]
        return sum(x in ("sí", "si") for x in v), len(v)

    cm, nm = exactitud(manual)
    cp, np_ = exactitud(plataforma)
    salida.append(["Respuestas correctas", f"{cm} de {nm} ({pct(cm, nm)})", f"{cp} de {np_} ({pct(cp, np_)})", ""])

    def encontro(grupo):
        v = [str(f.get("encontro_respuesta") or "").strip().lower() for f in grupo]
        return sum(x in ("sí", "si") for x in v), len([x for x in v if x])

    em, nem = encontro(manual)
    ep, nep = encontro(plataforma)
    salida.append(["Encontró la respuesta", f"{em} de {nem} ({pct(em, nem)})", f"{ep} de {nep} ({pct(ep, nep)})", ""])
    return salida


def imprimir(titulo, tabla):
    print(f"\n{titulo}")
    anchos = [max(len(str(f[i])) for f in tabla) for i in range(len(tabla[0]))]
    for fila in tabla:
        print("  ".join(str(c).ljust(a) for c, a in zip(fila, anchos)))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("resultados", type=Path)
    parser.add_argument("--tiempos", type=Path)
    parser.add_argument("--k", type=int, default=5)
    args = parser.parse_args()

    filas = leer_hoja(args.resultados, "Resultados")
    manual = plataforma = []
    if args.tiempos:
        manual = [f for f in leer_hoja(args.tiempos, "Manual") if num(f.get("tiempo_segundos")) is not None]
        plataforma = [f for f in leer_hoja(args.tiempos, "Plataforma") if num(f.get("tiempo_segundos")) is not None]

    tablas = [
        ("Tabla A. Métricas de recuperación de la plataforma", tabla_recuperacion(filas, args.k)),
        ("Tabla B. Calidad de las respuestas generadas", tabla_calidad(filas)),
        ("Tabla C. Tiempos de respuesta", tabla_tiempos(filas, manual, plataforma)),
    ]
    if manual and plataforma:
        tablas.append(("Tabla D. Comparación búsqueda manual vs. plataforma", tabla_comparacion(manual, plataforma)))

    libro = Workbook()
    libro.remove(libro.active)
    for titulo, tabla in tablas:
        imprimir(titulo, tabla)
        hoja = libro.create_sheet(titulo.split(".")[0].replace("Tabla ", "Tabla_"))
        hoja.append([titulo])
        hoja["A1"].font = Font(bold=True)
        for fila in tabla:
            hoja.append(fila)
        for celda in hoja[2]:
            celda.font = Font(bold=True)
        hoja.column_dimensions["A"].width = 60
        for letra in "BCDEFG":
            hoja.column_dimensions[letra].width = 18

    salida = args.resultados.parent / "resumen_cap5.xlsx"
    libro.save(salida)
    print(f"\nTablas guardadas en {salida}")


if __name__ == "__main__":
    main()
