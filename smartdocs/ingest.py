# -*- coding: utf-8 -*-
"""Captura: extracción de texto (DOCX/PDF), limpieza, división en secciones y fragmentación."""
import re, os, csv
from dataclasses import dataclass, asdict
import pymupdf as fitz  # PyMuPDF
from docx import Document

MAX_WORDS = 80          # tamaño máximo de un fragmento (palabras)
HEADER_PATTERNS = [     # encabezados / pies de página que se eliminan en la limpieza
    r"^FinanData Corporation\s*[-–]\s*Documento de uso interno$",
    r"^P[áa]gina\s+\d+$",
    r"^[A-Z]{3}-\d{3}\s+v\d+(\.\d+)*(\s*[-–].*)?$",
]
SEC_RE = re.compile(r"^(\d+)\.\s+(.+)$")


@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    archivo: str
    titulo: str
    tipo: str
    departamento: str
    version: str
    fecha: str
    estado: str
    tema: str
    repositorio: str
    sec_no: int
    sec_title: str
    page: int
    text: str


def clean_text(s: str) -> str:
    """Normaliza espacios, une palabras cortadas por guion de fin de línea y elimina caracteres de control."""
    s = s.replace("­", "").replace("\xa0", " ")
    s = re.sub(r"(\w)-\n(\w)", r"\1\2", s)
    s = re.sub(r"[\x00-\x08\x0b-\x1f]", "", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def _is_boilerplate(line: str) -> bool:
    return any(re.match(p, line.strip()) for p in HEADER_PATTERNS)


def extract_docx(path):
    """Devuelve lista de secciones (no, título, texto, página) usando los estilos de encabezado."""
    doc = Document(path)
    sections, cur = [], None
    for p in doc.paragraphs:
        t = p.text.strip()
        if not t:
            continue
        m = SEC_RE.match(t)
        if p.style.name.startswith("Heading") and m:
            cur = [int(m.group(1)), m.group(2), [], 1]
            sections.append(cur)
        elif cur is not None:
            cur[2].append(t)
    return [(n, ti, clean_text(" ".join(tx)), pg) for n, ti, tx, pg in sections]


def extract_pdf(path):
    """Extrae secciones de un PDF: elimina encabezados/pies y detecta títulos numerados."""
    sections, cur = [], None
    with fitz.open(path) as pdf:
        for pno, page in enumerate(pdf, 1):
            for line in page.get_text().split("\n"):
                line = line.strip()
                if not line or _is_boilerplate(line):
                    continue
                m = SEC_RE.match(line)
                if m and len(line) < 90:
                    cur = [int(m.group(1)), m.group(2), [], pno]
                    sections.append(cur)
                elif cur is not None:
                    cur[2].append(line)
    return [(n, ti, clean_text("\n".join(tx)), pg) for n, ti, tx, pg in sections]


def extract_plain(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        return clean_text(" ".join(p.text for p in Document(path).paragraphs))
    with fitz.open(path) as pdf:
        lines = [l for pg in pdf for l in pg.get_text().split("\n") if l.strip() and not _is_boilerplate(l)]
    return clean_text("\n".join(lines))


def split_sentences(text):
    parts = re.split(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ¿¡0-9])", text)
    out = []
    for p in parts:                      # reúne "Paso 1." con la oración que sigue
        if out and re.fullmatch(r"Paso \d+\.", out[-1]):
            out[-1] = out[-1] + " " + p
        else:
            out.append(p)
    return out


def chunk_section(text, max_words=MAX_WORDS):
    """Fragmenta por oraciones (hasta max_words) con solapamiento de una oración."""
    sents = split_sentences(text)
    if len(text.split()) <= max_words:
        return [text]
    chunks, cur = [], []
    for s in sents:
        if cur and sum(len(x.split()) for x in cur) + len(s.split()) > max_words:
            chunks.append(" ".join(cur))
            cur = [cur[-1]] if len(cur[-1].split()) < max_words / 2 else []
        cur.append(s)
    if cur and (not chunks or " ".join(cur) != chunks[-1]):
        chunks.append(" ".join(cur))
    return chunks


def load_manifest(raw_dir):
    with open(os.path.join(raw_dir, "..", "metadata.csv"), encoding="utf-8") as f:
        return {r["archivo"]: r for r in csv.DictReader(f)}


def ingest_file(path, meta):
    ext = os.path.splitext(path)[1].lower()
    secs = extract_docx(path) if ext == ".docx" else extract_pdf(path)
    if not secs:                                   # documento sin títulos numerados: se trata como una sola sección
        raw = extract_plain(path)
        secs = [(1, "Contenido", raw, 1)] if raw else []
    chunks = []
    for no, title, text, page in secs:
        for j, piece in enumerate(chunk_section(text), 1):
            cid = f'{meta["doc_id"]}-v{meta["version"]}-s{no}-c{j}'
            chunks.append(Chunk(cid, meta["doc_id"], meta["archivo"], meta["titulo"], meta["tipo"], meta["departamento"],
                                meta["version"], meta["fecha"], meta["estado"], meta["tema"], meta["repositorio"],
                                no, title, page, piece))
    return chunks


def ingest_folder(raw_dir):
    manifest = load_manifest(raw_dir)
    chunks = []
    for fn in sorted(os.listdir(raw_dir)):
        if fn in manifest:
            chunks += ingest_file(os.path.join(raw_dir, fn), manifest[fn])
    return chunks
