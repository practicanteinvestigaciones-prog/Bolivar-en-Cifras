"""Producto interno bruto: la página aprobada del repositorio (pib.html) con sus datos (el JSON #datos-pib), sus guiones del kit
y su hoja (estilos_bec.css, la única que enlaza), sin cambios. La hoja se extiende a los paneles de la plantilla (.hoja)."""
TITULO = "Producto interno bruto"  # igual al nombre en la lista TEMAS de tablero.js


def preparar(raiz):
    pagina = (raiz / "tableros/aprobados/economicos/pib/pib.html").read_text(encoding="utf-8")
    i, j = pagina.index('<div class="tablero-bec">'), pagina.index("</main>") + len("</main>")
    k = pagina.index('<script type="application/json" id="datos-pib">')
    datos = pagina[k:pagina.index("</script>", k) + len("</script>")]
    html = pagina[i:j] + "</div></div>" + datos
    kit = raiz / "recursos/tableros/pib_kit"
    guiones = [(kit / n).read_text(encoding="utf-8") for n in
               ("bec.js", "controles_tableros.js", "integracion.js", "informacion.js", "mapa_pib.js", "pib.js")]
    css = (kit / "estilos_bec.css").read_text(encoding="utf-8").replace("@scope (.tablero-bec)", "@scope (.tablero-bec, .hoja)")
    return {"html": html, "guiones": guiones, "css": css}
