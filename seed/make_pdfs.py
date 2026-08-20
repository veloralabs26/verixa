"""
Generate the demo-corpus PDFs.

These are excerpt-compilation stand-ins for the real source documents, clearly
labelled as such on every page. The point is that the ingestion pipeline that
consumes them is real: it extracts genuine per-line bounding boxes, so a
citation resolves to an actual highlighted region on an actual page.

Dropping the real regulator PDF into the same pipeline requires no code change.
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable

from corpus import DOCUMENTS

OUT = os.path.join(os.path.dirname(__file__), "pdfs")
os.makedirs(OUT, exist_ok=True)

INK = colors.HexColor("#0b0b0b")
MUTED = colors.HexColor("#6b6b66")
ACCENT = colors.HexColor("#2a78d6")

title_st = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=INK, spaceAfter=4)
meta_st = ParagraphStyle("m", fontName="Helvetica", fontSize=9, leading=13, textColor=MUTED, spaceAfter=2)
banner_st = ParagraphStyle("b", fontName="Helvetica-Oblique", fontSize=7.6, leading=10, textColor=colors.HexColor("#b45309"))
sec_st = ParagraphStyle("s", fontName="Helvetica-Bold", fontSize=10.5, leading=14, textColor=ACCENT,
                        spaceBefore=12, spaceAfter=4)
body_st = ParagraphStyle("p", fontName="Helvetica", fontSize=10, leading=15.5, textColor=INK, spaceAfter=6)


def footer(canv, doc):
    canv.saveState()
    canv.setFont("Helvetica", 7.5)
    canv.setFillColor(MUTED)
    canv.drawString(20 * mm, 12 * mm, "VERIXA demo corpus — excerpt compilation, not the source document")
    canv.drawRightString(190 * mm, 12 * mm, f"Page {doc.page}")
    canv.restoreState()


def build(doc_def):
    path = os.path.join(OUT, f"{doc_def['id']}.pdf")
    d = SimpleDocTemplate(path, pagesize=A4, topMargin=20 * mm, bottomMargin=20 * mm,
                          leftMargin=22 * mm, rightMargin=22 * mm,
                          title=doc_def["title"], author=doc_def["publisher"])
    story = [
        Paragraph(doc_def["authority"], meta_st),
        Paragraph(doc_def["title"], title_st),
        Paragraph(f"{doc_def['publisher']} · {doc_def['year']} · {doc_def['doc_type']}", meta_st),
        Paragraph(doc_def["url"], meta_st),
        Spacer(1, 3 * mm),
        HRFlowable(width="100%", thickness=0.7, color=colors.HexColor("#e1e0d9")),
        Spacer(1, 2 * mm),
        Paragraph(
            "DEMO CORPUS NOTICE — This file is an excerpt compilation prepared for the VERIXA demonstration. "
            "The document identity above is real and publicly published; the provision text below is a "
            "paraphrased summary, not a verbatim quotation. Replace this file with the source PDF to obtain "
            "verbatim citations through the identical ingestion pipeline.", banner_st),
        Spacer(1, 4 * mm),
    ]
    for section, text, _dims, _nodes in doc_def["provisions"]:
        story.append(Paragraph(section, sec_st))
        story.append(Paragraph(text, body_st))
    d.build(story, onFirstPage=footer, onLaterPages=footer)
    return path


if __name__ == "__main__":
    made = [build(x) for x in DOCUMENTS]
    print(f"generated {len(made)} PDFs into {OUT}")
    for m in made:
        print(" ", os.path.basename(m), os.path.getsize(m), "bytes")
