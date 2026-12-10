"""Construcción: cuerpo v10 y datos v6, tal cual. Los datos salen de codigo/construccion/proceso_r/."""
import json
import pathlib
import re

TITULO = "Construcción"  # igual al nombre en la lista TEMAS de tablero.js
ORIGINAL = pathlib.Path(__file__).resolve().parent / "original"


def cambia(texto, pares):
    for viejo, nuevo in pares:
        assert texto.count(viejo) == 1, (texto.count(viejo), viejo[:90])
        texto = texto.replace(viejo, nuevo)
    return texto


def partes():
    """HTML, código y datos del tablero original, sin ningún cambio."""
    datos = (ORIGINAL / "datos_tablero_v6.json").read_text(encoding="utf-8").strip()
    cuerpo = (ORIGINAL / "cuerpo_construccion_v10.html").read_text(encoding="utf-8")
    estilo = cuerpo[:cuerpo.index("<main>")]
    marco = re.search(r'(<nav class="secciones".*?)<style>@media print', cuerpo, re.S)[1]
    # cuatro elementos de la portada original que su código busca por id
    html = '<svg id="h-silueta"></svg><svg id="h-ubica"></svg><span id="h-anio"></span><span id="version"></span>' + marco + re.search(r"(<main>.*</main>)", cuerpo, re.S)[1]
    js = re.search(r"<script>\n(const D = .*)</script>", cuerpo, re.S)[1]
    return estilo, html, js, datos


def preparar(raiz):
    _, html, js, datos = partes()
    js = cambia(js, [
        # cuatro textos decían «abajo» o «en la barra»: aquí la pantalla es otra
        ("Abajo se comparan esas áreas entre sí; elija una ciudad en la barra para ver cuánto tardan sus obras.", "En «Ciudades» se comparan esas áreas entre sí; en «Cuánto tarda», elija una para ver cuánto tardan sus obras."),
        ("por separado; abajo, la carrera", "por separado; en «La carrera» están"),
        (" Abajo, las ciudades que sí mide; elija una en la barra para compararla", " En «Ciudades» están las que sí mide; elija una para compararla"),
        (" Abajo, el crédito promedio de los departamentos que sí publica", " En «Crédito promedio» están los departamentos que sí publica"),
        # corrección: en el anexo del cemento el código 99 es «Resto» y la v10 lo mostraba como Vichada, que en DIVIPOLA también es 99
        ("const D = /*__DATA__*/null;", "const D = " + datos + ";\nD.cem = D.cem.filter(r => r.n !== 'RESTO');")])
    licencias = [[r["a"], r["area"]] for r in json.loads(datos)["elic_dpto_anual"] if r["c"] == "13" and r["a"] <= 2025]
    return {"html": html, "guiones": [js], "inicio": {"s": licencias}}  # inicio: serie de la que sale la cifra de la portada
