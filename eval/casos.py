import sys, os, json, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from smartdocs.search import Searcher
S = Searcher(); TH = json.load(open("data/config.json"))["threshold"]
CASOS = [  # n, tipo, consulta, esperado, secciones aceptables (None = rechazo esperado)
 (1, "Consulta válida", "¿Qué hago si un cliente olvida su contraseña?", "Procedimiento de restablecimiento de MAN-001 v3.2 §7 (vigente)", [("MAN-001", 7)]),
 (2, "Consulta similar (sinónimos)", "Mi cuenta de empleado quedó bloqueada, ¿cómo la desbloqueo?", "PRO-001 §2 o §3 (restablecer acceso de colaborador)", [("PRO-001", 2), ("PRO-001", 3)]),
 (3, "Consulta ambigua", "¿Cuánto tiempo se conservan los expedientes?", "Resultado justificable: POL-004 §5 o POL-002 §5", [("POL-004", 5), ("POL-002", 5)]),
 (4, "Información inexistente", "¿Cuál es la política de uso de redes sociales de la empresa?", "Mensaje de «sin resultado confiable»", None),
 (5, "Mayor complejidad (varias secciones)", "Perdí una memoria USB con información de la empresa, ¿qué hago?", "POL-001 §5/§6 o PRO-004 §2 en los 3 primeros", [("POL-001", 5), ("POL-001", 6), ("PRO-004", 2)]),
]
rows = []
for n, tipo, q, esp, ok in CASOS:
    r = S.search(q, "semantic", k=10, threshold=TH)
    seen, top = set(), []
    for x in r["results"]:
        k = (x["doc_id"], x["sec_no"])
        if k not in seen: seen.add(k); top.append((x, k))
    top3 = [f'{k[0]} §{k[1]} ({x["score"]:.2f})' for x, k in top[:3]]
    if ok is None: cumple = not r["confident"]
    else: cumple = any(k in ok for _, k in top[:3]) and r["confident"]
    rows.append(dict(n=n, tipo=tipo, q=q, esperado=esp, confiable=r["confident"], top3=top3, ms=round(r["ms"], 1), cumple=bool(cumple)))
    kw = S.search(q, "keyword", k=3)
    rows[-1]["kw_top3"] = [f'{x["doc_id"]} §{x["sec_no"]}' for x in kw["results"]]
json.dump(rows, open("eval/casos.json", "w"), ensure_ascii=False, indent=1)
for r in rows: print(r["n"], r["cumple"], r["confiable"], r["top3"], "| kw", r["kw_top3"])
