/* Competitividad: ficha de la plantilla estándar. Cifras, gráficas y textos son los de competitividad.html (D, K, S, render…).
   Dos vistas, las dos pestañas del tablero: Índice departamental (IDC, 33 territorios) e Índice de ciudades (ICC, 44 ciudades).
   Sin mapa grande: el IDC trae su propio mapa de Colombia (queda como panel) y el ICC es por ciudad. */
{
const G=id=>document.getElementById(id);let AZ=null,quieto=false;
const $$=(k,x)=>G(x+'_'+k);
const hold=document.createElement('div');hold.hidden=true;document.body.append(hold);
// título de un panel: un h2 nuevo con la «i»; el texto de ayuda de la sección pasa a la ficha «Cómo leerlo»
const tit=(id,t,ayuda)=>{const h=document.createElement('h2');h.id='h-'+id;h.textContent=t;const i=document.createElement('button');i.className='bi';i.type='button';i.textContent='i';h.append(i);
 const f=document.createElement('div');f.className='fi';f.id='fi-'+id;f.textContent=ayuda||'';hold.append(h,f);return'#h-'+id};
const envuelve=(id,nodos)=>{const w=document.createElement('div');w.id=id;w.className='cmp-cuerpo';nodos[0].before(w);nodos.forEach(n=>w.append(n));return'#'+id};
const ayudaSec=(k,n)=>{const s=G('p-'+k).querySelectorAll('.sec-cab p')[n];return s?s.textContent:''};
const piezas=k=>{const P=G('p-'+k),sec=P.querySelectorAll('section.sec'),it=(id,t,b,ay)=>({k:id,t,h:tit(id,t,ay),b,d:['#fi-'+id],pinta:()=>{}});
 const gen=it('gen-'+k,'Puesto general',[envuelve('cg-'+k,[$$(k,'heroEt'),$$(k,'heroNom'),P.querySelector('.puesto'),$$(k,'sky')])],'Puntaje general del índice (0 a 10) de todos los territorios, de mayor a menor. Clic en una barra para elegir ese territorio.');
 const ros=it('ros-'+k,'Los 13 pilares',[envuelve('cr-'+k,[...sec[0].querySelector('.dos').children[0].children])],ayudaSec(k,0));
 const fyr=it('fyr-'+k,'Fortalezas y retos',[envuelve('cf-'+k,[sec[0].querySelector('.duo')])],'Pilares en los que el territorio ocupa los mejores y los peores puestos.');
 const zc=sec[1].querySelector('.zoom').lastElementChild;
 const zoo=it('zoo-'+k,'Zoom a un pilar',[envuelve('cz-'+k,[sec[1].querySelector('.pils-fila'),...zc.children])],ayudaSec(k,1));
 const r={izq:[gen,ros,zoo],der:[fyr]};
 if(k==='idc')r.der.push(it('map-idc','Mapa del pilar',[envuelve('cm-idc',[...sec[1].querySelector('.zoom').firstElementChild.children])],'Puntaje del pilar elegido en cada departamento.'));
 else r.der.push(it('cmp-icc','Compara dos ciudades',[envuelve('cc-icc',[...sec[2].querySelector('.card').children])],ayudaSec(k,2)));
 return r};
const V={idc:piezas('idc'),icc:piezas('icc')};
// tarjetas: puesto y puntaje general, con los mismos textos de la cabecera del tablero (pastillas)
const kp=document.createElement('div');kp.id='kpis-cmp';G('pie').before(kp);
const tarjetas=()=>{const k=S.tema,t=K[k],c=[`<article class="kpi"><h2>Puesto general</h2><div class="v">${$$(k,'heroPuesto').textContent}</div><span class="d">${$$(k,'heroDe').textContent} ${t.plur} · ${t.sigla} ${S.y}</span></article>`];
 const nom=['Puntaje general','Cambio de puntaje','Cambio de puesto'];
 [...$$(k,'heroCifras').querySelectorAll('.pastilla')].forEach((p,i)=>{const sm=p.querySelector('small'),v=[...p.childNodes].filter(n=>n!==sm).map(n=>n.textContent).join('');c.push(`<article class="kpi"><h2>${nom[i]||''}</h2><div class="v">${v}</div><span class="d">${sm?sm.textContent:''}</span></article>`)});
 kp.innerHTML=c.join('')};
const lec=document.createElement('p');lec.id='lec-cmp';kp.after(lec);
const r0=render;render=function(...x){const o=r0.apply(this,x);tarjetas();lec.textContent=$$(S.tema,'heroLect').textContent;
 if(AZ&&!quieto){if(AZ.S.v!==S.tema){AZ.S.v=S.tema;AZ.S.i=S.tema}AZ.S.a=S.y;AZ.dibuja()}return o};
const ponTema=t=>{if(S.tema===t)return;S.tema=t;quieto=true;render();quieto=false};
tarjetas();lec.textContent=$$(S.tema,'heroLect').textContent;
const ind=(n,k,f)=>({n,anios:K[k].anios,v:()=>null,f:v=>String(v),fte:f});
const fte='Consejo Privado de Competitividad y Universidad del Rosario';
const inds={idc:ind('Índice Departamental de Competitividad','idc',fte),icc:ind('Índice de Competitividad de Ciudades','icc',fte)};
const notas=document.createElement('div');notas.id='nt-cmp';notas.append(G('pieComo'),G('fuente'));G('pie').append(notas);
AZ=ARMAZON({titulo:'Competitividad',archivo:'competitividad',terr:'territorio',terrs:'territorios',geo:[],
 todo:{c:'',n:'Bolívar'},sel:()=>'',nombre:()=>K[S.tema].nomT(foco(S.tema)),elegir(){},
 reinicia(){quieto=true;['tema','dep','ciu','ciu2','y','pil'].forEach(k=>S[k]=INICIAL[k]);render();quieto=false},
 alAnio(a){if(S.y===a)return;S.y=a;quieto=true;render();quieto=false},alInd(){},
 filtros:[{nodo:'#fDep',title:'Departamento'},{nodo:'#fCiu',title:'Ciudad'}],
 tarjetas:{nodo:'#kpis-cmp',get inds(){return Array(kp.children.length).fill(S.tema)},
  ficha(n,caja){const t=kp.children[n];return caja(t.querySelector('h2').textContent+': '+t.querySelector('.v').textContent,t.querySelector('.d').textContent+'<div class="fte">'+fte+'</div>')}},
 inds,lectura:'#lec-cmp',
 vistas:[{k:'idc',n:'Índice departamental',ind:'idc',alAbrir(){ponTema('idc')},...V.idc},{k:'icc',n:'Índice de ciudades',ind:'icc',alAbrir(){ponTema('icc')},...V.icc}],
 cubierto:['.top *','.barra *','.hero *','.sec *','#pie *','#kpis-cmp *'],
 notas:['#nt-cmp'],csv:()=>G('descargarCsv').click(),
 escenas:[{v:'idc',i:'idc',l:'gen-idc',r:'fyr-idc'},{v:'icc',i:'icc',l:'ros-icc',r:'cmp-icc'}]});
const en={fDep:'idc',fCiu:'icc'};Object.entries(en).forEach(([k,v])=>{const l=G(k)&&G(k).closest('label');if(l)l.dataset.en=v});
window.AZ=AZ;render();
}
