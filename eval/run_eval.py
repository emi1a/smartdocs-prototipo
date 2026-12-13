# -*- coding: utf-8 -*-
"""Evaluación de SmartDocs: búsqueda semántica vs. palabras clave (BM25)."""
import sys, os, json, statistics as st
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
from smartdocs.search import Searcher
from eval.questions import Q, OOS

S = Searcher()
PER = {}
METHODS = ("semantic", "dense", "keyword", "hybrid")


def dedupe(results):
    seen, out = set(), []
    for r in results:
        key = (r["doc_id"], r["sec_no"])
        if key not in seen:
            seen.add(key); out.append(r)
    return out


def ranked(method, q, **kw):
    r = S.search(q, method, k=40, threshold=0.0, **kw)
    return dedupe(r["results"]), r["ms"]


def metrics(method, items, **kw):
    P1, P3, R3, R5, H5, MRR, pos, ms, D3 = [], [], [], [], [], [], [], [], []
    for qid, split, cat, q, rel in items:
        res, t = ranked(method, q, **kw); ms.append(t)
        keys = [(r["doc_id"], r["sec_no"]) for r in res]
        relpairs = rel; rel = set(rel)
        hits = [k in rel for k in keys]
        P1.append(float(hits[0]) if hits else 0.0)
        D3.append(float(any(r["doc_id"] in {d for d, _ in relpairs} for r in res[:3])))
        P3.append(sum(hits[:3]) / 3)
        R3.append(sum(h for h in hits[:3]) / len(rel))
        R5.append(sum(h for h in hits[:5]) / len(rel))
        H5.append(float(any(hits[:5])))
        first = next((i + 1 for i, h in enumerate(hits) if h), None)
        MRR.append(1 / first if first else 0.0)
        if first: pos.append(first)
    m = lambda x: round(float(np.mean(x)), 3)
    PER[(method, tuple(q[0] for q in items))] = (MRR, H5)
    return dict(n=len(items), P1=m(P1), P3=m(P3), R3=m(R3), R5=m(R5), Hit5=m(H5), DocHit3=m(D3), MRR=m(MRR),
                pos_prom=round(float(np.mean(pos)), 2) if pos else None, ms=round(float(np.mean(ms)), 2))


# ---- 1. calibración del umbral de confianza (solo con las preguntas "dev") --------------------
def top_score(q):
    return S.search(q, "semantic", k=1, threshold=0.0)["results"][0]["score"]

dev_pos = [top_score(q[3]) for q in Q if q[1] == "dev"]
dev_neg = [top_score(o[3]) for o in OOS if o[1] == "dev"]
best = None
for th in np.arange(0.10, 0.95, 0.005):
    tpr = np.mean([s >= th for s in dev_pos]); tnr = np.mean([s < th for s in dev_neg])
    bal = (tpr + tnr) / 2
    if best is None or bal > best[0] + 1e-9: best = (bal, [th])
    elif abs(bal - best[0]) < 1e-9: best[1].append(th)
TH = float(np.median(best[1]))
print(f"Umbral calibrado (dev): {TH:.3f}  | dev+ min={min(dev_pos):.3f}  dev- max={max(dev_neg):.3f}")

# ---- 2. métricas de recuperación -----------------------------------------------------------
sets = {"todas (30)": Q, "dev (10)": [q for q in Q if q[1] == "dev"], "test (20)": [q for q in Q if q[1] == "test"]}
out = {"threshold": TH, "retrieval": {}}
for name, items in sets.items():
    out["retrieval"][name] = {m: metrics(m, items) for m in METHODS}

# por categoría (todas)
out["by_cat"] = {}
for cat in sorted({q[2] for q in Q}):
    items = [q for q in Q if q[2] == cat]
    out["by_cat"][cat] = {m: metrics(m, items) for m in METHODS}

# ---- 3. rechazo de preguntas sin respuesta documental -----------------------------------------
def abstain(method, q):
    return not S.search(q, method, k=1, threshold=TH)["confident"]   # BM25: solo rechaza si ningún término coincide

