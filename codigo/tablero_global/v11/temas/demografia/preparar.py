"""Demografía: la página aprobada del repositorio (poblacion.html), con sus datos y su código.
Un solo cambio en el código: la sección (Población / Nacimientos y defunciones) se elige desde la plantilla y no desde la dirección de la página."""
import re

TITULO = "Demografía"  # igual al nombre en la lista TEMAS de tablero.js


def cambia(texto, viejo, nuevo):
    assert texto.count(viejo) == 1, (texto.count(viejo), viejo[:90])
    return texto.replace(viejo, nuevo)


def preparar(raiz):
    pagina = (raiz / "tableros/aprobados/sociales/demografia/poblacion.html").read_text(encoding="utf-8")
    saca = lambda patron: re.search(patron, pagina, re.S)[1]
    cuerpo = saca(r'(<main id="principal" tabindex="-1">.*?</main>)')
    cuerpo = cambia(cambia(cuerpo, '<main id="principal" tabindex="-1">', '<div id="principal">'), "</main>", "</div>")
    html = cuerpo + '<script type="application/json" id="datos">' + saca(r'<script type="application/json" id="datos">(.*?)</script>') + "</script>"
    js = saca(r'<script>\n("use strict";.*?)</script>')
    js = cambia(js, 'const seccionDeRuta = () => location.hash === "#nacimientos-defunciones" ? "vitales" : "poblacion";',
                'const seccionDeRuta = () => window.SECCION_BEC || (location.hash === "#nacimientos-defunciones" ? "vitales" : "poblacion");')
    kit = raiz / "recursos/tableros/demografia_kit"
    return {"html": html, "guiones": [(kit / "bec.js").read_text(encoding="utf-8"), js]}
