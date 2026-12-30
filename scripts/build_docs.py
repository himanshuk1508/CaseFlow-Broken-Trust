
from pathlib import Path
import re

from docx import Document
from docx.shared import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Preformatted, ListFlowable, ListItem
)

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs" / "Technical-Writeup.md"
DOCX_OUT = ROOT / "docs" / "CaseFlow-Technical-Writeup.docx"
PDF_OUT = ROOT / "docs" / "CaseFlow-Technical-Writeup.pdf"


def inline_text(text):
    """Convert basic Markdown inline formatting to plain text."""
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"\*(.*?)\*", r"\1", text)
    return text


def build_docx(lines):
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)

    doc.styles["Normal"].font.name = "Arial"
    doc.styles["Normal"].font.size = Pt(10)

    in_code = False
    code_lines = []

    for line in lines:
        stripped = line.strip()

        if stripped.startswith("```"):
            if in_code:
                p = doc.add_paragraph()
                run = p.add_run("\n".join(code_lines))
                run.font.name = "Courier New"
                run.font.size = Pt(9)
                code_lines = []
                in_code = False
            else:
                in_code = True
            continue

        if in_code:
            code_lines.append(line)
            continue

        if not stripped:
            continue
        if stripped == "---":
            doc.add_paragraph("—" * 30)
        elif stripped.startswith("# "):
            doc.add_heading(inline_text(stripped[2:]), level=0)
        elif stripped.startswith("## "):
            doc.add_heading(inline_text(stripped[3:]), level=1)
        elif stripped.startswith("### "):
            doc.add_heading(inline_text(stripped[4:]), level=2)
        elif stripped.startswith("- [ ] "):
            doc.add_paragraph(
                "☐ " + inline_text(stripped[6:]), style="List Bullet"
            )
        elif stripped.startswith("- "):
            doc.add_paragraph(
                inline_text(stripped[2:]), style="List Bullet"
            )
        elif re.match(r"^\d+\.\s", stripped):
            doc.add_paragraph(
                inline_text(re.sub(r"^\d+\.\s", "", stripped)),
                style="List Number",
            )
        else:
            doc.add_paragraph(inline_text(stripped))

    doc.save(DOCX_OUT)


def build_pdf(lines):
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="DocTitle", parent=styles["Title"],
        alignment=TA_CENTER, fontSize=20, leading=25,
        textColor=colors.HexColor("#17365D"), spaceAfter=18
    ))
    styles.add(ParagraphStyle(
        name="H2Custom", parent=styles["Heading2"],
        fontSize=14, leading=18, spaceBefore=12, spaceAfter=6
    ))
    styles.add(ParagraphStyle(
        name="H3Custom", parent=styles["Heading3"],
        fontSize=11, leading=14, spaceBefore=8, spaceAfter=4
    ))
    styles.add(ParagraphStyle(
        name="CodeCustom", parent=styles["Code"],
        fontName="Courier", fontSize=8, leading=10,
        leftIndent=8, rightIndent=8, spaceBefore=4, spaceAfter=8
    ))

    story = []
    in_code = False
    code_lines = []

    def safe(text):
        text = inline_text(text)
        text = (text.replace("&", "&amp;")
                    .replace("<", "&lt;")
                    .replace(">", "&gt;"))
        return text

    for line in lines:
        stripped = line.strip()

        if stripped.startswith("```"):
            if in_code:
                story.append(Preformatted(
                    "\n".join(code_lines), styles["CodeCustom"]
                ))
                story.append(Spacer(1, 4))
                code_lines = []
                in_code = False
            else:
                in_code = True
            continue

        if in_code:
            code_lines.append(line)
            continue

        if not stripped:
            story.append(Spacer(1, 4))
        elif stripped == "---":
            story.append(Spacer(1, 6))
        elif stripped.startswith("# "):
            story.append(Paragraph(safe(stripped[2:]), styles["DocTitle"]))
        elif stripped.startswith("## "):
            story.append(Paragraph(safe(stripped[3:]), styles["Heading2"]))
        elif stripped.startswith("### "):
            story.append(Paragraph(safe(stripped[4:]), styles["H3Custom"]))
        elif stripped.startswith("- [ ] "):
            story.append(Paragraph("&#9744; " + safe(stripped[6:]), styles["BodyText"]))
        elif stripped.startswith("- "):
            story.append(Paragraph("&#8226; " + safe(stripped[2:]), styles["BodyText"]))
        elif re.match(r"^\d+\.\s", stripped):
            story.append(Paragraph(safe(stripped), styles["BodyText"]))
        else:
            story.append(Paragraph(safe(stripped), styles["BodyText"]))

    pdf = SimpleDocTemplate(
        str(PDF_OUT), pagesize=A4,
        rightMargin=18 * mm, leftMargin=18 * mm,
        topMargin=18 * mm, bottomMargin=18 * mm,
        title="CaseFlow: Broken Trust - Technical Write-up",
        author="CaseFlow Challenge Team"
    )
    pdf.build(story)


def main():
    if not SOURCE.exists():
        raise SystemExit(f"Source file not found: {SOURCE}")

    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    build_docx(lines)
    build_pdf(lines)

    print(f"DOCX created: {DOCX_OUT}")
    print(f"PDF created:  {PDF_OUT}")


if __name__ == "__main__":
    main()
