"""Comercio exterior: la página aprobada del repositorio (comercio_exterior.html), con sus datos (D, el detalle comprimido XZ
y el mapa mundial GEO), su código y la hoja de su kit, sin cambios. La hoja ya viene limitada a .tablero-bec; se extiende a
los paneles de la plantilla (.hoja)."""
import re

TITULO = "Comercio exterior"  # igual al nombre en la lista TEMAS de tablero.js


def preparar(raiz):
    pagina = (raiz / "tableros/aprobados/comercio_exterior/comercio_exterior/comercio_exterior.html").read_text(encoding="utf-8")
    i, j = pagina.index('<div class="tablero-bec"'), pagina.index("</main>") + len("</main>")
    html = pagina[i:j] + "</div></div>"
    principal = re.search(r"<script>\n(const D = .*?)</script>", pagina, re.S)[1]
    kit = raiz / "recursos/tableros/comercio_exterior_kit"
    css = (kit / "estilos_bec.css").read_text(encoding="utf-8").replace("@scope (.tablero-bec)", "@scope (.tablero-bec, .hoja)")
    return {"html": html, "guiones": [(kit / "bec.js").read_text(encoding="utf-8"), principal], "css": css}
