/* capa11.js — la navegación que ya tiene Mercado laboral (v7 a v10), ahora en la plantilla común de los temas.
   Corre dentro de cada tema, después de armazon.js y de la ficha. No toca datos ni cifras: solo reubica controles.
   1. migas «Inicio › grupo › tema» (los menús los abre el tablero de afuera)  2. filtros con buscador  3. menú «Más»
   4. mapa en tres tamaños (normal, grande con lista, oculto) y «Comparar» con palabras  5. «Está viendo…» y fichas de filtros
   6. «Cómo leerlo» con palabras  7. mapa opcional: si el tema (o la vista, con sinMapa) no trae mapa, el cuerpo ocupa todo el ancho;
   un filtro con data-en="vista1 vista2" solo aparece en esas vistas */
window.CAPA11=function(){
const I=window.AZI;if(!I||I.CAPA)return;
const {S,T}=I,q=(s,r=document)=>r.querySelector(s),qa=(s,r=document)=>[...r.querySelectorAll(s)],Z=id=>document.getElementById('az-'+id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const manda=o=>{try{parent.postMessage({bec:T.titulo,...o},'*')}catch(e){}};
const ini=window.INICIAL||{},app=q('.app'),SIN_MAPA=!T.geo||!T.geo.length;
const SV=d=>`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`,FLE='<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2.500 4.500 6 8l3.500-3.500"/></svg>';
const AMP='M14 4h6v6M20 4l-7 7M10 20H4v-6M4 20l7-7',RED='M4 14h6v6M10 14l-7 7M20 10h-6V4M14 10l7-7',IZQ='M15 6l-6 6 6 6',DER='M9 6l6 6-6 6';
app.classList.add('c11');

/* 1. migas */
const h1=q('.barra h1'),nav=document.createElement('nav');nav.className='migas';nav.setAttribute('aria-label','Está en');
nav.innerHTML=`<ol><li><button type="button" data-m="casa">Inicio</button></li>${ini.g11?`<li class="m-g"><button type="button" data-m="g" aria-haspopup="true" aria-expanded="false">${esc(ini.g11)}${FLE}</button></li>`:''}<li aria-current="page"><button type="button" data-m="t" class="m-t" aria-haspopup="true" aria-expanded="false" title="Cambiar de tema">${esc(T.titulo)}${FLE}</button></li></ol>`;
h1.classList.add('oculto');Z('casa').hidden=true;h1.after(nav);
nav.onclick=e=>{const b=e.target.closest('[data-m]');if(!b)return;const r=b.getBoundingClientRect(),ya=b.getAttribute('aria-expanded')==='true';
 qa('[data-m]',nav).forEach(x=>x.setAttribute('aria-expanded','false'));if(ya)return manda({m11:''});if(b.dataset.m!=='casa')b.setAttribute('aria-expanded','true');manda({m11:b.dataset.m,r:[r.left,r.bottom]})};
addEventListener('message',e=>{if(e.source===parent&&e.data&&e.data.m11cerro){qa('[data-m]',nav).forEach(x=>x.setAttribute('aria-expanded','false'));const b=q('[data-m="'+e.data.m11cerro+'"]',nav);if(b&&e.data.foco)b.focus()}});
document.addEventListener('pointerdown',()=>{if(q('[aria-expanded=true]',nav)){qa('[data-m]',nav).forEach(x=>x.setAttribute('aria-expanded','false'));manda({m11:''})}});
document.addEventListener('keydown',e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();manda({bus11:1})}});

/* 2. filtros: cada lista del tema pasa a un botón con buscador (Filtro, el mismo de Mercado laboral) */
const NFI={'Comparar con otro departamento':'Comparar con'},FL=[];
qa('#az-campos>label').forEach(l=>{const s=q('select',l);if(!s)return l.classList.add('c11-propio');
 const d=document.createElement('div');l.classList.add('oculto');l.after(d);const f={s,d,l,etq:NFI[l.title]||l.title||s.getAttribute('aria-label')||'Filtro',firma:''};FL.push(f)});
function filtros(){FL.forEach(f=>{f.d.hidden=f.l.dataset.en!==undefined&&!f.l.dataset.en.split(' ').includes(S.v);const op=[...f.s.options].filter(o=>!o.hidden).map(o=>[o.value,o.textContent.trim()]),firma=op.map(x=>x.join('=')).join('|');
 if(firma!==f.firma){f.firma=firma;const vacio=op.find(x=>x[0]==='');f.F=Filtro(f.d,{etq:f.etq,opciones:op.filter(x=>x[0]!==''),ninguno:vacio?vacio[1]:null,valor:f.s.value,alElegir:v=>{f.s.value=v;f.s.dispatchEvent(new Event('change',{bubbles:true}))}})}
 f.F.inhabilita([...f.s.options].filter(o=>o.disabled).map(o=>o.value));f.F.pon(f.s.value)})}

