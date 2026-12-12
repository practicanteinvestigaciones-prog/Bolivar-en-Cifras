"""Salud: la página aprobada del repositorio (salud.html), con sus datos, su código y su hoja de estilos, sin cambios.
Su hoja ya viene limitada a .tablero-bec; se extiende a los paneles de la plantilla (.hoja), adonde pasan las gráficas."""
import re

TITULO = "Salud"  # igual al nombre en la lista TEMAS de tablero.js


def preparar(raiz):
    pagina = (raiz / "tableros/aprobados/sociales/salud/salud.html").read_text(encoding="utf-8")
    i, j = pagina.index('<div class="tablero-bec">'), pagina.index("</main>") + len("</main>")
    html = pagina[i:j] + "</div></div></div>"
    principal = re.search(r"<script>\n(const D = .*?)</script>", pagina, re.S)[1]
    # cambios al código (ninguno toca cifras): dentro del marco no se puede escribir la dirección de la página (sin esto, el tablero se detiene)
    viejo = "history.replaceState(null, '', '#' + new URLSearchParams(p));"
    assert principal.count(viejo) == 1
    principal = principal.replace(viejo, "try { " + viejo + " } catch (e) { /* dentro del tablero global */ }")
    estilos = re.findall(r"<style>(.*?)</style>", pagina, re.S)
    css = "\n".join(e.replace("@scope (.tablero-bec)", "@scope (.tablero-bec, .hoja)") for e in estilos if "@scope (.tablero-bec)" in e)
    # y una guarda: con el panel oculto, el treemap de concentración pide etiqueta a un nodo sin datos
    for viejo, nuevo in [("formatter: q => q.data.f.c + '\\n' + miles(q.data.f.v)", "formatter: q => q.data.f ? q.data.f.c + '\\n' + miles(q.data.f.v) : ''"),
                         ("formatter: q => { const f = q.data.f; if (f.otros)", "formatter: q => { const f = q.data.f; if (!f) return ''; if (f.otros)")]:
        assert principal.count(viejo) == 1, viejo
        principal = principal.replace(viejo, nuevo)
    kit = raiz / "recursos/tableros/mercado_laboral_kit"
    return {"html": html, "guiones": [(kit / "bec.js").read_text(encoding="utf-8"), principal], "css": css}
