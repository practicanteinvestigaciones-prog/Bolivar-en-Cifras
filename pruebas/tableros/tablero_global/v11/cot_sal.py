# Cotejo v11 frente al tablero aprobado. Uso, desde la raíz del repositorio:
#   python pruebas/tableros/tablero_global/v11/cot_sal.py   (opcional: ruta de otro tablero_global_v11.html)
# Necesita Playwright y Microsoft Edge (channel='msedge'). Debe terminar en «N de N».
import sys,pathlib,re
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parents[4]
V=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else R/'tableros/para_revision/tablero_global/tablero_global_v11.html').resolve().as_uri();O=(R/'tableros/aprobados/sociales/salud/salud.html').as_uri()
CASOS=[dict(tema='afil',dep='13',y=2025),dict(tema='afil',dep='08',y=2020),dict(tema='vac',dep='13',vy='2024',bio=3,mun='13430'),dict(tema='vac',dep='70',vy='2019',bio=0,mun=''),
 dict(tema='mort',ind=6260,per='2022',mun='13001'),dict(tema='mort',ind=6261,per='2019-2021',mun=''),dict(tema='cap',grp='CAMAS',med='hab',naju='',mun='13468'),dict(tema='cap',grp='AMBULANCIAS',med='cant',naju='Pública',mun=''),
 dict(tema='serv',smun='13244',serv='URGENCIAS',naju=''),dict(tema='serv',smun='13001',serv='PSIQUIATRÍA',naju='Privada')]
IDS=['kAfil','afLect','afTit','vaLect','nVaMapa','tMoHero','moNum','nMoMapa','moTop','tCaFicha','caFicha','nCaMapa','caConc','svLect','svBig','svMunSub']
JS="""(c)=>{Object.assign(S,c);render();const o={};%s.forEach(i=>{const e=document.getElementById(i);o[i]=e?e.textContent.replace(/\\s+/g,' ').trim():null});return o}"""%IDS
MAPA="""()=>{const out={};const k=({vac:'vaMapa',mort:'moMapa',cap:'caMapa'})[S.tema];if(!k||!CH[k]||!CH[k].__csv)return null;const az=AZ.T.inds[AZ.S.i];
 let dif=0,n=0;CH[k].__csv.forEach(r=>{const c=r[1],v=az.v(c,AZ.S.a);const ref=S.tema==='vac'?r[4]:S.tema==='mort'?r[5]:(S.med==='hab'?r[6]:r[4]);
 const vv=v==null?null:S.tema==='cap'&&S.med==='hab'?Math.round(v*100)/100:S.tema==='cap'?v:Math.round(v*10)/10;n++;if(!(vv===ref||(vv==null&&ref==null)))dif++});return {n,dif}}"""
def corre(url,marco):
    with sync_playwright() as p:
        b=p.chromium.launch(channel='msedge');g=b.new_page(viewport={'width':1440,'height':900});err=[]
        g.on('pageerror',lambda e:err.append(str(e)[:150]+' '+(e.stack or '')[:500]))
        g.add_init_script("localStorage.setItem('bec-guia-v9','1')");g.goto(url);g.wait_for_timeout(5000)
        f=[x for x in g.frames if x!=g.main_frame][0] if marco else g
        r=[];m=[]
        for c in CASOS:
            r.append(f.evaluate(JS,c))
            if marco:
                if c['tema'] in('vac','mort') and re.match(r'^\d+$',str(c.get('vy',c.get('per','')))): 
                    f.evaluate("a=>{AZ.S.v=S.tema;AZ.S.i=({vac:'va',mort:'mo'})[S.tema];AZ.S.a=a}",int(c.get('vy',c.get('per'))))
                elif c['tema']=='cap': f.evaluate("()=>{AZ.S.v='cap';AZ.S.i='ca';AZ.S.a=D.anio_pob}")
                else: m.append(None);continue
                m.append(f.evaluate(MAPA))
        b.close();print('errores',err[:3]);return r,m
(a,_),(v,m)=corre(O,False),corre(V+'#t=Salud',True)
tot=dif=0
for c,x,y,mm in zip(CASOS,a,v,m):
    N=lambda s:re.sub(r'\s|i$','',s or '');d=[k for k in IDS if N(x[k])!=N(y[k])]
    tot+=1;dif+=bool(d)
    print('OK ' if not d else 'DIF',c,'mapa:',mm)
    for k in d: print('   ',k,'\n     orig',(x[k] or '')[:300],'\n     v11 ',(y[k] or '')[:300])
print(tot-dif,'de',tot,'estados idénticos')
