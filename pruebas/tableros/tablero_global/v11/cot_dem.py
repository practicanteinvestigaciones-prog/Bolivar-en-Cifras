# Cotejo v11 frente al tablero aprobado. Uso, desde la raíz del repositorio:
#   python pruebas/tableros/tablero_global/v11/cot_dem.py   (opcional: ruta de otro tablero_global_v11.html)
# Necesita Playwright y Microsoft Edge (channel='msedge'). Debe terminar en «N de N».
import sys,pathlib,re
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parents[4]
V=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else R/'tableros/para_revision/tablero_global/tablero_global_v11.html').resolve().as_uri();O=(R/'tableros/aprobados/sociales/demografia/poblacion.html').as_uri()
CASOS=[('poblacion','',2025,''),('poblacion','13001',2020,'1'),('poblacion','13468',2018,'2'),('vitales','',2024,''),('vitales','13430',2019,''),('vitales','',2026,'')]
JS="""([sc,c,y,s])=>{window.SECCION_BEC=sc;if(!window.AZ)history.replaceState(null,'',sc==='vitales'?'#nacimientos-defunciones':'#');cambiarSeccion();municipio.value=c;anio.value=String(y);sexo.value=s;renderizar();
return document.getElementById('tarjetas').innerText.replace(/\\s+/g,' ')}"""
def corre(url,marco):
    with sync_playwright() as p:
        b=p.chromium.launch(channel='msedge');g=b.new_page(viewport={'width':1440,'height':900});err=[]
        g.on('pageerror',lambda e:err.append(str(e)))
        g.add_init_script("localStorage.setItem('bec-guia-v9','1')");g.goto(url);g.wait_for_timeout(4500)
        f=[x for x in g.frames if x!=g.main_frame][0] if marco else g
        r=[f.evaluate(JS,list(c)) for c in CASOS];b.close();print('errores',err[:3]);return r
a=corre(O,False);v=corre(V+'#t=Demograf%C3%ADa',True)
n=lambda t:re.sub(r'\s|i(?=\s|$)','',t)
for c,x,y in zip(CASOS,a,v): print('OK ' if n(x)==n(y) else 'DIF',c,x[:260] if n(x)==n(y) else f'\n  orig {x}\n  v11  {y}')
