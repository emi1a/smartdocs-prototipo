# -*- coding: utf-8 -*-
"""Captura y actualización: alta de documentos nuevos (regla R2: una sola versión vigente por documento)."""
import csv, os
from .index import RAW, build_index
from .ingest import ingest_file

COLS = ["archivo", "doc_id", "titulo", "tipo", "departamento", "version", "fecha", "estado", "tema", "repositorio"]


def add_document(filename, data: bytes, meta: dict):
    """Guarda el archivo, actualiza el manifiesto, marca versiones anteriores como no vigentes y reindexa."""
    dest = os.path.join(RAW, filename)
    with open(dest, "wb") as f:
        f.write(data)
    meta = dict(meta, archivo=filename)
    n_new = len(ingest_file(dest, meta))               # lanza error si el archivo no se puede leer
    if n_new == 0:
        os.remove(dest)
        raise ValueError("No se pudo extraer texto del documento (¿es un PDF escaneado o está vacío?).")
    mp = os.path.join(RAW, "..", "metadata.csv")
    with open(mp, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows = [r for r in rows if r["archivo"] != filename]
    if meta["estado"] == "vigente":
        for r in rows:
            if r["doc_id"] == meta["doc_id"]:
                r["estado"] = "no vigente"
    rows.append({c: meta[c] for c in COLS})
    with open(mp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    chunks = build_index(verbose=False)
    return n_new, len(chunks)
