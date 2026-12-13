import json, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
R = json.load(open("eval/results.json"))["retrieval"]["todas (30)"]
# ---------- métricas
mets = [("P1", "Precision@1"), ("R5", "Recall@5"), ("Hit5", "Hit@5"), ("MRR", "MRR")]
meths = [("semantic", "Semántica (términos)", "#257de0"), ("dense", "Embedding por fragmento", "#f2a600"),
         ("keyword", "Palabras clave (BM25)", "#f47230"), ("hybrid", "Híbrida (RRF)", "#00b894")]
fig, ax = plt.subplots(figsize=(9, 4.2)); w = 0.2
for j, (m, lab, c) in enumerate(meths):
    xs = [i + (j - 1.5) * w for i in range(4)]; vs = [R[m][k] for k, _ in mets]
    b = ax.bar(xs, vs, w * 0.9, color=c, label=lab)
    for x, v in zip(xs, vs): ax.text(x, v + 0.015, f"{v:.2f}", ha="center", fontsize=8, color="#191919")
ax.set_xticks(range(4)); ax.set_xticklabels([l for _, l in mets]); ax.set_ylim(0, 1.0)
ax.set_ylabel("Valor (30 preguntas)"); ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", color="#e6e6e6", lw=.6); ax.set_axisbelow(True)
ax.legend(frameon=False, ncol=2, loc="upper left", bbox_to_anchor=(0, 1.18))
fig.tight_layout(); fig.savefig("docs/fig/metricas.png", dpi=200); plt.close(fig)

# ---------- arquitectura
def box(ax, x, y, w, h, t, fc="#eef3fb", ec="#257de0", fs=8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs)
def arrow(ax, x1, y1, x2, y2): ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.2))
fig, ax = plt.subplots(figsize=(11, 6)); ax.set_xlim(0, 11); ax.set_ylim(0, 6.2); ax.axis("off")
ax.text(0.1, 5.95, "Proceso A · Carga e indexación (administrador)", fontsize=10, weight="bold")
A = ["PDF / DOCX +\nmetadata.csv", "Extracción\nPyMuPDF /\npython-docx", "Limpieza y\nsecciones", "Fragmentación\n≤80 palabras", "Términos y vectores\nspaCy\nes_core_news_lg"]
for i, t in enumerate(A):
    box(ax, 0.1 + i * 2.15, 4.65, 1.8, 1.0, t); 
    if i: arrow(ax, 0.1 + i * 2.15 - 0.35, 5.15, 0.1 + i * 2.15, 5.15)
box(ax, 2.6, 3.2, 2.6, 0.9, "SQLite\nfragmentos, metadatos,\nconsultas", "#fdf3e3", "#f2a600")
box(ax, 5.6, 3.2, 2.4, 0.9, "Índice FAISS\n(vectores por fragmento)", "#fdf3e3", "#f2a600")
box(ax, 8.2, 3.2, 2.6, 0.9, "Almacén de términos\n(lemas + vectores)", "#fdf3e3", "#f2a600")
for x in (3.9, 6.8, 9.5): arrow(ax, 9.3 if x == 9.5 else 8.0, 4.65, x, 4.1) if False else None
arrow(ax, 9.3, 4.65, 9.5, 4.1); arrow(ax, 7.0, 4.65, 6.8, 4.1); arrow(ax, 4.0, 4.65, 3.9, 4.1)
ax.text(0.1, 2.75, "Proceso B · Consulta (empleado)", fontsize=10, weight="bold")
B = ["Pregunta en\nlenguaje natural", "Interfaz Streamlit\n+ filtros", "Búsqueda\nsemántica /\nBM25 / híbrida", "Umbral de\nconfianza", "Resultados:\nfragmento, documento,\nversión, página"]
for i, t in enumerate(B):
    box(ax, 0.1 + i * 2.15, 1.35, 1.8, 1.0, t, "#eaf7f3", "#00b894")
    if i: arrow(ax, 0.1 + i * 2.15 - 0.35, 1.85, 0.1 + i * 2.15, 1.85)
arrow(ax, 5.2, 3.2, 5.4, 2.35)
box(ax, 0.1, 0.05, 5.0, 0.8, "Registro de consultas y retroalimentación\n(útil / no útil) → vacíos de documentación", "#f6eefb", "#6a4ce2", 8)
box(ax, 5.5, 0.05, 5.3, 0.8, "Evaluación: Precision@K, Recall@K, MRR\ncomparación con BM25", "#f6eefb", "#6a4ce2", 8)
fig.savefig("docs/fig/arquitectura.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("ok")
