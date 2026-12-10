"""Comprueba las lecturas visibles y su respuesta a selección y cambio de tamaño."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
report = {'errores': [], 'vistas': []}
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={'width':1440,'height':1000}, reduced_motion='reduce')
    page.on('pageerror', lambda e: report['errores'].append(str(e)))
    page.goto((SITE / 'tableros/aprobados/sociales/demografia/poblacion.html').as_uri())
    page.wait_for_function("document.querySelector('#clave-piramide').textContent.length>0")
    # Comparar con un aprobado evita validar solo que existan las clases del kit.
    reference = browser.new_page(viewport={'width':1440,'height':1000}, reduced_motion='reduce')
    reference.goto((SITE / 'tableros/aprobados/sociales/mercado_laboral/mercado_laboral_v3.html').as_uri())
    visual = '''selectors=>selectors.map(selector=>{const el=document.querySelector(selector),c=getComputedStyle(el);return {fondo:c.backgroundColor,radio:c.borderRadius,borde:c.borderWidth,familia:c.fontFamily,tamano:c.fontSize,peso:c.fontWeight,padding:c.padding}})'''
    esperado = reference.evaluate(visual, ['.tarjeta','.tarjeta .et','.tarjeta .v','section.panel','section.panel h2'])
    actual = page.evaluate(visual, ['.kpi','.kpi h2','.kpi .valor','section.panel','section.panel h2'])
    # Textos y número de indicadores varían por tema; estos estilos son compartidos.
    for i in [0,3]:
        for k in ['fondo','radio','borde','padding']:
            assert actual[i][k] == esperado[i][k], (i,k,actual[i],esperado[i])
    for i in [1,2,4]:
        for k in ['familia','tamano','peso']:
            assert actual[i][k] == esperado[i][k], (i,k,actual[i],esperado[i])
    assert page.locator('.bec-portada').bounding_box()['width']==1440
    assert page.locator('.indice-bec').count()==0
    assert page.locator('.bec-portada .territorio').count()==0
    report['comparacion_mercado_laboral']={'tarjetas_paneles_tipografia':'coinciden','navegacion_lateral_demografia':False,'portada_ancho_completo':True}
    reference.close()
    for tab in ['poblacion','vitales']:
        page.locator('#enlace-'+tab).click()
        page.wait_for_timeout(100)
        ids = ['clave-piramide','clave-mapa-poblacion'] if tab=='poblacion' else ['clave-serie','clave-mapa-vital','clave-mortalidad','clave-causas']
        for width in [1440,390,320,1440]:
            page.set_viewport_size({'width':width,'height':1000})
            page.wait_for_timeout(220)
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), (tab,width)
            csv=page.locator('#descargar-csv').bounding_box()
            reset=page.locator('#reiniciar').bounding_box()
            campos=page.locator('.filtros-demografia').bounding_box()
            assert abs(csv['x']-reset['x'])<1 and csv['y']+csv['height']<reset['y']
            assert csv['x']>=campos['x']+campos['width']
            for id_ in ids:
                el=page.locator('#'+id_)
                assert el.is_visible() and el.inner_text().strip(), id_
                assert el.get_attribute('role')=='status', id_
            report['vistas'].append({'seccion':tab,'ancho':width,'lecturas':{id_:page.locator('#'+id_).inner_text() for id_ in ids}})
            if width in [1440,390]:
                page.screenshot(path=str(OUT / f'presentacion_{tab}_{width}.png'), full_page=True)
        page.select_option('#anio','2025')
        page.select_option('#sexo','1')
        page.locator('#buscar-municipio').fill('Cartagena')
        page.locator('#buscar-municipio').press('ArrowDown')
        page.locator('#buscar-municipio').press('Enter')
        page.wait_for_timeout(80)
        mapid='clave-mapa-poblacion' if tab=='poblacion' else 'clave-mapa-vital'
        t=page.locator('#'+mapid).inner_text()
        assert 'Cartagena' not in t and '2025' not in t and 'Mujeres' not in t, t
        selector='#boton-mapa-envejecimiento' if tab=='poblacion' else '#boton-vital-def'
        anterior=page.locator('#'+mapid).inner_text()
        page.locator(selector).click()
        assert page.locator('#'+mapid).inner_text()!=anterior
        page.locator('#reiniciar').click()
    assert not report['errores'], report['errores']
    browser.close()
(OUT / 'presentacion_20261208.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('Lecturas y filtros de ambas secciones; sin errores ni desbordamiento entre 320 y 1440 px.')
