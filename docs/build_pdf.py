# -*- coding: utf-8 -*-
import json, os, subprocess, sys, io, contextlib, collections, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import matplotlib
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle, Image, PageBreak,
                                KeepTogether, Preformatted)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
F = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
for n, f in (("DV", "DejaVuSans.ttf"), ("DV-B", "DejaVuSans-Bold.ttf"), ("DV-I", "DejaVuSans-Oblique.ttf"), ("DV-M", "DejaVuSansMono.ttf")):
    pdfmetrics.registerFont(TTFont(n, os.path.join(F, f)))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DV-B", italic="DV-I", boldItalic="DV-B")

R = json.load(open(f"{ROOT}/eval/results.json")); CASOS = json.load(open(f"{ROOT}/eval/casos.json"))
USAB = json.load(open(f"{ROOT}/shots/usabilidad_tiempos.json")); TH = R["threshold"]
ALL = R["retrieval"]["todas (30)"]; TEST = R["retrieval"]["test (20)"]; DEV = R["retrieval"]["dev (10)"]
BLUE = colors.HexColor("#1f5fae"); GREY = colors.HexColor("#555555"); LIGHT = colors.HexColor("#eef3fb")

body = ParagraphStyle("body", fontName="DV", fontSize=9.2, leading=13.6, alignment=TA_JUSTIFY, spaceAfter=6)
small = ParagraphStyle("small", parent=body, fontSize=7.8, leading=10.6, alignment=0, spaceAfter=0)
cell = ParagraphStyle("cell", parent=small, fontSize=7.6, leading=10)
cellb = ParagraphStyle("cellb", parent=cell, fontName="DV-B")
cap = ParagraphStyle("cap", parent=body, fontSize=8, leading=10.5, textColor=GREY, alignment=TA_CENTER, spaceAfter=10)
h1 = ParagraphStyle("h1", fontName="DV-B", fontSize=15, leading=19, textColor=BLUE, spaceBefore=4, spaceAfter=8, keepWithNext=1)
h2 = ParagraphStyle("h2", fontName="DV-B", fontSize=11, leading=14, textColor=colors.HexColor("#222222"), spaceBefore=8, spaceAfter=4, keepWithNext=1)
bullet = ParagraphStyle("bullet", parent=body, leftIndent=14, bulletIndent=3, spaceAfter=2)
mono = ParagraphStyle("mono", fontName="DV-M", fontSize=6.6, leading=8.6, backColor=colors.HexColor("#f4f4f4"), borderPadding=5, spaceAfter=8)
title = ParagraphStyle("title", fontName="DV-B", fontSize=26, leading=32, alignment=TA_CENTER, textColor=BLUE)
center = ParagraphStyle("center", parent=body, alignment=TA_CENTER, fontSize=11, leading=16)

P = lambda t, s=body: Paragraph(t, s)
def B(items): return [Paragraph(i, bullet, bulletText="•") for i in items]
def tbl(data, widths, header=True, zebra=True, align_right_cols=()):
    rows = [[Paragraph(str(c), cellb if (header and i == 0) else cell) for c in r] for i, r in enumerate(data)]
    t = Table(rows, colWidths=[w * cm for w in widths], repeatRows=1 if header else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c8c8c8")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if header: st.append(("BACKGROUND", (0, 0), (-1, 0), LIGHT))
    t.setStyle(TableStyle(st)); return t
def fig(path, w_cm, caption):
    from PIL import Image as PI
    iw, ih = PI.open(path).size
    return KeepTogether([Image(path, width=w_cm * cm, height=w_cm * cm * ih / iw), P(caption, cap)])

class Doc(BaseDocTemplate):
    def __init__(self, fn):
        super().__init__(fn, pagesize=letter, leftMargin=2.2 * cm, rightMargin=2.2 * cm, topMargin=2.2 * cm, bottomMargin=2.0 * cm,
                         title="SmartDocs – Proyecto Final, Parte 2", author="Equipo 03")
        fr = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="f")
        self.addPageTemplates([PageTemplate(id="cover", frames=[fr]), PageTemplate(id="main", frames=[fr], onPage=self.hf)])
    def hf(self, c, d):
        c.saveState(); c.setFont("DV", 7.5); c.setFillColor(GREY)
        c.drawString(2.2 * cm, 1.2 * cm, "Equipo 03 · SmartDocs · Proyecto Final, Parte 2")
        c.drawRightString(letter[0] - 2.2 * cm, 1.2 * cm, f"Página {d.page}"); c.restoreState()
    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name in ("h1", "h2"):
            lvl = 0 if f.style.name == "h1" else 1
            self.notify("TOCEntry", (lvl, f.getPlainText(), self.page))

# ------------------------------------------------------------------ datos para tablas
from smartdocs.index import load_chunks
chunks = load_chunks(os.path.join(ROOT, "data", "index"))
docs = collections.OrderedDict()
for c in chunks:
    d = docs.setdefault(c["archivo"], dict(c, n=0, words=0)); d["n"] += 1; d["words"] += len(c["texto"].split())
nvig = sum(1 for c in chunks if c["estado"] == "vigente")
pipver = {}
out = subprocess.run([sys.executable, "-m", "pip", "list", "--format=json"], capture_output=True, text=True).stdout
for p in json.loads(out): pipver[p["name"].lower()] = p["version"]
v = lambda n: pipver.get(n.lower(), "?")
f2 = lambda x: f"{x:.2f}"
S = []
# ------------------------------------------------------------------ portada
S += [Spacer(1, 3 * cm), P("UNIVERSIDAD TECMILENIO", center), P("Sistemas y Tecnologías de Administración del Conocimiento", center), Spacer(1, 1.2 * cm),
      P("PROYECTO FINAL, PARTE 2", ParagraphStyle("t2", parent=center, fontName="DV-B", fontSize=13)), Spacer(1, 0.4 * cm), P("SmartDocs", title),
      P("Prototipo funcional de un buscador inteligente de documentos con búsqueda semántica", center), Spacer(1, 0.5 * cm),
      P("Caso empresarial: FinanData Corporation", center), Spacer(1, 1.5 * cm), P("<b>Equipo 03</b>", center),
      P("Emiliano Muñoz de la Rosa<br/>Braulio Levi Morales Espinoza<br/>Roberto Israel Bernal Roque", center), Spacer(1, 0.8 * cm),
      P("Docente: Frederik Timoteo Castillo Pedraza", center), P("Fecha: 26 de noviembre de 2026", center)]
