/* Salud: ficha de la plantilla estándar. Cifras, gráficas y textos son los de salud.html (D, S, render, agregado, capSum…).
   El mapa grande muestra, en cada sección, el mismo dato municipal que el mapa de esa sección en el tablero aprobado.
   Aseguramiento solo tiene datos por departamento: esa sección va sin mapa. */
{
const G=id=>document.getElementById(id);let AZ=null,quieto=false;
const sec=x=>(typeof x==='string'?G(x):x).closest('section');
const id=(n,k)=>{if(n)n.id=k;return'#'+k};
// título del panel: el h2 del tablero con la «i» de la plantilla; su ayuda (.tip) pasa a la ficha del panel
const titulo=(k,s)=>{const h=s.querySelector('h2'),tp=h.querySelector('.tp'),tip=s.querySelector('.ayuda>.tip'),p=document.createElement('div');p.className='fi';p.id='fi-'+k;
 if(tp){const sp=tp.querySelector('span[id]');h.replaceChildren(sp||tp.textContent)}if(tip){tip.removeAttribute('role');tip.classList.remove('tip');p.append(tip)}
 const i=document.createElement('button');i.className='bi';i.type='button';i.textContent='i';i.title='Qué muestra y cómo se calcula';h.append(i);if(!h.id)h.id='h-'+k;h.after(p);return h};
const it=(k,t,h,b,d,c)=>({k,t,h,b,d:(d||[]).filter(x=>x&&document.querySelector(x)),c,pinta:()=>{}});
// Aseguramiento
const izqAf=[it('reg','Regímenes',titulo('reg',sec('afGrupos')),['#afGrupos'],['#fi-reg']),it('ser','Año a año',titulo('ser',sec('afSerie')),['#lAfSerie','#afSerie'],['#fi-ser'])];
const derAf=[it('car','Frente al Caribe',titulo('car',sec('afComp')),['#lAfComp','#afComp'],['#fi-car']),it('inf','Informalidad',titulo('inf',sec('afInf')),['#afInf'],['#afInfNota','#fi-inf'])];
// Vacunación
const izqVa=[it('vca','Frente al Caribe',titulo('vca',sec('vaDots')),['#vaDots'],['#fi-vca'])];
// Mortalidad
const sTop=sec('moTop'),hTop=sTop.querySelector('.mo-mapa h3');hTop.id='tMoTop';
const izqMo=[it('ind','Indicadores',titulo('ind',sec('moLista')),['#moLista'],['#nMoLista','#fi-ind']),
 it('tas','Tasa y muertes',titulo('tas',sec('moNum')),['#moNum','#lMoBarras','#moBarras'],['#fi-tas']),
 it('top','Dónde hay más casos',hTop,['#moTop'],['#fi-top']),
 it('cau','Causas',titulo('cau',sec('moCausas')),['#moCausas'],['#nMoCausas','#fi-cau']),
 it('man','Antes y ahora',titulo('man',sec('moMan')),['#lMoMan','#moMan'],['#nMoMan','#fi-man'],[id(sec('moMan').querySelector('.mo-sel'),'moSel')])];
{const f=document.createElement('div');f.className='fi';f.id='fi-top';f.append(G('sMoMapa'));hTop.after(f)}
// Capacidad instalada
const sFi=sec('caFicha');id(sFi.querySelector('h3'),'caTipoT');id(sec('caMapa').querySelector('.ca-med'),'caMed');id(sec('caConc').querySelector('.ca-sinw'),'caSinW');
const izqCa=[it('fic','Recurso',titulo('fic',sFi),['#caFicha','#caTipoT','#caTipo'],['#nCaFicha','#fi-fic'],['#caSel','#caMed']),
 it('con','Concentración',titulo('con',sec('caConc')),['#caConc','#caConcLey','#caSinW'],['#nCaConc','#fi-con'])];
// Servicios por municipio
const cMun=G('svMunTit').closest('section'),cCua=G('svCuad').closest('section');id(G('svCuad').parentNode,'svCuadW');id(cCua.querySelector('h2'),'tSvCuad');id(cCua.querySelector('.sv-sub'),'sSvCuad');id(cCua.querySelector('.sv-ley'),'lSvCuad');
const izqSv=[it('mun','El municipio',G('svMunTit'),['#svBig','#svPasos','#svMunSub','#svFaltaT','#svFalta',id(cMun.querySelector('.sv-todos'),'svTodosW')],[]),
 it('cua','Servicios principales',G('tSvCuad'),['#lSvCuad','#svCuadW'],['#sSvCuad'])];
// indicadores del mapa: los mismos valores que dibuja cada mapa del tablero
const FS='Ministerio de Salud',NOMS=['No habilitado','Solo a distancia, en casa o en jornadas','Se atiende en una sede'];
// c = '' es todo Bolívar: suma de los 46 municipios (como la ficha del recurso del tablero)
const capV=c=>{const v=capSum(r=>(!c||r[0]===c)&&r[1]===S.grp&&(!S.naju||r[3]===S.naju)),p=c?D.pob[c]:Object.values(D.pob).reduce((a,b)=>a+b,0);return S.med==='hab'?(p?v/p*1000:null):v};
const inds={
 af:{n:'Afiliados al sistema de salud',anios:D.af[BOL].map(r=>r[0]),v:()=>null,f:v=>miles(v),fte:FS+', BDUA'},
 va:{get n(){return 'Cobertura de '+vNom(S.bio)},anios:VANUAL.map(Number),v:(c,a)=>{const x=c?D.vacm.find(z=>z[0]===c&&z[1]===String(a)&&z[2]===S.bio):vac(BOL,String(a),S.bio);return x?x[3]*100:null},f:v=>pct(v),
  fte:FS+', repositorio de coberturas del PAI',ref:{n:'Bolívar',v:a=>{const x=vac(BOL,String(a),S.bio);return x?x[3]*100:null}}},
 mo:{get n(){return MI[S.ind].nombre},anios:MANIOS,v:(c,a)=>{const g=c?agregado(D.mm,c,S.ind,{a,b:a}):agregado(D.md,BOL,S.ind,{a,b:a});return g?g.t:null},f:v=>miles(v,1),
  fte:'DANE, Estadísticas Vitales',ref:{n:'Bolívar',v:a=>{const g=agregado(D.md,BOL,S.ind,{a,b:a});return g?g.t:null}},sin:()=>'Sin registro para este municipio, indicador y año.'},
 ca:{get n(){return NGRP[S.grp]+(S.med==='hab'?' por 1.000 habitantes':'')+(S.naju?' ('+S.naju.toLowerCase()+')':'')},anios:[D.anio_pob],v:c=>capV(c),f:v=>miles(v,S.med==='hab'?2:0),fte:FS+', REPS (corte '+D.corte_reps+')'},
 sv:{get n(){return nomS(S.serv)+(S.naju?' ('+S.naju.toLowerCase()+')':'')},anios:[D.anio_pob],v:c=>estadoS(c,S.serv),f:v=>NOMS[v],fte:FS+', REPS (corte '+D.corte_serv+')'}};
// lectura del pie: la frase del tablero para la sección abierta
const lec=document.createElement('p');lec.id='lec-sal';G('principal').append(lec);
const LEC={afil:'afLect',vac:'vaLect',mort:'nMoMapa',cap:'nCaMapa',serv:'svLect'};
const frase=()=>{const o=G(LEC[S.tema]);lec.innerHTML=o?o.innerHTML:''};
const anioDe=()=>S.tema==='afil'?S.y:S.tema==='vac'?+S.vy:S.tema==='mort'?(/^\d+$/.test(S.per)?+S.per:null):D.anio_pob;
const r0=render;render=function(...x){const o=r0.apply(this,x);frase();const k=document.querySelector('[data-kpis]');if(k)k.hidden=S.tema!=='afil';
 if(AZ&&!quieto){if(AZ.S.v!==S.tema){AZ.S.v=S.tema;AZ.S.i=({afil:'af',vac:'va',mort:'mo',cap:'ca',serv:'sv'})[S.tema]}const a=anioDe();if(a!=null&&AZ.T.inds[AZ.S.i].anios.includes(a))AZ.S.a=a;AZ.dibuja()}return o};
const abre=t=>()=>{if(S.tema===t)return;quieto=true;S.tema=t;render();quieto=false};
const notas=document.createElement('div');notas.id='nt-sal';notas.append(G('principal').querySelector(':scope>footer'));G('principal').append(notas);
AZ=ARMAZON({titulo:'Salud',archivo:'salud',terr:'municipio',terrs:'municipios',mapaAria:'Mapa de Bolívar por municipio',verTodo:'Ver todo Bolívar',acerca:.45,
 geo:D.geo.features.filter(f=>D.mun.includes(f.properties.cod_divipola)).map(f=>({c:f.properties.cod_divipola,n:nom(f.properties.cod_divipola),g:f.geometry})),
 todo:{c:'',n:'Bolívar'},
 sel:()=>S.tema==='serv'?S.smun:S.mun,
 elegir(c){if(S.tema==='serv'&&!c)c=INICIAL.smun;elegirMunicipio(S.tema==='serv'?'serv':'mun',c)},
 reinicia(){Object.assign(S,INICIAL);MAP_SELECTED.mun=MAP_ZOOM.mun=MAP_SELECTED.serv=MAP_ZOOM.serv=false;quieto=true;render();quieto=false},
 alAnio(a){quieto=true;if(S.tema==='afil')S.y=a;else if(S.tema==='vac')S.vy=String(a);else if(S.tema==='mort')S.per=String(a);render();quieto=false},alInd(){},
 filtros:[{nodo:'#fDep',title:'Departamento'},{nodo:'#fBio',title:'Vacuna'},{nodo:'#fPer',title:'Periodo'},{nodo:'#fServ',title:'Servicio'},{nodo:'#fNaju',title:'Naturaleza'}],
 tarjetas:{nodo:'#kAfil',inds:['af','af','af','af'],ficha(n,caja){const t=G('kAfil').children[n],d=t.querySelector('.def');return caja(t.querySelector('h2').textContent+': '+t.querySelector('.v').textContent,(t.querySelector('.d')?t.querySelector('.d').textContent:'')+(d?`<div class="sep">${d.innerHTML}</div>`:''))}},
 inds,lectura:'#lec-sal',
 vistas:[{k:'afil',n:'Aseguramiento',ind:'af',sinMapa:true,alAbrir:abre('afil'),izq:izqAf,der:derAf},
  {k:'vac',n:'Vacunación',ind:'va',alAbrir:abre('vac'),izq:izqVa,der:['evo','rank']},
  {k:'mort',n:'Mortalidad',ind:'mo',alAbrir:abre('mort'),izq:izqMo,der:['evo','rank']},
  {k:'cap',n:'Capacidad instalada',ind:'ca',alAbrir:abre('cap'),izq:izqCa,der:['rank']},
  {k:'serv',n:'Servicios por municipio',ind:'sv',alAbrir:abre('serv'),izq:izqSv,der:['rank']}],
 cubierto:['#vaMapa','#moMapa','#caMapa','#svMapa','#corte *','.temas *','#principal > section','.sv-ley','.ayuda *','.fila2 > section *','.mo-mapa *','.ca-top *','.sv-grid *','#p-serv > section *','#p-red *','#kRed *','#avRed'],
 notas:['#nt-sal'],csv:()=>G('bec-csv').click(),
 escenas:[{v:'afil',i:'af',l:'reg',r:'car'},{v:'vac',i:'va',l:'vca',r:'rank'},{v:'mort',i:'mo',l:'tas',r:'evo'},{v:'cap',i:'ca',l:'fic',r:'rank'},{v:'serv',i:'sv',l:'mun',r:'rank'}]});
// filtros que solo valen en una sección (como en el tablero aprobado)
{const en={fDep:'afil vac',fBio:'vac',fPer:'mort',fServ:'serv',fNaju:'serv cap'};Object.entries(en).forEach(([k,v])=>{const l=G(k)&&G(k).closest('label');if(l)l.dataset.en=v});}
window.AZ=AZ;render();
}
