# Cotejo v11 frente al tablero aprobado. Uso, desde la raíz del repositorio:
#   python pruebas/tableros/tablero_global/v11/cot_cdv.py   (opcional: ruta de otro tablero_global_v11.html)
# Necesita Playwright y Microsoft Edge (channel='msedge'). Debe terminar en «N de N».
"""Cotejo Costo de vida: tablero aprobado frente a la v11. Por estado: tarjetas, textos y datos de las gráficas de la pestaña."""
import sys,pathlib
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parents[4]
V=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else R/'tableros/para_revision/tablero_global/tablero_global_v11.html').resolve().as_uri();O=(R/'tableros/aprobados/economicos/costo_de_vida/costo_de_vida.html').as_uri()
CASOS=[dict(tema='ipc'),dict(tema='ipc',c=2,y=2022,m=6,dv='casc'),dict(tema='ipc',c=10,y=2020,m=12,dv='heat'),dict(tema='baz',y=2024,m=3),dict(tema='baz',y=2021,m=7,prod=5),
 dict(tema='agro'),dict(tema='agro',dep='08',yb=2021),dict(tema='agro',dep='23',yb=2019)]
PON="""(c)=>{c=Object.assign({},c);const t=c.tema;S.tema=t;delete c.tema;if(c.prod!==undefined)c.prod=D.articulos[c.prod][0];if(t==='agro'&&c.yb===undefined)c.yb=null;Object.assign(S,c);render();return t+JSON.stringify(c)}"""
LEE="""()=>{const t=id=>{const e=document.getElementById(id);return e?e.textContent.replace(/\\s+/g,''):null};const op=id=>{const e=document.getElementById(id),c=e&&echarts.getInstanceByDom(e);return c?JSON.stringify((c.getOption().series||[]).map(s=>s.data)):null};
 const r={};['kpis','kpisBaz','kpisAgro','resumen','subDiv','notaEvo','subRank','subPrecio','notaPrecio','subAgro','leyAgro','infoBox','notaDiv'].forEach(i=>r[i]=t(i));
 const vis={ipc:['evo','rank','cascada','heat'],baz:['precio','abast'],agro:['agro','agroEvo']}[S.tema];vis.forEach(i=>r['g:'+i]=op(i));
 r.claves=[...document.querySelectorAll('.panel .clave')].map(x=>x.textContent.replace(/\\s+/g,'')).sort().join('|');return r}"""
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
a=corre(O,False);v=corre(V+'#t=Costo%20de%20vida',True);ok=0
for x,y in zip(a,v):
    d=[k for k in x if x[k]!=y.get(k)];ok+=not d
    print('OK ' if not d else 'DIF',x['caso'],'| graficas',[(k,len(x[k] or '')) for k in x if k.startswith('g:')])
    for k in d: print('   ',k,'\n     orig',(x[k] or '')[:200],'\n     v11 ',(y.get(k) or '')[:200])
print(ok,'de',len(a))
