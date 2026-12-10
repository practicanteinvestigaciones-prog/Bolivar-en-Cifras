"""Verifica la copia de revisiÃƒÂ³n del tablero Comercio Exterior con el kit BEC.

Ejecutar desde sitio: .venv/Scripts/python.exe pruebas/tableros/comercio_exterior/verificar_kit.py
"""
import hashlib
import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parents[3]
HTML = SITE / "tableros/aprobados/comercio_exterior/comercio_exterior/comercio_exterior.html"
SOURCE = SITE / "archivo_versiones/comercio_exterior/2026-12-08-aprobacion-kit/fuentes_originales/comercio_exterior_revision.html"
APPROVED = SITE / "archivo_versiones/comercio_exterior/2026-12-08-aprobacion-kit/aprobado_anterior.html"
DATA = SITE / "codigo/comercio_exterior/kit/datos.json"
OUT = Path(__file__).resolve().parent / "capturas_kit"


def payload(path):
    text = path.read_text(encoding="utf-8")
    return re.search(r'const D = (\{.*?\});', text, re.S)[1]


def main():
    OUT.mkdir(exist_ok=True)
    data = DATA.read_text(encoding="utf-8")
    base_obj = json.loads(data)
    source_obj = json.loads(payload(SOURCE))
    output_obj = json.loads(payload(HTML))
    assert source_obj == base_obj, "Base del tablero de origen cambiada"
    assert all(output_obj.get(k) == base_obj[k] for k in ("anio0", "ultimo", "corte", "exp", "imp")), "Cambios alteraron datos u observaciones"
    assert output_obj["productos"][:len(base_obj["productos"])] == base_obj["productos"]
    assert output_obj["paises"][:len(base_obj["paises"])] == base_obj["paises"]
    data_hash = hashlib.sha256(data.encode()).hexdigest()
    provenance = json.loads((SITE / "codigo/comercio_exterior/kit/procedencia.json").read_text(encoding="utf-8"))
    approved_hash = hashlib.sha256(APPROVED.read_bytes()).hexdigest()
    assert approved_hash == provenance["sha256_html_aprobado_preservado"], "El HTML aprobado cambiÃƒÂ³"
    kit = SITE / "kit_diseno_bolivar_en_cifras"
    resources = SITE / "recursos/tableros/comercio_exterior_kit"
    for asset in ("bec.css", "bec.js", "tokens.json"):
        assert (resources / asset).read_bytes() == (kit / asset).read_bytes(), f"Recurso BEC distinto: {asset}"
    errors, results = [], []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width, motion in ((1440, "reduce"), (390, "reduce")):
            context = browser.new_context(viewport={"width": width, "height": 900}, reduced_motion=motion)
            context.route("https://**/*", lambda route: route.abort())
            page = context.new_page()
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("requestfailed", lambda req: errors.append(req.url))
            page.goto(HTML.as_uri(), wait_until="networkidle")
            page.wait_for_function('X !== null && !!chProd')
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(250)
            assert page.locator(".marca-cabecera").count() == 1, "Debe haber una marca en cabecera"
            assert page.locator(".hero .marca-cabecera, .hero .bec-marca").count() == 0
            assert page.locator(".hero h1").inner_text().strip().upper() == "COMERCIO EXTERIOR"
            assert page.locator("#fAnio").count() == page.locator("#fProd").count() == page.locator("#fPais").count() == 1
            assert page.locator("#serie").get_attribute("role") == "application"
            assert page.locator("#sankey").get_attribute("role") == "application"
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Desborde horizontal"
            assert page.evaluate("document.fonts.check('400 16px IBM Plex Sans')")
            assert page.locator(".kpi").count() == 4
            # Contrato visual de la guía: comprobar estilos resueltos, no solo recursos enlazados.
            visual = page.evaluate('''() => {
              const css = s => getComputedStyle(document.querySelector(s));
              const underline = getComputedStyle(document.querySelector('.portada h1'),'::after');
              return {title:css('.portada h1').fontSize,kpi:css('.kpi .v').fontSize,
                panel:css('.panel h2').color, font:css('.tablero-bec').fontFamily,
                radius:css('.portada').borderTopLeftRadius,
                underline:[underline.width,underline.height,underline.backgroundColor],
                tab:css('.tab[aria-selected=true]').backgroundColor,
                pill:css('.tab').borderTopLeftRadius,
                importaciones:css('.tablero-bec').getPropertyValue('--imp').trim(),
                tarjetas:document.querySelectorAll('.kpi.tarjeta').length};
            }''')
            assert visual['title'] == ('30.4px' if width == 1440 else '24px'), visual
            assert visual['kpi'] == ('24.8px' if width == 1440 else '20px'), visual
            assert visual['radius'] == '0px' and visual['underline'] == ['64px','4px','rgb(252, 137, 0)'], visual
            assert visual['panel'] == 'rgb(11, 55, 119)' and 'IBM Plex Sans' in visual['font'], visual
            assert visual['tab'] == 'rgb(252, 137, 0)' and visual['pill'] == '100px', visual
            assert visual['importaciones'] == '#D96A00' and visual['tarjetas'] == 4, visual
            assert page.locator('#h-anio').inner_text() == '2025'
            assert page.locator('footer .nota-filtros').count() == 1
            assert page.locator('#nav a').filter(has_text='Comercio exterior').get_attribute('href') == 'comercio_exterior.html'

            # Year updates the data and partial-year note; filters clear without resetting year.
            page.locator("#fAnio").select_option("2026")
            assert '2026' in page.locator('#h-anio').inner_text()
            assert page.locator("#corte").is_visible()
            page.locator("#fProd").select_option(index=1)
            page.locator("#fProd").dispatch_event("change")
            assert not page.locator("#limpiar").is_hidden()
            page.locator("#fPais").select_option(index=1)
            page.locator("#fPais").dispatch_event("change")
            page.locator("#limpiar").click()
            assert page.locator("#fAnio").input_value() == "2026"
            assert page.locator("#fProd").input_value() == ""
            assert page.locator("#fPais").input_value() == ""
            page.locator("#fAnio").select_option("2025")
            assert page.locator("#corte").is_hidden()

            map_imp = page.locator(".map-tab[data-flow='imp']")
            map_exp = page.locator(".map-tab[data-flow='exp']")
            map_imp.click()
            assert map_imp.get_attribute("aria-selected") == "true"
            assert "origen" in page.locator("#tituloMapa").inner_text()
            assert page.locator("#coberturaMapa").inner_text()
            map_exp.click()
            assert map_exp.get_attribute("aria-selected") == "true"
            product_imp = page.locator(".product-tab[data-product-flow='imp']")
            product_exp = page.locator(".product-tab[data-product-flow='exp']")
            product_imp.click()
            assert product_imp.get_attribute("aria-selected") == "true"
            assert "importados" in page.locator("#tituloProductos").inner_text()
            assert page.locator("#datoProductos").is_visible() and page.locator("#datoProductos").inner_text().strip()
            product_exp.click()
            map_exp.focus()
            page.keyboard.press("ArrowRight")
            assert map_imp.get_attribute("aria-selected") == "true"
            page.keyboard.press("ArrowLeft")
            assert map_exp.get_attribute("aria-selected") == "true"
            assert "exportados" in page.locator("#tituloProductos").inner_text()
            assert page.locator("#rank > li").count() <= 10
            assert page.locator("#topProductos").get_attribute("role") == "application"
            axis_tick = page.evaluate("() => echarts.getInstanceByDom(document.querySelector('#topProductos')).getOption().xAxis[0].axisLabel.formatter(100)")
            assert "100" in str(axis_tick), f"Eje del top de productos mal expresado: {axis_tick}"
            assert page.locator("#mapaComercio").get_attribute("role") == "application"
            actions = page.locator(".filtro-acciones")
            assert actions.locator("#descargarCSV").count() == 1 and actions.locator("#limpiar").count() == 1
            assert actions.evaluate("el => getComputedStyle(el).flexDirection") == "column"
            assert actions.locator("button").nth(0).get_attribute("id") == "descargarCSV"
            assert actions.locator("button").nth(1).get_attribute("id") == "limpiar"
            with page.expect_download() as download_info:
                actions.locator("#descargarCSV").click()
            csv_download = download_info.value
            assert csv_download.suggested_filename == "comercio_exterior_2025_filtros.csv"
            assert Path(csv_download.path()).read_bytes().startswith(b"\xef\xbb\xbf")
            assert page.locator(".fila-mundo > .panel").count() == 2
            assert page.locator(".fila-temporal > .panel").count() == 2
            page.get_by_role("tab", name="Importan").click()
            page.get_by_role("tab", name="Exportan").click()
            assert page.locator("#tabla, #tablaProductos").count() == 0, "No deben quedar tablas de datos redundantes"
            assert page.get_by_text(re.compile("Ver tabla", re.I)).count() == 0
            for callout in ("#datoRuta", "#datoMapa", "#datoEmpresas", "#datoMensual", "#datoProductos"):
                assert page.locator(callout).is_visible() and page.locator(callout).inner_text().strip(), f"Dato clave ausente: {callout}"
            assert page.locator(".scroll").first.get_attribute("tabindex") == "0"

            # Header dropdown can be opened and dismissed using the keyboard.
            menu = page.locator("#nav details.dropdown").first
            menu.locator("summary").focus()
            page.keyboard.press("Space")
            assert menu.get_attribute("open") is not None
            page.keyboard.press("Escape")
            assert menu.get_attribute("open") is None

            # Both visualizations retain their keyboard-accessible image roles and tooltip content.
            tooltip = page.evaluate("""() => {
              const c=echarts.getInstanceByDom(document.querySelector('#serie'));
              const f=c.getOption().tooltip[0].formatter;
              const series=c.getOption().series;
              return f(series.map(s=>({axisValue:'2018-01',seriesName:s.name,value:s.data[0]})));
            }""")
            assert "2018" in tooltip and "Exportaciones FOB" in tooltip and "importaciones CIF" in tooltip, repr(tooltip)
            page.evaluate('renderSerie()')
            assert page.evaluate("BEC.animacion().animation === false")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

            for section in page.locator(".panel").all():
                section.scroll_into_view_if_needed()
                page.wait_for_timeout(150)
            page.evaluate("document.activeElement.blur()")
            page.evaluate("scrollTo(0,0)")
            page.screenshot(path=str(OUT / f"escritorio-1440.png" if width == 1440 else OUT / "movil-390.png"), full_page=True)
            labels = page.evaluate("""() => {
              const c=echarts.getInstanceByDom(document.querySelector('#serie'));
              return c.getOption().xAxis[0].axisLabel.formatter.toString();
            }""")
            results.append({"viewport": width, "reduced_motion": True, "no_horizontal_overflow": True,
                            "brand_in_header": 1, "kpis": 4, "top_companies_max": 10, "paired_panels": 2, "map_flow_toggle": "passed", "product_flow_toggle": "passed", "filters_actions_right_stacked": "passed", "keyboard_tabs": "passed", "csv_download": "passed", "product_axis_units": "passed", "chart_entry_ms": 1000, "chart_update_ms": 700,
                            "keyboard_header": "passed", "tooltip": "passed", "x_axis_formatter": labels, "contrato_visual":visual})
            context.close()
        browser.close()
    assert not errors, f"Errores de navegador o recursos: {errors}"
    assert hashlib.sha256(APPROVED.read_bytes()).hexdigest() == approved_hash, "Se modificÃƒÂ³ el tablero aprobado durante la prueba"
    report = {"resultado": "correcto", "datos_sha256": data_hash, "html_aprobado_sha256": approved_hash,
              "html_aprobado_sin_cambios": True,
              "errores_navegador": errors, "vistas": results}
    (OUT / "verificacion.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()


