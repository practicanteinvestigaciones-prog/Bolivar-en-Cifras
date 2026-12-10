"""La navegación real debe funcionar dentro de una copia del repositorio."""

from functools import partial
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import unquote, urlsplit

import pytest
from playwright.sync_api import sync_playwright

from bolivar_en_cifras.rutas import PORTADA, RAIZ_REPOSITORIO


class Referencias(HTMLParser):
    def __init__(self):
        super().__init__()
        self.enlaces = []

    def handle_starttag(self, tag, attrs):
        self.enlaces.extend(valor for clave, valor in attrs if clave in {"href", "src"} and valor)


def test_paginas_activas_resuelven_dentro_del_repositorio():
    paginas = [PORTADA, *RAIZ_REPOSITORIO.glob("tableros/**/*.html")]
    for pagina in paginas:
        referencias = Referencias()
        referencias.feed(pagina.read_text(encoding="utf-8-sig"))
        for enlace in referencias.enlaces:
            url = urlsplit(enlace)
            if url.scheme or url.netloc or not url.path:
                continue
            destino = (pagina.parent / unquote(url.path)).resolve()
            assert destino.is_relative_to(RAIZ_REPOSITORIO), (pagina, enlace)
            assert destino.exists(), (pagina, enlace)


@pytest.mark.parametrize("ancho", [390, 1440])
def test_portada_tableros_y_regreso(ancho):
    servidor = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=RAIZ_REPOSITORIO)
    )
    hilo = Thread(target=servidor.serve_forever, daemon=True)
    hilo.start()
    origen = f"http://127.0.0.1:{servidor.server_port}"
    direccion = origen + "/pagina%20principal/Bolivar-en-Cifras.html.html"
    try:
        with sync_playwright() as playwright:
            navegador = playwright.chromium.launch()
            pagina = navegador.new_page(viewport={"width": ancho, "height": 900})
            errores = []
            pagina.on("pageerror", lambda error: errores.append(str(error)))
            pagina.on("requestfailed", lambda request: errores.append(request.url))
            pagina.on("response", lambda response: errores.append(response.url) if response.status >= 400 else None)
            pagina.goto(direccion, wait_until="networkidle")
            assert pagina.title() == "Bolívar en Cifras"
            assert pagina.evaluate("document.documentElement.scrollWidth <= innerWidth")
            enlaces = pagina.locator("#cabecera-sitio a[href*='tableros/aprobados/']").evaluate_all(
                "links => [...new Set(links.map(a => a.href))]"
            )
            destinos = {
                (RAIZ_REPOSITORIO / unquote(urlsplit(enlace).path).lstrip("/")).resolve()
                for enlace in enlaces
            }
            assert destinos == set(RAIZ_REPOSITORIO.glob("tableros/aprobados/**/*.html"))
            for enlace in enlaces:
                pagina.goto(enlace, wait_until="networkidle")
                inicio = pagina.locator("#cabecera-sitio a.navhome")
                assert unquote(urlsplit(inicio.evaluate("a => a.href")).path) == "/pagina principal/Bolivar-en-Cifras.html.html"
                inicio.click()
                pagina.wait_for_url(direccion + "#inicio")
            assert not errores, errores
            navegador.close()
    finally:
        servidor.shutdown()
        hilo.join()
        servidor.server_close()
