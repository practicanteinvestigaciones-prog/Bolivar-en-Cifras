/* Educación: ficha de la plantilla estándar. Cifras, gráficas y textos son los de educacion.html (D, g, MI, render…).
   El mapa es el de los 46 municipios de Bolívar; los departamentos se eligen en «Territorio». */
{
const G=id=>document.getElementById(id);let AZ=null,quieto=false;
const sec=id=>G(id).closest('section');
// título de cada panel: el h2 del tablero, con la «i» de la plantilla; su ayuda (si tiene) pasa a la ficha del panel
const titulo=(k,h,s)=>{s=s||h.closest('section');const tp=h.querySelector('.tp'),tip=s&&s.querySelector('.tip'),p=document.createElement('div');p.className='fi';p.id='fi-'+k;
 if(tp){tp.querySelector('.i')?.remove();h.textContent=tp.textContent}if(tip){tip.removeAttribute('role');tip.classList.remove('tip');p.append(tip)}
 const i=document.createElement('button');i.className='bi';i.type='button';i.textContent='i';i.title='Qué muestra y cómo se calcula';h.append(i);if(!h.id)h.id='h-'+k;h.after(p);
 const c=s&&s.querySelector('.bec-clave');if(c)c.id='cl-'+k;return h};
const id=(n,k)=>{if(n)n.id=k;return'#'+k};
// paneles: [clave, pestaña, título, gráficas, notas, controles]
const it=(k,t,h,b,d,c)=>({k,t,h,b,d:d.filter(x=>x&&document.querySelector(x)),c,pinta:()=>{}});
const P=x=>G('p-'+x);
const hAcc=titulo('pg',P('acceso').querySelector('.sec h2'),sec('pgAcc'));id(sec('pgAcc').querySelector('.pg-w'),'pgw-acc');id(P('acceso').querySelector('.sec-sub'),'sub-acc');
const hTra=titulo('tray',P('trayectoria').querySelector('.sec h2'),sec('pgTray'));id(P('trayectoria').querySelector('.sec-sub'),'sub-tra');
const izqA=[it('pg','Como 100 personas',hAcc,['#pgw-acc'],['#sub-acc','#fi-pg'],['#chNiv']),
 it('cob','Cobertura',titulo('cob',sec('cCob').querySelector('h2')),['#lCob','#cCob'],['#sCob','#fi-cob','#nCob']),
 it('mat','Matrícula',titulo('mat',sec('cMat').querySelector('h2')),['#lMat','#cMat'],['#sMat','#fi-mat','#nMat']),
 it('esc','Dónde se pierden',titulo('esc',sec('cEsc').querySelector('h2')),['#lEsc','#cEsc'],['#fi-esc','#nEsc'])];
const derA=['evo','rank',it('sed','Sedes',titulo('sed',sec('cSed').querySelector('h2')),['#lSedH','#cSed','#lSed','#wafSed'],['#sSed','#fi-sed']),
 it('eps','Estudiantes por sede',titulo('eps',sec('cEps').querySelector('h2')),['#epsSed','#lEps','#cEps'],['#sEps','#fi-eps','#nSed'])];
const izqT=[it('tray','Como 100 estudiantes',hTra,['#txTray','#pgTray','#lecCien'],['#sub-tra','#fi-tray'],['#chTn']),
 it('tr','Aprobación y deserción',titulo('tr',G('tTr')),['#lTr','#cTr'],['#sTr','#fi-tr','#nTr'],['#chTi']),
 it('ext','Extraedad',titulo('ext',sec('extra').querySelector('h2')),['#extra','#lecExt'],[id(sec('extra').querySelector('.sub'),'sExt'),'#fi-ext'])];
const derT=['evo','rank',it('tra','Tránsito entre niveles',titulo('tra',sec('puentes').querySelector('h2')),['#puentes'],[id(sec('puentes').querySelector('.sub'),'sTra'),'#fi-tra','#nTra'])];
const semQ=G('bloqueQ').querySelector('.tabs');semQ.id='semQ';id(G('bloqueQ').querySelector('.cab>.nota'),'nSem');id(P('calidad').querySelector('.sec-sub'),'sub-cal');
const izqC=[it('q','Puntaje por año',titulo('q',G('tQ')),['#avisoQ','#lQ','#cQ'],['#sQ','#fi-q','#nSem','#sub-cal'],['#semQ','#chQ']),
 it('rad','Por prueba',titulo('rad',sec('cRad').querySelector('h2')),['#lRad','#cRad','#lecRad'],['#sSbP','#fi-rad']),
 it('pl','Planteles',titulo('pl',sec('cPl').querySelector('h2')),['#lPl','#cPl'],['#sPl','#fi-pl']),
 it('sbx','Cobertura y puntaje',titulo('sbx',sec('cSbX').querySelector('h2')),['#cSbX','#lecSbX'],[id(sec('cSbX').querySelector('.sub'),'sSbX'),'#fi-sbx'])];
const sR=sec('cRel'),ejes=sR.querySelector('.cab>div[style]');ejes.id='ejesRel';id(sR.querySelector('.cab .sub'),'sRel');id(P('municipios').querySelector('.sec-sub'),'sub-mun');
const izqM=[it('rel','Comparar dos indicadores',titulo('rel',sR.querySelector('h2')),['#cRel','#lecRel'],['#sRel','#fi-rel','#sub-mun'],['#ejesRel'])];
// indicadores del mapa: los mismos del mapa de municipios del tablero (MI), con su clave y su formato
const FTE='Ministerio de Educación Nacional: SINEB, SIMAT; ICFES',byCod={};E.forEach((d,i)=>{if(i>=ND)byCod[d.c]=i});
const inds={};MI.forEach((m,i)=>{const an=ANOS().filter(y=>[...Array(NE).keys()].some(e=>g(m.k(),e,y)!==null));
 inds['m'+i]={n:m.t,anios:an,v:(c,a)=>g(m.k(),+c,a),f:v=>m.f(v),fte:'Ministerio de Educación Nacional: SINEB',ref:{n:'Bolívar',v:a=>g(m.k(),BOL,a)},
  ficha:(c,a)=>{const b=g(m.k(),BOL,a),co=g(m.k(),COL,a);return`Bolívar: <b>${b===null?'sin dato':m.f(b)}</b><br>Colombia: <b>${co===null?'sin dato':m.f(co)}</b>`},sin:()=>'Sin dato publicado para este municipio y año.'}});
// frase del pie: las mismas cifras de las tarjetas
const lec=document.createElement('p');lec.id='lec-edu';G('original').append(lec);
const frase=()=>{const e=S.ent,y=S.y,v=(k,f)=>{const x=g(k,e,y);return x===null?'sin dato':f(x)};
 lec.innerHTML=`En ${y}, en <b>${esc(eName(e))}</b>, la cobertura neta fue de <b>${v('cobertura_neta|Total|Total',pct)}</b> y la deserción, de <b>${v(sk('desercion','Total'),x=>pct(x))}</b> (${SECN[S.sec]}). Matrícula: <b>${v(sk('matricula_todos_los_grados','Total'),x=>miles(x))}</b> estudiantes.`};
const r0=render;render=function(...x){const o=r0.apply(this,x);frase();document.dispatchEvent(new Event('change'));if(AZ&&!quieto){if(AZ.T.inds[AZ.S.i].anios.includes(S.y))AZ.S.a=S.y;AZ.dibuja()}return o};frase();
const abre=t=>()=>{if(S.tab===t)return;quieto=true;setTab(t);quieto=false};
// fuente, método y definiciones
const nt=document.createElement('div');nt.id='nt-edu';nt.innerHTML='<h2>Fuente y método</h2>'+[...G('principal').querySelectorAll('footer.pie>div')].map(x=>'<p>'+x.innerHTML+'</p>').join('')+'<h3>Definiciones</h3>'+Object.values(DEF).map(x=>'<p>'+x+'</p>').join('');G('original').append(nt);
AZ=ARMAZON({titulo:'Educación',archivo:'educacion',terr:'municipio',terrs:'municipios',mapaAria:'Mapa de Bolívar por municipio',verTodo:'Ver todo Bolívar',acerca:.45,
 geo:GEO.features.filter(f=>byCod[+f.properties.cod_divipola]!==undefined).map(f=>{const e=byCod[+f.properties.cod_divipola];return{c:String(e),n:E[e].n,g:f.geometry}}),
 todo:{c:String(BOL),n:'Bolívar'},nombre:c=>E[+c]&&E[+c].n,
 sel:()=>String(S.ent),elegir(c){S.ent=+c;render()},
 reinicia(){quieto=true;G('becReset').click();quieto=false},
 alAnio(a){if(S.y!==a){S.y=a;quieto=true;render();quieto=false}},alInd(k){S.mi=+k.slice(1)},
 filtros:[{nodo:'#fEnt',title:'Territorio'},{nodo:'#fSec',title:'Sector'}],
 tarjetas:{nodo:'#kpis',inds:['m0','m1','m8','m3','>q'],ficha(n,caja){const t=G('kpis').children[n],tip=t.querySelector('.tip');return caja(t.querySelector('h2').textContent.replace(/i$/,'')+': '+t.querySelector('.v').textContent,[...t.querySelectorAll('.d,.r')].map(x=>x.textContent).filter(Boolean).join('<br>')+(tip?`<div class="sep">${tip.innerHTML}</div>`:'')+`<div class="fte">${FTE}</div>`)}},
 inds,lectura:'#lec-edu',
 vistas:[{k:'acceso',n:'Acceso y cobertura',ind:'m0',alAbrir:abre('acceso'),izq:izqA,der:derA},{k:'trayectoria',n:'Trayectoria',ind:'m3',alAbrir:abre('trayectoria'),izq:izqT,der:derT},
  {k:'calidad',n:'Calidad',ind:'m0',alAbrir:abre('calidad'),izq:izqC,der:['evo','rank']},{k:'municipios',n:'Municipios',ind:'m0',alAbrir:abre('municipios'),izq:izqM,der:['rank','evo']}],
 cubierto:['#cMapa','#rk','.rk-h','.ramp *','#refMapa','#nMapa','.sec *','.sec-sub','#chipA','#chipT','#chipQ','#chipMu','footer.pie *'],
 notas:['#nt-edu'],csv:()=>G('becCsv').click(),
 escenas:[{v:'acceso',i:'m0',l:'pg',r:'rank'},{v:'acceso',i:'m1',l:'cob',r:'evo'},{v:'trayectoria',i:'m3',l:'tr',r:'rank'},{v:'calidad',i:'m0',l:'q',r:'evo'},{v:'municipios',i:'m7',l:'rel',r:'rank'}]});
window.AZ=AZ;
}
