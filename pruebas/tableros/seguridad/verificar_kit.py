"""Prueba visual/funcional de la copia kit de Seguridad.

Ejecutar desde sitio: .venv/Scripts/python.exe pruebas/tableros/seguridad/verificar_kit.py
"""
import hashlib
import json
import re
import csv
import io
from pathlib import Path

from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parents[3]
HTML = SITE / "tableros/para_revision/seguridad_kit/seguridad.html"
APPROVED = SITE / "tableros/aprobados/sociales/seguridad/seguridad.html"
DATA = SITE / "codigo/seguridad/kit/datos.json"
OUT = Path(__file__).resolve().parent / "capturas_kit"


def get_data(path):
    return re.search(r'<script id="datos-seguridad" type="application/json">(.*?)</script>',
                     path.read_text(encoding="utf-8"), re.S)[1]


def main():
    OUT.mkdir(exist_ok=True)
    expected = hashlib.sha256(APPROVED.read_bytes()).hexdigest()
    data = DATA.read_text(encoding="utf-8")
    assert get_data(APPROVED) == data == get_data(HTML), "El bloque JSON debe ser idéntico al aprobado"
    errors, views = [], []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (1440, 390):
            context = browser.new_context(viewport={"width": width, "height": 900}, reduced_motion="reduce")
            page = context.new_page()
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("requestfailed", lambda r: errors.append(r.url))
            page.goto(HTML.as_uri(), wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            assert page.locator(".marca-cabecera").count() == 1
            assert page.locator(".tablero-bec .marca-cabecera, .tablero-bec .bec-marca").count() == 0
            assert page.locator(".tablero-bec h1").inner_text() == "SEGURIDAD"
            assert page.locator(".hero-territorio").inner_text() == "Bolívar"
            assert page.locator(".pestanas a").count() == 3
            assert page.locator(".grafico").count() == 4
            assert page.locator(".kpi").count() == 3
            assert page.evaluate("document.fonts.check('400 16px IBM Plex Sans')")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Desborde horizontal"
            assert not page.locator('link[href$="/bec.css"]').count(), "El kit global no debe alterar la cabecera"
            assert page.locator('link[href$="/estilos_bec.css"]').count() == 1
            if width == 1440:
                fields = page.locator('.filtros .campo').evaluate_all('(els) => els.map(e => Math.round(e.getBoundingClientRect().top))')
                assert len(set(fields)) == 1, "Filtros en una fila cuando caben"
            for action in ('descargar','reiniciar'):
                button = page.locator('#' + action)
                button.focus()
                assert button.locator('.ayuda-accion').is_visible()
                page.keyboard.press('Escape')
                assert not button.locator('.ayuda-accion').is_visible()
                assert button.evaluate("e => getComputedStyle(e).borderRadius") == '100px'
            assert page.evaluate("BEC.animacion().animation === false")
            assert page.evaluate("[...document.querySelectorAll('.grafico')].filter(e=>e.offsetWidth).length === 4")

            # KPI definitions open by keyboard and touch/click. Chart keyboard access announces
            # the same compact Dato clave content used by pointer and touch tooltips.
            ayuda = page.locator(".titulo-ayuda").first
            ayuda.focus()
            assert page.locator(".titulo-ayuda").first.get_attribute("aria-expanded") == "false"
            page.locator(".titulo-ayuda").first.click()
            assert page.locator(".titulo-ayuda").first.get_attribute("aria-expanded") == "true"
            page.locator("#ranking").focus()
            page.keyboard.press("ArrowRight")
            assert "Dato clave" in page.locator("#lectura-grafico").inner_text()
            assert "casos" in page.locator("#lectura-grafico").inner_text()
            tooltip_check = page.evaluate("""() => {
              const make = id => {
                const option = echarts.getInstanceByDom(document.getElementById(id)).getOption();
                const formatter = option.tooltip[0].formatter;
                if (id === 'mapa') return formatter({name: option.series[0].data[0].name});
                if (id === 'ranking') { const d=option.series[0].data[0]; return formatter({name:d.name,value:d.value,data:d}); }
                const d=option.series[0].data[0];
                return formatter({name:option.yAxis[0].data[0],seriesName:option.series[0].name,value:d,dataIndex:0});
              };
              return ['mapa','ranking','edad'].map(id => make(id));
            }""")
            assert all("Dato clave" in html and "Lectura" not in html for html in tooltip_check)
            page.locator("#mapa").focus()
            page.keyboard.press("ArrowRight")
            assert "Dato clave" in page.locator("#lectura-grafico").inner_text()
            page.locator("#historico").focus()
            page.keyboard.press("ArrowRight")
            assert page.locator("#ficha-anio").is_visible()
            assert "dato clave" in page.locator("#ficha-anio").inner_text().lower()

            # Download includes every source observation matching active filters and selected year.
            page.locator("#anio").select_option("2025")
            expected_rows = page.evaluate("""() => {
              const i = datos[delito].casos[2025] || [];
              const mi = municipios.findIndex(([c]) => c === $('municipio').value);
              return i.filter(r => (mi < 0 || r[1] === mi) && ($('genero').value === 'todos' || r[2] === Number($('genero').value)) &&
                ($('arma').value === 'todos' || r[3] === Number($('arma').value))).length;
            }""")
            with page.expect_download() as pending:
                page.locator("#descargar").click()
            downloaded = pending.value
            content = downloaded.path().read_bytes().decode("utf-8-sig")
            rows = list(csv.reader(io.StringIO(content), delimiter=";"))
            assert rows[0] == ["Delito", "Año", "Fecha", "Código municipal", "Municipio", "Género", "Arma o medio", "Grupo de edad", "Cantidad", "Unidad", "Departamento", "Vista", "Indicador", "Periodo inicio", "Periodo fin", "Cobertura"]
            detail = [r for r in rows[1:] if r[11] == 'Detalle del año seleccionado']
            annual = [r for r in rows[1:] if r[11] == 'Histórico anual']
            monthly = [r for r in rows[1:] if r[11] == 'Histórico mensual']
            assert len(detail) == expected_rows
            assert all(row[1] == "2025" for row in detail)
            assert all(row[9] == 'casos' and row[10] == 'Bolívar' for row in rows[1:])
            expected_history = page.evaluate('filasHistorico.map(f => [String(f.anio), f.total, f.meses])')
            assert [(r[1], int(r[8])) for r in annual] == [(a,t) for a,t,_ in expected_history]
            for a,total,months in expected_history:
                assert sum(int(r[8]) for r in monthly if r[1] == a) == total
                assert len([r for r in monthly if r[1] == a]) == sum(v is not None for v in months)
            assert len(rows) > 2, "La descarga contiene el detalle anual, no solo el top del gráfico"
            page.locator("#reiniciar").click()

            # Confirm the independent crime tabs and year filters still change the data.
            page.locator("#enlace-hurtos").click()
            page.wait_for_timeout(100)
            assert page.locator(".pestanas a[aria-current]").get_attribute("href") == "#hurtos"
            assert page.locator(".kpi .valor").first.inner_text() == "4.366"
            page.locator("#anio").select_option("2025")
            assert page.locator(".kpi .valor").first.inner_text() == "7.046"
            page.locator("#reiniciar").click()
            assert page.locator("#anio").input_value() == "2026"
            page.locator("#enlace-homicidios").click()
            page.wait_for_timeout(80)
            assert page.locator(".kpi .valor").first.inner_text() == "390"

            # Keyboard support in the shared navigation and municipal combobox.
            menu = page.locator("#nav details.dropdown").first
            menu.locator("summary").focus()
            page.keyboard.press("Space")
            assert menu.get_attribute("open") is not None
            page.keyboard.press("Escape")
            assert menu.get_attribute("open") is None
            municipio = page.locator("#buscar-municipio")
            municipio.focus()
            municipio.fill("Cartagena")
            page.keyboard.press("ArrowDown")
            page.keyboard.press("Enter")
            assert "Cartagena" in municipio.input_value()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.locator("#reiniciar").click()
            page.locator('#reiniciar').evaluate('e => e.blur()')
            page.mouse.move(0,0)
            page.evaluate("scrollTo(0,0)")
            page.screenshot(path=str(OUT / ("escritorio-1440.png" if width == 1440 else "movil-390.png")), full_page=True)
            views.append({"ancho": width, "sin_desborde": True, "marca_cabecera_unica": True,
                          "fuente_ibm_plex": True, "prefers_reduced_motion": True,
                          "pestañas_y_filtros": "correctos", "navegacion_teclado": "correcta",
                          "tooltips_dato_clave": "mapa, ranking, perfil e histórico accesibles",
                          "csv": "detalle completo del año y filtros vigentes verificado"})
            context.close()
        normal = browser.new_page(viewport={"width": 1440, "height": 900}, reduced_motion="no-preference")
        normal.goto(HTML.as_uri(), wait_until="networkidle")
        motion = normal.evaluate("""() => ({settings:BEC.animacion(), reveal:document.querySelector('section.panel').classList.contains('revela'),
          duration:getComputedStyle(document.querySelector('section.panel')).transitionDuration})""")
        assert motion["settings"]["animationDuration"] == 1000
        assert motion["settings"]["animationDurationUpdate"] == 700
        assert motion["reveal"] and "0.7s" in motion["duration"]
        normal.emulate_media(reduced_motion='reduce')
        normal.wait_for_function('Object.values(charts).every(c => c.getOption().animation === false)')
        normal.set_viewport_size({'width':390,'height':900})
        normal.wait_for_timeout(250)
        assert normal.evaluate('document.documentElement.scrollWidth <= innerWidth')
        normal.set_viewport_size({'width':1000,'height':900})
        normal.wait_for_timeout(250)
        assert normal.locator('.grilla').evaluate("e => getComputedStyle(e).gridTemplateColumns.split(' ').length") == 1
        downloads_checked = 0
        for crime in ('homicidios','hurtos','extorsiones'):
            normal.locator('#enlace-' + crime).click()
            for year in normal.locator('#anio option').evaluate_all('els => els.map(e=>e.value)'):
                normal.locator('#anio').select_option(year)
                expected_detail = normal.evaluate('datos[delito].casos[Number($("anio").value)]')
                with normal.expect_download() as pending:
                    normal.locator('#descargar').press('Enter')
                export = list(csv.DictReader(io.StringIO(pending.value.path().read_bytes().decode('utf-8-sig')), delimiter=';'))
                detail = [r for r in export if r['Vista'] == 'Detalle del año seleccionado']
                assert len(detail) == len(expected_detail)
                assert sum(int(r['Cantidad']) for r in detail) == sum(r[5] for r in expected_detail)
                assert all(r['Año'] == year for r in detail)
                assert all(r['Delito'].lower() == crime for r in export)
                downloads_checked += 1
            # Compound filters: municipality, gender and weapon must all affect both views.
            normal.evaluate('''() => {
              const r=datos[delito].casos[Number($('anio').value)][0];
              $('municipio').value=municipios[r[1]][0]; $('genero').value=String(r[2]);
              $('arma').value=String(r[3]); actualizar();
            }''')
            expected_detail = normal.evaluate('''() => datos[delito].casos[Number($('anio').value)].filter(r => municipios[r[1]][0] === $('municipio').value && String(r[2]) === $('genero').value && String(r[3]) === $('arma').value)''')
            expected_history = normal.evaluate('filasHistorico.map(f=>[f.anio,f.total])')
            with normal.expect_download() as pending:
                normal.locator('#descargar').press('Enter')
            export = list(csv.DictReader(io.StringIO(pending.value.path().read_bytes().decode('utf-8-sig')), delimiter=';'))
            detail = [r for r in export if r['Vista'] == 'Detalle del año seleccionado']
            assert len(detail) == len(expected_detail)
            assert sum(int(r['Cantidad']) for r in detail) == sum(r[5] for r in expected_detail)
            assert [(int(r['Año']),int(r['Cantidad'])) for r in export if r['Vista']=='Histórico anual'] == [tuple(r) for r in expected_history]
            downloads_checked += 1
            normal.locator('#reiniciar').click()
        normal.close()
        browser.close()
    assert not errors, errors
    assert hashlib.sha256(APPROVED.read_bytes()).hexdigest() == expected, "No se esperaba modificar el HTML aprobado"
    report = {"resultado": "correcto", "sha256_datos": hashlib.sha256(data.encode()).hexdigest(),
              "html_aprobado_intacto": True, "animacion_normal": "entrada 1000ms; actualizacion 700ms; revelado 700ms",
              "errores": errors, "vistas": views, "descargas_csv_verificadas": downloads_checked}
    (OUT / "verificacion.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
