# -*- coding: utf-8 -*-
"""Genera los archivos DOCX/PDF de la base documental simulada y el manifiesto de metadatos."""
import csv, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from corpus_data import DOCS
from docx import Document
from docx.shared import Pt
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

RAW = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(RAW, exist_ok=True)

def make_docx(d):
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"; doc.styles["Normal"].font.size = Pt(11)
    doc.add_heading(f'{d["doc_id"]} · {d["titulo"]}', level=0)
    doc.add_paragraph(f'Versión {d["version"]} · Fecha: {d["fecha"]} · Área: {d["departamento"]} · Estado: {d["estado"]}')
    for i, (t, txt) in enumerate(d["secciones"], 1):
        doc.add_heading(f"{i}. {t}", level=1)
        doc.add_paragraph(txt)
    sec = doc.sections[0]
    sec.header.paragraphs[0].text = "FinanData Corporation – Documento de uso interno"
    sec.footer.paragraphs[0].text = f'{d["doc_id"]} v{d["version"]} – Prohibida su reproducción sin autorización'
    doc.save(os.path.join(RAW, d["archivo"]))

def make_pdf(d):
    ss = getSampleStyleSheet()
    h0 = ParagraphStyle("h0", parent=ss["Title"], fontSize=17, leading=21)
    h1 = ParagraphStyle("h1", parent=ss["Heading2"], fontSize=12.5, spaceBefore=10)
    body = ParagraphStyle("b", parent=ss["BodyText"], fontSize=10.5, leading=14)
    def hf(c, doc_):
        c.saveState(); c.setFont("Helvetica", 8)
        c.drawString(54, 760, "FinanData Corporation - Documento de uso interno")
        c.drawString(54, 30, f'{d["doc_id"]} v{d["version"]}')
        c.drawRightString(558, 30, f"Página {doc_.page}")
        c.restoreState()
    story = [Paragraph(f'{d["doc_id"]} · {d["titulo"]}', h0),
             Paragraph(f'Versión {d["version"]} · Fecha: {d["fecha"]} · Área: {d["departamento"]} · Estado: {d["estado"]}', body),
             Spacer(1, 8)]
    for i, (t, txt) in enumerate(d["secciones"], 1):
        story += [Paragraph(f"{i}. {t}", h1), Paragraph(txt, body)]
    SimpleDocTemplate(os.path.join(RAW, d["archivo"]), pagesize=letter, topMargin=60, bottomMargin=54).build(
        story, onFirstPage=hf, onLaterPages=hf)

for d in DOCS:
    (make_docx if d["fmt"] == "docx" else make_pdf)(d)

cols = ["archivo", "doc_id", "titulo", "tipo", "departamento", "version", "fecha", "estado", "tema", "repositorio"]
with open(os.path.join(RAW, "..", "metadata.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
    for d in DOCS: w.writerow({c: d[c] for c in cols})
print(len(DOCS), "documentos generados en", os.path.abspath(RAW))
