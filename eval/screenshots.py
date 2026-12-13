# -*- coding: utf-8 -*-
import time, json, os
from playwright.sync_api import sync_playwright
OUT = os.path.join(os.path.dirname(__file__), "..", "shots"); os.makedirs(OUT, exist_ok=True)
URL = "http://localhost:8501"
log = {}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1500, "height": 1000}, device_scale_factor=1.3)
    pg.goto(URL); pg.wait_for_selector("text=Pregunta a la base de conocimiento", timeout=60000); time.sleep(1.5)
    pg.screenshot(path=f"{OUT}/01_inicio.png")

    def ask(q, shot, t_key=None):
        t0 = time.time()
        box = pg.get_by_label("Escribe tu pregunta en lenguaje natural")
        box.fill(q); box.press("Enter")
        pg.wait_for_selector("text=resultados en", timeout=30000); time.sleep(1.2)
        if t_key: log[t_key] = round(time.time() - t0, 1)
        pg.screenshot(path=f"{OUT}/{shot}.png", full_page=False)

    ask("¿Qué hago si un cliente olvida su contraseña?", "02_busqueda_contrasena", "tarea1_s")
    ask("¿Cómo solicito una laptop nueva?", "03_busqueda_laptop")
    ask("¿Cuál es la receta del pozole?", "04_sin_resultado_confiable", "tarea3_s")
    # comparación
    pg.get_by_role("tab", name="⚖️ Semántica vs. palabras clave").click(); time.sleep(2.5)
    pg.screenshot(path=f"{OUT}/05_comparacion.png")
    pg.get_by_role("tab", name="📚 Documentos").click(); time.sleep(1.5); pg.screenshot(path=f"{OUT}/06_documentos.png")
    pg.get_by_role("tab", name="📊 Evaluación").click(); time.sleep(1.5); pg.screenshot(path=f"{OUT}/07_evaluacion.png")
    pg.get_by_role("tab", name="🗒️ Registro de consultas").click(); time.sleep(1.5); pg.screenshot(path=f"{OUT}/08_registro.png")
    # sidebar: carga
    pg.get_by_role("tab", name="🔎 Búsqueda").click(); time.sleep(1)
    pg.get_by_text("➕ Cargar documento nuevo").click(); time.sleep(1); pg.screenshot(path=f"{OUT}/09_carga.png")
    b.close()
json.dump(log, open(f"{OUT}/usabilidad_tiempos.json", "w")); print(log)
