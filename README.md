# SmartDocs — Buscador inteligente de documentos (prototipo)

Prototipo de búsqueda semántica sobre documentos internos (manuales, políticas y procedimientos) para el caso **FinanData Corporation**. Permite hacer preguntas en lenguaje natural y obtener los fragmentos más relevantes, con su documento, sección y página de origen.

Proyecto académico de **Sistemas y Tecnologías de Administración del Conocimiento** (Universidad TecMilenio). Interfaz hecha con **Streamlit**.

> **Autoría:** En equipo

> **Datos:** los documentos de FinanData son ficticios, creados con fines académicos. No contienen información real.

## Qué hace

- **Búsqueda semántica:** encuentra la respuesta aunque la pregunta no use las mismas palabras («laptop» encuentra «equipo de cómputo»).
- **Cuatro métodos de búsqueda:** semántica (principal), densa (un vector por fragmento con FAISS), palabras clave (BM25) e híbrida (fusión de semántica y BM25).
- **Umbral de confianza:** si ningún fragmento es suficientemente cercano, avisa que no encontró un resultado confiable en lugar de inventar una respuesta. Los fragmentos más cercanos se muestran solo como referencia.
- **Explicación de relevancia:** resalta la oración que mejor responde la pregunta y muestra qué términos de la consulta se relacionan con el texto («contraseña» ≈ «clave»).
- **Filtros** por tipo de documento, departamento, tema y versión vigente. Por defecto se excluyen las versiones **no vigentes**.
- **Carga de documentos nuevos** (PDF o Word) con sus metadatos. Al cargar una versión nueva de un código, las anteriores quedan como no vigentes.
- **Comparación lado a lado** de la búsqueda semántica contra BM25, con el tiempo de respuesta de cada método.
- **Evaluación** con 30 preguntas con respuesta documental y 6 sin respuesta (para comprobar que el sistema no responda lo que no está documentado).
- **Registro de consultas y retroalimentación (👍 / 👎)** en SQLite, para detectar **vacíos de documentación**.

## Cómo funciona

**Proceso A: indexación** (`smartdocs/ingest.py`, `embed.py`, `index.py`)

1. **Captura:** lee los documentos de `data/raw` (PDF con PyMuPDF y Word con python-docx) y los asocia con sus metadatos de `data/metadata.csv`.
2. **Limpieza:** elimina encabezados y pies de página, une palabras cortadas por guion y normaliza espacios.
3. **Secciones y fragmentos:** detecta los títulos numerados (`1. Título`) y divide cada sección en fragmentos de hasta 80 palabras, por oraciones y con solapamiento de una oración.
4. **Vectores:** calcula los embeddings (ver abajo).
5. **Almacenamiento:** índice **FAISS** (similitud coseno) en `data/index/faiss.index`, el modelo de vectores (`embedder.pkl`), un almacén de términos (`terms.pkl`) y una base **SQLite** (`smartdocs.db`) con fragmentos, metadatos y registro de consultas. Al reindexar se conserva el historial de consultas.

**Embeddings** (`smartdocs/embed.py`). Dos backends intercambiables con la variable `SMARTDOCS_BACKEND`:

| Backend | Descripción |
|---|---|
| `spacy` (por defecto) | Vectores de palabras de spaCy (`es_core_news_lg`) con lematización, promediados con pesos IDF y eliminación del primer componente principal (método SIF, Arora et al., 2017) |
| `st` | `sentence-transformers` con un modelo multilingüe (`paraphrase-multilingual-MiniLM-L12-v2` por defecto). Requiere descargar el modelo; con este backend la búsqueda `semantic` usa la `dense` |

**Proceso B: búsqueda** (`smartdocs/search.py`)

| Método | Cómo funciona |
|---|---|
| `semantic` (principal) | Compara cada término de la pregunta con los términos del fragmento mediante la similitud coseno de sus vectores (1.0 si es el mismo lema; se ignoran similitudes menores a 0.35) y promedia con pesos IDF |
| `dense` | Un vector por fragmento (promedio SIF) y búsqueda en FAISS |
| `keyword` | BM25 (`rank-bm25`) sobre título, sección y texto |
| `hybrid` | Fusión por rangos recíprocos (RRF) de `semantic` y `keyword` |

