"""
Ram Assistant Bot — PDF generator (fpdf2, light).

Brain ke structured text (headings + bullets) se ek real PDF banata hai.
Limit: fpdf2 ke core fonts (Helvetica) sirf latin-1 hain — Roman-script
Hinglish/English sahi aata hai; Devanagari '?' ban jata hai. Isliye
brain ko /pdf me hamesha Roman script me likhne ko kaha jata hai.
"""
import re

from fpdf import FPDF


def _latin1(text):
    """Non-latin-1 characters ko '?' me badlo — PDF crash nahi karega."""
    return (text or "").encode("latin-1", "replace").decode("latin-1")


def parse_structured(text):
    """Brain ke structured text ko parse karo:
      '# Title'       -> title
      '## Heading'    -> naya section
      '- bullet' / '• bullet' / '* bullet' -> bullet line
      baaki non-empty line -> paragraph line
    Returns (title, [(heading, [lines...]), ...]).
    Lines ko ('bullet', text) ya ('para', text) tuples me rakha jata hai."""
    title = ""
    sections = []
    current = None
    for raw in (text or "").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("# "):
            title = line[2:].strip()
            continue
        if line.startswith("## "):
            current = (line[3:].strip(), [])
            sections.append(current)
            continue
        if current is None:
            current = ("", [])
            sections.append(current)
        bullet = re.match(r"^[-*•]\s+(.*)$", line)
        if bullet:
            current[1].append(("bullet", bullet.group(1).strip()))
        else:
            current[1].append(("para", line))
    return title, sections


def build_pdf_bytes(title, sections):
    """(title, sections) se real PDF bytes banao. Header %PDF hota hai."""
    pdf = FPDF(format="A4", unit="mm")
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(16, 16, 16)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 17)
    pdf.multi_cell(0, 9, _latin1(title or "Document"))
    pdf.ln(3)
    pdf.set_draw_color(120, 120, 120)
    pdf.line(16, pdf.get_y(), 194, pdf.get_y())
    pdf.ln(5)
    for heading, lines in sections:
        if heading:
            pdf.set_font("Helvetica", "B", 13)
            pdf.multi_cell(0, 8, _latin1(heading))
            pdf.ln(1)
        for kind, text in lines:
            pdf.set_font("Helvetica", "", 11)
            if kind == "bullet":
                x = pdf.get_x()
                pdf.set_x(x + 5)
                pdf.multi_cell(0, 6.5, _latin1("•  " + text))
            else:
                pdf.multi_cell(0, 6.5, _latin1(text))
            pdf.ln(0.5)
        pdf.ln(2)
    pdf.set_y(-15)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(130, 130, 130)
    pdf.cell(0, 8, _latin1("By Mahesh Kumar"), align="C")
    data = pdf.output()
    return bytes(data)
