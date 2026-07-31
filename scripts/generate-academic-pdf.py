from __future__ import annotations

import html
import re
from pathlib import Path

from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    KeepTogether,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "mapa-estrategia-pruebas-academico.md"
OUTPUT = ROOT / "entrega" / "mapa-estrategia-pruebas.pdf"

FONT_DIR = Path(r"C:\Windows\Fonts")
FONT_FILES = {
    "Arial": FONT_DIR / "arial.ttf",
    "Arial-Bold": FONT_DIR / "arialbd.ttf",
    "Arial-Italic": FONT_DIR / "ariali.ttf",
}
PAGE_BREAK = "<!-- PAGE BREAK -->"
MARKERS = [
    "[NOMBRE DEL ESTUDIANTE]",
    "[APELLIDO]",
    "[ASIGNATURA]",
    "[DOCENTE]",
    "[INSTITUCIÓN]",
    "[FECHA]",
]


def register_fonts() -> None:
    missing = [str(path) for path in FONT_FILES.values() if not path.exists()]
    if missing:
        raise FileNotFoundError("No se encontraron las fuentes Arial: " + ", ".join(missing))
    for name, path in FONT_FILES.items():
        pdfmetrics.registerFont(TTFont(name, str(path)))
    pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold", italic="Arial-Italic", boldItalic="Arial-Bold")


def inline_markup(value: str) -> str:
    escaped = html.escape(value)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escaped)
    escaped = re.sub(r"\*(.+?)\*", r"<i>\1</i>", escaped)
    return escaped


def styles() -> dict[str, ParagraphStyle]:
    base = dict(
        fontName="Arial",
        fontSize=12,
        leading=18,
        textColor=colors.HexColor("#202124"),
        spaceAfter=6,
        allowWidows=0,
        allowOrphans=0,
        splitLongWords=1,
    )
    return {
        "body": ParagraphStyle("Body", alignment=TA_JUSTIFY, **base),
        "left": ParagraphStyle("Left", alignment=TA_LEFT, **base),
        "title": ParagraphStyle(
            "Title",
            fontName="Arial-Bold",
            fontSize=12,
            leading=18,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#17365D"),
            spaceAfter=18,
            keepWithNext=1,
        ),
        "heading": ParagraphStyle(
            "Heading",
            fontName="Arial-Bold",
            fontSize=12,
            leading=18,
            alignment=TA_LEFT,
            textColor=colors.HexColor("#17365D"),
            spaceBefore=6,
            spaceAfter=6,
            keepWithNext=1,
        ),
        "reference": ParagraphStyle(
            "Reference",
            fontName="Arial",
            fontSize=12,
            leading=18,
            alignment=TA_LEFT,
            leftIndent=18,
            firstLineIndent=-18,
            spaceAfter=6,
            splitLongWords=1,
        ),
        "pre": ParagraphStyle(
            "Pre",
            fontName="Arial",
            fontSize=12,
            leading=18,
            alignment=TA_LEFT,
            leftIndent=24,
            spaceAfter=6,
        ),
        "cell": ParagraphStyle(
            "Cell",
            fontName="Arial",
            fontSize=12,
            leading=18,
            alignment=TA_LEFT,
            spaceAfter=0,
            splitLongWords=1,
        ),
        "cell_header": ParagraphStyle(
            "CellHeader",
            fontName="Arial-Bold",
            fontSize=12,
            leading=18,
            alignment=TA_LEFT,
            textColor=colors.white,
            spaceAfter=0,
            splitLongWords=1,
        ),
    }


def parse_table(lines: list[str], style_map: dict[str, ParagraphStyle]) -> Table:
    rows: list[list[str]] = []
    for line in lines:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        rows.append(cells)

    data = []
    for row_index, row in enumerate(rows):
        style = style_map["cell_header"] if row_index == 0 else style_map["cell"]
        data.append([Paragraph(inline_markup(cell), style) for cell in row])

    table = Table(data, colWidths=[1.20 * inch, 3.30 * inch, 1.05 * inch], repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#7F8C8D")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F4F7FA")),
            ]
        )
    )
    return table


def page_flowables(page_text: str, page_number: int, style_map: dict[str, ParagraphStyle]):
    lines = page_text.strip().splitlines()
    story = []
    index = 0
    first_paragraph = True

    while index < len(lines):
        raw = lines[index]
        stripped = raw.strip()

        if not stripped:
            index += 1
            continue

        if stripped.startswith("|"):
            table_lines = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                table_lines.append(lines[index].strip())
                index += 1
            story.append(KeepTogether(parse_table(table_lines, style_map)))
            story.append(Spacer(1, 6))
            continue

        if raw.startswith("    "):
            pre_lines = []
            while index < len(lines) and (lines[index].startswith("    ") or not lines[index].strip()):
                if lines[index].startswith("    "):
                    pre_lines.append(lines[index][4:])
                index += 1
            story.append(Preformatted("\n".join(pre_lines), style_map["pre"]))
            continue

        if stripped.startswith("# "):
            story.append(Paragraph(inline_markup(stripped[2:]), style_map["title"]))
        elif stripped.startswith("## "):
            story.append(Paragraph(inline_markup(stripped[3:]), style_map["heading"]))
        else:
            selected = style_map["reference"] if page_number == 4 else style_map["body"]
            if page_number == 1 and first_paragraph:
                selected = style_map["left"]
            story.append(Paragraph(inline_markup(stripped), selected))
            first_paragraph = False
        index += 1

    return story


def footer(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("Arial", 12)
    canvas.setFillColor(colors.HexColor("#4A4A4A"))
    canvas.drawCentredString(LETTER[0] / 2, 0.55 * inch, f"Página {doc.page}")
    canvas.restoreState()


def main() -> None:
    register_fonts()
    source_text = SOURCE.read_text(encoding="utf-8")
    pages = source_text.split(PAGE_BREAK)

    if len(pages) != 4:
        raise ValueError(f"La fuente académica debe definir 4 páginas; se encontraron {len(pages)}.")
    missing_markers = [marker for marker in MARKERS if marker not in source_text]
    if missing_markers:
        raise ValueError("Faltan marcadores académicos: " + ", ".join(missing_markers))

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    style_map = styles()
    story = []
    for page_number, page_text in enumerate(pages, start=1):
        story.extend(page_flowables(page_text, page_number, style_map))
        if page_number < len(pages):
            story.append(PageBreak())

    document = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=LETTER,
        rightMargin=inch,
        leftMargin=inch,
        topMargin=inch,
        bottomMargin=inch,
        title="Configuración del entorno y mapa de estrategia de pruebas",
        author="[NOMBRE DEL ESTUDIANTE] [APELLIDO]",
        subject="Actividad 1 - Pruebas y calidad de software móvil",
    )
    document.build(story, onFirstPage=footer, onLaterPages=footer)

    reader = PdfReader(str(OUTPUT))
    if len(reader.pages) != 4:
        raise RuntimeError(f"El PDF debe tener exactamente 4 páginas; tiene {len(reader.pages)}.")

    print(f"PDF generado: {OUTPUT}")
    print("Páginas: 4")
    print("Formato: Letter, Arial 12, interlineado 18 pt, márgenes 72 pt")


if __name__ == "__main__":
    main()