**Confianza:** un resultado es confiable si el mejor puntaje semántico alcanza el umbral (0.40 por defecto, calibrado con `eval/run_eval.py` y guardado en `data/config.json`). En `keyword`, solo falla cuando ningún término coincide.

## Pestañas de la aplicación

| Pestaña | Contenido |
|---|---|
| 🔎 Búsqueda | Pregunta en lenguaje natural, método (semántica o híbrida), resultados con puntaje y retroalimentación |
| ⚖️ Semántica vs. palabras clave | Misma pregunta con los dos métodos, lado a lado |
| 📚 Documentos | Tabla de documentos indexados (versión, estado, fragmentos y secciones) |
| 📊 Evaluación | Precision@1/@3, Recall@5, Hit@5, DocHit@3, MRR y tiempo medio por método |
| 🗒️ Registro de consultas | Historial de consultas y posibles vacíos de documentación |

## Cómo ejecutarlo

```bash
pip install -r requirements.txt
python -m spacy download es_core_news_lg

# 1) Construir el índice a partir de los documentos en data/raw
#    (solo la primera vez o al cambiar los documentos)
python -m smartdocs.index

# 2) Iniciar la aplicación
streamlit run app/streamlit_app.py
```

Para regenerar las métricas de evaluación:

```bash
python eval/run_eval.py
```

Para usar el backend de `sentence-transformers` (opcional):

```bash
pip install sentence-transformers
SMARTDOCS_BACKEND=st python -m smartdocs.index     # en PowerShell: $env:SMARTDOCS_BACKEND="st"
```

> Ajusta la ruta de `streamlit_app.py` si tu carpeta tiene otro nombre.

## Estructura del proyecto

```
smartdocs_prototipo/
├── app/streamlit_app.py      Interfaz (Streamlit)
├── smartdocs/
│   ├── ingest.py             Extracción, limpieza y fragmentación de documentos
│   ├── embed.py              Embeddings (spaCy + SIF o sentence-transformers)
│   ├── index.py              Índice FAISS + SQLite y registro de consultas
│   ├── search.py             Métodos de búsqueda y umbral de confianza
│   └── admin.py              Carga e indexación de documentos nuevos
├── data/
│   ├── raw/                  Documentos de FinanData (PDF y Word)
│   ├── metadata.csv          Metadatos de cada archivo
│   ├── index/                Índice generado (no se sube a Git)
│   └── config.json           Umbral de confianza
├── eval/                     Preguntas de evaluación, run_eval.py y results.json
└── requirements.txt
```

## Metadatos de los documentos

`data/metadata.csv` tiene una fila por archivo, con las columnas: `archivo`, `doc_id`, `titulo`, `tipo` (Manual, Política, Procedimiento), `departamento`, `version`, `fecha`, `estado` (vigente / no vigente), `tema` y `repositorio` (SharePoint o unidad de red compartida).

## Resultados de la evaluación

_(Pega aquí la tabla de la pestaña "Evaluación": Precision@1, Precision@3, Recall@5, Hit@5, DocHit@3, MRR y tiempo medio por método.)_

## Limitaciones

- Corpus pequeño y ficticio; el desempeño con documentos reales puede variar.
- El umbral de confianza se calibró con las preguntas de evaluación y puede necesitar reajuste con otros documentos.
- Recupera fragmentos; no genera respuestas redactadas.
- La detección de secciones depende de títulos numerados (`1. Título`); los documentos con otro formato se tratan como una sola sección.
- Los términos que no existen en el vocabulario de spaCy no tienen vector, así que no participan en la coincidencia semántica (sí en BM25).
- _(Agrega las limitaciones que identificaste durante el proyecto.)_

## Tecnologías

Python · Streamlit · spaCy · FAISS · SQLite · rank-bm25 · PyMuPDF · python-docx · Pandas · NumPy (opcional: sentence-transformers)
