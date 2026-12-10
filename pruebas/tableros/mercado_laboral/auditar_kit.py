"""Verificación de la nueva copia; conserva la entrega y el aprobado."""
import csv
import hashlib
import io
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

SITIO = Path(__file__).resolve().parents[3]
SALIDA = SITIO / 'tableros/aprobados/sociales/mercado_laboral'
OUT = SITIO / 'pruebas/tableros/mercado_laboral/evidencia_kit'
OUT.mkdir(parents=True, exist_ok=True)
informe = {'errores': [], 'pantallas': [], 'csv': []}
procedencia = json.loads((SALIDA / 'procedencia.json').read_text(encoding='utf-8'))
for nombre, huella in procedencia['protegidos'].items():
    assert hashlib.sha256((SITIO / nombre).read_bytes()).hexdigest() == huella, nombre
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={'width':1440,'height':1000}, reduced_motion='reduce')
    page.on('pageerror', lambda e: informe['errores'].append(str(e)))
    page.goto((SALIDA / 'mercado_laboral_v3.html').as_uri())
    page.wait_for_function('Object.keys(charts).length===12')
    source = browser.new_page()
    source.goto((SITIO / 'archivo_versiones/mercado_laboral/2026-12-08-aprobacion-kit/fuentes_originales/mercado_laboral_v3c.html').as_uri())
    source.wait_for_function("typeof D !== 'undefined'")
    assert page.evaluate('JSON.stringify(D)') == source.evaluate('JSON.stringify(D)')
    source.close()
    assert page.locator('#cabecera-sitio .marca-cabecera').count() == 1
    assert page.locator('.tablero-bec .marca,.marca-die').count() == 0
    informe['filtros'] = page.evaluate('''async()=>{
      let n=0; const issues=[];
      for(const [d] of dptos)for(const a of anios)for(const s of ['total','mujer','hombre']) {
        $('f-dpto').value=d;$('f-anio').value=a;$('f-sexo').value=s;
        $('f-sexo').dispatchEvent(new Event('change'));
        for(const [id,c] of Object.entries(charts))if(!c.getOption())issues.push(id);
        n++;if(n%12===0)await new Promise(r=>setTimeout(r,0));
      }return {combinaciones:n,hallazgos:issues};
    }''')
    page.locator('#bec-reset').click()
    assert page.evaluate('st()') == {'d':'13','a':2025,'s':'total'}
    for d,a,s in [('13','2025','total'),('05','2022','mujer')]:
        page.select_option('#f-dpto',d)
        page.select_option('#f-anio',a)
        page.select_option('#f-sexo',s)
        with page.expect_download() as dl:
            page.locator('#bec-csv').click()
        filas = list(csv.DictReader(io.StringIO(Path(dl.value.path()).read_text(encoding='utf-8-sig')), delimiter=';'))
        assert filas and all(r['unidad'] and (r['cod_divipola']==d or r['vista']=='Comparación departamental') for r in filas)
        indices = [r for r in filas if r['dimension']=='indicador' and r['vista']!='Comparación departamental']
        esperados = page.evaluate('D.indicadores.filter(r=>r.d===st().d&&r.s===st().s)')
        assert len(indices)==len(esperados)
        for row,r in zip(indices,esperados):
            assert float(row['valor'].replace(',','.'))==r['est']
            assert int(row['periodo'])==r['a']
        assert any(r['vista']=='Perfiles calculadora' for r in filas)
        assert not any(r['valor'] for r in filas if r['vista']=='Perfiles calculadora' and r['calidad']=='no publicar')
        informe['csv'].append({'departamento':d,'año':a,'sexo':s,'filas':len(filas),'indicadores_cotejados':len(indices)})
    page.locator('#bec-reset').click()
    for width in [1440,1024,768,390,320,1440]:
        page.set_viewport_size({'width':width,'height':1000})
        page.wait_for_timeout(450)
        vista = page.evaluate('''()=>({ancho:innerWidth,pagina:document.documentElement.scrollWidth,
          graficos:Object.entries(charts).map(([id,c])=>({id,ancho:c.getWidth(),contenedor:$(id).clientWidth}))})''')
        informe['pantallas'].append(vista)
        assert vista['pagina']<=width, vista
        assert all(abs(c['ancho']-c['contenedor'])<=1 for c in vista['graficos']), vista
        page.screenshot(path=str(OUT/f'tablero_{width}.png'),full_page=True)
    page.emulate_media(reduced_motion='no-preference')
    page.wait_for_timeout(1100)
    page.emulate_media(reduced_motion='reduce')
    assert page.evaluate('Object.values(charts).every(c=>c.getOption().animation===false)')
    browser.close()
(OUT / 'informe.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2),encoding='utf-8')
assert not informe['errores'], informe['errores']
assert not informe['filtros']['hallazgos']
print(json.dumps(informe,ensure_ascii=False))
