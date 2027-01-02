"""Crea la plantilla de Excel para medir la búsqueda manual (grupo de comparación).

Uso (desde la carpeta backend):
    python -m evaluacion.plantilla_tiempos evaluacion/banco_preguntas.csv --participantes 3

Toma las preguntas con muestra_manual = "si" y genera evaluacion/plantilla_tiempos_manual.xlsx
con dos hojas para llenar:
- "Manual": cada participante busca la respuesta abriendo los PDF (puede usar Ctrl+F).
- "Plataforma": los mismos participantes hacen la otra mitad de las preguntas en la plataforma web,
  para comparar el tiempo de una persona real usando cada método (diseño contrabalanceado).
"""
import argparse
import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

COLUMNAS = ["participante", "id", "pregunta", "tiempo_segundos", "encontro_respuesta",
            "documento_y_pagina", "respuesta_correcta", "observaciones"]

INSTRUCCIONES = [
    "PROTOCOLO DE MEDICIÓN (búsqueda manual vs. plataforma)",
    "",
    "1. Participantes: 3 a 5 personas que NO conozcan los documentos (compañeros, empleados de una microempresa).",
    "2. Hoja 'Manual': el participante tiene la carpeta con los 7 PDF abierta en el computador.",
    "   Puede abrir cualquier PDF y usar Ctrl+F. No puede usar la plataforma ni internet.",
    "3. El evaluador lee la pregunta en voz alta y arranca el cronómetro del celular.",
    "4. Se detiene el cronómetro cuando el participante dice la respuesta y el documento/página, o cuando se rinde.",
    "   Límite: 5 minutos (300 s) por pregunta. Si se rinde o pasa el límite, escriba 300 y 'No' en encontro_respuesta.",
    "5. Anote el tiempo en SEGUNDOS (por ejemplo 1 min 25 s = 85) y califique respuesta_correcta",
    "   comparando con la respuesta esperada del archivo banco_preguntas.csv.",
    "6. Hoja 'Plataforma': el mismo procedimiento, pero el participante escribe la pregunta en la plataforma web",
    "   y responde con lo que ella muestra. Para no favorecer a ningún método, cada participante hace la mitad de",
    "   las preguntas con un método y la otra mitad con el otro (ya vienen repartidas así en las dos hojas), de",
    "   modo que cada pregunta se mide con ambos métodos usando participantes distintos.",
    "7. Las preguntas P67 y P72 no tienen respuesta en los documentos: la respuesta correcta es decir que no está.",
    "8. Guarde el archivo con el mismo nombre al terminar; el script evaluacion.resumen lo lee.",
]


def _hoja(libro, titulo, filas):
    hoja = libro.create_sheet(titulo)
    hoja.append(COLUMNAS)
    for f in filas:
        hoja.append(f + ["", "", "", "", "", ""][: len(COLUMNAS) - len(f)])
    for celda in hoja[1]:
        celda.font = Font(bold=True)
        if celda.value in ("tiempo_segundos", "encontro_respuesta", "documento_y_pagina",
                           "respuesta_correcta", "observaciones"):
            celda.fill = PatternFill("solid", fgColor="FFF2CC")
    for letra, ancho in zip("ABCDEFGH", [13, 7, 60, 15, 18, 35, 18, 30]):
        hoja.column_dimensions[letra].width = ancho
    for fila in hoja.iter_rows(min_row=2):
        for celda in fila:
            celda.alignment = Alignment(wrap_text=True, vertical="top")
    ultima = len(filas) + 1
    for letra in ("E", "G"):
        validacion = DataValidation(type="list", formula1='"Sí,Parcial,No"', allow_blank=True)
        hoja.add_data_validation(validacion)
        validacion.add(f"{letra}2:{letra}{ultima}")
    numero = DataValidation(type="whole", operator="between", formula1="0", formula2="300", allow_blank=True)
    hoja.add_data_validation(numero)
    numero.add(f"D2:D{ultima}")
    hoja.freeze_panes = "D2"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_preguntas", type=Path)
    parser.add_argument("--participantes", type=int, default=3)
    parser.add_argument("--solo-manual", action="store_true",
                        help="Todas las preguntas en la hoja Manual (sin hoja Plataforma)")
    parser.add_argument("--salida", type=Path, default=Path(__file__).parent / "plantilla_tiempos_manual.xlsx")
    args = parser.parse_args()

    with args.csv_preguntas.open(encoding="utf-8-sig") as f:
        preguntas = [p for p in csv.DictReader(f, delimiter=";") if p.get("muestra_manual", "").lower() == "si"]

    manual, plataforma = [], []
    for n in range(1, args.participantes + 1):
        participante = f"Participante {n}"
        for i, p in enumerate(preguntas):
            # contrabalanceo: los participantes impares hacen las preguntas pares en manual y viceversa
            destino = manual if args.solo_manual or (i + n) % 2 == 0 else plataforma
            destino.append([participante, p["id"], p["pregunta"]])

    libro = Workbook()
    inicio = libro.active
    inicio.title = "Instrucciones"
    for linea in INSTRUCCIONES:
        inicio.append([linea])
    inicio["A1"].font = Font(bold=True, size=13)
    inicio.column_dimensions["A"].width = 120
    _hoja(libro, "Manual", manual)
    _hoja(libro, "Plataforma", plataforma)
    libro.save(args.salida)
    print(f"Plantilla creada: {args.salida} ({len(preguntas)} preguntas, {args.participantes} participantes)")


if __name__ == "__main__":
    main()
