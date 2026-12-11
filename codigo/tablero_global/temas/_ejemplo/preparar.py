"""Ejemplo mínimo para copiar: población de Bolívar por municipio (no se publica; las carpetas con «_» se ignoran).

Enseña las piezas de un tema con datos reales de la página aprobada de Demografía. No es el tablero de Demografía.
"""
import json
import re

TITULO = "Demografía"  # debe ser igual al nombre en la lista TEMAS de tablero.js


def preparar(raiz):
    pagina = (raiz / "tableros/aprobados/sociales/demografia/poblacion.html").read_text(encoding="utf-8")
    d = json.loads(re.search(r'<script[^>]*id="datos"[^>]*>(.*?)</script>', pagina, re.S)[1])
    datos = {"anios": d["anios"], "mun": d["municipios"], "geo": d["geo"],
             "pob": {c: {a: sum(map(sum, d["series"][c][str(a)][0])) for a in d["anios"]} for c in d["municipios"]}}
    # Aquí va el HTML del tablero original. En este ejemplo son unas pocas piezas escritas a mano.
    html = """
    <select id="f-mun"></select>
    <div id="tarjetas"><div><span class="et">Habitantes</span><span class="v" id="t-pob"></span><span class="p" id="t-anio"></span></div>
      <div><span class="et">Cambio en un año</span><span class="v" id="t-var"></span><span class="p">frente al año anterior</span></div></div>
    <p id="lectura"></p>
    <h3 class="st" data-i="barras">Habitantes por año <button class="bi" type="button">i</button></h3>
    <div class="graf" id="g-barras"></div>
    <div class="fi" id="fi-barras" hidden><p><b>Qué muestra:</b> la población proyectada por el DANE en cada año.</p></div>
    <p class="nota" id="nota-barras">DANE, proyecciones de población. Son proyecciones, no conteos.</p>
    <div id="s-notas"><h2>Fuente y método</h2><p>DANE, proyecciones de población municipal por sexo y edad.</p></div>"""
    return {"html": html, "guiones": ["const D = " + json.dumps(datos, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";"]}
