# Cotejo v11 frente al tablero aprobado. Uso, desde la raíz del repositorio:
#   python pruebas/tableros/tablero_global/v11/cot_edu.py   (opcional: ruta de otro tablero_global_v11.html)
# Necesita Playwright y Microsoft Edge (channel='msedge'). Debe terminar en «N de N».
import sys,pathlib,json
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parents[4]
V=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else R/'tableros/para_revision/tablero_global/tablero_global_v11.html').resolve().as_uri();O=(R/'tableros/aprobados/sociales/educacion/educacion.html').as_uri()
CASOS=[(13,2025,'Total'),(None,2024,'Oficial'),(0,2020,'No oficial'),(3,2019,'Total'),('13468',2018,'Oficial'),('13001',2023,'Total')]
JS="""([e,y,s])=>{if(typeof e==='string')e=E.findIndex((d,i)=>i>=ND&&String(d.c)===e);if(e===null)e=BOL;S.ent=e;S.y=y;S.sec=s;render();
const k=document.getElementById('kpis').innerText.replace(/\\s+/g,' ');const l=[...document.querySelectorAll('#rk .rk-row')].slice(0,0);return k}"""
def corre(url,marco):
    with sync_playwright() as p:
        b=p.chromium.launch(channel='msedge');g=b.new_page(viewport={'width':1440,'height':900})
        g.add_init_script("localStorage.setItem('bec-guia-v9','1')");g.goto(url);g.wait_for_timeout(4500)
        f=[x for x in g.frames if x!=g.main_frame][0] if marco else g
        r=[f.evaluate(JS,list(c)) for c in CASOS]
        # mapa: valores de los 10 indicadores municipales, todos los municipios, todos los años
        r.append(f.evaluate("()=>JSON.stringify(MI.map(m=>ANOS().map(y=>[...Array(NE).keys()].map(e=>g(m.k(),e,y)))))").__hash__())
        b.close();return r
a=corre(O,False);v=corre(V+'#t=Educaci%C3%B3n',True)
ok=0
for c,x,y in zip(CASOS+['MI'],a,v):
    print('OK ' if x==y else 'DIF',c,'' if x==y else f'\n  orig {x}\n  v11  {y}');ok+=x==y
print(ok,'de',len(a));print(a[0])
