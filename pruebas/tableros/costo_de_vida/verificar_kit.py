"""Datos preservados, controles, CSV completo, interacción y contrato visual BEC."""
import csv
import hashlib
import io
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit
from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / 'evidencia_kit'
HTML = SITE / 'tableros/aprobados/economicos/costo_de_vida/costo_de_vida.html'
SOURCE = SITE / 'archivo_versiones/costo_de_vida/2026-12-08-aprobacion-kit/fuentes_originales/v7_original/precios_7.html'


def payload(p):
    return re.search(r'const D = (\{[^\n]+\});', p.read_text('utf-8')).group(1)


def main():
    OUT.mkdir(exist_ok=True)
    assert payload(HTML) == payload(SOURCE)
    original_hash = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    manifest = json.loads((SITE/'codigo/costo_de_vida/kit/procedencia.json').read_text('utf-8'))
    assert original_hash == manifest['sha256_origen']
    report = {'json_identico':True,'vistas':[],'csv':[]}
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        context = browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce',accept_downloads=True)
        context.route('https://**/*',lambda r:r.abort())
        page = context.new_page()
        page.on('pageerror',lambda e:errors.append(e.stack))
        page.on('requestfailed',lambda r:errors.append(r.url))
        page.goto(HTML.as_uri(),wait_until='networkidle')
        page.wait_for_function('typeof chB !== "undefined" && !!chB')
        for href in page.locator('a[href],script[src],link[href]').evaluate_all('els=>els.map(e=>e.href||e.src)'):
            parsed=urlsplit(href)
            if parsed.scheme=='file':assert Path(unquote(parsed.path).lstrip('/')).exists(),href
        assert page.locator('#cabecera-sitio').count()==1
        assert page.locator('.portada h1').inner_text()=='COSTO DE VIDA'
        assert page.evaluate("getComputedStyle(document.querySelector('.kpi .v')).fontFamily.includes('IBM Plex Sans')")
        assert '5,94' in page.inner_text('#kpis .kpi:first-child .v')
        # All territories and products, one render per selection, without fetching external data.
        checks = page.evaluate('''() => {
          let count=0;
          for(let c=0;c<D.ciudades.length;c++){S.c=c;S.tema='ipc';render();if(!document.querySelector('#kpis').textContent.trim())throw Error('Sin KPI');count++;}
          S.c=CI;
          for(let y=A0;y<=UY;y++){S.y=y;S.m=y===UY?UM:12;render();for(const dv of ['info','casc','heat']){S.dv=dv;render();count++;}}
          S.tema='baz';
          for(const [id]of D.articulos){S.prod=id;render();count++;}
          S.tema='agro';
          for(const dep of Object.keys(D.deptos)){S.dep=dep;S.yb=null;render();for(const y of aniosB()){S.yb=y;render();count++;}}
          restablecer();S.tema='ipc';render();return count;
        }''')
        report['selecciones_renderizadas']=checks
        for tema in ['ipc','baz','agro']:
            page.click('#tab-'+tema)
            page.wait_for_timeout(100)
            assert page.evaluate("getComputedStyle(document.querySelector('.paisaje-agro')).display !== 'none'") == (tema=='agro'),tema
            expected = page.evaluate('filasCsvKit()')
            # Independently reconcile exports with embedded observations and period/territory filters.
            page.evaluate('''() => {
              const rows=filasCsvKit(), near=(a,b)=>Math.abs(a-b)<.00001;
              if(S.tema==='ipc'){
                const data=rows.filter(r=>r[0]==='Divisiones históricas');
                if(data.length!==12*NM*2)throw Error('Detalle divisiones incompleto');
                for(const r of data){const [y,m]=r[2].split('-').map(Number), d=DIVC.indexOf(r[4]);const v=(r[6]==='Contribución'?D.con:D.var)[S.c][d][ix(y,m)]??null;if(r[7]!==v)throw Error('Divisiones no concilian');}
              }else if(S.tema==='baz'){
                const data=rows.filter(r=>r[0]==='Abastecimiento histórico');
                if(data.length!==D.abast.length)throw Error('Abastecimiento incompleto');
                data.forEach((r,i)=>{if(r[7]!==null&&!near(r[7],D.abast[i]))throw Error('Abastecimiento no concilia');});
                const dataP=rows.filter(r=>r[0]==='Serie histórica de precios'&&r[6]==='Promedio');
                dataP.forEach((r,i)=>{if(r[7]!== (D.precios[S.prod][0][i]??null))throw Error('Precio no concilia');});
              }else{
                const data=rows.filter(r=>r[0]==='Detalle agrícola del año');
                const source=D.agro.filter(r=>r[0]===S.yb&&r[1].startsWith(S.dep));
                if(data.length!==source.length*3)throw Error('Detalle municipal incompleto');
                const expected=source.reduce((s,r)=>s+(r[3]||0),0),actual=data.filter(r=>r[6]==='Área sembrada').reduce((s,r)=>s+(r[7]||0),0);
                if(!near(expected,actual)||!near(actual,agroResumen(S.dep,S.yb).sem))throw Error('Área no concilia');
                const pec=rows.filter(r=>r[0]==='Detalle pecuario histórico');
                if(pec.length!==D.pecuario.filter(r=>r[1].startsWith(S.dep)).length)throw Error('Pecuario incompleto');
              }
            }''')
            with page.expect_download() as download:page.click('#descargarKit')
            content=Path(download.value.path()).read_bytes()
            assert content.startswith(b'\xef\xbb\xbf')
            rows=list(csv.reader(io.StringIO(content.decode('utf-8-sig')),delimiter=';'))
            assert len(rows)-1==len(expected)
            assert all(len(r)==10 for r in rows)
            for exported,wanted in zip(rows[1:],expected):
                for cell,value in zip(exported,wanted):
                    if isinstance(value,(int,float)):assert abs(float(cell.replace(',','.'))-value)<.000001
                    elif value is None:assert cell==''
                    else:assert cell==str(value)
            report['csv'].append({'vista':tema,'filas':len(expected),'cotejo_completo':True})
            for width in [1440,1024,768,390,320]:
                page.set_viewport_size({'width':width,'height':1000})
                page.wait_for_timeout(350)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(tema,width)
                assert page.evaluate("[...KIT_CHARTS,...pecCharts].filter(c=>!c.isDisposed()&&c.getDom().offsetParent).every(c=>Math.abs(c.getWidth()-c.getDom().clientWidth)<2)"),(tema,width)
                assert page.locator('.panel:visible .clave').count()==page.locator('.panel:visible').count(),tema
                assert page.locator('details.datos:visible').count()==0
                assert page.evaluate("getComputedStyle(document.querySelector('.portada h1')).fontSize") == ('24px' if width<=620 else '30.4px')
                if width in [1440,390]:
                    for p in page.locator('.panel:visible').all():p.scroll_into_view_if_needed();page.wait_for_timeout(80)
                    page.evaluate("[...KIT_CHARTS,...pecCharts].filter(c=>!c.isDisposed()).forEach(c=>c.dispatchAction({type:'hideTip'}));scrollTo(0,0)")
                    page.mouse.move(0,0);page.screenshot(path=str(OUT/f'{tema}-{width}.png'),full_page=True)
                report['vistas'].append({'tema':tema,'ancho':width,'sin_desbordamiento':True})
        # Keyboard navigation, dynamic descriptions, hidden/no-observation periods and reset.
        page.set_viewport_size({'width':1440,'height':1000})
        page.click('#tab-ipc');page.wait_for_timeout(400)
        page.locator('#rank').focus();page.keyboard.press('Home');page.wait_for_timeout(100)
        assert 'Puesto 1' in page.locator('#panel-tRank .clave').inner_text(),page.locator('#panel-tRank .clave').inner_text()
        page.keyboard.press('Enter')
        assert page.evaluate('S.c===ranking(S.y,S.m).orden[0][0]')
        page.click('[data-dv=heat]');page.locator('#heat').focus();page.keyboard.press('Home');page.keyboard.press('Escape')
        page.click('#reset');assert page.evaluate('S.c===CI && S.y===UY && S.m===UM && S.dv==="info"')
        # No-data overlays must be removed when observed data returns.
        page.evaluate("S.tema='agro';S.dep='88';S.yb=null;render();S.dep='13';S.yb=2025;render()")
        assert page.evaluate("!(chG.getOption().graphic||[]).some(g=>(g.elements||[]).some(e=>e.type==='text'&&/Sin cultivos/.test(e.style?.text||'')))")
        page.click('#tab-ipc')
        page.locator('#kpis .definicion button').first.focus();assert page.locator('#kpis [role=tooltip]').first.is_visible()
        page.keyboard.press('Escape');assert page.locator('#kpis [role=tooltip]').first.is_hidden()
        # Changing motion preference preserves valid chart state.
        page.emulate_media(reduced_motion='no-preference');page.wait_for_timeout(1100)
        assert page.evaluate('[...KIT_CHARTS].filter(c=>!c.isDisposed()&&c.getDom().offsetParent).every(c=>c.getOption().animation===true)')
        page.emulate_media(reduced_motion='reduce');page.wait_for_timeout(150)
        assert page.evaluate('[...KIT_CHARTS].filter(c=>!c.isDisposed()).every(c=>c.getOption().animation===false)')
        assert not errors,errors
        browser.close()
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==original_hash
    report.update({'errores_navegador':errors,'original_preservado':True,'resultado':'correcto'})
    (OUT/'informe.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf-8')
    print(f'{checks} selecciones; tres CSV conciliados; tres vistas a cinco anchos: correcto')


if __name__=='__main__':main()