out["abstention"] = {}
AB = ("semantic", "keyword", "hybrid")
for method in AB:
    pos_ok = [not abstain(method, q[3]) for q in Q]           # respondió cuando sí había respuesta
    neg_ok = [abstain(method, o[3]) for o in OOS]             # rechazó cuando no había respuesta
    out["abstention"][method] = dict(
        respondidas_correctamente=f"{sum(pos_ok)}/{len(pos_ok)}", rechazos_correctos=f"{sum(neg_ok)}/{len(neg_ok)}",
        detalle_rechazo={o[0]: bool(ok) for o, ok in zip(OOS, neg_ok)})
test_oos = [o for o in OOS if o[1] == "test"]
out["abstention_test"] = {m: f"{sum(abstain(m, o[3]) for o in test_oos)}/{len(test_oos)}" for m in AB}

# ---- 3b. bootstrap de la diferencia semántica - palabras clave (30 preguntas) ------------------------------
rng = np.random.default_rng(7)
key_all = tuple(q[0] for q in Q)
a_mrr, a_h = map(np.array, PER[("semantic", key_all)]); b_mrr, b_h = map(np.array, PER[("keyword", key_all)])
def boot(d):
    bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(5000)]
    return [round(float(d.mean()), 3), round(float(np.percentile(bs, 2.5)), 3), round(float(np.percentile(bs, 97.5)), 3)]
out["bootstrap_sem_minus_kw"] = dict(MRR=boot(a_mrr - b_mrr), Hit5=boot(a_h - b_h))
print("Bootstrap semántica-keyword (media, IC95%):", out["bootstrap_sem_minus_kw"])

# ---- 4. efecto del filtro de vigencia ----------------------------------------------------------
def obsolete_in_top3(method, only_vigente):
    n = 0
    for qid, split, cat, q, rel in Q:
        r = S.search(q, method, k=3, threshold=0.0, only_vigente=only_vigente)
        n += any(x["estado"] != "vigente" for x in r["results"])
    return n
out["vigencia"] = {m: dict(sin_filtro=obsolete_in_top3(m, False), con_filtro=obsolete_in_top3(m, True)) for m in METHODS}

# ---- 5. detalle por pregunta ----------------------------------------------------------------------
det = []
for qid, split, cat, q, rel in Q:
    row = dict(id=qid, split=split, cat=cat, q=q, rel=[f"{d}§{s}" for d, s in rel])
    for m in METHODS:
        res, _ = ranked(m, q)
        keys = [(r["doc_id"], r["sec_no"]) for r in res]
        first = next((i + 1 for i, k in enumerate(keys) if k in set(rel)), None)
        row[m] = dict(top3=[f'{r["doc_id"]}§{r["sec_no"]} ({r["score"]:.2f})' for r in res[:3]], first_correct=first)
    det.append(row)
out["detalle"] = det

json.dump(out, open(os.path.join(os.path.dirname(__file__), "results.json"), "w"), ensure_ascii=False, indent=1)
json.dump({"threshold": TH}, open(os.path.join(os.path.dirname(__file__), "..", "data", "config.json"), "w"))

# ---- impresión ------------------------------------------------------------------------------------
for name, d in out["retrieval"].items():
    print(f"\n== {name} ==")
    for m, v in d.items(): print(f"  {m:9s}", v)
print("\nPor categoría:")
for c, d in out["by_cat"].items(): print(" ", c, {m: (v["P1"], v["MRR"]) for m, v in d.items()})
print("\nRechazo:", json.dumps(out["abstention"], ensure_ascii=False)); print("Rechazo test:", out["abstention_test"])
print("Obsoletos en top3:", out["vigencia"])
print("\nFallos (semántica primer correcto > 1 o ninguno):")
for r in det:
    if r["semantic"]["first_correct"] != 1:
        print(" ", r["id"], r["q"], "| rel", r["rel"], "| sem", r["semantic"]["top3"], r["semantic"]["first_correct"], "| kw", r["keyword"]["first_correct"])
