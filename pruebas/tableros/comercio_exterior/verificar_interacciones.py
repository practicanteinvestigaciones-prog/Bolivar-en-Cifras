"""Casos táctiles, ayudas y filtros sin observaciones en la revisión BEC."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / 'revision_20261208'
HTML = SITE / 'tableros/aprobados/comercio_exterior/comercio_exterior/comercio_exterior.html'


def main():
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={'width':390,'height':844},has_touch=True,reduced_motion='reduce')
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(HTML.as_uri());page.wait_for_function('!!chProd')
        for selector in [".map-tab[data-flow='imp']",".product-tab[data-product-flow='imp']",".tab[data-f='imp']"]:
            page.locator(selector).tap()
            assert page.get_attribute(selector,'aria-selected')=='true'
        page.locator('#rank summary').first.tap()
        assert page.locator('#rank details').first.get_attribute('open') is not None
        page.locator('#rank summary').first.tap()
        page.locator('.kpi-def summary').first.tap()
        assert page.locator('.kpi-def').first.get_attribute('open') is not None
        page.keyboard.press('Escape')
        assert page.locator('.kpi-def').first.get_attribute('open') is None
        page.locator('#mapaComercio').focus();page.keyboard.press('Home');page.wait_for_timeout(100)
        assert 'registra' in page.inner_text('#datoMapa')
        # Sparse filters must display no denominator instead of a false 0 percent.
        pair = page.evaluate('''() => {
          S.y=2025;S.m=null;S.d=null;
          for(let p=0;p<D.productos.length;p++)for(let c=0;c<5;c++){
            S.p=p;S.c=c;if(!total('imp',S.y)&&!total('exp',S.y)){render();return {p,c};}
          }
          throw Error('No se encontró un caso vacío');
        }''')
        assert page.locator('#kpis .kpi').nth(3).inner_text().find('No calculable')>=0
        assert page.locator('#rank').inner_text()=='Sin datos'
        assert 'No hay productos' in page.inner_text('#datoProductos')
        page.locator('#limpiar').tap()
        assert page.input_value('#fAnio')=='2025'
        assert all(page.input_value(s)=='' for s in ['#fMes','#fProd','#fPais','#fAduana'])
        page.evaluate("Object.assign(S,{tab:'exp',mapFlow:'exp',productFlow:'exp'});render();scrollTo(0,0);document.activeElement.blur()")
        page.wait_for_timeout(150)
        page.screenshot(path=str(OUT/'movil-tactil.png'),full_page=True)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errors,errors
        browser.close()
    result = {'resultado':'correcto','ancho':390,'pestanas_tactiles':True,'ayudas_tactiles_y_escape':True,
              'mapa_por_teclado':True,'filtros_sin_observaciones':pair,'cobertura_sin_denominador':True,
              'restablecer_conserva_anio':True,'errores':errors}
    (OUT/'interacciones.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=True))


if __name__=='__main__':
    main()
