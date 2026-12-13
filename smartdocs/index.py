# -*- coding: utf-8 -*-
"""Almacenamiento: índice vectorial FAISS + base SQLite con fragmentos, metadatos y registro de consultas."""
import os, pickle, sqlite3, json, time
from dataclasses import asdict
import numpy as np
import faiss
from .ingest import ingest_folder, Chunk
from .embed import make_embedder

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW = os.path.join(ROOT, "data", "raw")
IDX = os.path.join(ROOT, "data", "index")

SCHEMA = """
CREATE TABLE IF NOT EXISTS fragmentos (
  fid INTEGER PRIMARY KEY, chunk_id TEXT UNIQUE, doc_id TEXT, archivo TEXT, titulo TEXT, tipo TEXT, departamento TEXT,
  version TEXT, fecha TEXT, estado TEXT, tema TEXT, repositorio TEXT, sec_no INTEGER, sec_title TEXT, page INTEGER, texto TEXT);
CREATE TABLE IF NOT EXISTS consultas (
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, texto TEXT, metodo TEXT, n_resultados INTEGER, top_chunk TEXT, top_score REAL, util INTEGER);
"""


def build_index(raw_dir=RAW, out_dir=IDX, verbose=True):
    """Proceso A: carga documentos -> extrae -> limpia -> fragmenta -> embeddings -> índice + base SQLite."""
    os.makedirs(out_dir, exist_ok=True)
    chunks = ingest_folder(raw_dir)
    emb = make_embedder()
    texts = [f"{c.titulo}. {c.sec_title}. {c.text}" for c in chunks]
    emb.fit(texts)
    X = emb.encode(texts)
    index = faiss.IndexIDMap(faiss.IndexFlatIP(X.shape[1]))
    index.add_with_ids(X, np.arange(len(chunks), dtype="int64"))
    faiss.write_index(index, os.path.join(out_dir, "faiss.index"))
    with open(os.path.join(out_dir, "embedder.pkl"), "wb") as f:
        pickle.dump(emb.state(), f)
    if getattr(emb, "supports_soft", False):          # almacén de términos para la coincidencia semántica
        lem, vecs, owner = [], [], []
        for i, t in enumerate(texts):
            l, v = emb.token_vectors(t)
            lem += l; vecs.append(v); owner += [i] * len(l)
        with open(os.path.join(out_dir, "terms.pkl"), "wb") as f:
            pickle.dump(dict(lemmas=lem, vecs=np.concatenate(vecs), owner=np.array(owner)), f)
    dbp = os.path.join(out_dir, "smartdocs.db")
    old_log = []
    if os.path.exists(dbp):                         # conserva el registro de consultas al reindexar
        con = sqlite3.connect(dbp)
        try:
            old_log = con.execute("SELECT ts,texto,metodo,n_resultados,top_chunk,top_score,util FROM consultas").fetchall()
        except sqlite3.Error:
            pass
        con.close(); os.remove(dbp)
    con = sqlite3.connect(dbp); con.executescript(SCHEMA)
    for i, c in enumerate(chunks):
        con.execute("INSERT INTO fragmentos VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (i, c.chunk_id, c.doc_id, c.archivo, c.titulo, c.tipo, c.departamento, c.version, c.fecha, c.estado,
                     c.tema, c.repositorio, c.sec_no, c.sec_title, c.page, c.text))
    con.executemany("INSERT INTO consultas(ts,texto,metodo,n_resultados,top_chunk,top_score,util) VALUES (?,?,?,?,?,?,?)", old_log)
    con.commit(); con.close()
    if verbose:
        print(f"[index] {len(set(c.archivo for c in chunks))} archivos -> {len(chunks)} fragmentos, dim={X.shape[1]}, backend={emb.name}")
    return chunks


def load_chunks(out_dir=IDX):
    con = sqlite3.connect(os.path.join(out_dir, "smartdocs.db")); con.row_factory = sqlite3.Row
    rows = [dict(r) for r in con.execute("SELECT * FROM fragmentos ORDER BY fid")]
    con.close()
    return rows


def log_query(texto, metodo, n, top_chunk, top_score, out_dir=IDX):
    con = sqlite3.connect(os.path.join(out_dir, "smartdocs.db"))
    cur = con.execute("INSERT INTO consultas(ts,texto,metodo,n_resultados,top_chunk,top_score,util) VALUES (?,?,?,?,?,?,NULL)",
                      (time.strftime("%Y-%m-%d %H:%M:%S"), texto, metodo, n, top_chunk, top_score))
    con.commit(); qid = cur.lastrowid; con.close()
    return qid


def set_feedback(qid, util, out_dir=IDX):
    con = sqlite3.connect(os.path.join(out_dir, "smartdocs.db"))
    con.execute("UPDATE consultas SET util=? WHERE id=?", (int(util), qid)); con.commit(); con.close()


if __name__ == "__main__":
    build_index()