from reportlab.platypus.doctemplate import NextPageTemplate
S += [NextPageTemplate("main"), PageBreak()]
toc = TableOfContents(); toc.levelStyles = [ParagraphStyle("t1", fontName="DV-B", fontSize=9.5, leading=15, leftIndent=0),
                                            ParagraphStyle("t2", fontName="DV", fontSize=8.5, leading=12, leftIndent=14)]
S += [P("Índice", h1), toc, PageBreak()]

# ------------------------------------------------------------------ introducción
S += [P("Introducción", h1),
 P("En la primera etapa del proyecto el Equipo 03 diagnosticó el problema de FinanData Corporation: manuales, políticas y procedimientos dispersos en distintas ubicaciones, con búsquedas que dependen de recordar el título del documento o las palabras exactas. "
   "Se propuso SmartDocs, un buscador que recupera fragmentos de documentos por el <i>significado</i> de la pregunta y siempre muestra el documento de origen."),
 P("Este documento presenta la segunda etapa: un <b>prototipo funcional</b> que carga documentos reales en PDF y Word, los limpia y fragmenta, los indexa, atiende preguntas en lenguaje natural desde una interfaz web y se evalúa contra la búsqueda tradicional por palabras clave. "
   "Todos los datos son simulados y coherentes con la empresa; no contienen información personal real."),
 P("El documento sigue la estructura solicitada y reporta tanto lo que funcionó como lo que no. En particular, la evaluación muestra que la ventaja de la búsqueda semántica sobre BM25 es <b>real pero modesta y no concluyente estadísticamente</b> con las 30 preguntas disponibles; "
   "las secciones 9 y 10 explican las razones y las mejoras previstas.")]

# ------------------------------------------------------------------ 1 primera etapa
S += [P("1. Primera etapa: empresa, problema y solución diseñada", h1),
 P("<b>Empresa.</b> FinanData Corporation ofrece servicios financieros y soluciones de procesamiento y administración de información empresarial. El problema se ubica en Gestión Documental y Operaciones Administrativas, donde el personal consulta constantemente manuales, políticas y procedimientos."),
 P("<b>Problema.</b> Los documentos están en ubicaciones distintas, no hay clasificación común ni claridad sobre la versión vigente, y la búsqueda por palabras exactas falla cuando el empleado usa términos distintos a los del manual (por ejemplo «clave» en lugar de «contraseña»)."),
 P("<b>Solución diseñada.</b> Se eligió una ontología (clases Documento, Fragmento, Procedimiento, Tema, Departamento, Empleado, Consulta, Sistema y Repositorio; reglas R1–R4) y un grafo conceptual de 13 nodos y 15 relaciones. "
   "Las funcionalidades propuestas fueron: carga e indexación, búsqueda semántica, resultados con documento de origen, comparación con palabras clave y filtros por metadatos."),
 P("<b>Aplicación de la administración del conocimiento.</b> La tabla muestra cómo el prototipo implementa cada etapa del ciclo de vida del conocimiento definido en la primera etapa. SmartDocs opera sobre conocimiento <i>explícito</i> (Nonaka y Takeuchi, 1995) y reduce la dependencia del conocimiento tácito: el criterio experto de «qué manual aplica» se sustituye por un buscador que muestra el fragmento correcto a cualquier empleado."),
 tbl([["Etapa", "Qué hace el prototipo", "Dónde se ve"],
      ["Captura", "Carga PDF/DOCX con metadatos (tipo, área, versión, fecha, estado, tema, repositorio) y extrae el texto.", "Barra lateral «Cargar documento»; <font name='DV-M'>smartdocs/ingest.py</font>"],
      ["Organización", "Limpieza, división en secciones y fragmentos (≤80 palabras) con tema, documento y departamento (ontología).", "Pestaña «Documentos»"],
      ["Almacenamiento", "Índice central: SQLite (fragmentos, metadatos, consultas), FAISS (vectores) y almacén de términos.", "<font name='DV-M'>data/index/</font>"],
      ["Compartición", "Cualquier empleado consulta el mismo índice desde la interfaz web, con filtros por tipo, área y tema.", "Pestaña «Búsqueda»"],
      ["Uso / reutilización", "Pregunta en lenguaje natural → fragmentos con documento, versión y página, y explicación de relevancia.", "Resultados con «Por qué es relevante»"],
      ["Actualización", "Al cargar una versión nueva la anterior pasa a «no vigente» (regla R2) y deja de aparecer; las consultas sin resultado confiable señalan vacíos.", "Pestaña «Registro de consultas»"]],
     [2.6, 9.0, 5.0])]

