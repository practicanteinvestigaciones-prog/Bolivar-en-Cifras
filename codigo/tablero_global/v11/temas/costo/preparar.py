"""Costo de vida: la página aprobada del repositorio (costo_de_vida.html) con sus datos y su código, sin cambios, más
definiciones_tableros.js (la ayuda de los títulos, que la página enlaza). La hoja del kit se extiende a los paneles (.hoja)."""
import re

TITULO = "Costo de vida"  # igual al nombre en la lista TEMAS de tablero.js


def preparar(raiz):
    pagina = (raiz / "tableros/aprobados/economicos/costo_de_vida/costo_de_vida.html").read_text(encoding="utf-8")
    i, j = pagina.index('<div class="tablero-bec" data-theme="light">'), pagina.index("</main>") + len("</main>")
    html = pagina[i:j] + "</div></div>"
    principal = re.search(r"<script>\n(const D = .*?)</script>", pagina, re.S)[1]
    rec = raiz / "recursos/tableros"
    guiones = [(rec / "definiciones_tableros.js").read_text(encoding="utf-8"),
               (rec / "costo_de_vida_kit/bec.js").read_text(encoding="utf-8"), principal]
    css = (rec / "costo_de_vida_kit/estilos_bec.css").read_text(encoding="utf-8").replace("@scope (.tablero-bec)", "@scope (.tablero-bec, .hoja)")
    return {"html": html, "guiones": guiones, "css": css}
