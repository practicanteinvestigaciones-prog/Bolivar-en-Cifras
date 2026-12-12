"""Pobreza y condiciones de vida: la página aprobada del repositorio (pobreza_servicios.html), con sus datos, su código y
la hoja de su kit, sin cambios. La hoja ya viene limitada a .tablero-bec; se extiende a los paneles de la plantilla (.hoja)."""
import re

TITULO = "Pobreza y condiciones de vida"  # igual al nombre en la lista TEMAS de tablero.js


def preparar(raiz):
    pagina = (raiz / "tableros/aprobados/sociales/pobreza_servicios/pobreza_servicios.html").read_text(encoding="utf-8")
    i, j = pagina.index('<div class="tablero-bec">'), pagina.index("</main>") + len("</main>")
    html = pagina[i:j] + "</div>"
    principal = re.search(r"<script>\n(const D = .*?)</script>", pagina, re.S)[1]
    kit = raiz / "recursos/tableros/pobreza_servicios_kit"
    css = (kit / "estilos.css").read_text(encoding="utf-8").replace("@scope (.tablero-bec)", "@scope (.tablero-bec, .hoja)")
    return {"html": html, "guiones": [(kit / "bec.js").read_text(encoding="utf-8"), principal], "css": css}