# ------------------------------------------------------------------ 2 arquitectura
S += [PageBreak(), P("2. Arquitectura tecnológica final", h1),
 P("La figura 1 muestra los componentes que realmente se implementaron. El <b>proceso A</b> (carga e indexación) se ejecuta cuando el administrador agrega un documento; el <b>proceso B</b> (consulta) se ejecuta en cada pregunta. "
   "El registro de consultas y la evaluación cierran el ciclo de mejora."),
 fig(f"{ROOT}/docs/fig/arquitectura.png", 16.2, "Figura 1. Arquitectura implementada de SmartDocs."),
 P("2.1 Cambios respecto a la propuesta inicial (Parte 1)", h2),
 tbl([["Componente", "Propuesta inicial", "Implementación final", "Motivo"],
      ["Embeddings", "sentence-transformers (paraphrase-multilingual-MiniLM-L12-v2)", "spaCy <font name='DV-M'>es_core_news_lg</font> (vectores de palabras de 300 d) con coincidencia semántica por términos; el código admite sentence-transformers (<font name='DV-M'>SMARTDOCS_BACKEND=st</font>)",
       "En el entorno de desarrollo no se pudo descargar el modelo desde Hugging Face (acceso de red bloqueado). El modelo de spaCy sí estaba disponible. La ruta sentence-transformers está programada pero <b>no fue ejecutada ni evaluada</b>."],
      ["Índice vectorial", "FAISS o ChromaDB", "FAISS (<font name='DV-M'>IndexFlatIP</font>) + SQLite", "FAISS cubre la búsqueda por embedding por fragmento; SQLite guarda metadatos y consultas."],
      ["Búsqueda base", "BM25", "rank_bm25 (BM25Okapi) sin acentos ni palabras vacías", "Sin cambio."],
      ["Interfaz", "Streamlit o Gradio", "Streamlit", "Sin cambio."],
      ["NLP complementario", "spaCy (entidades)", "spaCy (lematización, vectores)", "Las entidades se difieren: el grafo sigue como diseño conceptual."],
      ["Métricas", "Precisión@3, cobertura@5, posición", "Precision@1/@3, Recall@3/@5, Hit@5, MRR, posición promedio, rechazo de preguntas sin respuesta", "Se alinean con las métricas recomendadas (Precision@K, Recall@K)."]],
     [2.4, 3.4, 5.4, 5.4]),
 P("2.2 Organización de los datos", h2),
 P("Los documentos originales viven en <font name='DV-M'>data/raw/</font> junto con <font name='DV-M'>metadata.csv</font> (un registro por archivo). Al indexar se genera <font name='DV-M'>data/index/</font> con: <b>smartdocs.db</b> (SQLite: tablas <i>fragmentos</i> y <i>consultas</i>), <b>faiss.index</b> (un vector por fragmento), "
   "<b>terms.pkl</b> (lemas y vectores de cada fragmento) y <b>embedder.pkl</b> (pesos IDF y componente principal). Las consultas se filtran por metadatos antes de ordenar (por ejemplo, solo versiones vigentes).")]

# ------------------------------------------------------------------ 3 herramientas
S += [P("3. Herramientas seleccionadas", h1),
 tbl([["Función", "Herramienta (versión)", "Justificación"],
      ["Lenguaje", "Python " + sys.version.split()[0], "Ecosistema de NLP y recuperación de información."],
      ["Lectura de documentos", f"PyMuPDF {v('pymupdf')}; python-docx {v('python-docx')}", "Extraen texto, títulos y número de página de PDF y Word."],
      ["NLP", f"spaCy {v('spacy')} + es_core_news_lg 3.8.0", "Lematización en español y 500 000 vectores de palabras de 300 dimensiones."],
      ["Búsqueda por palabras clave", f"rank-bm25 {v('rank-bm25')}", "Línea base tradicional (BM25) para comparar."],
      ["Índice vectorial", f"faiss-cpu {v('faiss-cpu')}", "Similitud coseno eficiente; admite filtros por identificador."],
      ["Almacenamiento", "SQLite (biblioteca estándar)", "Fragmentos, metadatos y registro de consultas en un solo archivo."],
      ["Cálculo numérico", f"NumPy {v('numpy')}; pandas {v('pandas')}", "Cálculo de similitudes y tablas."],
      ["Interfaz", f"Streamlit {v('streamlit')}", "Aplicación web sin desarrollar front-end."],
      ["Evidencias y documento", f"Playwright {v('playwright')}; Matplotlib {v('matplotlib')}; ReportLab {v('reportlab')}", "Capturas automáticas, gráficas y PDF."],
      ["Control de versiones", "Git y GitHub", "Colaboración del equipo."]],
     [3.6, 5.8, 7.2]),
 P("<b>Preparación del entorno.</b> Instalación: <font name='DV-M'>pip install streamlit rank_bm25 pymupdf spacy faiss-cpu python-docx</font> y el modelo con <font name='DV-M'>pip install es_core_news_lg-3.8.0-py3-none-any.whl</font>. "
   "Ejecución: <font name='DV-M'>python src/make_corpus.py</font> (genera los documentos de prueba), <font name='DV-M'>python -m smartdocs.index</font> (indexa), <font name='DV-M'>python eval/run_eval.py</font> (evalúa) y <font name='DV-M'>streamlit run app/streamlit_app.py</font> (interfaz)."),
 P("Estructura del proyecto:", body),
 Preformatted("smartdocs/\n ├─ smartdocs/   ingest.py · embed.py · index.py · search.py · admin.py\n ├─ app/         streamlit_app.py\n ├─ data/        raw/ (15 archivos) · metadata.csv · index/ · config.json\n ├─ eval/        questions.py · run_eval.py · casos.py · results.json\n └─ src/         corpus_data.py · make_corpus.py", mono)]

# ------------------------------------------------------------------ 4 datos
S += [PageBreak(), P("4. Preparación de los datos y base de conocimiento", h1),
 P(f"<b>Conjunto de datos.</b> Se generaron <b>{len(docs)} documentos simulados</b> de FinanData (6 manuales/políticas en Word y procedimientos en PDF) que suman <b>{len(chunks)} fragmentos</b> ({nvig} de documentos vigentes). "
   "El contenido es ficticio y cubre operaciones financieras, seguridad de la información, atención a clientes, cumplimiento, recursos humanos y tecnología. Se incluyó una versión anterior (v3.1) del Manual de Operaciones Financieras con instrucciones distintas y obsoletas, "
   "para probar el control de vigencia. Se usaron formatos mixtos (DOCX y PDF) y los PDF incluyen encabezados y pies de página, para que la limpieza sea necesaria."),
 tbl([["Archivo", "Tipo", "Área", "Versión", "Estado", "Fragmentos", "Palabras"]] +
     [[d["archivo"].replace("_", " ").rsplit(".", 1)[0][:48], d["tipo"], d["departamento"], d["version"], d["estado"], d["n"], d["words"]] for d in docs.values()],
     [5.0, 2.5, 3.3, 1.5, 1.8, 1.3, 1.5]),
 P("Tabla 1. Documentos de la base de conocimiento.", cap),
 P("<b>Limpieza y preparación.</b> (1) Extracción: títulos de sección por estilo (DOCX) o por patrón de numeración (PDF). (2) Eliminación de encabezados y pies de página y de números de página mediante expresiones regulares. "
   "(3) Normalización de espacios, caracteres de control, guiones de fin de línea y espacios duros. (4) División por secciones y fragmentación por oraciones con un máximo de 80 palabras y solapamiento de una oración; las listas «Paso 1… Paso 5» se conservan unidas a su texto. "
   "(5) Cada fragmento recibe un identificador (por ejemplo <font name='DV-M'>MAN-001-v3.2-s7-c1</font>) y hereda los metadatos del documento. (6) Para la representación se antepone el título del documento y de la sección al texto del fragmento."),
 P("<b>Mecanismo de almacenamiento.</b> Cada fragmento se guarda en SQLite con sus metadatos y se calcula (a) su vector SIF para FAISS y (b) la lista de lemas con vectores para la coincidencia por términos. "
   "Al reindexar se conserva el registro de consultas. La regla R2 se implementa en <font name='DV-M'>admin.add_document</font>: al cargar una versión vigente nueva, las anteriores del mismo código pasan a «no vigente».")]
