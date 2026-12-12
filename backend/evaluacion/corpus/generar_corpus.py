"""Genera los PDFs del corpus de prueba a partir de contenido.py.

Los PDFs ya están en esta carpeta (corpus/pdf). Solo necesitas correr este script si
cambias el contenido. Requiere reportlab:
    pip install reportlab
    python -m evaluacion.corpus.generar_corpus        (desde la carpeta backend)
"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (KeepTogether, ListFlowable, ListItem, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

from evaluacion.corpus.contenido import DOCUMENTOS, EMPRESA, NIT

CARPETA = Path(__file__).parent / "pdf"

_base = getSampleStyleSheet()
TITULO = ParagraphStyle("titulo", parent=_base["Title"], fontSize=16, spaceAfter=4)
CODIGO = ParagraphStyle("codigo", parent=_base["Normal"], fontSize=9, textColor=colors.grey,
                        alignment=1, spaceAfter=10)
SUBTITULO = ParagraphStyle("sub", parent=_base["Heading2"], fontSize=12, spaceBefore=8, spaceAfter=4,
                           textColor=colors.HexColor("#1F4E79"))
TEXTO = ParagraphStyle("texto", parent=_base["Normal"], fontSize=10.5, leading=14.5,
                       alignment=TA_JUSTIFY, spaceAfter=6)
CELDA = ParagraphStyle("celda", parent=_base["Normal"], fontSize=9.5, leading=12)


def _tabla(filas):
    datos = [[Paragraph(str(c), CELDA) for c in fila] for fila in filas]
    tabla = Table(datos, repeatRows=1, hAlign="LEFT")
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9E2F3")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return tabla


def _bloques(pagina):
    for tipo, valor in pagina:
        if tipo == "h":
            yield Paragraph(valor, SUBTITULO)
        elif tipo == "p":
            yield Paragraph(valor, TEXTO)
        elif tipo == "l":
            yield ListFlowable([ListItem(Paragraph(v, TEXTO), leftIndent=12) for v in valor],
                               bulletType="bullet", start="•", leftIndent=12)
        elif tipo == "t":
            yield KeepTogether([_tabla(valor), Spacer(1, 6)])


def generar_documento(doc: dict) -> Path:
    ruta = CARPETA / f"{doc['titulo']}.pdf"
    total = len(doc["paginas"])

    def encabezado_y_pie(canvas, plantilla):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawString(2 * cm, LETTER[1] - 1.3 * cm, f"{EMPRESA} · {NIT}")
        canvas.drawRightString(LETTER[0] - 2 * cm, LETTER[1] - 1.3 * cm, doc["titulo"])
        canvas.drawString(2 * cm, 1.2 * cm, "Documento de uso interno – empresa ficticia para fines académicos")
        canvas.drawRightString(LETTER[0] - 2 * cm, 1.2 * cm, f"Página {plantilla.page} de {total}")
        canvas.restoreState()

    historia = [Paragraph(doc["titulo"], TITULO), Paragraph(doc["codigo"], CODIGO)]
    for i, pagina in enumerate(doc["paginas"]):
        if i > 0:
            historia.append(PageBreak())
        historia.extend(_bloques(pagina))

    plantilla = SimpleDocTemplate(str(ruta), pagesize=LETTER, title=doc["titulo"], author=EMPRESA,
                                  leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm)
    plantilla.build(historia, onFirstPage=encabezado_y_pie, onLaterPages=encabezado_y_pie)
    return ruta


def main() -> None:
    CARPETA.mkdir(exist_ok=True)
    for doc in DOCUMENTOS:
        print("Generado:", generar_documento(doc))


if __name__ == "__main__":
    main()
