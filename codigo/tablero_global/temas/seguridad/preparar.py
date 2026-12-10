"""Seguridad: la página aprobada del repositorio, con sus datos y su código sin cambios."""
import re

TITULO = "Seguridad"  # igual al nombre en la lista TEMAS de tablero.js


def preparar(raiz):
    pagina = (raiz / "tableros/aprobados/sociales/seguridad/seguridad.html").read_text(encoding="utf-8")
    saca = lambda patron: re.search(patron, pagina, re.S)[1]
    html = (saca(r'(<nav class="pestanas".*?</nav>)') + '<div id="principal">' + saca(r'(<div class="contenido-principal">.*?)<footer class="fuentes-tablero"') + "</div></div>"
            + '<script id="datos-seguridad" type="application/json">' + saca(r'<script id="datos-seguridad" type="application/json">(.*?)</script>') + "</script>")
    kit = raiz / "recursos/tableros/seguridad_kit"
    return {"html": html, "guiones": [(kit / n).read_text(encoding="utf-8") for n in ("controles_tableros.js", "bec.js")] + [saca(r'<script>\n("use strict";.*?)</script>')]}