buf = io.StringIO()
from smartdocs.ingest import ingest_folder
raw = os.path.join(ROOT, "data", "raw"); chs = ingest_folder(raw)
cnt = collections.Counter(c.archivo for c in chs)
log = ["$ python -m smartdocs.index", f"[ingest] {len(cnt)} archivos leídos desde data/raw (metadata.csv)"]
for a, n in cnt.items(): log.append(f"[ingest] {a[:58]:58s} -> {n:2d} fragmentos")
log += [f"[ingest] total: {len(chs)} fragmentos · máx. palabras por fragmento: {max(len(c.text.split()) for c in chs)} · promedio: {sum(len(c.text.split()) for c in chs)/len(chs):.1f}",
        f"[index] {len(cnt)} archivos -> {len(chs)} fragmentos, dim=300, backend=spaCy es_core_news_lg + IDF/SIF", "[index] faiss.index · smartdocs.db · terms.pkl · embedder.pkl escritos en data/index/"]
S += [P("Registro del proceso de carga y preparación (salida real de la ejecución):", body), Preformatted("\n".join(log), mono)]
# demo de consulta a los datos preparados
from smartdocs.search import Searcher
SS = Searcher()
S += [P("<b>Demostración de que el sistema consulta los datos preparados.</b> Ejemplo con SQLite sobre el índice construido:", body),
      Preformatted("sqlite> SELECT chunk_id, estado, sec_title FROM fragmentos WHERE doc_id='MAN-001' AND sec_no=7;\n" +
                   "\n".join(f"{c['chunk_id']:22s} {c['estado']:11s} {c['sec_title'][:50]}" for c in chunks if c["doc_id"] == "MAN-001" and c["sec_no"] == 7), mono)]

# ------------------------------------------------------------------ 5 prototipo inteligente
S += [PageBreak(), P("5. Desarrollo del prototipo inteligente", h1),
 P("El módulo inteligente recibe una pregunta, calcula un puntaje para cada fragmento <i>a partir de los datos</i> (no hay respuestas escritas a mano) y devuelve los mejores con su documento de origen. Se implementaron y compararon cuatro métodos:"),
 tbl([["Método", "Cómo funciona", "Rol"],
      ["<b>Semántica (coincidencia por términos)</b>", "Cada término de la pregunta (lematizado, sin palabras vacías) se compara con los términos del fragmento por similitud coseno de sus vectores (se acepta si ≥ 0.35; el mismo lema vale 1.0). Se toma la mejor coincidencia por término y se promedia con peso IDF.", "Método principal"],
      ["Embedding por fragmento", "Un vector por fragmento (promedio de vectores ponderado por IDF, con eliminación del primer componente principal, método SIF) y búsqueda por coseno en FAISS.", "Comparación"],
      ["Palabras clave (BM25)", "BM25Okapi sobre tokens sin acentos ni palabras vacías.", "Línea base tradicional"],
      ["Híbrida", "Fusión por rangos recíprocos (RRF, k = 60) de la semántica y BM25.", "Comparación"]],
     [3.8, 10.2, 2.6]),
 P("Puntaje semántico de la pregunta <i>q</i> con el fragmento <i>d</i>:", body),
 P("<font name='DV-M'>score(q, d) = Σ<sub>t∈q</sub> idf(t) · max<sub>u∈d</sub> f(t, u) / Σ<sub>t∈q</sub> idf(t)</font>, donde <font name='DV-M'>f(t,u) = 1</font> si ambos tienen el mismo lema; "
   "<font name='DV-M'>f(t,u) = cos(v<sub>t</sub>, v<sub>u</sub>)</font> si es ≥ 0.35; y 0 en otro caso. Esta idea es análoga a la de BERTScore (Zhang et al., 2020), pero con vectores estáticos de palabras.", ParagraphStyle("f", parent=body, leftIndent=12)),
 P("<b>¿Por qué no se usó solo el embedding por fragmento?</b> Fue la primera implementación (con el modelo spaCy mediano y luego el grande) y tuvo el peor desempeño (Precision@1 de 0.30): al promediar los vectores de todas las palabras, los términos importantes se diluyen. "
   "La coincidencia por términos se eligió comparando los métodos <b>solo con las 10 preguntas de desarrollo</b>; las otras 20 se reservaron para reportar resultados (sección 7.2). Esta decisión de diseño está documentada en <font name='DV-M'>eval/run_eval.py</font>."),
 P("<b>Funciones adicionales.</b>"),
 *B(["<b>Filtros por metadatos</b>: tipo, departamento, tema y vigencia, aplicados antes de ordenar.",
     "<b>Explicación de relevancia</b>: para cada resultado se muestran los pares de términos que lo conectan con la pregunta (por ejemplo «laptop» ≈ «portátil», 0.45) y se resalta la oración más pertinente.",
     f"<b>Umbral de confianza</b>: si el mejor puntaje es menor que {TH:.2f} el sistema indica que no encontró un resultado confiable. El umbral se calibró únicamente con las preguntas de desarrollo (3 sin respuesta documental y 10 con respuesta).",
     "<b>Trazabilidad</b>: cada resultado incluye documento, versión, sección, página, área y repositorio (regla R4).",
     "<b>Registro de consultas</b> con retroalimentación «útil / no útil»; las consultas con puntaje bajo o marcadas como no útiles se listan como posibles vacíos de documentación."]),
 P("<b>Funcionamiento: entradas, procesamiento y salidas.</b> <i>Entradas</i>: documentos PDF/DOCX con metadatos (proceso A) y preguntas en lenguaje natural (proceso B). "
   "<i>Procesamiento</i>: extracción, limpieza, fragmentación y vectorización (A); lematización de la pregunta, cálculo de puntajes, filtros, umbral y ordenamiento (B). "
   "<i>Salidas</i>: fragmentos ordenados con puntaje, documento de origen y explicación; o el aviso de «sin resultado confiable».")]

