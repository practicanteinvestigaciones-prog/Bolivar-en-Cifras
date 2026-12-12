# Cotejo v11 frente al tablero aprobado. Uso, desde la raíz del repositorio:
#   python pruebas/tableros/tablero_global/v11/cot_pob.py   (opcional: ruta de otro tablero_global_v11.html)
# Necesita Playwright y Microsoft Edge (channel='msedge'). Debe terminar en «N de N».
import sys,pathlib,re
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parents[4]
V=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else R/'tableros/para_revision/tablero_global/tablero_global_v11.html').resolve().as_uri();O=(R/'tableros/aprobados/sociales/pobreza_servicios/pobreza_servicios.html').as_uri()
CASOS=[('pobreza',None,2025,'inc','evo','p'),('pobreza','Atlántico',2022,'gini','rank','e'),('pobreza','Colombia',2024,'ing','heat','p'),('servicios',None,2025,'inc','evo','p'),('servicios','San Andrés',2021,'inc','evo','p'),
 ('deficit',None,2024,'inc','evo','p'),('deficit','La Guajira',2025,'inc','evo','p'),('deficit','Colombia',2023,'inc','evo','p')]
IDS=['kpisP','infGente','lecComp','lecIng','lecCmp','nCmp','infSexo','nGen','kpisS','listS','lecCC','brecha','lecBre','lecSevo','lectDef','infDef','compD','zonaD','rankD','clave-panel']
JS="""([p,n,y,i,v,gg])=>{pestana=p;S.ent=n?E.findIndex(d=>d.n===n):BOL;S.y=y;S.ind=i;S.vista=v;S.g=gg;render();const o={};%s.forEach(k=>{const e=document.getElementById(k);o[k]=e?e.textContent.replace(/\\s+/g,'').trim():null});o.cmp=JSON.stringify((echarts.getInstanceByDom(document.getElementById('cCmp'))||{getOption:()=>({})}).getOption().series?.map(s=>s.data));return o}"""%IDS
def corre(url,marco):
    with sync_playwright() as p:
        b=p.chromium.launch(channel='msedge');g=b.new_page(viewport={'width':1440,'height':900});err=[]
        g.on('pageerror',lambda e:err.append(str(e)[:200]))
        g.add_init_script("localStorage.setItem('bec-guia-v9','1')");g.goto(url);g.wait_for_timeout(5000)
        f=[x for x in g.frames if x!=g.main_frame][0] if marco else g
        r=[f.evaluate(JS,list(c)) for c in CASOS];b.close();print('errores',err[:3]);return r
a=corre(O,False);v=corre(V+'#t=Pobreza%20y%20condiciones%20de%20vida',True);ok=0
for c,x,y in zip(CASOS,a,v):
    d=[k for k in IDS+['cmp'] if x[k]!=y[k]];ok+=not d
    print('OK ' if not d else 'DIF',c)
    for k in d: print('   ',k,'\n     orig',(x[k] or '')[:250],'\n     v11 ',(y[k] or '')[:250])
print(ok,'de',len(CASOS))
