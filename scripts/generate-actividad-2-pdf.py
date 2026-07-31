from __future__ import annotations

import html
import re
from pathlib import Path

from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "actividad-2" / "decisiones-diseno.md"
OUTPUT = ROOT / "entrega-actividad-2" / "Actividad-2-Decisiones-de-diseno.pdf"
PAGE_BREAK = "<!-- PAGE BREAK -->"

FONT_DIR = Path(r"C:\Windows\Fonts")
FONT_FILES = {
    "Arial": FONT_DIR / "arial.ttf",
    "Arial-Bold": FONT_DIR / "arialbd.ttf",
    "Consolas": FONT_DIR / "consola.ttf",
}


def register_fonts() -> None:
    missing = [str(path) for path in FONT_FILES.values() if not path.exists()]
    if missing:
        raise FileNotFoundError("No se encontraron fuentes requeridas: " + ", ".join(missing))
    for name, path in FONT_FILES.items():
        pdfmetrics.registerFont(TTFont(name, str(path)))


def inline_markup(value: str) -> str:
    escaped = html.escape(value)
    escaped = re.sub(r"`(.+?)`", r"<font name='Consolas'>\1</font>", escaped)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escaped)
    return escaped


def build_styles() -> dict[str, ParagraphStyle]:
    return {
        "title": ParagraphStyle(
            "Title",
            fontName="Arial-Bold",
            fontSize=15,
            leading=18,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#17365D"),
            spaceAfter=10,
        ),
        "heading": ParagraphStyle(
            "Heading",
            fontName="Arial-Bold",
            fontSize=10.5,
            leading=13,
            alignment=TA_LEFT,
            textColor=colors.HexColor("#17365D"),
            spaceBefore=4,
            spaceAfter=3,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "Body",
            fontName="Arial",
            fontSize=9.2,
            leading=11.6,
            alignment=TA_LEFT,
            textColor=colors.HexColor("#202124"),
            spaceAfter=4,
            allowWidows=0,
            allowOrphans=0,
        ),
        "bullet": ParagraphStyle(
            "Bullet",
            fontName="Arial",
            fontSize=9.1,
            leading=11.4,
            leftIndent=12,
            firstLineIndent=-8,
            spaceAfter=2,
        ),
        "code": ParagraphStyle(
            "Code",
            fontName="Consolas",
            fontSize=8.2,
            leading=10,
            leftIndent=10,
            textColor=colors.HexColor("#2F3B45"),
            spaceAfter=1,
        ),
        "cell": ParagraphStyle(
            "Cell",
            fontName="Arial",
            fontSize=8.6,
            leading=10.5,
            spaceAfter=0,
        ),
        "cell_header": ParagraphStyle(
            "CellHeader",
            fontName="Arial-Bold",
            fontSize=8.6,
            leading=10.5,
            textColor=colors.white,
            spaceAfter=0,
        ),
    }


def parse_table(lines: list[str], styles: dict[str, ParagraphStyle]) -> Table:
    rows: list[list[str]] = []
    for line in lines:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        rows.append(cells)

    data = []
    for index, row in enumerate(rows):
        style = styles["cell_header"] if index == 0 else styles["cell"]
        data.append([Paragraph(inline_markup(cell), style) for cell in row])

    table = Table(data, colWidths=[3.8 * inch, 2.25 * inch], repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9AA6B2")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 2.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F5F7FA")),
            ]
        )
    )
    return table


def page_flowables(text: str, styles: dict[str, ParagraphStyle]):
    lines = text.strip().splitlines()
    story = []
    index = 0

    while index < len(lines):
        raw = lines[index]
        stripped = raw.strip()
        if not stripped:
            index += 1
            continue

        if stripped.startswith("|"):
            table_lines = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                table_lines.append(lines[index])
                index += 1
            story.append(parse_table(table_lines, styles))
            story.append(Spacer(1, 4))
            continue

        if raw.startswith("    "):
            code_lines = []
            while index < len(lines) and (lines[index].startswith("    ") or not lines[index].strip()):
                if lines[index].startswith("    "):
                    code_lines.append(lines[index][4:])
                index += 1
            for code_line in code_lines:
                story.append(Paragraph(html.escape(code_line), styles["code"]))
            story.append(Spacer(1, 4))
            continue

        if stripped.startswith("- "):
            while index < len(lines) and lines[index].strip().startswith("- "):
                story.append(
                    Paragraph(
                        "- " + inline_markup(lines[index].strip()[2:]),
                        styles["bullet"],
                    )
                )
                index += 1
            story.append(Spacer(1, 2))
            continue

        if stripped.startswith("# "):
            story.append(Paragraph(inline_markup(stripped[2:]), styles["title"]))
        elif stripped.startswith("## "):
            story.append(Paragraph(inline_markup(stripped[3:]), styles["heading"]))
        else:
            story.append(Paragraph(inline_markup(stripped), styles["body"]))
        index += 1

    return story


def footer(canvas, document) -> None:
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#D7DEE5"))
    canvas.line(0.6 * inch, 0.48 * inch, LETTER[0] - 0.6 * inch, 0.48 * inch)
    canvas.setFont("Arial", 8)
    canvas.setFillColor(colors.HexColor("#5F6B76"))
    canvas.drawString(0.6 * inch, 0.3 * inch, "Task Manager - Actividad 2")
    canvas.drawRightString(LETTER[0] - 0.6 * inch, 0.3 * inch, f"Página {document.page} de 2")
    canvas.restoreState()


def main() -> None:
    register_fonts()
    source_text = SOURCE.read_text(encoding="utf-8")
    pages = source_text.split(PAGE_BREAK)
    if len(pages) != 2:
        raise ValueError(f"La fuente debe definir exactamente 2 páginas; contiene {len(pages)}.")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    styles = build_styles()
    story = []
    for page_number, page_text in enumerate(pages, start=1):
        story.extend(page_flowables(page_text, styles))
        if page_number < len(pages):
            story.append(PageBreak())

    document = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=LETTER,
        leftMargin=0.6 * inch,
        rightMargin=0.6 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.62 * inch,
        title="Actividad 2 - Decisiones de diseño de la suite de pruebas",
        author="Task Manager",
        subject="Suite de pruebas unitarias, hooks y componentes",
    )
    document.build(story, onFirstPage=footer, onLaterPages=footer)

    reader = PdfReader(str(OUTPUT))
    if len(reader.pages) != 2:
        raise RuntimeError(f"El PDF debe tener exactamente 2 páginas; tiene {len(reader.pages)}.")

    print(f"PDF generado: {OUTPUT}")
    print("Páginas: 2")


if __name__ == "__main__":
    main()
