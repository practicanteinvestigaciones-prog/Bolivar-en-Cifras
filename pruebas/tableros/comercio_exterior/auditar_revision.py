"""Auditoría de la copia BEC contra fuentes locales y Chromium. No escribe datos."""
import csv
import gzip
import hashlib
import io
import json
import unicodedata
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from urllib.parse import unquote, urlsplit

from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / 'revision_20261208'
HTML = SITE / 'tableros/aprobados/comercio_exterior/comercio_exterior/comercio_exterior.html'
ARCHIVE = SITE / 'archivo_versiones/comercio_exterior/2026-12-08-antes-revision-completa'


def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', str(s)).casefold()
                   if c.isalnum() and not unicodedata.combining(c))


def cents(v):
    return int((Decimal(str(v).replace(',', '.')) * 100).quantize(Decimal('1')))


def sources():
    base = json.loads((SITE / 'codigo/comercio_exterior/kit/datos.json').read_text('utf-8'))
    x = json.loads(gzip.decompress((SITE / 'codigo/comercio_exterior/kit/datos_detalle.json.gz').read_bytes()))
    products = base['productos'] + x['productos_extra']
    countries = base['paises'] + x['paises_extra']
    report = {}
    for f, rel in [('exp', 'datos_procesados/comercio_exterior/Fact_exp.csv'),
                   ('imp', 'datos_crudos/comercio_exterior/Fact_imp.csv')]:
        def dim(name, key, val):
            with (SITE / f'datos/datos_procesados/comercio_exterior/{name}_{f}.csv').open(encoding='utf-8-sig', newline='') as fh:
                return {int(r[key]): r[val] for r in csv.DictReader(fh)}
        pnames = dim('producto', f'id_producto_{f}', f'producto_name_{f}')
        cnames = dim('pais', f'id_pais_{f}', f'pais_name_{f}')
        enames = dim('empresa', f'id_empresa_{f}', f'empresa_name_{f}')
        # Names in the base are preserved, but must retain their original ID order.
        company_differences = [i for i, name in enames.items() if norm(name) != norm(base[f]['empresas'][i-1])]
        original, yearly, monthly = defaultdict(int), defaultdict(int), defaultdict(int)
        count = 0
        with (SITE / 'datos' / rel).open(encoding='utf-8-sig', newline='') as fh:
            for r in csv.DictReader(fh, delimiter=';'):
                assert r['cod_divipola'] == '13', 'Territorio diferente de Bolívar'
                year = int(next(v for k,v in r.items() if k.startswith('id_a')))
                month = int(r['id_mes'])
                customs = r['ADUANA_SALIDA' if f == 'exp' else 'ADUANA_PRESENTADA'] or 'Sin dato'
                key = (year, month, int(r[f'id_empresa_{f}'])-1,
                       norm(pnames[int(r[f'id_producto_{f}'])]), norm(cnames[int(r[f'id_pais_{f}'])]),
                       customs, r['SUBPARTIDA'].zfill(10))
                value = cents(r[f'valor_{f}'])
                original[key] += value
                yearly[year] += value
                monthly[(year,month)] += value
                count += 1
        detail = {}
        d = x[f]
        assert len({len(v) for v in d.values()}) == 1
        for i, v in enumerate(d['v']):
            key = (base['anio0'] + d['y'][i], d['m'][i], d['e'][i], norm(products[d['p'][i]][1]),
                   norm(countries[d['c'][i]]), x['aduanas'][f][d['d'][i]], d['s'][i])
            assert key not in detail, 'Detalle duplicado'
            detail[key] = cents(v)
        assert dict(original) == detail, f'Diferencia en las observaciones de {f}'
        old_year = defaultdict(int)
        for y,v in zip(base[f]['a']['y'],base[f]['a']['v']):
            old_year[base['anio0'] + y] += cents(v)
        report[f] = {'filas_fuente':count,'filas_detalle':len(detail),'conciliacion_completa':True,
                     'total_usd':sum(yearly.values())/100,
                     'diferencias_agregado_base_usd':{str(y):(v-old_year[y])/100 for y,v in yearly.items()},
                     'nombres_empresa_distintos_de_dimension':company_differences,
                     'meses_cubiertos':{str(y):[m for yy,m in sorted(monthly) if yy==y] for y in yearly}}
    return report


