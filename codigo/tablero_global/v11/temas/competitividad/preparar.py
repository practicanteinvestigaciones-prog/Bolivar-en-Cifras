"""Competitividad: la página aprobada del repositorio (competitividad.html), con sus datos y su código. Cambios, ninguno en cifras:
- history.replaceState va dentro de try (en el marco del tablero global el navegador no lo permite y detendría la página);
- se quita la @font-face que apunta a un archivo del repositorio (la letra ya está en el tablero global).
Los estilos se limitan a los paneles (@scope .hoja y .ct1), salvo las variables de color (:root), que el código lee del documento."""
import re

TITULO = "Competitividad"  # igual al nombre en la lista TEMAS de tablero.js


def cambia(s, a, b):
    assert s.count(a) == 1, a
    return s.replace(a, b)


def preparar(raiz):
    pagina = (raiz / "tableros/aprobados/economicos/competitividad/competitividad.html").read_text(encoding="utf-8")
    i = pagina.index('<header class="top">')
    j = pagina.index("<script>\nconst D = ")
    html = '<div class="tablero-cmp">' + pagina[i:j] + "</div>"
    principal = re.search(r"<script>\n(const D = .*?)</script>", pagina, re.S)[1]
    principal = cambia(principal, "function escribirHash() { history.replaceState(null, '', '#' + new URLSearchParams({ t: S.tema, d: S.dep, c: S.ciu, c2: S.ciu2, y: S.y, p: S.pil })); }",
                       "function escribirHash() { try { history.replaceState(null, '', '#' + new URLSearchParams({ t: S.tema, d: S.dep, c: S.ciu, c2: S.ciu2, y: S.y, p: S.pil })); } catch (e) {} }")
    estilos = [re.sub(r"@font-face\{font-family:'IBM Plex Sans';src:url\('\.\./[^}]*\}", "", e) for e in re.findall(r"<style[^>]*>(.*?)</style>", pagina, re.S)]
    raiz_re = re.compile(r":root\s*\{[^}]*\}")
    variables = "\n".join(m for e in estilos for m in raiz_re.findall(e))
    css = variables + "\n" + "\n".join("@scope (.hoja, .ct1) {\n" + raiz_re.sub("", e) + "\n}" for e in estilos)
    kit = raiz / "recursos/tableros/mercado_laboral_kit"
    return {"html": html, "guiones": [(kit / "bec.js").read_text(encoding="utf-8"), principal], "css": css}
