# Cotejo v11 frente al tablero aprobado. Uso, desde la raíz del repositorio:
#   python pruebas/tableros/tablero_global/v11/cot_cex.py   (opcional: ruta de otro tablero_global_v11.html)
# Necesita Playwright y Microsoft Edge (channel='msedge'). Debe terminar en «N de N».
import sys,pathlib,re,time
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parents[4]
V=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else R/'tableros/para_revision/tablero_global/tablero_global_v11.html').resolve().as_uri();O=(R/'tableros/aprobados/comercio_exterior/comercio_exterior/comercio_exterior.html').as_uri()
CASOS=[dict(y=2025,m=None,p=None,c=None,d=None,tab='exp',mapFlow='exp',productFlow='exp'),dict(y=2026,m=None,p=None,c=None,d=None,tab='imp',mapFlow='imp',productFlow='imp'),
 dict(y=2021,m=3,p=None,c=None,d=None,tab='exp',mapFlow='exp',productFlow='imp'),dict(y=2023,m=None,p=27,c=None,d=None,tab='imp',mapFlow='exp',productFlow='exp'),
 dict(y=2019,m=None,p=None,c='EU',d=None,tab='exp',mapFlow='imp',productFlow='exp'),dict(y=2024,m=None,p=None,c=None,d=0,tab='exp',mapFlow='exp',productFlow='exp')]
PRE="""(c)=>{if(c.c==='EU'){c=Object.assign({},c);c.c=D.paises.findIndex(n=>/ESTADOS UNIDOS/i.test(n));}if(c.p!==null){c=Object.assign({},c);c.p=[...document.getElementById('fProd').options].filter(o=>o.value!=='')[c.p%40].value*1}Object.assign(S,c);render();return c}"""
LEE="""()=>{const t=id=>{const e=document.getElementById(id);return e?e.textContent.replace(/\\s+/g,''):null};const op=ch=>ch?JSON.stringify((ch.getOption().series||[]).map(s=>s.data||s.links||null)):null;
 return {kpis:t('kpis'),rank:t('rank'),nota:t('notaRank'),cob:t('coberturaMapa'),per:t('periodoSerie'),tit:t('tituloProductos'),
 sk:op(typeof chS!=='undefined'&&chS),se:op(typeof chT!=='undefined'&&chT),ma:op(typeof chMap!=='undefined'&&chMap),pr:op(typeof chProd!=='undefined'&&chProd)}}"""
def corre(url,marco):
    with sync_playwright() as p:
        b=p.chromium.launch(channel='msedge');g=b.new_page(viewport={'width':1440,'height':900});err=[]
        g.on('pageerror',lambda e:err.append(str(e)[:200]))
        g.add_init_script("localStorage.setItem('bec-guia-v9','1')");g.goto(url);g.wait_for_timeout(10000)
        f=[x for x in g.frames if x!=g.main_frame][0] if marco else g
        r=[]
        for c in CASOS:
            k=f.evaluate(PRE,c);g.wait_for_timeout(1500);x=f.evaluate(LEE);x['caso']=str(k);r.append(x)
        b.close();print('errores',err[:3]);return r
a=corre(O,False);v=corre(V+'#t=Comercio%20exterior',True);ok=0
for x,y in zip(a,v):
    d=[k for k in x if x[k]!=y[k]];ok+=not d
    print('OK ' if not d else 'DIF',x['caso'][:120],'| sankey',len(x['sk'] or ''),'serie',len(x['se'] or ''),'mapa',len(x['ma'] or ''),'prod',len(x['pr'] or ''))
    for k in d: print('   ',k,'\n     orig',(x[k] or '')[:200],'\n     v11 ',(y[k] or '')[:200])
print(ok,'de',len(a))