/* 3. menú «Más»: las cuatro acciones de siempre, con nombre */
const men=document.createElement('details');men.className='menu';
men.innerHTML='<summary aria-label="Más opciones"><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="3" cy="8" r="1.6"/><circle cx="8" cy="8" r="1.6"/><circle cx="13" cy="8" r="1.6"/></svg>Más</summary><div></div>';
[['pres','M3 4h18v12H3zM12 16v4M8 20h8','Presentar'],['csv','M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5','Descargar los datos (CSV)'],['bnotas','M12 11v5.500M12 7.500v.2','Fuente, método y definiciones'],['reset','M4 10a8 8 0 1 1 1 8M4 4v6h6','Restablecer filtros']].forEach(([id,d,t])=>{const b=Z(id);if(!b)return;b.className='';b.removeAttribute('title');b.removeAttribute('aria-label');b.innerHTML=(id==='bnotas'?'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="'+d+'"/></svg>':SV(d))+t;q('div',men).append(b)});
q('.barra .filtros').append(men);q('div',men).addEventListener('click',()=>men.open=false);
document.addEventListener('pointerdown',e=>{if(men.open&&!men.contains(e.target))men.open=false});

/* 4. mapa: grande (con la lista al lado), normal u oculto */
let W=ini.w11||'n',modoC=false;const M=q('.mapa');
M.insertAdjacentHTML('afterbegin',`<div class="mbot"><button type="button" id="m11-am"></button><button type="button" id="m11-re" title="Ocultar el mapa para ver las gráficas más grandes" aria-label="Ocultar el mapa">${SV(IZQ)}<span>Ocultar</span></button></div>
 <button type="button" id="m11-mini" title="Abrir el mapa">${SV(DER)}<span></span></button>`);
if(T.comparar)q('header',M).insertAdjacentHTML('afterend','<div class="cmpz" id="m11-cz"></div>');
const comp=document.createElement('section');comp.className='comp11';comp.setAttribute('aria-label','Lista para comparar');Z('cuerpo').append(comp);
const tam=w=>{W=w;app.classList.toggle('w-a',w==='a');app.classList.toggle('w-r',w==='r');I.para();modoC=false;setTimeout(I.ajusta,30);dibuja11()};
q('#m11-am').onclick=()=>tam(W==='a'?'n':'a');q('#m11-re').onclick=()=>tam('r');q('#m11-mini').onclick=()=>tam('n');
q('#lienzo').addEventListener('click',e=>{const c=e.target.dataset&&e.target.dataset.c;if(!c||!modoC)return;e.stopImmediatePropagation();modoC=false;if(c!==I.sel())T.comparar(c);else dibuja11()},true);
M.addEventListener('click',e=>{const b=e.target.closest('[data-c11]');if(!b)return;const k=b.dataset.c11;if(k==='elige'){modoC=!modoC;dibuja11()}else if(k==='quita')quitaC()});
function quitaC(){const s=FL.find(f=>f.etq==='Comparar con');if(s&&[...s.s.options].some(o=>o.value==='')){s.s.value='';s.s.dispatchEvent(new Event('change',{bubbles:true}))}}
comp.addEventListener('click',e=>{const b=e.target.closest('[data-cf]');if(b)T.elegir(b.dataset.cf)});

/* 5. «Está viendo…» y fichas de filtros activos */
const F9=document.createElement('div');F9.className='f9';F9.setAttribute('role','group');F9.setAttribute('aria-label','Filtros activos');
const D0=I.sel();let f9antes=null;
function fichas(){const f=[I.sel()!==D0&&['d',T.terr?T.terr[0].toUpperCase()+T.terr.slice(1):'Territorio',I.nomS()],S.a!==I.ult(S.i)&&['a','Año',I.et(S.a)]].filter(Boolean),ids=f.map(x=>x[0]+x[2]).join('|');
 const nuevo=new Set(f9antes===null?[]:f.map(x=>x[0]+x[2]).filter(x=>!f9antes.split('|').includes(x)));f9antes=ids;
 const c=I.cmp()?`, comparado con <b>${esc(I.NOM[I.cmp()])}</b>`:'';
 F9.innerHTML=f.length?'<span class="f9-e">Filtros:</span>'+f.map(([k,n,v])=>`<span class="f9-c${nuevo.has(k+v)?' nuevo':''}">${n} · <b>${esc(v)}</b><button type="button" data-f9="${k}" aria-label="Quitar ${n}: ${esc(v)}"><svg viewBox="0 0 12 12" aria-hidden="true"><path d="M3 3l6 6M9 3l-6 6"/></svg></button></span>`).join('')+(f.length>1?'<button type="button" class="f9-x" data-f9="todo">Quitar todos</button>':'')+(c?`<span class="f9-0">${c.slice(2)}</span>`:'')
  :`<span class="f9-0">Está viendo <b>${esc(I.nomS())}</b>, <b>${esc(I.et(S.a))}</b>${c}. ${app.classList.contains('sin-mapa')?'Cambie esto arriba.':'Cambie esto arriba o haga clic en el mapa.'}</span>`;
 if(F9.parentNode!==Z('cuerpo')||F9!==Z('cuerpo').firstChild)Z('cuerpo').prepend(F9)}
