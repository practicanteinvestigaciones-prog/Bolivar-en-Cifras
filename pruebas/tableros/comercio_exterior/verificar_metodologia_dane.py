"""Conciliación independiente FOB original, filtros, interfaz y CSV en Chromium."""
import csv
import gzip
import hashlib
import io
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / 'metodologia_dane_20261208'
HERE = SITE / 'codigo/comercio_exterior/kit'


def main():
    OUT.mkdir(exist_ok=True)
    d = json.loads(gzip.decompress((HERE/'datos_detalle.json.gz').read_bytes()))['imp']
    fob = json.loads(gzip.decompress((HERE/'importaciones_fob.json.gz').read_bytes()))['fob']
    original = defaultdict(Decimal)
    raw = SITE/'datos/datos_crudos/comercio_exterior/ImpBol2018-2026.csv'
    for r in csv.DictReader(raw.open(encoding='utf-8-sig', newline='')):
        original[r['FECHA_PRESENTACION'][:6]] += Decimal(r['VALOR_FOB_USD'])
    detail = defaultdict(Decimal)
    for i, value in enumerate(fob):
        detail[f"{2018+d['y'][i]}{d['m'][i]:02}"] += Decimal(str(value))
    assert original == detail, 'FOB mensual diferente de los originales'
    errors = []
    report = {'meses_fob_conciliados':len(original), 'filtros':[], 'csv':[]}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        context = browser.new_context(viewport={'width':1440,'height':1000}, reduced_motion='reduce', accept_downloads=True)
        context.route('https://**/*', lambda r:r.abort())
        page = context.new_page()
        page.on('pageerror', lambda e:errors.append(str(e)))
        page.on('requestfailed', lambda r:errors.append(r.url))
        page.goto((SITE/'tableros/aprobados/comercio_exterior/comercio_exterior/comercio_exterior.html').as_uri())
        page.wait_for_function('X && !!chProd')
        configs = [{'y':y,'m':m,'p':None,'c':None,'d':None} for y in range(2018,2027) for m in [None,1,7]]
        configs += page.evaluate('''() => {const a=[]; for(let i=0;i<X.imp.v.length;i+=Math.ceil(X.imp.v.length/20)) a.push({y:Y0+X.imp.y[i],m:Math.min(X.imp.m[i],corteDe(Y0+X.imp.y[i])),p:X.imp.p[i],c:X.imp.c[i],d:null}); return a;}''')
        configs += [{'y':2025,'m':2,'p':None,'c':None,'d':0}, {'y':2025,'m':None,'p':99999,'c':None,'d':None}]
        for config in configs:
            actual = page.evaluate('''c => {
              Object.assign(S,c);render();
              const ex=totalFob('exp',S.y), im=totalFob('imp',S.y), bal=ex-im;
              const cards=[...document.querySelectorAll('#kpis .kpi')];
              if(!cards[2].textContent.includes(fM(Math.abs(bal))) || !cards[2].textContent.includes('FOB − FOB')) throw Error('Tarjeta balanza');
              if(!cards[3].textContent.includes(im ? pct(ex/im*100,0) : 'No calculable')) throw Error('Tarjeta cobertura');
              if(!document.querySelector('#cols').textContent.includes('balanza FOB '+(bal<0?'−':'+')+fM(Math.abs(bal)))) throw Error('Sankey balanza');
              return {fob:im,exp:ex,balanza:bal,cobertura:im?ex/im*100:null};
            }''', config)
            expected = sum(Decimal(str(v)) for i,v in enumerate(fob)
                           if 2018+d['y'][i]==config['y'] and d['m'][i] <= (7 if config['y']==2026 else 12)
                           and (config['m'] is None or d['m'][i]==config['m'])
                           and (config['p'] is None or d['p'][i]==config['p'])
                           and (config['c'] is None or d['c'][i]==config['c']))
            assert abs(float(expected)-actual['fob']) < .02
            report['filtros'].append({'seleccion':config, **actual})
        for config in [configs[21],configs[24],configs[-3]]:
            page.evaluate('c=>{Object.assign(S,c);render()}',config)
            expected = page.evaluate("() => ({detalle:['exp','imp'].map(f=>totalFob(f,S.y)),serie:datosSerie('FOB')})")
            with page.expect_download() as download:
                page.click('#descargarCSV')
            rows = list(csv.DictReader(io.StringIO(Path(download.value.path()).read_text('utf-8-sig')),delimiter=';'))
            for j,(flow,label) in enumerate([('exp','Exportaciones'),('imp','Importaciones')]):
                selected = [r for r in rows if r['Vista']=='Detalle del año' and r['Flujo']==label]
                assert abs(float(sum(Decimal(r['Valor FOB USD'].replace(',','.')) for r in selected))-expected['detalle'][j]) < .02
                historical = [r for r in rows if r['Vista']=='Serie mensual histórica' and r['Flujo']==label]
                exported = {(int(r['Año']),int(r['Mes'])):Decimal(r['Valor FOB USD'].replace(',','.')) for r in historical}
                wanted = {(2018+i//12,i%12+1):Decimal(str(v)).quantize(Decimal('.01')) for i,v in enumerate(expected['serie'][flow]) if v is not None}
                assert exported == wanted
            report['csv'].append({'seleccion':config,'fob_conciliado':True})
        page.evaluate('Object.assign(S,{y:2025,m:null,p:null,c:null,d:null});render()')
        for width in [1440,390,320]:
            page.set_viewport_size({'width':width,'height':1000})
            page.wait_for_timeout(400)
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            page.screenshot(path=str(OUT/f'vista-{width}.png'),full_page=True)
        # Partial coverage: August exports must not produce an inferred balance.
        page.locator('#serie').focus();page.keyboard.press('End');page.wait_for_timeout(100)
        assert 'Falta uno de los dos flujos' in page.inner_text('#datoMensual')
        assert not errors, errors
        browser.close()
    protected = json.loads((SITE/'archivo_versiones/comercio_exterior/2026-12-08-antes-revision-completa/huellas_protegidas.json').read_text('utf-8'))
    for rel,digest in protected.items():
        assert hashlib.sha256((SITE / ('archivo_versiones/comercio_exterior/2026-12-08-aprobacion-kit/aprobado_anterior.html' if rel == 'tableros/aprobados/comercio_exterior/comercio_exterior/comercio_exterior.html' else rel)).read_bytes()).hexdigest()==digest, rel
    report.update({'originales_intactos':True,'errores_navegador':errors,'resultado':'correcto'})
    (OUT/'informe.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf-8')
    print(f"FOB: {len(original)} meses, {len(configs)} filtros, 3 CSV y vistas 1440/390/320 px correctos")


if __name__ == '__main__':
    main()
