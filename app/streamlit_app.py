# -*- coding: utf-8 -*-
import os, sys, json, sqlite3, warnings
warnings.filterwarnings("ignore")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
import pandas as pd
import streamlit as st
from smartdocs.search import Searcher, DEFAULT_THRESHOLD
from smartdocs.index import IDX, log_query, set_feedback
from smartdocs.admin import add_document

st.set_page_config(page_title="SmartDocs · FinanData", page_icon="🔎", layout="wide")


@st.cache_resource(show_spinner="Cargando índice…")
def get_searcher():
    return Searcher()


def threshold():
    try:
        return json.load(open(os.path.join(ROOT, "data", "config.json")))["threshold"]
    except Exception:
        return DEFAULT_THRESHOLD


try:
    S = get_searcher()
except Exception as e:                      # error de entorno / índice inexistente
    st.error("No se encontró el índice. Ejecuta `python -m smartdocs.index` para construirlo.")
    st.exception(e)
    st.stop()
TH = threshold()
METHOD_LABEL = {"semantic": "Semántica", "keyword": "Palabras clave (BM25)", "hybrid": "Híbrida", "dense": "Embedding por fragmento"}

# ------------------------------------------------------------------ barra lateral: filtros y carga
with st.sidebar:
    st.title("🔎 SmartDocs")
    st.caption("Buscador inteligente de documentos · FinanData Corporation")
    st.subheader("Filtros")
    df_meta = pd.DataFrame(S.chunks)
    f_tipo = st.multiselect("Tipo de documento", sorted(df_meta.tipo.unique()))
    f_dep = st.multiselect("Departamento", sorted(df_meta.departamento.unique()))
    f_tema = st.multiselect("Tema", sorted(df_meta.tema.unique()))
    solo_vigente = st.checkbox("Solo versiones vigentes", value=True)
    k = st.slider("Resultados a mostrar", 1, 10, 5)
    filters = dict(only_vigente=solo_vigente, tipo=f_tipo or None, departamento=f_dep or None, tema=f_tema or None)
    st.divider()
    with st.expander("➕ Cargar documento nuevo"):
        up = st.file_uploader("Archivo (PDF o Word)", type=["pdf", "docx"])
        doc_id = st.text_input("Código (p. ej. MAN-004)")
        titulo = st.text_input("Título")
        tipo = st.selectbox("Tipo", ["Manual", "Política", "Procedimiento"])
        dep = st.selectbox("Departamento", sorted(df_meta.departamento.unique()))
        ver = st.text_input("Versión", "1.0")
        fecha = st.date_input("Fecha de actualización")
        tema_n = st.text_input("Tema", "Gestión documental")
        repo = st.selectbox("Repositorio", ["SharePoint", "Unidad de red compartida"])
        if st.button("Indexar documento", type="primary"):
            if not (up and doc_id and titulo):
                st.warning("Selecciona un archivo y completa código y título.")
            else:
                try:
                    with st.spinner("Extrayendo, fragmentando y calculando embeddings…"):
                        n, tot = add_document(up.name, up.getvalue(), dict(
                            doc_id=doc_id.strip(), titulo=titulo.strip(), tipo=tipo, departamento=dep, version=ver,
                            fecha=str(fecha), estado="vigente", tema=tema_n, repositorio=repo))
                    get_searcher.clear()
                    st.success(f"Documento indexado: {n} fragmentos nuevos ({tot} en total). Las versiones anteriores de {doc_id} quedaron como no vigentes.")
                    st.rerun()
                except Exception as e:
                    st.error(f"No se pudo indexar el documento: {e}")

tab_busq, tab_comp, tab_docs, tab_eval, tab_log = st.tabs(
    ["🔎 Búsqueda", "⚖️ Semántica vs. palabras clave", "📚 Documentos", "📊 Evaluación", "🗒️ Registro de consultas"])


def show_results(r, query, key, with_feedback=False, qid=None):
    if not r["results"]:
        st.warning("No se encontraron fragmentos con los filtros seleccionados.")
        return
    if not r["confident"]:
        st.warning("⚠️ No encontré un resultado confiable para esta pregunta en los documentos cargados. "
                   "Puede que el tema no esté documentado; abajo se muestran los fragmentos más cercanos solo como referencia.")
    for x in r["results"]:
        with st.container(border=True):
            c1, c2 = st.columns([5, 1])
            badge = "🟢 vigente" if x["estado"] == "vigente" else "🔴 NO VIGENTE"
            c1.markdown(f"**{x['rank']}. {x['titulo']}** — §{x['sec_no']} {x['sec_title']}")
            c1.caption(f"{x['doc_id']} v{x['version']} · {x['tipo']} · {x['departamento']} · pág. {x['page']} · {x['repositorio']} · {badge}")
            c2.metric("Puntaje", f"{x['score']:.2f}")
            best = S.best_sentence(query, x["texto"]) if r["method"] != "keyword" else None
            if best and best != x["texto"]:
                st.markdown(x["texto"].replace(best, f"<mark>{best}</mark>"), unsafe_allow_html=True)
            else:
                st.write(x["texto"])
            if r["method"] in ("semantic", "hybrid"):
                mt = S.matched_terms(query, x["texto"])
                if mt:
                    st.caption("Por qué es relevante: " + " · ".join(
                        f"«{a}» ≈ «{b}» ({s:.2f})" if a != b else f"«{a}» (coincide)" for a, b, s in mt[:6]))
    if with_feedback and qid:
        fb = st.columns([1, 1, 6])
        if fb[0].button("👍 Útil", key=f"u{key}"): set_feedback(qid, 1); st.toast("Gracias, registrado.")
        if fb[1].button("👎 No útil", key=f"n{key}"): set_feedback(qid, 0); st.toast("Gracias, lo usaremos para detectar vacíos.")