# ------------------------------------------------------------------ 6 interfaz
SH = f"{ROOT}/shots"
S += [PageBreak(), P("6. Interfaz del sistema", h1),
 P("La interfaz es una aplicación web con Streamlit y cinco pestañas: <b>Búsqueda</b>, <b>Semántica vs. palabras clave</b> (comparación lado a lado), <b>Documentos</b>, <b>Evaluación</b> y <b>Registro de consultas</b>. La barra lateral contiene los filtros y la carga de documentos."),
 P("<b>Recorrido del usuario.</b> (1) El empleado abre la aplicación y escribe su pregunta o elige un ejemplo. (2) El sistema muestra los fragmentos ordenados por relevancia con documento, versión, página y la oración resaltada. "
   "(3) Si lo desea, filtra por tipo, área o tema, o compara con la búsqueda por palabras clave. (4) Marca el resultado como útil o no útil. (5) El personal de Gestión Documental carga documentos nuevos desde la barra lateral y revisa el registro de consultas."),
 fig(f"{SH}/02_busqueda_contrasena.png", 14.2, "Figura 2. Búsqueda semántica: «¿Qué hago si un cliente olvida su contraseña?». El primer resultado es el procedimiento vigente, con la oración resaltada y los términos que coinciden."),
 fig(f"{SH}/04_sin_resultado_confiable.png", 14.2, "Figura 3. Pregunta sin respuesta documental: el sistema avisa que no encontró un resultado confiable y muestra los fragmentos más cercanos solo como referencia."),
 fig(f"{SH}/05_comparacion.png", 14.2, "Figura 4. Comparación para «¿Cómo solicito una laptop nueva?»: la búsqueda semántica relaciona «laptop» con «equipo de cómputo/computadoras portátiles»; BM25 no encuentra el procedimiento porque ningún documento contiene la palabra «laptop»."),
 P("<b>Mensajes de error y de ausencia de resultados.</b> La interfaz informa cuando no hay fragmentos con los filtros elegidos, cuando el resultado no es confiable, cuando el índice no existe (con la instrucción para construirlo) y cuando un archivo cargado no puede leerse (por ejemplo, un PDF escaneado sin texto)."),
 P("6.1 Prueba básica de usabilidad", h2),
 P(f"Se realizó un <b>recorrido automatizado</b> con un navegador (Playwright) que ejecuta tres tareas típicas sobre la interfaz real: (T1) encontrar cómo atender a un cliente que olvidó su contraseña; (T2) comparar los dos métodos; (T3) formular una pregunta sin respuesta documental. Resultados:"),
 tbl([["Tarea", "Interacciones necesarias", "Tiempo hasta ver el resultado", "Resultado observado"],
      ["T1. Consulta de contraseña olvidada", "2 (escribir y Enter)", f"{USAB['tarea1_s']} s", "Procedimiento correcto en la primera posición, con fuente."],
      ["T2. Comparar métodos", "1 clic (pestaña)", "< 3 s", "Dos columnas con resultados de ambos métodos."],
      ["T3. Pregunta sin respuesta", "2 (escribir y Enter)", f"{USAB['tarea3_s']} s", "Aviso «no encontré un resultado confiable»."]],
     [4.6, 3.6, 3.8, 4.6]),
 P("<b>Alcance y límite de esta prueba.</b> Mide solo la fluidez técnica del recorrido (pasos y tiempos de respuesta); <b>no sustituye una prueba con personas</b>. El equipo debe aplicar el protocolo de la tabla siguiente con al menos tres compañeros y registrar sus resultados:"),
 tbl([["Participante", "T1 (¿lo logró? / tiempo)", "T2", "T3", "Calificación de claridad (1–5)", "Comentarios"],
      ["P1", "", "", "", "", ""], ["P2", "", "", "", "", ""], ["P3", "", "", "", "", ""]], [2.2, 3.6, 2.0, 2.0, 3.4, 3.4])]

