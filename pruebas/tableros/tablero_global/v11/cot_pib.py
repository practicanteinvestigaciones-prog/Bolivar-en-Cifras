# Cotejo v11 frente al tablero aprobado. Uso, desde la raíz del repositorio:
#   python pruebas/tableros/tablero_global/v11/cot_pib.py   (opcional: ruta de otro tablero_global_v11.html)
# Necesita Playwright y Microsoft Edge (channel='msedge'). Debe terminar en «N de N».
"""Cotejo PIB: tablero aprobado (pib.html) frente a la v11. Por estado: tarjetas, titular y, por panel (título), texto y datos de sus series."""
import sys,pathlib,json
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parents[4]
V=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else R/'tableros/para_revision/tablero_global/tablero_global_v11.html').resolve().as_uri();O=(R/'tableros/aprobados/economicos/pib/pib.html').as_uri()
CASOS=[('caribe','13','2025','3'),('caribe','08','2019','1'),('caribe','44','2010','7'),('caribe','13','2021','10'),('contexto','13','2025','3'),('contexto','13','2014','3'),('contexto','13','2008','3')]
PON="""([v,t,a,ac])=>{territorio.value=t;anio.value=a;actividad.value=ac;if(vista!==v){vista=v;document.getElementById('campo-territorio').hidden=document.getElementById('campo-actividad').hidden=v!=='caribe'}renderizar();return v+'/'+t+'/'+a+'/'+ac}"""
LEE="""()=>{const t=e=>e?e.textContent.replace(/\\s+/g,''):null;const r={res:t(document.getElementById('resumen')),
 kpis:[...document.querySelectorAll('.tarjeta')].filter(x=>!x.closest('template')).map(t).sort().join('|')};
 document.querySelectorAll('article.panel').forEach(p=>{if(p.closest('template'))return;const h=p.querySelector('h3 .titulo-ayuda');const k=h?h.textContent:'?';const g=p.querySelector('.grafico');const c=g&&echarts.getInstanceByDom(g);
  r['P:'+k]=t(p.querySelector('.subtitulo'))+'#'+t(p.querySelector('.frase'))+'#'+(c?JSON.stringify((c.getOption().series||[]).map(s=>s.data)):'sin')});return r}"""
def corre(url,marco):
    with sync_playwright() as p:
        b=p.chromium.launch(channel='msedge');g=b.new_page(viewport={'width':1440,'height':900});err=[]
        g.on('pageerror',lambda e:err.append(str(e)[:200]))
        g.add_init_script("localStorage.setItem('bec-guia-v9','1')");g.goto(url);g.wait_for_timeout(6000)
        f=[x for x in g.frames if x!=g.main_frame][0] if marco else g
        r=[]
        for c in CASOS:
            k=f.evaluate(PON,list(c));g.wait_for_timeout(3000);x=f.evaluate(LEE);x['caso']=k;r.append(x)
        b.close();print('errores',err[:3]);return r
a=corre(O,False);v=corre(V+'#t=Producto%20interno%20bruto',True);ok=0
for x,y in zip(a,v):
    ks=set(x)|set(y);d=[k for k in ks if x.get(k)!=y.get(k)];ok+=not d
    print('OK ' if not d else 'DIF',x['caso'],'paneles',sum(k.startswith('P:') for k in x),'/',sum(k.startswith('P:') for k in y))
    for k in d: print('   ',k[:60],'\n     orig',(x.get(k) or '')[:160],'\n     v11 ',(y.get(k) or '')[:160])
print(ok,'de',len(a))