def main():
    OUT.mkdir(exist_ok=True)
    report = {'fecha':'2026-12-08','fuentes':sources(),'vistas':[],'csv':[]}
    (OUT/'fuentes.json').write_text(json.dumps(report['fuentes'],ensure_ascii=False,indent=2),encoding='utf-8')
    print('Fuentes conciliadas',flush=True)
    protected = json.loads((ARCHIVE / 'huellas_protegidas.json').read_text('utf-8'))
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        context = browser.new_context(viewport={'width':1440,'height':1000}, reduced_motion='reduce', accept_downloads=True)
        context.route('https://**/*', lambda r:r.abort())
        page = context.new_page()
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('requestfailed',lambda r:errors.append(r.url))
        page.goto(HTML.as_uri(),wait_until='networkidle')
        page.wait_for_function('X !== null && typeof chProd !== "undefined" && !!chProd')
        # All local link destinations and all same-page navigation anchors.
        broken = page.evaluate('''() => [...document.querySelectorAll('.indice a')].filter(a=>!document.getElementById(a.hash.slice(1))).map(a=>a.hash)''')
        assert not broken, broken
        for href in page.locator('a[href],script[src],link[href]').evaluate_all("els=>els.map(e=>e.href||e.src)"):
            parsed = urlsplit(href)
            if parsed.scheme == 'file':
                path = Path(unquote(parsed.path).lstrip('/'))
                assert path.exists(), str(path)
        # Exercise every year, all months, each flow, and sparse combinations.
        scenarios = page.evaluate('''() => {
          const checks = [];
          for(let y=Y0;y<=ULT;y++) for(const m of [null,1,corteDe(y)]) checks.push({y,m,p:null,c:null,d:null});
          const d=X.exp;
          for(let i=0;i<d.y.length;i+=Math.ceil(d.y.length/24)) checks.push({y:Y0+d.y[i],m:d.m[i],p:d.p[i],c:d.c[i],d:d.d[i]});
          let done=0;
          for(const c of checks){
            Object.assign(S,c);render();
            const prod=chProd.getOption().series[0].data.reduce((s,r)=>s+r.value*1e6,0);
            if(prod>total(S.productFlow,S.y)+.01) throw Error('Top supera el total');
            const series=chT.getOption().series;
            for(const [idx,f] of ['exp','imp'].entries()){
              const arr=series[idx].data;
              const sum=arr.slice((S.y-Y0)*12,(S.y-Y0)*12+corteDe(S.y)).reduce((s,v)=>s+(v||0),0);
              if(Math.abs(sum-total(f,S.y))>.02) throw Error('Serie y KPI difieren');
            }
            if(!total('imp',S.y) && !document.querySelector('#kpis').textContent.includes('No calculable')) throw Error('Cobertura cero no válida');
            if(/NaN|Infinity|undefined/.test(document.querySelector('main').textContent)) throw Error('Número no válido');
            done++;
          }
          Object.assign(S,{y:anioIni,m:null,p:null,c:null,d:null});render();return done;
        }''')
        report['combinaciones_renderizadas'] = scenarios
        print(f'{scenarios} combinaciones comprobadas',flush=True)
        # A future month must not silently compare with an observed prior year.
        page.select_option('#fAnio','2025'); page.select_option('#fMes','12');page.select_option('#fAnio','2026')
        assert page.input_value('#fMes') == ''
        assert page.locator('#fMes option[value="12"]').is_disabled()
        page.select_option('#fAnio','2025')
        # Actual keyboard values, rather than injecting a synthetic zero tooltip.
        page.locator('#serie').focus();page.keyboard.press('Home')
        page.wait_for_timeout(100)
        assert 'enero 2018' in page.inner_text('#datoMensual')
        assert 'US$ 0,00 M; importaciones CIF US$ 0,00 M' not in page.inner_text('#datoMensual')
        page.keyboard.press('Enter');assert page.input_value('#fAnio') == '2018'
        page.keyboard.press('End');page.keyboard.press('Enter');assert page.input_value('#fAnio') == '2026'
        report['serie_teclado'] = True
        # A lower-ranked product must never be described as the leader.
        page.select_option('#fAnio','2025')
        page.locator('#topProductos').focus();page.keyboard.press('ArrowDown')
        page.wait_for_timeout(100)
        assert 'producto consultado' in page.inner_text('#datoProductos')
        assert 'mayor valor' not in page.inner_text('#datoProductos')
        # Native disclosure keyboard and Escape.
        summary = page.locator('#rank summary').first
        summary.focus();page.keyboard.press('Enter');assert page.locator('#rank details').first.get_attribute('open') is not None
        page.keyboard.press('Escape');assert page.locator('#rank details').first.get_attribute('open') is None
        # CSV: compare both views with observations and the plotted historical series.
        for config in [{'y':2025,'m':None,'p':None,'c':None,'d':None},
                       {'y':2026,'m':2,'p':None,'c':None,'d':None},
                       page.evaluate("() => ({y:2025,m:2,p:X.exp.p[0],c:X.exp.c[0],d:X.exp.d[0]})")]:
            page.evaluate('(c)=>{Object.assign(S,c);render()}', config)
            expected = page.evaluate('''() => ({counts:['exp','imp'].map(f=>filas(f,S.y).length), totals:['exp','imp'].map(f=>total(f,S.y)),series:datosSerie()})''')
            with page.expect_download() as pending:page.click('#descargarCSV')
            content = Path(pending.value.path()).read_bytes()
            assert content.startswith(b'\xef\xbb\xbf')
            rows = list(csv.DictReader(io.StringIO(content.decode('utf-8-sig')),delimiter=';'))
            for j,(f,label) in enumerate([('exp','Exportaciones'),('imp','Importaciones')]):
                selected=[r for r in rows if r['Vista']=='Detalle del año' and r['Flujo']==label]
                assert len(selected)==expected['counts'][j]
                assert abs(sum(cents(r['Valor USD']) for r in selected)/100-expected['totals'][j]) < .02
                historical=[r for r in rows if r['Vista']=='Serie mensual histórica' and r['Flujo']==label]
                expected_months={ (2018+i//12,i%12+1):cents(v) for i,v in enumerate(expected['series'][f]) if v is not None }
                assert {(int(r['Año']),int(r['Mes'])):cents(r['Valor USD']) for r in historical}==expected_months
            assert all(r['Territorio']=='Bolívar' and r['Unidad']=='USD' for r in rows)
            report['csv'].append({'filtros':config,'registros':len(rows),'detalle_y_serie_conciliados':True})
        page.evaluate('Object.assign(S,{y:anioIni,m:null,p:null,c:null,d:null});render()')
        for width in [1440,1024,768,390,320,1440]:
            page.set_viewport_size({'width':width,'height':900});page.wait_for_timeout(350)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
            assert page.evaluate("[chS,chT,chMap,chProd].every(c=>Math.abs(c.getWidth()-c.getDom().clientWidth)<2)"), width
            for sel in ['#serie','#topProductos','#mapaComercio']:
                assert page.locator(sel).bounding_box()['width']>0
            page.evaluate("document.activeElement.blur();scrollTo(0,0)")
            page.wait_for_timeout(100)
            page.screenshot(path=str(OUT/f'vista-{width}.png'),full_page=True)
            report['vistas'].append({'ancho':width,'sin_desbordamiento':True,'graficos_redimensionados':True})
        # Motion preference changes while open; all chart instances comply.
        page.emulate_media(reduced_motion='no-preference');page.wait_for_timeout(1200)
        assert page.evaluate('[chS,chT,chMap,chProd].every(c=>c.getOption().animation===true)')
        page.emulate_media(reduced_motion='reduce');page.wait_for_timeout(100)
        assert page.evaluate('[chS,chT,chMap,chProd].every(c=>c.getOption().animation===false)')
        report['movimiento_dinamico'] = True
        report['errores_navegador'] = errors
        assert not errors, errors
        browser.close()
    for rel,digest in protected.items():
        assert hashlib.sha256((SITE / ('archivo_versiones/comercio_exterior/2026-12-08-aprobacion-kit/aprobado_anterior.html' if rel == 'tableros/aprobados/comercio_exterior/comercio_exterior/comercio_exterior.html' else rel)).read_bytes()).hexdigest()==digest, rel
    report['datos_originales_y_aprobado_intactos'] = True
    report['resultado'] = 'correcto'
    (OUT/'informe.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
