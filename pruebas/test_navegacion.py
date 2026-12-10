from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import pytest
from playwright.sync_api import expect, sync_playwright

from bolivar_en_cifras.compilar import compilar


@pytest.fixture
def vista_previa(proyecto, datos_ejemplo):
    salida = compilar(proyecto, datos_ejemplo)
    servidor = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=salida))
    hilo = Thread(target=servidor.serve_forever, daemon=True)
    hilo.start()
    try:
        yield f"http://127.0.0.1:{servidor.server_port}/"
    finally:
        servidor.shutdown()
        hilo.join()
        servidor.server_close()


@pytest.mark.parametrize("ancho", [360, 1280])
def test_portada_ficha_y_regreso(vista_previa, ancho):
    with sync_playwright() as playwright:
        navegador = playwright.chromium.launch()
        pagina = navegador.new_page(viewport={"width": ancho, "height": 850})
        fallos = []
        pagina.on("pageerror", lambda error: fallos.append(str(error)))
        pagina.on("response", lambda respuesta: fallos.append(respuesta.url) if respuesta.status >= 400 else None)
        pagina.goto(vista_previa, wait_until="networkidle")
        expect(pagina.get_by_role("heading", level=1)).to_have_text("Bolívar en Cifras")
        pagina.keyboard.press("Tab")
        expect(pagina.get_by_role("link", name="Saltar al contenido")).to_be_focused()
        pagina.keyboard.press("Enter")
        expect(pagina.get_by_role("main")).to_be_focused()

        ficha = pagina.get_by_role("link", name="Datos sociales Indicador de ejemplo 9,1 % Bolívar · 2024")
        pagina.keyboard.press("Tab")
        expect(pagina.get_by_role("link", name="Explorar indicadores")).to_be_focused()
        pagina.keyboard.press("Tab")
        expect(ficha).to_be_focused()
        pagina.keyboard.press("Enter")
        expect(pagina.get_by_role("heading", level=1)).to_have_text("Indicador de ejemplo")
        expect(pagina.get_by_role("row").filter(has_text="2022")).to_contain_text("Sin dato")
        expect(pagina.get_by_role("row").filter(has_text="2024")).to_contain_text("9,1")
        expect(pagina.locator("svg.bigchart polyline")).to_have_count(2)
        assert pagina.evaluate("document.documentElement.scrollWidth === window.innerWidth")

        pagina.get_by_role("link", name="Volver a los indicadores").click()
        expect(pagina.get_by_role("heading", name="Indicadores", exact=True)).to_be_visible()
        assert not fallos
        navegador.close()
