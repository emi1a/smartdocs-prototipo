# -*- coding: utf-8 -*-
"""Proceso B: búsqueda.

Métodos disponibles:
  semantic : coincidencia semántica por términos. Cada término de la pregunta se compara con los términos del fragmento
             mediante la similitud coseno de sus vectores (1.0 si es el mismo lema) y se promedia con pesos IDF.
             Así «laptop» encuentra «equipo de cómputo» aunque no compartan palabras.  [método principal]
  dense    : un vector por fragmento (promedio SIF de vectores) + FAISS (similitud coseno).
  keyword  : búsqueda tradicional por palabras clave (BM25).
  hybrid   : fusión por rangos recíprocos (RRF) de semantic y keyword.
"""
import os, pickle, re, time
import numpy as np
import faiss
from rank_bm25 import BM25Okapi
from .index import IDX, load_chunks
from .embed import make_embedder, strip_accents

TAU = 0.35                 # similitud mínima entre dos términos para considerarlos relacionados
DEFAULT_THRESHOLD = 0.40   # umbral de confianza del mejor resultado (calibrado en eval/run_eval.py)

STOP = set("""a al algo ante con contra cual cuales cuando de del desde donde el ella ellos en entre era es esta este esto
estos fue ha hay la las le les lo los me mi mis muy ni no nos o para pero por que se si sin sobre su sus te tu tus un una uno unos
y ya yo como cuanto cuantos cuanta cuantas hace hacer hago puedo debo tiene tienen son ser""".split())
_STOP_NA = {strip_accents(s) for s in STOP}


def kw_tokens(text):
    text = strip_accents(text.lower())
    return [w for w in re.findall(r"[a-z0-9]+", text) if w not in _STOP_NA and len(w) > 1]


class Searcher:
    def __init__(self, idx_dir=IDX):
        self.idx_dir = idx_dir
        self.chunks = load_chunks(idx_dir)
        self.index = faiss.read_index(os.path.join(idx_dir, "faiss.index"))
        self.emb = make_embedder()
        with open(os.path.join(idx_dir, "embedder.pkl"), "rb") as f:
            self.emb.load_state(pickle.load(f))
        self.bm25 = BM25Okapi([kw_tokens(f'{c["titulo"]} {c["sec_title"]} {c["texto"]}') for c in self.chunks])
        self.terms = None
        tp = os.path.join(idx_dir, "terms.pkl")
        if os.path.exists(tp):
            with open(tp, "rb") as f:
                self.terms = pickle.load(f)
            self._lem = np.array(self.terms["lemmas"])
            self._starts = np.searchsorted(self.terms["owner"], np.arange(len(self.chunks)))

    # ---- filtros por metadatos ---------------------------------------------------------------
    def allowed(self, only_vigente=True, tipo=None, departamento=None, tema=None):
        ids = []
        for i, c in enumerate(self.chunks):
            if only_vigente and c["estado"] != "vigente": continue
            if tipo and c["tipo"] not in tipo: continue
            if departamento and c["departamento"] not in departamento: continue
            if tema and c["tema"] not in tema: continue
            ids.append(i)
        return np.array(ids, dtype="int64")

    # ---- puntajes de cada método para TODOS los fragmentos ---------------------------------------
    def scores_semantic(self, query):
        n = len(self.chunks)
        if self.terms is None:
            return self.scores_dense(query)
        lem, qv = self.emb.token_vectors(query)
        if not lem:
            return np.zeros(n)
        w = np.array([self.emb.term_weight(l) for l in lem])
        sim = qv @ self.terms["vecs"].T                              # (términos de la pregunta × términos del corpus)
        sim = np.where(sim >= TAU, sim, 0.0)
        exact = (np.array(lem)[:, None] == self._lem[None, :])
        sim = np.where(exact, 1.0, sim)
        best = np.maximum.reduceat(sim, self._starts, axis=1)       # mejor coincidencia por fragmento
        return (w[:, None] * best).sum(0) / w.sum()

    def scores_dense(self, query):
        q = self.emb.encode([query])
        D, I = self.index.search(q, self.index.ntotal)
        s = np.zeros(len(self.chunks)); s[I[0]] = D[0]
        return s

    def scores_keyword(self, query):
        return np.asarray(self.bm25.get_scores(kw_tokens(query)))

    @staticmethod
    def _rrf(*score_lists, k=60):
        out = np.zeros(len(score_lists[0]))
        for sc in score_lists:
            for r, i in enumerate(np.argsort(-sc)):
                if sc[i] > 0: out[i] += 1.0 / (k + r + 1)
        return out

    def scores(self, query, method):
        if method == "semantic": return self.scores_semantic(query)
        if method == "dense": return self.scores_dense(query)
        if method == "keyword": return self.scores_keyword(query)
        if method == "hybrid": return self._rrf(self.scores_semantic(query), self.scores_keyword(query))
        raise ValueError(method)

    # ---- API de búsqueda ------------------------------------------------------------------------
    def search(self, query, method="semantic", k=5, threshold=DEFAULT_THRESHOLD, **filters):
        """Devuelve resultados ordenados, si el mejor resultado es confiable y el tiempo de consulta (ms)."""
        t0 = time.perf_counter()
        ids = self.allowed(**filters)
        sc = self.scores(query, method)
        order = [i for i in np.argsort(-sc) if i in set(ids.tolist())][:k]
        order = [i for i in order if sc[i] > 0] if method in ("keyword", "hybrid") else order
        res = [dict(rank=r + 1, score=float(sc[i]), **self.chunks[int(i)]) for r, i in enumerate(order)]
        if method == "keyword":
            confident = bool(res)                         # BM25 solo "falla" cuando ningún término coincide
        elif method == "hybrid":
            sem = self.scores_semantic(query)
            confident = bool(res) and float(sem[order[0]]) >= threshold or (bool(res) and float(sem.max()) >= threshold)
        else:
            confident = bool(res) and res[0]["score"] >= threshold
        return dict(results=res, confident=confident, ms=(time.perf_counter() - t0) * 1000, method=method)

    def semantic(self, query, k=5, threshold=DEFAULT_THRESHOLD, **f): return self.search(query, "semantic", k, threshold, **f)
    def keyword(self, query, k=5, **f): return self.search(query, "keyword", k, **f)

    # ---- oración más pertinente dentro de un fragmento (resaltado) --------------------------------
    def best_sentence(self, query, text):
        from .ingest import split_sentences
        sents = split_sentences(text)
        if len(sents) < 2 or self.terms is None:
            return text
        lem, qv = self.emb.token_vectors(query)
        if not lem: return text
        w = np.array([self.emb.term_weight(l) for l in lem]); best, bi = -1, 0
        for j, s in enumerate(sents):
            sl, sv = self.emb.token_vectors(s)
            if not sl: continue
            sim = qv @ sv.T; sim = np.where(sim >= TAU, sim, 0.0)
            sim = np.where(np.array(lem)[:, None] == np.array(sl)[None, :], 1.0, sim)
            sc = (w * sim.max(1)).sum() / w.sum()
            if sc > best: best, bi = sc, j
        return sents[bi]

    # ---- términos de la pregunta que "conectan" con el fragmento (explicación del resultado) --------
    def matched_terms(self, query, text):
        if self.terms is None: return []
        lem, qv = self.emb.token_vectors(query); cl, cv = self.emb.token_vectors(text)
        out = []
        for l, v in zip(lem, qv):
            if l in cl: out.append((l, l, 1.0)); continue
            if len(cl):
                s = cv @ v; j = int(np.argmax(s))
                if s[j] >= TAU: out.append((l, cl[j], float(s[j])))
        return out