F9.onclick=e=>{const b=e.target.closest('[data-f9]');if(!b)return;const k=b.dataset.f9;I.para();
 if((k==='d'||k==='todo')&&I.sel()!==D0)T.elegir(D0);if(k==='a'||k==='todo')I.pon({a:I.ult(S.i)})};

/* 6. «Cómo leerlo»: la «i» del título pasa a la derecha, con palabras */
function leerlo(){Object.values(I.HOJA).forEach(H=>{const b=q('.bi',H.tt);if(!b||b.dataset.c11)return;b.dataset.c11=1;b.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 11v5.500M12 7.500v.2"/></svg><span>Cómo leerlo</span>';b.title='Cómo leerlo, definición y fuente';H.tt.append(b)})}

/* lo que cambia con cada clic */
function dibuja11(){const vs=(T.vistas||[]).find(v=>v.k===S.v),sm=SIN_MAPA||!!(vs&&vs.sinMapa);app.classList.toggle('sin-mapa',sm);q('#m11-am').hidden=q('#m11-re').hidden=sm;filtros();fichas();leerlo();
 const i=I.IN(),s=I.sel(),k=I.cmp(),v=I.V(s);
 q('#m11-am').innerHTML=SV(W==='a'?RED:AMP)+`<span>${W==='a'?'Tamaño normal':'Mapa grande'}</span>`;q('#m11-am').title=W==='a'?'Volver al tamaño normal':'Ver el mapa grande, con la lista al lado';
 q('#m11-mini span').innerHTML=`Mapa<b>${esc(I.nomS())}</b><b class="p">${v==null?'—':esc(i.fc?i.fc(v):I.val(v))}</b>`;
 const cz=q('#m11-cz');if(cz){cz.classList.toggle('activo',modoC);cz.innerHTML=modoC?`<p>Haga clic en el mapa sobre el ${T.terr} con el que quiere comparar.</p><button type="button" data-c11="elige">Cancelar</button>`
  :k?`<span class="chip-c"><i></i>Comparando con <b>${esc(I.NOM[k])}</b></span><button type="button" data-c11="elige">Cambiar</button>${FL.some(f=>f.etq==='Comparar con'&&[...f.s.options].some(o=>o.value===''))?'<button type="button" data-c11="quita">Quitar</button>':''}`
  :`<button type="button" class="b-cz" data-c11="elige">+ Comparar con otro ${T.terr}</button>`}
 M.classList.toggle('eligiendo',modoC);
 if(W==='a'){const o=I.orden(),mx=Math.max(...o.map(x=>Math.abs(x[1])),1e-9),f=x=>i.fc?i.fc(x):I.val(x);
  comp.innerHTML=`<h2>${esc(i.n)}, ${esc(I.et(S.a))}</h2><p class="s">De mayor a menor, ${o.length} ${T.terrs} con dato. Haga clic en uno para elegirlo.</p><div class="cf-l">`+o.map(([c,x],n)=>`<button type="button" class="cf${c===s?' yo':c===k?' ot':''}" data-cf="${c}" aria-pressed="${c===s}"><span class="n">${n+1}. ${esc(I.NOM[c])}</span><b>${esc(f(x))}</b><i style="width:${Math.max(1,Math.abs(x)/mx*100).toFixed(1)}%"></i></button>`).join('')+'</div>';
  const yo=q('.cf.yo',comp);if(yo)yo.scrollIntoView({block:'nearest'})}else comp.replaceChildren()}
I.CAPA=dibuja11;
if(W!=='n')tam(W);else{dibuja11();setTimeout(I.ajusta,30)}
};
if(window.AZI)CAPA11();
