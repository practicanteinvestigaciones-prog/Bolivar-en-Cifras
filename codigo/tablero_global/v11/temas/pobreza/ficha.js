/* Pobreza y condiciones de vida: ficha de la plantilla estándar. Cifras, gráficas y textos son los de pobreza_servicios.html
   (D, S, pestana, render, g, cov…). La base es departamental (Caribe y Colombia): el tema va sin mapa y el territorio se elige arriba. */
{
const G=id=>document.getElementById(id);let AZ=null,quieto=false;
const sec=x=>G(x).closest('section');
const id=(n,k)=>{if(n)n.id=k;return'#'+k};
const titulo=(k,s)=>{const h=s.querySelector('h2'),tp=h.querySelector('.tp'),tip=s.querySelector('.ayuda>.tip'),p=document.createElement('div');p.className='fi';p.id='fi-'+k;
 if(tp){const sp=tp.querySelector('span[id]');h.replaceChildren(sp||tp.querySelector('span').textContent)}if(tip){tip.removeAttribute('role');tip.classList.remove('tip');p.append(tip)}
 const i=document.createElement('button');i.className='bi';i.type='button';i.textContent='i';i.title='Qué muestra y cómo se calcula';h.append(i);if(!h.id)h.id='h-'+k;h.after(p);return h};
const it=(k,t,h,b,d,c)=>({k,t,h,b,d:(d||[]).filter(x=>x&&document.querySelector(x)),c,pinta:()=>{}});
// Pobreza
const sCmp=sec('cCmp'),sGen=sec('cGen');id(sCmp.querySelector('.cab>div[style]'),'ctlCmp');id(sGen.querySelector('.cab>.tabs'),'ctlGen');id(sGen.querySelector('.leyenda:not([id])'),'leyGen');
const izqP=[it('gen','De cada 100',titulo('gen',sec('infGente')),['#infGente'],['#fi-gen']),it('com','Cómo ha cambiado',titulo('com',sec('cComp')),['#leyComp','#cComp','#lecComp'],['#fi-com']),
 it('ing','Ingreso',titulo('ing',sec('cIngL')),['#leyIngL','#cIngL','#lecIng'],['#fi-ing'])];
const derP=[it('cmp','Cómo se compara',titulo('cmp',sCmp),['#leyCmp','#cCmp','#lecCmp'],['#nCmp','#fi-cmp'],['#ctlCmp']),
 it('sex','Hombres y mujeres',titulo('sex',sGen),['#leyGen','#infSexo','#cGen'],['#nGen','#fi-sex'],['#ctlGen'])];
// Servicios públicos
const sSin=sec('listS');id(sSin.querySelector('.cab>.tabs'),'ctlSin');
const izqS=[it('sin','Hogares sin servicio',titulo('sin',sSin),['#listS','#lecCC'],['#nListS','#fi-sin'],['#ctlSin']),it('sev','Cómo ha cambiado',titulo('sev',sec('cSevo')),['#leyS','#cSevo','#lecSevo'],['#fi-sev'])];
const derS=[it('bre','Brecha frente a Colombia',titulo('bre',sec('brecha')),['#brecha','#lecBre'],['#fi-bre'])];
// Déficit habitacional
const sRk=sec('rankD');id(sRk.querySelector('.zs-ley'),'leyRankD');
const izqD=[it('inf','De cada 100 hogares',titulo('inf',sec('infDef')),['#avisoD','#lectDef','#infDef'],['#fi-inf']),it('cmd','Qué le falta',titulo('cmd',sec('compD')),['#compD'],['#fi-cmd'])];
const derD=[it('zon','Cabecera y zona rural',titulo('zon',sec('zonaD')),['#zonaD'],['#fi-zon']),it('rkd','Frente al Caribe',titulo('rkd',sRk),['#leyRankD','#rankD'],['#fi-rkd'])];
// indicadores: los de las tarjetas del tablero (mismas funciones g y cov)
const rango=(a,b)=>{const r=[];for(let y=a;y<=b;y++)r.push(y);return r};
const AD=rango(2023,D.anos[D.anos.length-1]),AS=rango(SY0,SY1);
const inds={
 inc:{n:'Pobreza monetaria',anios:ANOSP(),v:(c,a)=>g(1,+c,a),f:v=>pct(v),fte:'DANE, Pobreza monetaria y desigualdad'},
 ext:{n:'Pobreza monetaria extrema',anios:ANOSP(),v:(c,a)=>g(2,+c,a),f:v=>pct(v),fte:'DANE, Pobreza monetaria y desigualdad'},
 gini:{n:'Coeficiente de Gini',anios:ANOSP(),v:(c,a)=>g(5,+c,a),f:fG,fte:'DANE, Pobreza monetaria y desigualdad'},
 ing:{n:'Ingreso per cápita',anios:ANOSP(),v:(c,a)=>g(6,+c,a),f:fI,fte:'DANE, Pobreza monetaria y desigualdad'},
 def:{n:'Déficit habitacional',anios:AD,v:(c,a)=>{const x=D.H[c+'|'+a+'|Total|Total|'];return x?x[1]:null},f:v=>pct(v),fte:'DANE, Encuesta Nacional de Calidad de Vida'}};
SRV.forEach(s=>inds['s'+s.vid]={n:s.n,anios:AS,v:(c,a)=>cov(s.vid,+c,a),f:v=>pct(v),fte:'DANE, Encuesta Nacional de Calidad de Vida'});
// tarjetas: las de la sección abierta (kpisP o kpisS), copiadas tal cual a la franja de la plantilla
const kp=document.createElement('section');kp.id='kpis-pob';G('principal').append(kp);
const copia=()=>{const o=pestana==='pobreza'?G('kpisP'):pestana==='servicios'?G('kpisS'):null;kp.innerHTML=o?o.innerHTML:'';const k=document.querySelector('[data-kpis]');if(k)k.hidden=!o};
// lectura del pie: el resumen que el tablero escribe en #clave-panel
const lec=document.createElement('p');lec.id='clave-panel';G('principal').append(lec);
const r0=render;render=function(...x){const o=r0.apply(this,x);copia();if(AZ&&!quieto){if(AZ.S.v!==pestana){AZ.S.v=pestana;AZ.S.i=({pobreza:'inc',servicios:'s16',deficit:'def'})[pestana]}
 if(AZ.T.inds[AZ.S.i].anios.includes(S.y))AZ.S.a=S.y;AZ.dibuja()}return o};copia();
const abre=t=>()=>{if(pestana===t)return;quieto=true;pestana=t;render();quieto=false};
const nt=document.createElement('div');nt.id='nt-pob';nt.append(G('principal').querySelector('footer.pie'));G('principal').append(nt);
AZ=ARMAZON({titulo:'Pobreza y condiciones de vida',archivo:'pobreza',terr:'departamento',terrs:'departamentos',geo:[],
 todo:{c:String(BOL),n:E[BOL].n},nombre:c=>E[+c]&&E[+c].n,
 sel:()=>String(S.ent),elegir(c){S.ent=+c;render()},
 reinicia(){quieto=true;S.ent=BOL;S.y=pestana==='pobreza'?PY1:pestana==='servicios'?SY1:AD[AD.length-1];render();quieto=false},
 alAnio(a){if(S.y!==a){S.y=a;quieto=true;render();quieto=false}},alInd(){},
 filtros:[{nodo:'#fDep',title:'Territorio'}],
 tarjetas:{nodo:'#kpis-pob',get inds(){return pestana==='pobreza'?['inc','ext','gini','ing']:pestana==='servicios'?SRV.map(s=>'s'+s.vid):[]},
  ficha(n,caja){const t=kp.children[n];return caja(t.querySelector('h2').textContent+': '+t.querySelector('.v').textContent,[...t.querySelectorAll('.d,.r')].map(x=>x.textContent).filter(Boolean).join('<br>'))}},
 inds,lectura:'#clave-panel',
 vistas:[{k:'pobreza',n:'Pobreza',ind:'inc',alAbrir:abre('pobreza'),izq:izqP,der:derP},{k:'servicios',n:'Servicios públicos',ind:'s16',alAbrir:abre('servicios'),izq:izqS,der:derS},
  {k:'deficit',n:'Déficit habitacional',ind:'def',alAbrir:abre('deficit'),izq:izqD,der:derD}],
 cubierto:['.portada *','#indice *','.filtros *','.sec *','.sec-sub','#kpisP *','#kpisS *','.ayuda *','.card *','.fila2 *','#bloqueD *'],
 notas:['#nt-pob'],csv:()=>exportarVistaCSV(),
 escenas:[{v:'pobreza',i:'inc',l:'gen',r:'cmp'},{v:'pobreza',i:'ing',l:'ing',r:'sex'},{v:'servicios',i:'s16',l:'sin',r:'bre'},{v:'deficit',i:'def',l:'inf',r:'rkd'}]});
window.AZ=AZ;render();
}