# ------------------------------------------------------------------ 7 pruebas
S += [PageBreak(), P("7. Pruebas de funcionamiento y métricas", h1),
 P("7.1 Casos de prueba", h2),
 P("Se ejecutaron cinco casos representativos en el prototipo (método semántico, umbral " + f"{TH:.2f}" + "). El resultado se marca «Sí» cuando el fragmento esperado aparece entre los tres primeros con resultado confiable (o, en el caso 4, cuando el sistema rechaza la pregunta). Las salidas son las reales; se indican entre paréntesis los puntajes."),
 tbl([["#", "Tipo / entrada", "Resultado esperado", "Resultado obtenido (3 primeros) y BM25", "¿Cumple?"]] +
     [[c["n"], f"<b>{c['tipo']}</b><br/>«{c['q']}»", c["esperado"],
       ("; ".join(c["top3"]) + f"<br/>Confiable: {'sí' if c['confiable'] else 'no'} · {c['ms']} ms<br/><i>BM25:</i> " + "; ".join(c["kw_top3"])),
       "Sí" if c["cumple"] else "<b>No</b>"] for c in CASOS], [0.6, 4.4, 3.6, 6.8, 1.4]),
 P("Tabla 2. Casos de prueba con salidas reales.", cap),
 P("<b>Análisis de los casos.</b> Los casos 1, 2, 3 y 5 se cumplen. En el caso 2 el procedimiento correcto (PRO-001 §2) queda en segundo lugar, detrás de una sección del manual de atención a clientes sobre bloqueo de cuentas del <i>cliente</i>: es una confusión plausible entre cuentas de empleados y de clientes. "
   "El <b>caso 4 falla</b>: el sistema no rechaza la pregunta sobre redes sociales y devuelve con alta confianza la sección de trabajo remoto sobre «redes de Wi-Fi públicas» (puntaje 0.89), porque «redes» coincide léxicamente. Es una limitación real del umbral (sección 9)."),
 P("7.2 Indicadores seleccionados y conjunto de evaluación", h2),
 P("Se redactaron <b>30 preguntas con respuesta</b> (directas, con sinónimos, ambiguas y de mayor complejidad; cada una con las secciones de la base documental que la responden) y <b>6 preguntas sin respuesta documental</b>. "
   "Diez preguntas y tres sin respuesta (<i>dev</i>) se usaron para elegir el método principal y calibrar el umbral; las 20 restantes y las 3 sin respuesta (<i>test</i>) solo se usaron para reportar. "
   "Se resolvió la relevancia a nivel de sección (documento y número) y los resultados repetidos de una misma sección se cuentan una vez. Indicadores: <b>Precision@K</b>, <b>Recall@K</b> (fracción de secciones relevantes recuperadas), <b>Hit@5</b> (cobertura), <b>MRR</b> (rango recíproco medio), tiempo de consulta y rechazo correcto de preguntas sin respuesta. "
   "Nota: con una sola sección relevante, Precision@3 no puede superar 0.33; por eso se destaca Precision@1."),
 tbl([["Método", "P@1", "P@3", "R@3", "R@5", "Hit@5", "Doc@3", "MRR", "Pos. prom.", "ms"]] +
     [[lab, f2(ALL[m]["P1"]), f2(ALL[m]["P3"]), f2(ALL[m]["R3"]), f2(ALL[m]["R5"]), f2(ALL[m]["Hit5"]), f2(ALL[m]["DocHit3"]), f2(ALL[m]["MRR"]), ALL[m]["pos_prom"], ALL[m]["ms"]]
      for m, lab in (("semantic", "<b>Semántica (términos)</b>"), ("dense", "Embedding por fragmento"), ("keyword", "Palabras clave (BM25)"), ("hybrid", "Híbrida (RRF)"))],
     [4.2, 1.2, 1.2, 1.2, 1.2, 1.4, 1.4, 1.2, 1.9, 1.2]),
 P("Tabla 3. Resultados con las 30 preguntas. Doc@3 = el documento correcto aparece entre los 3 primeros; pos. prom. = posición promedio del primer resultado correcto (solo preguntas en que aparece).", cap),
 fig(f"{ROOT}/docs/fig/metricas.png", 14.5, "Figura 5. Comparación de los cuatro métodos (30 preguntas). Los valores se rotulan sobre las barras."),
 tbl([["Subconjunto", "Método", "P@1", "R@5", "Hit@5", "MRR"]] +
     [[nm, lab, f2(d[m]["P1"]), f2(d[m]["R5"]), f2(d[m]["Hit5"]), f2(d[m]["MRR"])] for nm, d in (("Desarrollo (10)", DEV), ("Prueba (20)", TEST)) for m, lab in (("semantic", "Semántica"), ("keyword", "BM25"), ("hybrid", "Híbrida"))],
     [3.4, 3.6, 1.6, 1.6, 1.6, 1.6]),
 P("Tabla 4. Resultados separados: la selección del método se hizo con «Desarrollo»; «Prueba» es la estimación no usada para decidir.", cap)]
bs = R["bootstrap_sem_minus_kw"]; ab = R["abstention"]; vg = R["vigencia"]; bc = R["by_cat"]
S += [P("7.3 Resultados por tipo de pregunta, rechazo y vigencia", h2),
 tbl([["Tipo de pregunta (n)", "Semántica P@1 / MRR", "BM25 P@1 / MRR"]] +
     [[f"{c} ({d['semantic']['n']})", f"{f2(d['semantic']['P1'])} / {f2(d['semantic']['MRR'])}", f"{f2(d['keyword']['P1'])} / {f2(d['keyword']['MRR'])}"] for c, d in bc.items()], [5, 5.5, 5.5]),
 P("Tabla 5. Desempeño por tipo de pregunta.", cap),
 tbl([["Prueba", "Semántica", "BM25", "Híbrida"],
      ["Preguntas con respuesta que el sistema contesta (de 30)", ab["semantic"]["respondidas_correctamente"], ab["keyword"]["respondidas_correctamente"], ab["hybrid"]["respondidas_correctamente"]],
      ["Preguntas sin respuesta documental rechazadas (de 6)", ab["semantic"]["rechazos_correctos"], ab["keyword"]["rechazos_correctos"], ab["hybrid"]["rechazos_correctos"]],
      ["  · de ellas, en el subconjunto de prueba (de 3)", R["abstention_test"]["semantic"], R["abstention_test"]["keyword"], R["abstention_test"]["hybrid"]],
      ["Preguntas con un resultado NO vigente entre los 3 primeros, sin filtro de vigencia (de 30)", vg["semantic"]["sin_filtro"], vg["keyword"]["sin_filtro"], vg["hybrid"]["sin_filtro"]],
      ["Ídem, con el filtro de vigencia activado", vg["semantic"]["con_filtro"], vg["keyword"]["con_filtro"], vg["hybrid"]["con_filtro"]]], [9.0, 2.5, 2.5, 2.6]),
 P("Tabla 6. Rechazo de preguntas sin respuesta y efecto del filtro de vigencia. BM25 solo «rechaza» cuando ninguna palabra de la pregunta aparece en los documentos.", cap)]

