# Cotejo v11 frente al tablero aprobado. Uso, desde la raíz del repositorio:
#   python pruebas/tableros/tablero_global/v11/cot_fin.py   (opcional: ruta de otro tablero_global_v11.html)
# Necesita Playwright y Microsoft Edge (channel='msedge'). Debe terminar en «N de N».
"""Cotejo Finanzas públicas: tablero aprobado frente a la v11. Por estado: tarjetas, claves, notas y datos de las 4 gráficas."""
import sys,pathlib
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parents[4]
V=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else R/'tableros/para_revision/tablero_global/tablero_global_v11.html').resolve().as_uri();O=(R/'tableros/aprobados/economicos/finanzas_publicas/finanzas_publicas.html').as_uri()
CASOS=[dict(y=2026,q=2,sec=None,tree='ing',ritmo='ing'),dict(y=2025,q=4,sec=None,tree='gas',ritmo='gas'),dict(y=2024,q=3,sec=1,tree='gas',ritmo='ing'),
 dict(y=2022,q=4,sec=2,tree='ing',ritmo='gas'),dict(y=2021,q=2,sec=0,tree='gas',ritmo='ing'),dict(y=2023,q=1,sec=4,tree='ing',ritmo='ing')]
PON="(c)=>{Object.assign(S,c);S.drill=null;render();return JSON.stringify(c)}"
LEE="""()=>{const t=id=>{const e=document.getElementById(id);return e?e.textContent.replace(/\\s+/g,''):null};const op=id=>{const c=echarts.getInstanceByDom(document.getElementById(id));return c?JSON.stringify((c.getOption().series||[]).map(s=>[s.data,s.links])):null};
 const r={};['kpis','corte','clave-sankey','clave-tree','clave-ritmo','clave-heat','statsRitmo','leyRitmo','notaRitmo','notaHeat','miga'].forEach(i=>r[i]=t(i));['sankey','treemap','ritmo','heat'].forEach(i=>r['g:'+i]=op(i));return r}"""
def corre(url,marco):
    with sync_playwright() as p:
        b=p.chromium.launch(channel='msedge');g=b.new_page(viewport={'width':1440,'height':900});err=[]
        g.on('pageerror',lambda e:err.append(str(e)[:200]))
        g.add_init_script("localStorage.setItem('bec-guia-v9','1')");g.goto(url);g.wait_for_timeout(6000)
        f=[x for x in g.frames if x!=g.main_frame][0] if marco else g
        r=[]
        for c in CASOS:
            k=f.evaluate(PON,c);g.wait_for_timeout(2500);x=f.evaluate(LEE);x['caso']=k;r.append(x)
        b.close();print('errores',err[:3]);return r
a=corre(O,False);v=corre(V+'#t=Finanzas%20p%C3%BAblicas',True);ok=0
for x,y in zip(a,v):
    d=[k for k in x if x[k]!=y[k]];ok+=not d
    print('OK ' if not d else 'DIF',x['caso'],'| longitudes',[len(x[k] or '') for k in x if k.startswith('g:')])
    for k in d: print('   ',k,'\n     orig',(x[k] or '')[:200],'\n     v11 ',(y[k] or '')[:200])
print(ok,'de',len(a))
