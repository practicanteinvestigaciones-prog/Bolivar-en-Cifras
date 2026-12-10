"""Verificación visual y funcional de la copia BEC de Demografía."""
import hashlib
import csv
import io
import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parents[3]
HTML = SITE / "tableros/aprobados/sociales/demografia/poblacion.html"
APPROVED = SITE / "tableros/aprobados/sociales/demografia/poblacion.html"
DATA = SITE / "codigo/demografia/kit/datos.json"
MANIFEST = SITE / "codigo/demografia/kit/procedencia.json"
ORIGINAL = SITE / "archivo_versiones/demografia/2026-12-08-aprobacion-kit/fuentes_originales/poblacion_aprobada_antes_kit.html"
CAPTURES = Path(__file__).resolve().parent


def payload(path):
    return re.search(r'<script type="application/json" id="datos">(.*?)</script>', path.read_text(encoding="utf-8"), re.S)[1]


def main():
    original = payload(APPROVED)
    assert payload(HTML) == original == DATA.read_text(encoding="utf-8"), "Los datos embebidos no coinciden"
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert hashlib.sha256(original.encode()).hexdigest() == manifest["sha256_datos"]
    assert hashlib.sha256(APPROVED.read_bytes()).hexdigest() == manifest["sha256_html_generado"]
    assert hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() == manifest["sha256_html_origen"]
    errors, viewports = [], []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width, height in ((1440, 1000), (390, 844)):
            context = browser.new_context(viewport={"width": width, "height": height}, reduced_motion="reduce")
            context.route("https://**/*", lambda route: route.abort())
            page = context.new_page()
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("requestfailed", lambda request: errors.append(request.url))
            page.on("console", lambda message: errors.append(message.text) if message.type == "error" else None)
            page.goto(HTML.as_uri(), wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(250)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"Desborde a {width}px"
            assert page.locator("#cabecera-sitio .marca-cabecera").count() == 1
            assert page.locator(".bec-portada .marca-cabecera").count() == 0
            assert page.locator(".bec-portada h1").inner_text() == "DEMOGRAF\u00cdA"
            assert page.evaluate("document.fonts.check('400 16px IBM Plex Sans')")
            assert page.locator("#anio").count() == page.locator("#sexo").count() == page.locator("#buscar-municipio").count() == 1
            assert page.locator("#fuentes-bec").is_visible()
            assert page.evaluate("BEC.animacion().animation === false")
            assert page.evaluate("Object.values(graficos).every(g => g.getOption().textStyle.fontFamily.includes('IBM Plex Sans'))")
            assert page.evaluate("Object.values(graficos).every(g => g.getOption().animation === false)")
            assert page.locator(".bec-portada svg.paisaje").count() == 1
            assert page.locator(".bec-portada .paisaje .capa").count() >= 4

            # Filters and reset update the existing dashboard's current state.
            page.locator("#anio").select_option("2025")
            page.locator("#sexo").select_option("1")
            assert "2025" in page.locator("#resumen").inner_text()
            assert "mujer" in page.locator("#resumen").inner_text().casefold()
            page.locator("#buscar-municipio").fill("Cartagena")
            page.locator("#buscar-municipio").press("ArrowDown")
            page.locator("#buscar-municipio").press("Enter")
            assert page.locator("#municipio").input_value() == "13001"
            page.locator("#reiniciar").focus()
            page.keyboard.press("Enter")
            assert page.locator("#municipio").input_value() == ""
            assert page.locator("#sexo").input_value() == ""

            # Download preserves the complete filtered series and all municipal map rows.
            with page.expect_download() as pending:
                page.locator("#descargar-csv").click()
            download = pending.value
            csv_path = CAPTURES / "demografia-poblacion-verificacion.csv"
            download.save_as(csv_path)
            rows = list(csv.reader(io.StringIO(csv_path.read_text(encoding="utf-8-sig"))))
            assert rows[0][:5] == ["vista", "tipo_registro", "codigo_divipola", "territorio", "anio"]
            tipos = [row[1] for row in rows[1:]]
            assert tipos.count("poblacion_por_edad") == 42
            assert tipos.count("mapa_indicador") == 230
            assert len(rows) - 1 == 277
            assert {row[4] for row in rows[1:] if row[1] == "poblacion_por_edad"} == {page.locator("#anio").input_value()}
            assert len({row[2] for row in rows[1:] if row[1] == "mapa_indicador"}) == 46
            csv_path.unlink()
            page.screenshot(path=str(CAPTURES / f'poblacion-{width}.png'), full_page=True)
            # A selected municipality/sex/year limits pyramid rows; comparison is explicit.
            page.locator('#anio').select_option('2025')
            page.locator('#sexo').select_option('1')
            page.locator('#buscar-municipio').fill('Cartagena')
            page.locator('#buscar-municipio').press('ArrowDown')
            page.locator('#buscar-municipio').press('Enter')
            page.locator('#comparar-piramide').select_option('2024')
            filtered = page.evaluate('filasCSVCompleta()')
            pyramid = [r for r in filtered[1:] if r[1] == 'poblacion_por_edad']
            assert len(pyramid) == 42
            assert {r[4] for r in pyramid} == {2024, 2025}
            assert all(r[2] == '13001' and r[5] == 'Mujeres' for r in pyramid)
            assert all(r[13] == 2025 for r in filtered[1:])
            assert len([r for r in filtered[1:] if r[1] == 'mapa_indicador']) == 230
            page.locator('#reiniciar').click()
            assert page.locator('.indice-bec').count() == 0

            # The tab navigation, chart tooltips and annual records remain keyboard accessible.
            page.locator("#enlace-vitales").click()
            assert page.evaluate("location.hash") == "#nacimientos-defunciones"
            page.wait_for_timeout(120)
            for chart in ("#serie", "#grafico-vital", "#piramide-mortalidad"):
                page.locator(chart).focus()
                page.keyboard.press("ArrowRight")
                live = page.locator(chart + "-lectura-teclado")
                assert live.inner_text().strip(), f"Tooltip de teclado vac?o en {chart}"
            with page.expect_download() as pending:
                page.locator("#descargar-csv").click()
            vital_path = CAPTURES / "demografia-vitales-verificacion.csv"
            pending.value.save_as(vital_path)
            vital_rows = list(csv.reader(io.StringIO(vital_path.read_text(encoding="utf-8-sig"))))
            vital_types = [row[1] for row in vital_rows[1:]]
            assert {"serie_anual", "mapa_indicador", "mortalidad_por_edad", "causa_edad_conteo"}.issubset(set(vital_types))
            assert len(vital_rows) - 1 == 1073
            cause_rows = [r for r in vital_rows[1:] if r[1].startswith('causa_edad_')]
            assert cause_rows and all(r[15] for r in cause_rows)
            vital_path.unlink()
            first_year = page.locator("#anios-serie button").first
            first_year.focus()
            page.keyboard.press("Enter")
            assert not page.locator("#ficha-serie").is_hidden()
            page.keyboard.press("Escape")
            assert page.locator("#ficha-serie").is_hidden()
            assert page.evaluate("document.activeElement.matches('#anios-serie button')")

            # The shared header dropdown responds to keyboard and Escape.
            menu = page.locator("#nav details.dropdown").first
            page.locator("#nav summary").first.focus()
            page.keyboard.press("Enter")
            assert menu.get_attribute("open") is not None
            page.keyboard.press("Escape")
            assert menu.get_attribute("open") is None
            # Changing width after charts were created must also preserve layout.
            page.set_viewport_size({'width':390 if width == 1440 else 1440,'height':height})
            page.wait_for_timeout(180)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.evaluate("[...document.querySelectorAll('main *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1).map(e=>[e.id,e.className,e.getBoundingClientRect().right]).slice(0,12)")
            page.set_viewport_size({'width':width,'height':height})
            page.wait_for_timeout(180)
            page.mouse.move(0, 0)
            page.evaluate("document.activeElement?.blur()")
            page.evaluate("Object.values(graficos).forEach(g=>g.dispatchAction({type:'hideTip'}))")
            page.wait_for_timeout(400)
            page.evaluate("scrollTo(0,0)")
            page.screenshot(path=str(CAPTURES / f"demografia-{width}.png"), full_page=True)
            viewports.append({"width": width, "height": height, "no_horizontal_overflow": True,
                              "single_header_brand": True, "IBM_Plex_Sans": True,
                              "filters_reset_tabs_keyboard": True, "CSV_all_records": True, "chart_tooltips_keyboard": True, "reduced_motion": True})
            context.close()

        # Motion is enabled for ordinary preferences and sections reveal on entry.
        context = browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="no-preference")
        context.route("https://**/*", lambda route: route.abort())
        page = context.new_page()
        page.goto(HTML.as_uri(), wait_until="networkidle")
        page.wait_for_timeout(200)
        assert page.locator("section.panel.revela").count() >= 1
        assert page.evaluate("BEC.animacion().animation === true")
        assert page.evaluate("getComputedStyle(document.querySelector('.paisaje .ola')).animationName !== 'none'")
        page.evaluate("scrollTo(0,400)")
        page.wait_for_timeout(60)
        assert page.evaluate("document.querySelector('.paisaje .capa').style.transform !== ''")
        page.emulate_media(reduced_motion='reduce')
        page.wait_for_function('Object.values(graficos).every(g=>g.getOption().animation===false)')
        assert page.evaluate('Object.values(graficos).every(g=>g.getOption().animation===false)')
        context.close()
        browser.close()
    assert not errors, f"Errores de consola o recursos: {errors}"
    report = {"resultado": "correcto", "datos_sha256": manifest["sha256_datos"],
              "html_aprobado_coincide_con_generador": True, "errores": errors, "vistas": viewports,
              "paisaje_animado_con_parallax": True, "csv_population_rows": 277, "csv_vital_rows": 1073, "csv_verified": True, "chart_tooltips_keyboard": True,
              "csv_filtered_year_sex_municipality_comparison": True, "csv_cause_codes": True,
              "responsive_after_resize": True, "annual_card_escape_focus": True, "motion_preference_change": True,
              "movimiento_normal": "revelado de secciones y animación de gráficos activo"}
    (CAPTURES / "verificacion.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
