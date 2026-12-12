"""Funciones compartidas por las pruebas del tablero global."""
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parents[3]
SALIDA = RAIZ / "tableros/para_revision/tablero_global/tablero_global.html"
sys.path.insert(0, str(RAIZ / "codigo/tablero_global"))


def navegador(p):
    """Chromium de Playwright; si no está instalado, Edge."""
    try:
        return p.chromium.launch()
    except Exception:
        return p.chromium.launch(channel="msedge")


def abrir(b, url, errores, ancho=1440, alto=810, celular=False):
    """Página sin internet; anota errores de JavaScript, de consola y cualquier pedido a la red."""
    c = b.new_context(viewport={"width": ancho, "height": alto}, is_mobile=celular, has_touch=celular, reduced_motion="reduce", offline=True, accept_downloads=True)
    g = c.new_page()
    g.on("pageerror", lambda e: errores.append(str(e)[:200]))
    g.on("console", lambda m: m.type == "error" and errores.append("consola: " + m.text[:200]))
    g.on("request", lambda r: r.url.startswith("http") and errores.append("pide internet: " + r.url[:100]))
    g.goto(url)
    # En Linux el cursor inicial puede quedar sobre el menú que se expande al pasar.
    # Apartarlo permite comprobar clics reales en el contenido sin forzarlos.
    g.mouse.move(ancho - 5, alto - 5)
    return g


def marco(g, tema):
    """Espera a que el tema abra dentro del tablero y devuelve su marco."""
    g.wait_for_selector("#marcos iframe.ve", state="attached", timeout=20000)
    f = g.query_selector("#marcos iframe.ve").content_frame()
    f.wait_for_function("()=>window.AZ&&document.querySelector('#az-lectura').textContent.trim()", timeout=20000)
    g.wait_for_timeout(700)
    return f