# ------------------------------------------------------------------ 8 resultados y análisis
S += [P("8. Resultados y análisis", h1),
 P(f"<b>Comparación con palabras clave.</b> Con las 30 preguntas, la búsqueda semántica obtuvo Hit@5 de {f2(ALL['semantic']['Hit5'])} frente a {f2(ALL['keyword']['Hit5'])} de BM25 y Recall@5 de {f2(ALL['semantic']['R5'])} frente a {f2(ALL['keyword']['R5'])}; la Precision@1 es igual ({f2(ALL['semantic']['P1'])}) y el MRR casi igual ({f2(ALL['semantic']['MRR'])} vs. {f2(ALL['keyword']['MRR'])}). "
   f"En el subconjunto de prueba (20) la semántica mantiene la ventaja en Recall@5 ({f2(TEST['semantic']['R5'])} vs. {f2(TEST['keyword']['R5'])}) y Hit@5 ({f2(TEST['semantic']['Hit5'])} vs. {f2(TEST['keyword']['Hit5'])}), pero BM25 queda ligeramente mejor en Precision@1 ({f2(TEST['keyword']['P1'])} vs. {f2(TEST['semantic']['P1'])}) y MRR."),
 P(f"<b>Significancia.</b> Con un bootstrap de 5 000 remuestreos, la diferencia semántica − BM25 en MRR es {bs['MRR'][0]:+.2f} (IC 95 %: {bs['MRR'][1]:+.2f} a {bs['MRR'][2]:+.2f}) y en Hit@5 es {bs['Hit5'][0]:+.2f} (IC 95 %: {bs['Hit5'][1]:+.2f} a {bs['Hit5'][2]:+.2f}). "
   "Ambos intervalos incluyen el cero: <b>con 30 preguntas no se puede afirmar que la búsqueda semántica sea mejor que BM25</b>; solo que es competitiva y que cubre mejor ciertos casos."),
 P("<b>Dónde ayuda la semántica.</b> En preguntas directas (P@1 0.73 vs. 0.55) y ambiguas (1.00 vs. 0.67) y, sobre todo, cuando la pregunta usa palabras que no están en el manual: «laptop» (manual: «equipo de cómputo, computadoras portátiles»), BM25 no devuelve el documento correcto; la semántica lo coloca primero (en el documento correcto). "
   "También hay casos como «reembolsan por el hotel» (manual: «hospedaje») donde la semántica encuentra el documento, aunque no siempre la sección exacta (Doc@3 de 0.93 vs. 0.87)."),
 P("<b>Dónde falla o no ayuda.</b> (1) Preguntas con términos técnicos exactos («copias de seguridad», «versiones anteriores», «filtraron datos»): BM25 acierta en primer lugar y la semántica puede preferir secciones que comparten términos genéricos. En la categoría «complejidad» BM25 obtuvo P@1 de 1.00 frente a 0.60. "
   "(2) Los vectores de palabras no distinguen bien <i>contexto</i>: «clave de acceso» puede acercarse a pasos de restablecimiento en lugar de a los requisitos de contraseñas. (3) El umbral de confianza deja fuera 4 de 30 preguntas legítimas y no rechaza 2 de 6 sin respuesta."),
 P("<b>Control de vigencia.</b> Sin el filtro, 3 de 30 consultas de la semántica y 5 de 30 de BM25 mostraron la versión 3.1 (obsoleta) entre los tres primeros resultados; por ejemplo, el procedimiento antiguo que asignaba una contraseña temporal por teléfono. Con el filtro activado, ninguna. Este es el beneficio más claro e independiente del método de búsqueda."),
 P("<b>Tiempo.</b> La consulta tarda unos milisegundos con 88 fragmentos (BM25 ≈ 0.3 ms, semántica ≈ 3 ms). El tiempo de búsqueda no es un factor diferenciador en este tamaño de base; la mejora respecto a la situación actual está en el tiempo que el empleado ahorra al no abrir documentos completos."),
 P("<b>Valor para la organización.</b> El prototipo demuestra que un empleado puede obtener en segundos el fragmento pertinente con su fuente y versión vigente, aun cuando use un vocabulario distinto al del manual. Reduce el riesgo de aplicar un procedimiento obsoleto, facilita la incorporación de personal nuevo y, mediante el registro de consultas, revela temas sin documentación. "
   "No se midió el ahorro de tiempo real en personas; sería el siguiente indicador a estudiar.")]

# ------------------------------------------------------------------ 9 limitaciones
S += [P("9. Limitaciones y oportunidades de mejora", h1),
 tbl([["Limitación identificada", "Evidencia", "Mejora propuesta"],
      ["Los vectores de palabras no capturan el contexto ni la intención de la oración.", "Embedding por fragmento: P@1 0.30; fallos con «clave de acceso» (Q09) y «versiones anteriores» (Q28).", "Usar un modelo de oraciones multilingüe (paraphrase-multilingual-MiniLM). El código ya lo admite con <font name='DV-M'>SMARTDOCS_BACKEND=st</font>; falta ejecutarlo y reevaluar cuando haya acceso al modelo."],
      ["El umbral de confianza no rechaza preguntas cercanas léxicamente a los documentos.", "Caso 4 (redes sociales → Wi-Fi públicas, 0.89) y N04 (crédito hipotecario).", "Calibrar con más preguntas sin respuesta; añadir verificación de que los términos <i>principales</i> de la pregunta estén cubiertos; un reranker (cross-encoder)."],
      ["Evaluación pequeña y escrita por el mismo equipo que redactó los documentos.", "IC 95 % de las diferencias incluye 0; 30 preguntas.", "Reunir preguntas reales del personal (registro de consultas) y que las etiquete alguien ajeno al equipo; ampliar a 100 o más."],
      ["Documentos simulados, cortos y limpios.", "88 fragmentos; PDF generados con texto.", "Probar con manuales reales (con tablas, imágenes y PDF escaneados con OCR)."],
      ["No se probó el sistema con usuarios reales.", "Solo recorrido automatizado (sección 6.1).", "Aplicar el protocolo con al menos 3 personas y medir tiempo de búsqueda antes y después."],
      ["La ontología y el grafo siguen siendo diseño conceptual.", "Alcance definido en la Parte 1.", "Poblar un grafo (p. ej. Neo4j) con las relaciones documento–tema–departamento y usarlo para expandir resultados (procedimientos relacionados, área a escalar)."],
      ["Sin control de acceso por usuario ni generación de respuestas redactadas.", "Fuera del alcance.", "Autenticación por rol; fase posterior con RAG que cite los fragmentos recuperados."]], [5.2, 5.0, 6.4])]

