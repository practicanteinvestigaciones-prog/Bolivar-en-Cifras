# Cotejo v11 frente al tablero aprobado. Uso, desde la raíz del repositorio:
#   python pruebas/tableros/tablero_global/v11/cot_cmp.py   (opcional: ruta de otro tablero_global_v11.html)
# Necesita Playwright y Microsoft Edge (channel='msedge'). Debe terminar en «N de N».
"""Cotejo Competitividad: tablero aprobado frente a la v11. Por estado: textos de cabecera, fortalezas, zoom, comparación y datos de las gráficas."""
import sys,pathlib
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parents[4]
V=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else R/'tableros/para_revision/tablero_global/tablero_global_v11.html').resolve().as_uri();O=(R/'tableros/aprobados/economicos/competitividad/competitividad.html').as_uri()
CASOS=[dict(tema='idc'),dict(tema='idc',dep='08',y=2022,pil='TIC'),dict(tema='idc',dep='05',y=2019,pil='SAL'),dict(tema='icc'),dict(tema='icc',ciu='08001',ciu2='11001',y=2024,pil='INF'),dict(tema='icc',ciu='05001',y=2020,pil='INS')]
PON="""(c)=>{const p=K[c.tema].pil;Object.assign(S,c);if(!p.includes(S.pil))S.pil=p[0];if(c.ciu2){document.getElementById('fCiu2')&&(document.getElementById('fCiu2').value=c.ciu2)}render();return JSON.stringify(c)+' pil='+S.pil}"""
LEE="""()=>{const k=S.tema,t=id=>{const e=document.getElementById(id+'_'+k)||document.getElementById(id);return e?e.textContent.replace(/\\s+/g,''):null};
 const op=id=>{const e=document.getElementById(id+'_'+k),c=e&&echarts.getInstanceByDom(e);return c?JSON.stringify((c.getOption().series||[]).map(s=>s.data)):null};const r={};
 ['heroEt','heroNom','heroPuesto','heroDe','heroCifras','heroLect','kRosa','leyRosa','fortT','fort','retoT','reto','kMapa','zoomT','zoomS','kZoom','esc','pils','cmpA','cmpRes','kComp','cmpFilas','pieComo','fuente'].forEach(i=>r[i]=t(i));
 ['sky','rosa','mapa'].forEach(i=>r['g:'+i]=op(i));return r}"""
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
a=corre(O,False);v=corre(V+'#t=Competitividad',True);ok=0
for x,y in zip(a,v):
    d=[k for k in x if x[k]!=y.get(k)];ok+=not d
    print('OK ' if not d else 'DIF',x['caso'],'| graficas',[(k,len(x[k] or '')) for k in x if k.startswith('g:')])
    for k in d: print('   ',k,'\n     orig',(x[k] or '')[:200],'\n     v11 ',(y.get(k) or '')[:200])
print(ok,'de',len(a))