# ------------------------------------------------------------------ pestaña búsqueda
with tab_busq:
    st.subheader("Pregunta a la base de conocimiento")
    ej = ["¿Qué hago si un cliente olvida su contraseña?", "¿Cómo solicito una laptop nueva?",
          "¿Cuántos días tengo para comprobar mis gastos de viaje?", "¿Cuál es la receta del pozole?"]
    cols = st.columns(len(ej))
    for i, e in enumerate(ej):
        if cols[i].button(e, key=f"ej{i}", use_container_width=True): st.session_state["q"] = e
    q = st.text_input("Escribe tu pregunta en lenguaje natural", key="q", placeholder="Ej.: ¿Qué hago si un cliente olvida su contraseña?")
    method = st.radio("Método", ["semantic", "hybrid"], format_func=lambda m: METHOD_LABEL[m], horizontal=True)
    if q is not None and q.strip():
        try:
            r = S.search(q.strip(), method, k=k, threshold=TH, **filters)
            qid = log_query(q.strip(), method, len(r["results"]), r["results"][0]["chunk_id"] if r["results"] else None,
                            r["results"][0]["score"] if r["results"] else None)
            st.caption(f"{len(r['results'])} resultados en {r['ms']:.1f} ms · umbral de confianza {TH:.2f}")
            show_results(r, q.strip(), "b", with_feedback=True, qid=qid)
        except Exception as e:
            st.error(f"Ocurrió un error al buscar: {e}")
    else:
        st.info("Escribe una pregunta o elige uno de los ejemplos para comenzar.")

# ------------------------------------------------------------------ pestaña comparación
with tab_comp:
    st.subheader("Misma pregunta, dos métodos")
    qc = st.text_input("Pregunta a comparar", value="¿Cómo solicito una laptop nueva?", key="qc")
    if qc.strip():
        a, b = st.columns(2)
        ra = S.search(qc.strip(), "semantic", k=3, threshold=TH, **filters)
        rb = S.search(qc.strip(), "keyword", k=3, **filters)
        with a:
            st.markdown("#### Búsqueda semántica"); st.caption(f"{ra['ms']:.1f} ms")
            show_results(ra, qc.strip(), "ca")
        with b:
            st.markdown("#### Palabras clave (BM25)"); st.caption(f"{rb['ms']:.1f} ms")
            if not rb["results"]:
                st.warning("Ningún documento contiene las palabras de la pregunta.")
            else:
                show_results(rb, qc.strip(), "cb")

# ------------------------------------------------------------------ pestaña documentos
with tab_docs:
    st.subheader("Documentos indexados")
    d = (pd.DataFrame(S.chunks).groupby(["doc_id", "titulo", "version", "tipo", "departamento", "estado", "tema", "repositorio", "archivo"])
         .agg(fragmentos=("chunk_id", "count"), secciones=("sec_no", "nunique")).reset_index().sort_values(["doc_id", "version"]))
    st.dataframe(d, use_container_width=True, hide_index=True)
    st.caption(f"{d.archivo.nunique()} archivos · {len(S.chunks)} fragmentos · los documentos «no vigente» se excluyen de los resultados por defecto (regla R2).")

# ------------------------------------------------------------------ pestaña evaluación
with tab_eval:
    st.subheader("Resultados de la evaluación (30 preguntas + 6 sin respuesta documental)")
    rp = os.path.join(ROOT, "eval", "results.json")
    if os.path.exists(rp):
        R = json.load(open(rp))
        tabla = pd.DataFrame(R["retrieval"]["todas (30)"]).T
        tabla.index = [METHOD_LABEL[i] for i in tabla.index]
        st.dataframe(tabla[["P1", "P3", "R5", "Hit5", "DocHit3", "MRR", "ms"]], use_container_width=True)
        st.caption("P1/P3 = Precision@1/@3 · R5 = Recall@5 · Hit5 = acierto en los 5 primeros · DocHit3 = documento correcto en los 3 primeros · MRR = rango recíproco medio · ms = tiempo medio.")
    else:
        st.info("Ejecuta `python eval/run_eval.py` para generar las métricas.")

# ------------------------------------------------------------------ pestaña registro
with tab_log:
    st.subheader("Registro de consultas y vacíos de documentación")
    con = sqlite3.connect(os.path.join(IDX, "smartdocs.db"))
    lg = pd.read_sql_query("SELECT ts AS fecha, texto AS consulta, metodo, n_resultados, ROUND(top_score,2) AS mejor_puntaje, util FROM consultas ORDER BY id DESC", con)
    con.close()
    if lg.empty:
        st.info("Aún no hay consultas registradas.")
    else:
        st.dataframe(lg, use_container_width=True, hide_index=True)
        low = lg[(lg.mejor_puntaje < TH) | (lg.util == 0)]
        st.markdown(f"**Posibles vacíos de documentación:** {len(low)} consultas con resultado poco confiable o marcadas como no útiles.")
        if len(low): st.dataframe(low[["consulta", "mejor_puntaje", "util"]], use_container_width=True, hide_index=True)