# ------------------------------------------------------------------ 10 conclusión
S += [P("10. Conclusión general", h1),
 P("SmartDocs pasó de la propuesta conceptual a un prototipo que funciona de extremo a extremo: carga PDF y Word con metadatos, limpia y fragmenta, indexa, responde preguntas en lenguaje natural con documento de origen, filtra por vigencia, avisa cuando no encuentra un resultado confiable y registra las consultas para detectar vacíos de documentación."),
 P("La evaluación fue más matizada de lo previsto. El primer enfoque (un vector por fragmento) fue claramente inferior a BM25; la coincidencia semántica por términos lo corrigió y logró mayor cobertura (Hit@5 0.87 vs. 0.80) con igual precisión en el primer resultado, pero la diferencia no es estadísticamente concluyente con 30 preguntas, y BM25 sigue siendo mejor cuando la pregunta contiene los términos técnicos exactos. "
   "El resultado más sólido del proyecto es el control de versiones vigentes y la trazabilidad de cada respuesta. La mejora más prometedora es sustituir los vectores de palabras por un modelo de oraciones multilingüe y reevaluar con preguntas reales del personal."),
 P("Desde la perspectiva de la administración del conocimiento, el sistema convierte conocimiento explícito disperso en conocimiento organizado, compartido y reutilizable, y vuelve visible la brecha entre lo que los empleados preguntan y lo que está documentado.")]

# ------------------------------------------------------------------ referencias
S += [PageBreak(), P("Referencias bibliográficas", h1)]
refs = ["Arora, S., Liang, Y., &amp; Ma, T. (2017). A simple but tough-to-beat baseline for sentence embeddings. <i>International Conference on Learning Representations (ICLR)</i>.",
 "Cormack, G. V., Clarke, C. L. A., &amp; Büttcher, S. (2009). Reciprocal rank fusion outperforms Condorcet and individual rank learning methods. <i>Proceedings of the 32nd International ACM SIGIR Conference</i>, 758–759.",
 "Efron, B., &amp; Tibshirani, R. J. (1993). <i>An introduction to the bootstrap</i>. Chapman &amp; Hall.",
 "Honnibal, M., Montani, I., Van Landeghem, S., &amp; Boyd, A. (2020). <i>spaCy: Industrial-strength natural language processing in Python</i> [Software]. Zenodo. https://doi.org/10.5281/zenodo.1212303",
 "Johnson, J., Douze, M., &amp; Jégou, H. (2021). Billion-scale similarity search with GPUs. <i>IEEE Transactions on Big Data, 7</i>(3), 535–547.",
 "Manning, C. D., Raghavan, P., &amp; Schütze, H. (2008). <i>Introduction to information retrieval</i>. Cambridge University Press.",
 "Nonaka, I., &amp; Takeuchi, H. (1995). <i>The knowledge-creating company: How Japanese companies create the dynamics of innovation</i>. Oxford University Press.",
 "Reimers, N., &amp; Gurevych, I. (2019). Sentence-BERT: Sentence embeddings using Siamese BERT-networks. <i>Proceedings of EMNLP-IJCNLP 2019</i>, 3982–3992.",
 "Robertson, S., &amp; Zaragoza, H. (2009). The probabilistic relevance framework: BM25 and beyond. <i>Foundations and Trends in Information Retrieval, 3</i>(4), 333–389.",
 "Zhang, T., Kishore, V., Wu, F., Weinberger, K. Q., &amp; Artzi, Y. (2020). BERTScore: Evaluating text generation with BERT. <i>International Conference on Learning Representations (ICLR)</i>."]
S += [Paragraph(r, ParagraphStyle("ref", parent=body, leftIndent=18, firstLineIndent=-18, alignment=0)) for r in refs]

# ------------------------------------------------------------------ anexos
S += [PageBreak(), P("Anexos", h1), P("Anexo A. Capturas adicionales de la interfaz", h2),
 fig(f"{SH}/03_busqueda_laptop.png", 12.5, "Figura A1. Búsqueda «¿Cómo solicito una laptop nueva?»."),
 fig(f"{SH}/06_documentos.png", 12.5, "Figura A2. Pestaña «Documentos»: archivos indexados, versión, estado y número de fragmentos."),
 fig(f"{SH}/07_evaluacion.png", 12.5, "Figura A3. Pestaña «Evaluación»."),
 fig(f"{SH}/08_registro.png", 12.5, "Figura A4. Registro de consultas y posibles vacíos de documentación."),
 fig(f"{SH}/09_carga.png", 12.5, "Figura A5. Formulario de carga de documentos nuevos."),
 PageBreak(), P("Anexo B. Resultado por pregunta", h2),
 P("Posición del primer resultado correcto (— = no aparece en las 40 primeras secciones). Relevantes: secciones que responden la pregunta.", body)]
det = [["ID", "Pregunta", "Tipo", "Conj.", "Relevantes", "Sem.", "BM25"]]
for r in R["detalle"]:
    fc = lambda x: x if x else "—"
    det.append([r["id"], r["q"], r["cat"], r["split"], ", ".join(r["rel"]), fc(r["semantic"]["first_correct"]), fc(r["keyword"]["first_correct"])])
S += [tbl(det, [1.0, 6.3, 1.9, 1.1, 3.5, 1.0, 1.1]), P("Preguntas sin respuesta documental: " + " · ".join(f"{o[0]}: «{o[3]}»" for o in __import__('eval.questions', fromlist=['OOS']).OOS), small)]

doc = Doc(f"{ROOT}/docs/Equipo03_ProyectoFinal_Parte2_SmartDocs.pdf")
doc.multiBuild(S)
print("PDF ok")
