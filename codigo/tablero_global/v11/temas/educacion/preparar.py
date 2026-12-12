"""Educación: la página aprobada del repositorio (educacion.html), con sus datos, su código y su hoja de estilos, sin cambios.
Los estilos de la página se limitan a las gráficas (@scope .hoja y .ct1), salvo sus variables de color para que no choquen con la plantilla."""
import re

TITULO = "Educación"  # igual al nombre en la lista TEMAS de tablero.js


def preparar(raiz):
    pagina = (raiz / "tableros/aprobados/sociales/educacion/educacion.html").read_text(encoding="utf-8")
    i, j = pagina.index('<main id="principal" tabindex="-1">'), pagina.index("</footer>") + len("</footer>")
    html = '<div id="principal" class="tablero-educacion">' + pagina[i + len('<main id="principal" tabindex="-1">'):j] + "</div>"
    principal = re.search(r'<script>\n(const D = .*?)</script>', pagina, re.S)[1]
    final = re.search(r"<script>\n(\(\(\)=>\{const byId=.*?)</script>", pagina, re.S)[1]
    estilos = re.findall(r"<style>(.*?)</style>", pagina, re.S)
    # las variables de color (:root, con su versión oscura) quedan globales: el código las lee del documento (cssv)
    # y sus nombres no chocan con los de la plantilla; el resto de reglas, limitado a las gráficas
    raiz_re = re.compile(r"(?:@media \(prefers-color-scheme: dark\) \{\s*)?:root[^{]*\{[^}]*\}(?:\s*\})?")
    variables = "\n".join(m for e in estilos for m in raiz_re.findall(e))
    css = variables + "\n" + "\n".join("@scope (.hoja, .ct1) {\n" + raiz_re.sub("", e).replace(".tablero-educacion ", "").replace(".panel-visualizacion ", "") + "\n}" for e in estilos)
    kit = raiz / "recursos/tableros/educacion_kit"
    return {"html": html, "guiones": [principal, (kit / "bec.js").read_text(encoding="utf-8"), final], "css": css}
