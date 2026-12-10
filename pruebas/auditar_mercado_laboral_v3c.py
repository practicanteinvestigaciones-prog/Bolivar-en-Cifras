"""Revisión funcional de la entrega v3c; no modifica el tablero."""
import json
import csv
import io
from collections import Counter
from itertools import product
from math import isfinite
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
URL = (ROOT / 'archivo_versiones/mercado_laboral/2026-12-08-aprobacion-kit/fuentes_originales/mercado_laboral_v3c.html').as_uri()

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 1000}, reduced_motion='reduce')
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(URL)
    page.wait_for_function("typeof charts !== 'undefined' && Object.keys(charts).length > 5")
    data = page.evaluate('D')
    report = {
        'data': {k: {'length': len(v), 'sample': v[0] if v else None} if isinstance(v, list) else type(v).__name__ for k,v in data.items()},
        'charts': page.evaluate('Object.keys(charts)'),
        'selects': page.eval_on_selector_all('select', '(xs)=>xs.map(x=>({id:x.id, options:[...x.options].map(o=>o.value)}))'),
        'buttons': page.eval_on_selector_all('button', '(xs)=>xs.map(x=>({id:x.id,k:x.dataset.k,text:x.textContent}))'),
        'errors':errors,
    }
    findings = []
    inds = {(r['d'],r['a'],r['s'],r['i']):r for r in data['indicadores']}
    expected = set(product([x[0] for x in data['dptos']],data['anios'],['total','mujer','hombre'],{r['i'] for r in data['indicadores']}))
    if set(inds) != expected or len(inds) != len(data['indicadores']):
        findings.append('Indicadores: claves faltantes o duplicadas')
    for r in data['indicadores']:
        if r['calidad'] == 'no publicar' or r['est'] is None:
            continue
        if not isfinite(r['est']) or r['est'] < 0:
            findings.append(f'Valor inválido: {r}')
        if r['i'] in ['TD','TO','TGP','Informalidad'] and r['est'] > 100:
            findings.append(f'Porcentaje fuera de rango: {r}')
        if r['li'] is not None and r['ls'] is not None and not r['li'] <= r['est'] <= r['ls']:
            findings.append(f'IC no contiene estimación: {r}')
    for d,a,s in product([x[0] for x in data['dptos']], data['anios'], ['total','mujer','hombre']):
        v = {i:inds[d,a,s,i]['est'] for i in ['PET','FT','OCU','DES','FFT','TD','TO','TGP']}
        if abs(v['FT']-v['OCU']-v['DES']) > 1 or abs(v['PET']-v['FT']-v['FFT']) > 1:
            findings.append(f'Totales no cuadran: {d,a,s}')
        for i, num, den in [('TD','DES','FT'),('TO','OCU','PET'),('TGP','FT','PET')]:
            if abs(v[i] - 100*v[num]/v[den]) > .01:
                findings.append(f'Tasa inconsistente: {d,a,s,i}')
    for d,a in product([x[0] for x in data['dptos']],data['anios']):
        ramas = [r for r in data['ramas'] if r['d']==d and r['a']==a and not r['r'].startswith('Actividades características')]
        if sum(r['ocu'] or 0 for r in ramas) != round(inds[d,a,'total','OCU']['est']):
            findings.append(f'Ocupados por rama no suman: {d,a}')
    report['integridad_datos'] = {'indicadores':len(inds), 'combinaciones':len(expected), 'hallazgos':findings}
    report['barrido'] = page.evaluate('''async () => {
      const issues=[]; let states=0, views=0;
      const audit=label=>{
        if(document.querySelectorAll('#tabla tbody tr').length!==10)issues.push(label+': tabla incompleta');
        for(const [id,c] of Object.entries(charts)){
          if(c.isDisposed() || !c.getOption())issues.push(label+': gráfico no inicializado '+id);
          for(const s of (c.getOption().series||[])) for(const item of (s.data||[])){
            const val=item && typeof item==='object'&&!Array.isArray(item)?item.value:item;
            const vals=Array.isArray(val)?val:[val];
            if(vals.some(v=>typeof v==='number'&&!Number.isFinite(v))) issues.push(label+': NaN/Infinity '+id);
          }
        }
        for(const tr of document.querySelectorAll('#tabla tbody tr')){
          const i=Object.keys(NOM).find(k=>NOM[k]===tr.cells[0].textContent);
          const {d,s}=st();
          anios.forEach((a,j)=>{const r=ind(d,a,s,i); const want=!publicable(r)?'sin dato':i==='Mediana_ingreso_real'?fmtP(r.est):['PET','FT','OCU','DES','FFT'].includes(i)?fmtN(r.est):fmt(r.est);
          if(tr.cells[j+1].textContent!==want)issues.push(label+': tabla difiere '+i);});
        }
      };
      for(const [d] of dptos) for(const a of anios) for(const s of ['total','mujer','hombre']){
        $('f-dpto').value=d; $('f-anio').value=a; $('f-sexo').value=s;
        $('f-sexo').dispatchEvent(new Event('change',{bubbles:true}));
        audit([d,a,s].join('/')); states++;
        if(s==='total'){
          for(const group of ['p-sk','p-evol','p-ingreso'])for(const button of $(group).querySelectorAll('button')){
            button.click(); audit([d,a,group,button.dataset.k].join('/')); views++;
          }
        }
        if(states%12===0)await new Promise(r=>setTimeout(r,0));
      }
      let calcTests=0, missing=0;
      for(const [d] of dptos){$('f-dpto').value=d;
        for(const s of ['mujer','hombre']) for(const e of [...$('c-edad').options].map(o=>o.value)) for(const u of D.calc_edu) for(const f of ['Formal','Informal']){
          $('c-sexo').value=s; $('c-edad').value=e; $('c-edu').value=u; $('c-form').value=f;
          $('c-form').dispatchEvent(new Event('change',{bubbles:true}));
          const r=D.calc.find(x=>x.d===d&&x.s===s&&x.e===e&&x.u===u&&x.f===f);
          if($('c-v').textContent!==(r&&r.ok?fmtP(r.v):'sin dato'))issues.push('Calculadora: '+[d,s,e,u,f]);
          if(!r||!r.ok)missing++; calcTests++;
        }
      }
      $('f-dpto').value='13'; $('f-anio').value='2025'; $('f-sexo').value='total'; $('f-sexo').dispatchEvent(new Event('change'));
      return {states,views,calcTests,calcSinDato:missing,issues};
    }''')
    # Descargas reales: verificar todas las filas exportadas contra el JSON.
    report['csv'] = []
    for button, department in [('b-csv-dpto','13'),('b-csv-todo',None)]:
        with page.expect_download() as dl:
            page.locator('#'+button).click()
        download = dl.value
        content = Path(download.path()).read_text(encoding='utf-8-sig')
        rows = list(csv.DictReader(io.StringIO(content), delimiter=';'))
        rows = [r for r in rows if r.get('indicador_codigo')]
        source = [r for r in data['indicadores'] if department is None or r['d']==department]
        mismatches = []
        for row in rows:
            r=inds[row['cod_divipola'],int(row['año']),row['sexo'],row['indicador_codigo']]
            value=None if row['estimacion']=='' else float(row['estimacion'].replace(',','.'))
            if value != r['est']:
                mismatches.append(row)
        report['csv'].append({'archivo':download.suggested_filename,'filas':len(rows),'esperadas':len(source),'diferencias':len(mismatches)})
    report['pantallas'] = []
    out = ROOT / 'pruebas' / 'revision_mercado_laboral_v3c'
    out.mkdir(exist_ok=True)
    for width in [1440,390]:
        page.set_viewport_size({'width':width,'height':900})
        page.evaluate("document.querySelectorAll('details').forEach(x=>x.open=true)")
        page.wait_for_timeout(500)
        for id_ in page.evaluate('Object.keys(charts)'):
            page.locator('#'+id_).scroll_into_view_if_needed()
            page.wait_for_timeout(60)
        layout=page.evaluate('''()=>({width:innerWidth,scrollWidth:document.documentElement.scrollWidth,charts:Object.entries(charts).map(([id,c])=>({id,width:c.getWidth(),height:c.getHeight(),series:(c.getOption().series||[]).length}))})''')
        report['pantallas'].append(layout)
        page.screenshot(path=str(out/f'tablero_{width}.png'),full_page=True)
    mobile = browser.new_page(viewport={'width':390,'height':844},reduced_motion='reduce')
    mobile.on('pageerror',lambda e:errors.append('mobile: '+str(e)))
    mobile.goto(URL)
    mobile.wait_for_function("typeof charts !== 'undefined' && Object.keys(charts).length===12")
    mobile.wait_for_timeout(400)
    report['movil_carga_directa'] = mobile.evaluate('''()=>({width:innerWidth,scrollWidth:document.documentElement.scrollWidth,desbordamientos:[...document.querySelectorAll('.graf, .mini-graf, canvas')].map(x=>({id:x.id||x.parentElement.id,left:x.getBoundingClientRect().left,right:x.getBoundingClientRect().right})).filter(x=>x.right>innerWidth+1||x.left < -1)})''')
    mobile.screenshot(path=str(out/'movil_carga_directa.png'),full_page=True)
    normal = browser.new_page(viewport={'width':1440,'height':900})
    normal.on('pageerror',lambda e:errors.append('animaciones: '+str(e)))
    normal.goto(URL)
    normal.wait_for_function("typeof charts !== 'undefined' && Object.keys(charts).length===12")
    for id_ in normal.evaluate('Object.keys(charts)'):
        normal.locator('#'+id_).scroll_into_view_if_needed()
        normal.wait_for_timeout(180)
    normal.locator('#det-tur').evaluate('(x)=>x.open=true')
    normal.wait_for_timeout(1200)
    normal.screenshot(path=str(out/'escritorio_animaciones.png'),full_page=True)
    report['errors']=errors
    (out/'resultado.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:report[k] for k in ['integridad_datos','barrido','csv','pantallas','movil_carga_directa','errors']},ensure_ascii=True))
    browser.close()
