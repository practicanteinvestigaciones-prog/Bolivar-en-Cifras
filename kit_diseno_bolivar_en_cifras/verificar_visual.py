from pathlib import Path
import json,re
from playwright.sync_api import sync_playwright

O=Path(__file__).resolve().parent
results=[]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for name,width,height,reduced in [('escritorio',1440,1000,'no-preference'),('movil',390,844,'no-preference'),('movimiento_reducido',1440,1000,'reduce')]:
        context=browser.new_context(viewport={'width':width,'height':height},reduced_motion=reduced,offline=True)
        page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((O/'plantilla.html').as_uri());page.wait_for_timeout(1300)
        page.evaluate('document.fonts.ready');page.locator('#graficos').scroll_into_view_if_needed();page.wait_for_timeout(1400)
        assert page.evaluate("echarts.getInstanceByDom(document.getElementById('g-barras')).getOption().series[0].data.length")==4
        page.locator('#animar').scroll_into_view_if_needed()
        page.locator('#animar').click();page.locator('#animar').click();page.wait_for_timeout(1100)
        assert page.locator('#contador').inner_text() in ['920','1.280']
        if reduced=='reduce':assert page.evaluate("echarts.getInstanceByDom(document.getElementById('g-barras')).getOption().animation") is False
        for panel in page.locator('section.panel').all():panel.scroll_into_view_if_needed();page.wait_for_timeout(750)
        page.evaluate('scrollTo(0,0)');page.wait_for_timeout(400)
        metrics=page.evaluate("""() => ({width:innerWidth,bodyWidth:document.documentElement.scrollWidth,font:getComputedStyle(document.querySelector('.tablero-bec')).fontFamily,fontLoaded:document.fonts.check('400 16px "IBM Plex Sans"'),brand:getComputedStyle(document.querySelector('.tablero-bec')).getPropertyValue('--brand').trim(),heroTitleAlign:getComputedStyle(document.querySelector('.portada h1')).textAlign,heroTitleTransform:getComputedStyle(document.querySelector('.portada h1')).textTransform,heroWidth:document.querySelector('.portada .hero').getBoundingClientRect().width,panels:[...document.querySelectorAll('section.panel')].every(p=>getComputedStyle(p).opacity==='1')})""")
        assert page.locator('#cabecera-sitio .marca-cabecera').count()==1
        assert page.locator('.tablero-bec header .marca').count()==0
        actions=page.locator('.filtros .accion-filtro')
        assert actions.count()==2
        assert actions.nth(0).get_attribute('aria-label')=='Descargar CSV'
        assert actions.nth(1).get_attribute('aria-label')=='Restablecer filtros'
        assert actions.nth(0).bounding_box()['x'] < actions.nth(1).bounding_box()['x']
        assert all(actions.nth(i).bounding_box()['width']==32 for i in range(2))
        assert metrics['bodyWidth']<=width,(name,metrics)
        if name=='escritorio':
            page.locator('#territorio').select_option(label='Tu territorio')
            page.locator('#periodo').select_option(label='Ejemplo B')
            page.locator('#restablecerFiltros').click()
            assert page.locator('#territorio').input_value()=='Bolívar'
            assert page.locator('#periodo').input_value()=='Ejemplo A'
            with page.expect_download() as info: page.locator('#descargarCsv').click()
            dl=info.value; payload=Path(dl.path()).read_bytes()
            assert dl.suggested_filename=='ejemplo-kit-datos-ficticios.csv'
            assert payload.startswith(b'\xef\xbb\xbf') and b'\"Indicador\";\"Territorio\";\"Periodo\";\"Valor\";\"Unidad\"' in payload
            assert payload.count(b'\r\n')==6
        assert metrics['fontLoaded'] and metrics['brand']=='#0B3777'
        assert metrics['heroTitleAlign']=='left' and metrics['heroTitleTransform']=='uppercase'
        assert metrics['heroWidth']>width*.75,(name,metrics)
        assert metrics['panels'] and not errors,(name,errors)
        page.screenshot(path=str(O/f'vista_{name}.png'),full_page=True)
        results.append({'modo':name,'errores_js':errors,**metrics})
        context.close()
    browser.close()
(O/'validacion_visual.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),'utf-8')
print(json.dumps(results,ensure_ascii=False,indent=2))
