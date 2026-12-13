# -*- coding: utf-8 -*-
"""Embeddings. Dos backends intercambiables (variable SMARTDOCS_BACKEND):

* ``spacy`` (por defecto): vectores de palabras de spaCy (es_core_news_md, 300 d) promediados con pesos IDF
  y con eliminación del primer componente principal (método SIF, Arora et al., 2017).
* ``st``: sentence-transformers con un modelo multilingüe (p. ej. paraphrase-multilingual-MiniLM-L12-v2).
  Requiere descargar el modelo desde Hugging Face.
"""
import math, os, re, unicodedata
import numpy as np

_NLP = None


def get_nlp():
    global _NLP
    if _NLP is None:
        import spacy
        _NLP = spacy.load(os.environ.get("SMARTDOCS_SPACY","es_core_news_lg"), disable=["parser", "ner"])
    return _NLP


def strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def l2norm(x):
    n = np.linalg.norm(x, axis=-1, keepdims=True)
    return x / np.maximum(n, 1e-9)


class SpacySIFEmbedder:
    name = "spaCy es_core_news_lg + IDF/SIF"

    def __init__(self):
        self.nlp = get_nlp()
        self.idf, self.pc, self.n_docs = {}, None, 0
        self._cache = {}

    # --- análisis de texto ------------------------------------------------------------------
    def tokens(self, text):
        """Lemas en minúscula, sin palabras vacías ni números; devuelve (lema, vector) por token."""
        out = []
        for t in self.nlp(text):
            if not t.is_alpha or t.is_stop or len(t.text) < 2:
                continue
            lemma = t.lemma_.lower()
            vec = None
            for cand in (t.lower_, lemma):
                lex = self.nlp.vocab[cand]
                if lex.has_vector:
                    vec = lex.vector
                    break
            out.append((lemma, vec))
        return out

    def _weight(self, lemma):
        df = self.idf.get(lemma, 0)
        return math.log((self.n_docs + 1) / (df + 1)) + 1.0

    def _raw(self, text):
        toks = [(l, v) for l, v in self.tokens(text) if v is not None and np.linalg.norm(v) > 0]
        if not toks:
            return np.zeros(self.nlp.vocab.vectors.shape[1], dtype="float32")
        w = np.array([self._weight(l) for l, _ in toks], dtype="float32")
        M = np.stack([v for _, v in toks])
        return (w[:, None] * M).sum(0) / w.sum()

    # --- API ------------------------------------------------------------------------------
    def fit(self, texts):
        self.n_docs = len(texts)
        df = {}
        for t in texts:
            for l in {l for l, _ in self.tokens(t)}:
                df[l] = df.get(l, 0) + 1
        self.idf = df
        X = np.stack([self._raw(t) for t in texts])
        u, s, vt = np.linalg.svd(X - 0, full_matrices=False)
        self.pc = vt[0]
        return self

    def encode(self, texts):
        X = np.stack([self._raw(t) for t in texts]).astype("float32")
        if self.pc is not None:
            X = X - np.outer(X @ self.pc, self.pc)
        return l2norm(X).astype("float32")

    def state(self):
        return dict(idf=self.idf, pc=self.pc, n_docs=self.n_docs)

    def load_state(self, st):
        self.idf, self.pc, self.n_docs = st["idf"], st["pc"], st["n_docs"]
        return self

    # --- coincidencia semántica por términos --------------------------------------------------
    def token_vectors(self, text):
        """Lemas y vectores unitarios de los términos de un texto (los que tienen vector)."""
        lem, vec = [], []
        for l, v in self.tokens(text):
            if v is not None and np.linalg.norm(v) > 0:
                lem.append(l); vec.append(v / np.linalg.norm(v))
        dim = self.nlp.vocab.vectors.shape[1]
        return lem, (np.stack(vec).astype("float32") if vec else np.zeros((0, dim), "float32"))

    def term_weight(self, lemma):
        return self._weight(lemma)

    supports_soft = True


class STEmbedder:
    supports_soft = False

    def __init__(self, model="paraphrase-multilingual-MiniLM-L12-v2"):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(model)
        self.name = f"sentence-transformers/{model}"

    def fit(self, texts):
        return self

    def encode(self, texts):
        return self.model.encode(list(texts), normalize_embeddings=True, show_progress_bar=False).astype("float32")

    def state(self):
        return {}

    def load_state(self, st):
        return self


def make_embedder():
    if os.environ.get("SMARTDOCS_BACKEND", "spacy") == "st":
        return STEmbedder(os.environ.get("SMARTDOCS_ST_MODEL", "paraphrase-multilingual-MiniLM-L12-v2"))
    return SpacySIFEmbedder()
