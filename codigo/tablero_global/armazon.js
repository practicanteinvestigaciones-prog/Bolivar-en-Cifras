/* armazon.js — plantilla estándar de un tema: barra, mapa azul, tarjetas, dos paneles con pestañas, línea de tiempo y lectura.
   El tema entrega una ficha (temas/*.js). Las gráficas, textos y cifras son los del tablero original: aquí solo se reubican sus nodos. */
window.ARMAZON=function(T){
'use strict';
const Z=id=>document.getElementById('az-'+id), q=(s,r=document)=>r.querySelector(s), qa=(s,r=document)=>[...r.querySelectorAll(s)];
const ORIG=q('#original'), QUI=matchMedia('(prefers-reduced-motion:reduce)').matches, TOCA=matchMedia('(hover:none)').matches;
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const uno=s=>{const e=typeof s==='string'?q(s):s;if(!e)throw Error('armazón: no existe '+s);return e};
const manda=o=>{try{parent.postMessage({bec:T.titulo,...o},'*')}catch(e){}};
const VK=T.vistas.map(v=>v.k), S={v:VK[0],i:T.vistas[0].ind,a:0,p:{}}, ini=window.INICIAL||{};
const IN=()=>T.inds[S.i], TERR=T.geo.map(x=>x.c), NOM=Object.fromEntries(T.geo.map(x=>[x.c,x.n]));
const ult=k=>T.inds[k].def||T.inds[k].anios.at(-1), sel=()=>T.sel(), cmp=()=>T.cmp?T.cmp():'';
const nomS=()=>NOM[sel()]||T.todo.n, et=a=>a+(IN().parcial===a?'*':'');
const val=x=>x==null?'sin dato':IN().f(x), V=(c,a=S.a)=>{const x=IN().v(c,a);return Number.isFinite(x)?x:null};
const orden=()=>TERR.map(c=>[c,V(c)]).filter(x=>x[1]!=null).sort((a,b)=>b[1]-a[1]);

/* ---------- paneles: se mueven los nodos originales ---------- */
const HOJA={};
// las hojas que no se ven siguen en el documento, con tamaño real: el código original las busca por su id
const DEP=document.createElement('div');DEP.id='az-deposito';DEP.setAttribute('aria-hidden','true');document.body.append(DEP);const guarda=e=>[...e.childNodes].forEach(n=>DEP.append(n));
function arma(){
 Z('vistas').innerHTML=T.vistas.map(v=>`<button data-v="${v.k}">${v.n}</button>`).join('');
 Z('cuerpo').innerHTML=`<div class="kpis" id="az-kpis"></div><div class="vista" id="az-vista" style="grid-template-columns:minmax(0,1.62fr) minmax(0,1fr)">${['izq','der'].map(l=>`<section class="panel" data-l="${l}"><div class="tt"></div><div class="cab2"><div class="pest" role="group" aria-label="Contenido del panel"></div><div class="ct"></div></div><div class="hs"></div></section>`).join('')}</div>`;
 const t=uno(T.tarjetas.nodo);t.classList.add('tarjs');t.hidden=false;Z('kpis').replaceWith(t);t.dataset.kpis='';t.classList.add('kpis');
 for(const v of T.vistas)for(const l of ['izq','der'])for(const h of v[l]){if(typeof h==='string'||HOJA[h.k])continue;
  const H=HOJA[h.k]={...h,tt:document.createElement('div'),ct:document.createElement('div'),el:document.createElement('div')};
  H.el.className='hoja';const tit=uno(h.h);H.tt.append(tit);tit.classList.add('tit');H.tt.className='ti1';H.ct.className='ct1';
  const c=document.createElement('div');c.className='cont'+(h.alto?' largo':'');if(h.alto)c.style.setProperty('--alto',h.alto+'px');h.b.map(uno).forEach(n=>c.append(n));
  (h.c||[]).map(x=>x.et?(uno(x.nodo).closest('label.chico')||etiqueta(x)):uno(x)).forEach(n=>H.ct.append(n));
  const d=document.createElement('div');d.className='detalle';(h.d||[]).map(s=>s.nota?nota(s.nota):uno(s)).forEach(n=>{if(n.matches('.fi'))n.hidden=false;d.append(n)});
  if(d.children.length){const b=document.createElement('button');b.className='mas';b.textContent='Ver todo';b.onclick=()=>abre(H,!H.el.classList.contains('abierta'));d.append(b);H.mas=b}
  H.el.append(c,d);DEP.append(H.tt,H.ct,H.el);
  const bi=q('.bi',tit);if(bi)bi.onclick=null;
 }
 const otras=qa('.graf,.grafico,.nota,.sub,.clave,.aviso,.leer,.fi,h3.st',ORIG).filter(n=>!n.closest('#s-notas,[data-fuera]')&&n.textContent.trim()||n.matches?.('.graf'));
 T.resto=otras.filter(n=>!(T.cubierto||[]).some(s=>n.matches(s))).map(n=>n.id||n.textContent.trim().slice(0,60));
}
const etiqueta=x=>{const l=document.createElement('label');l.className='campo chico';l.append(x.et,uno(x.nodo));return l};
function nota(ini){const n=qa('.nota,.sub,.aviso,.subtitulo,p',ORIG).find(p=>p.textContent.trim().startsWith(ini));if(!n)throw Error('armazón: falta la nota '+ini);return n}
// la «i» y «Ver todo» abren la misma ficha: definición, cómo leerlo y notas completas
function abre(H,si){H.el.classList.toggle('abierta',si);if(H.mas)H.mas.textContent=si?'Cerrar':'Ver todo';const b=q('.bi',H.tt);if(b){b.classList.toggle('on',si);b.setAttribute('aria-expanded',si)}}
document.addEventListener('click',e=>{const b=e.target.closest('.tt .bi');if(!b)return;e.stopImmediatePropagation();const H=Object.values(HOJA).find(h=>h.tt.contains(b));abre(H,!H.el.classList.contains('abierta'))},true);

const PROPIAS={evo:{k:'evo',t:'Evolución'},rank:{k:'rank',t:'Ranking'}};
const listaP=l=>{const v=T.vistas.find(x=>x.k===S.v);return[...v[l].map(h=>typeof h==='string'?PROPIAS[h]:HOJA[h.k])]};
function panel(l){
 const P=q(`.panel[data-l=${l}]`),L=listaP(l),id=S.v+l;if(!L.some(h=>h.k===S.p[id]))S.p[id]=L[0].k;const A=L.find(h=>h.k===S.p[id]);
 q('.pest',P).innerHTML=L.map(h=>`<button data-p="${l}" data-k="${h.k}" aria-pressed="${h===A}">${h.t}</button>`).join('');
 const tt=q('.tt',P),ct=q('.ct',P),hs=q('.hs',P);
 if(P.dataset.k!==A.k){P.dataset.k=A.k;[tt,ct,hs].forEach(e=>{if(q('.ti1,.ct1,.hoja',e))guarda(e)});
  if(PROPIAS[A.k]){tt.innerHTML='<h2 class="tit"></h2>';ct.replaceChildren();hs.innerHTML=`<p class="s"></p><div class="lz" id="az-${A.k}"></div>`}
  else{(A.c||[]).forEach(x=>{if(x.et)A.ct.append(uno(x.nodo).closest('label'))});tt.replaceChildren(A.tt);ct.replaceChildren(A.ct);hs.replaceChildren(A.el);abre(A,false);pinta(A)}}
 if(PROPIAS[A.k]){q('.tit',P).textContent=`${IN().n}${A.k==='rank'?', '+et(S.a):''}`;q('.s',hs).innerHTML=A.k==='rank'?`De mayor a menor, ${T.terrs}. Elija uno para verlo en todo el tablero.`:`${nomS()}${cmp()&&V2()?` <b style="color:var(--verde)">y ${NOM[cmp()]}</b>`:''}${IN().ref?` <span style="color:var(--t1)">· línea clara: ${IN().ref.n}</span>`:''}${IN().parcial?`. * ${IN().nparcial}`:''}`;(A.k==='rank'?ranking:evolucion)()}
 const on=q('[aria-pressed=true]',q('.pest',P));if(on&&q('.pest',P).scrollWidth>q('.pest',P).clientWidth)q('.pest',P).scrollLeft=on.offsetLeft-60;
}
const V2=()=>IN().anios.some(a=>V(cmp(),a)!=null);
function pinta(H){ // primero el tamaño, luego el dibujo: algunas gráficas calculan su diseño con el ancho
 const g=[...qa('[_echarts_instance_]',H.el)];g.forEach(e=>{const c=echarts.getInstanceByDom(e);if(c)c.resize({animation:{duration:0}})});if(H.pinta)H.pinta();
 requestAnimationFrame(()=>{qa('[_echarts_instance_]',H.el).forEach(e=>{const c=echarts.getInstanceByDom(e);if(c&&e.clientWidth&&(c.getWidth()!==e.clientWidth||c.getHeight()!==e.clientHeight))c.resize()});pliega()})}
const pliega=()=>qa('.detalle').forEach(d=>{const m=q('.mas',d);if(m&&!d.parentNode.classList.contains('abierta'))m.hidden=false});

/* ---------- dos pestañas comunes: evolución y ranking del indicador del mapa ---------- */
function evolucion(){const el=Z('evo');if(!el)return;const A=IN().anios,W=el.clientWidth,H=el.clientHeight,N=A.length,c=sel(),k=cmp();
 const p=A.map(a=>V(c,a)),o=k?A.map(a=>V(k,a)):[],r=IN().ref?A.map(a=>IN().ref.v(a)):[],all=[...p,...o,...r].filter(x=>x!=null);
 if(!p.some(x=>x!=null)){el.innerHTML=`<p class="vacio">${IN().sin?IN().sin(c):'Sin dato publicado.'}</p>`;return}
 let a=Math.min(...all),b=Math.max(...all);if(a>=0)a=0;const z=(b-a||1)*.14;b+=z;if(a<0)a-=z;
 const x=i=>N<2?W/2:34+i*(W-68)/(N-1),Y=v=>H-26-(v-a)/(b-a)*(H-44),ia=A.indexOf(S.a),fin=[...p,...o,...r].map(v=>v==null?null:Y(v));
 const cada=Math.ceil(N/Math.max(2,Math.floor(W/58))),linea=(v,col,w,d='')=>{const s=[];v.forEach((y,i)=>{if(y!=null)s.push((s.length&&v[i-1]!=null?'L':'M')+x(i)+' '+y)});return`<path d="${s.join('')}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linejoin="round" ${d}/>`};
 anima('evo'+N+(o.length?'c':''),fin,g=>{const P=g.slice(0,N),O=g.slice(N,N+o.length),R=g.slice(N+o.length);
  el.innerHTML=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(IN().n)} en ${nomS()}: ${A.map((t,i)=>t+', '+val(p[i])).join('; ')}">${a<0?`<line x1="10" x2="${W-10}" y1="${Y(0)}" y2="${Y(0)}" stroke="#DDE3EC"/>`:''}
  ${ia<0?'':`<line x1="${x(ia)}" x2="${x(ia)}" y1="0" y2="${H-22}" stroke="var(--nar)" stroke-width="1.5" stroke-dasharray="3 4"/>`}<line x1="10" x2="${W-10}" y1="${H-22}" y2="${H-22}" stroke="#DDE3EC"/>
  ${R.length?linea(R,'#A9C3E8',3):''}${O.length?linea(O,'#117A88',3):''}${linea(P,'#0B3777',3)}
  ${O.map((y,i)=>y==null?'':`<circle cx="${x(i)}" cy="${y}" r="4" fill="#fff" stroke="#117A88" stroke-width="2.5"/>`).join('')}
  ${P.map((y,i)=>{if(y==null)return'';const on=i===ia,v=on||N<=5||i===N-1&&ia!==N-2;return`<circle cx="${x(i)}" cy="${y}" r="${on?7:4.5}" fill="${on?'var(--nar)':IN().parcial===A[i]?'#fff':'#0B3777'}" stroke="${IN().parcial===A[i]&&!on?'#0B3777':'#fff'}" stroke-width="2"/>${v?`<text x="${Math.max(30,Math.min(W-30,x(i)))}" y="${y-13}" text-anchor="middle" font-size="13" font-weight="${on?700:600}" fill="#0B3777" stroke="#fff" stroke-width="3" paint-order="stroke">${IN().fc?IN().fc(p[i]):val(p[i])}</text>`:''}`}).join('')}
  ${A.map((t,i)=>`${(N-1-i)%cada&&i!==ia?'':(i!==ia&&ia>=0&&Math.abs(i-ia)<cada&&cada>1?'':`<text x="${x(i)}" y="${H-5}" text-anchor="middle" font-size="12" fill="#5B6880" font-weight="${i===ia?700:400}">${et(t)}</text>`)}<rect data-a="${t}" x="${x(i)-(W-68)/(2*Math.max(1,N-1))}" y="0" width="${(W-68)/Math.max(1,N-1)}" height="${H}" fill="transparent" style="cursor:pointer" data-tip="${esc(`<b>${nomS()}, ${et(t)}: ${val(p[i])}</b>${o[i]!=null?`<br><span class="x">${NOM[k]}: ${val(o[i])}</span>`:''}${r[i]!=null?`<br>${IN().ref.n}: ${val(r[i])}`:''}`)}"/>`).join('')}</svg>`});
 el.onclick=e=>{const t=e.target.dataset.a;if(t){para();pon({a:+t})}}}
function ranking(){const el=Z('rank');if(!el)return;const o=orden(),W=el.clientWidth-8,n=o.length;if(!n){el.innerHTML='<p class="vacio">Sin dato publicado para este año.</p>';return}
 const h=Math.max(19,Math.min(34,(el.clientHeight-2)/n)),H=h*n,fs=Math.min(13,h*.66),mx=Math.max(...o.map(x=>Math.abs(x[1]))),neg=o.some(x=>x[1]<0),X0=Math.min(164,W*.47),X1=W-66,X=v=>X0+Math.abs(v)/mx*(X1-X0),pos=Object.fromEntries(o.map((z,i)=>[z[0],i])),cs=sel(),k=cmp();
 const fin=TERR.flatMap(c=>pos[c]==null?[null,null]:[(pos[c]+.5)*h,X(o[pos[c]][1])]);
 anima('rk'+TERR.length,fin,g=>{el.innerHTML=`<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="${esc(IN().n)}, de mayor a menor">${TERR.map((c,j)=>{const i=pos[c];if(i==null)return'';const y=g[j*2],b=g[j*2+1],yo=c===cs,ot=c===k,v=o[i][1];
  return`<g data-c="${c}" data-f="d:${c}"><rect x="0" y="${y-h/2}" width="${W}" height="${h}" rx="5" fill="${yo?'#FFF4E5':'transparent'}"/><text x="4" y="${y+fs*.36}" font-size="${fs}" fill="${yo?'#0B3777':'#22304A'}" font-weight="${yo||ot?700:400}">${i+1}. ${corto(NOM[c])}</text><rect x="${X0}" y="${y-h*.29}" width="${Math.max(1,b-X0)}" height="${h*.58}" rx="3" fill="${yo?'#FC8900':ot?'#117A88':neg&&v<0?'#A9C3E8':'#C3D2E8'}"/><text x="${b+5}" y="${y+fs*.36}" font-size="${fs}" font-weight="${yo||ot?700:400}" fill="#22304A">${IN().fc?IN().fc(v):val(v)}</text></g>`}).join('')}</svg>`});
 if(pos[cs]!=null){const y=(pos[cs]+.5)*h;el.scrollTop=y>el.clientHeight-h?y-el.clientHeight/2:0}
 el.onclick=e=>{const c=e.target.closest('[data-c]');if(c)T.elegir(c.dataset.c)}}
const corto=n=>n.length>19?n.slice(0,17)+'…':n;

/* ---------- transiciones ---------- */
const cur={},corre={};
function anima(id,fin,pinta){cancelAnimationFrame(corre[id]);const a0=cur[id];if(QUI||!a0||a0.length!==fin.length||a0.every((x,i)=>x===fin[i])){cur[id]=fin;pinta(fin);return}
 const a=fin.map((x,i)=>a0[i]==null?x:a0[i]),t0=performance.now(),paso=t=>{const k=Math.min(1,Math.max(0,(t-t0)/700)),e=1-(1-k)**3;if(k===1){cur[id]=fin;pinta(fin);return}cur[id]=fin.map((x,i)=>x==null?null:a[i]+(x-a[i])*e);pinta(cur[id]);corre[id]=requestAnimationFrame(paso)};paso(t0)}

/* ---------- mapa ---------- */
const GR=Math.PI/180,my=la=>Math.log(Math.tan(Math.PI/4+la*GR/2))/GR,anillos=g=>g.type==='Polygon'?[g.coordinates]:g.coordinates;
const trazo=g=>anillos(g).map(p=>p.map(r=>'M'+r.map(([x,y])=>x.toFixed(3)+' '+(-my(y)).toFixed(3)).join('L')+'Z').join('')).join('');
const rgb=t=>{const s=[[29,74,142],[78,124,196],[143,180,236],[222,234,252]];t=Math.max(0,Math.min(.9999,t))*3;const i=t|0,f=t-i;return`rgb(${s[i].map((v,j)=>Math.round(v+(s[i+1][j]-v)*f))})`};
let VB,zoom=false;
function armaMapa(){
 const ps=T.geo.map(x=>({c:x.c,p:trazo(x.g)})),isla=T.isla&&ps.find(x=>x.c===T.isla);
 const path=x=>`<path data-c="${x.c}" data-f="d:${x.c}" class="si" d="${x.p}"/>`;
 q('#lienzo').innerHTML=`<svg preserveAspectRatio="xMidYMid meet" role="img" aria-label="${esc(T.mapaAria)}"><g id="capas">${ps.filter(x=>x!==isla).map(path).join('')}</g><g id="sai"></g></svg>`;
 const b=T.vb?null:q('#capas').getBBox();VB=T.vb||[b.x-b.width*.04,b.y-b.height*.03,b.width*1.08,b.height*1.06];q('#lienzo svg').setAttribute('viewBox',VB.join(' '));
 if(isla){const g=q('#sai');g.innerHTML=path(isla);const b=g.getBBox(),k=1.1/Math.max(b.width,b.height);g.insertAdjacentHTML('afterbegin',`<rect x="${b.x-.25/k}" y="${b.y-.2/k}" width="${b.width+.5/k}" height="${b.height+.4/k}" rx="${.12/k}"/>`);g.setAttribute('transform',`translate(${-79-b.x*k} ${-12.3-b.y*k}) scale(${k})`)}
 q('#lienzo').addEventListener('click',e=>{const c=e.target.dataset.c;if(c)T.elegir(c===sel()&&T.todo?T.todo.c:c)});
 Z('ind').innerHTML=Object.entries(T.inds).map(([k,i])=>`<option value="${k}">${i.n}</option>`).join('');Z('ind').onchange=e=>{para();ind(e.target.value)};
}
function dom(){const i=IN();if(i.dom)return i.dom(S.a);let a=1e15,b=-1e15;TERR.forEach(c=>i.anios.forEach(y=>{const v=V(c,y);if(v!=null){a=Math.min(a,v);b=Math.max(b,v)}}));return[i.raiz?0:a,b]}
function mapa(){
 const i=IN(),[a,b]=dom(),t=v=>{const x=b>a?Math.max(0,(v-a)/(b-a)):0;return i.raiz?Math.sqrt(x):x},o=orden(),s=sel(),k=cmp();
 qa('#lienzo path').forEach(p=>{const c=p.dataset.c,v=V(c);p.classList.toggle('sel',c===s);p.classList.toggle('cmp',c===k);p.style.fill=c===s?'var(--nar)':v==null?'rgba(157,189,240,.16)':rgb(t(v))});
 const pa=q(`#lienzo [data-c="${s}"]`),pc=k&&q(`#capas [data-c="${k}"]`),en=pa&&pa.closest('#capas');if(pc)pc.parentNode.append(pc);if(en)en.append(pa);if(!en)zoom=false;
 if(zoom){const r=pa.getBBox(),z=Math.min(VB[2]/r.width,VB[3]/r.height)*(T.acerca||.62),cx=r.x+r.width/2,cy=r.y+r.height/2;q('#capas').style.transform=`translate(${VB[0]+VB[2]/2-cx*z}px,${VB[1]+VB[3]/2-cy*z}px) scale(${z})`}else q('#capas').style.transform='none';
 q('#sai').style.opacity=zoom?0:1;Z('zoom').hidden=!en;Z('zoom').textContent=zoom?T.verTodo:'Acercar a '+nomS();
 Z('ind').value=S.i;Z('mt').textContent=et(S.a)+(i.parcial===S.a?' ('+i.nparcial+')':'');Z('ms').textContent=TOCA?`Toque un ${T.terr} para elegirlo.`:'Pase el cursor para ver la ficha; haga clic para elegir.';Z('fuente').textContent='Fuente: '+i.fte;
 const W=Math.max(200,Z('tira').clientWidth-36),x=v=>8+t(v)*(W-16),n=o.findIndex(z=>z[0]===s)+1,yo=V(s),ot=k?V(k):null,anc=z=>z<80?'start':z>W-80?'end':'middle',med=z=>z<80?0:z>W-80?W:z,f=v=>i.fc?i.fc(v):val(v);
 Z('tira').innerHTML=!o.length?'<div class="et"><span>Sin dato publicado para este año</span></div>':`<div class="et"><span>De menor a mayor${i.raiz?' (escala comprimida)':''}</span><span>${n?`Puesto <b>${n}</b> de ${o.length}`:NOM[s]?'<b>Sin dato</b>':`<b>${o.length}</b> ${T.terrs} con dato`}</span></div>
 <svg viewBox="0 0 ${W} 74" role="img" aria-label="Posición entre los ${o.length} ${T.terrs}"><defs><linearGradient id="esc">${[0,1,2,3].map(j=>`<stop offset="${j/3}" stop-color="${rgb(j/3)}"/>`).join('')}</linearGradient></defs><rect x="8" y="33" width="${W-16}" height="6" rx="3" fill="url(#esc)" opacity=".55"/>
 ${o.filter(z=>z[0]!==s&&z[0]!==k).map(([c,v])=>`<circle cx="${x(v)}" cy="36" r="5" fill="${rgb(t(v))}" stroke="#04275A" stroke-width="1.3" data-c="${c}" data-f="d:${c}"/>`).join('')}
 ${ot!=null?`<circle cx="${x(ot)}" cy="36" r="7" fill="#04275A" stroke="var(--cian)" stroke-width="3" data-c="${k}" data-f="d:${k}"/><text x="${med(x(ot))}" y="57" text-anchor="${anc(x(ot))}" style="fill:var(--cian)">${NOM[k]} ${f(ot)}</text>`:''}
 ${yo!=null&&NOM[s]?`<circle cx="${x(yo)}" cy="36" r="8" fill="var(--nar)" stroke="#fff" stroke-width="2" data-f="d:${s}"/><text x="${med(x(yo))}" y="21" text-anchor="${anc(x(yo))}">${NOM[s]} ${f(yo)}</text>`:''}
 <text class="eje" x="8" y="72">${f(a)}</text><text class="eje" x="${W-8}" y="72" text-anchor="end">${f(b)}</text></svg>`;
 if(!TOCA)Z('zoom').style.bottom=q('.mapa').clientHeight-Z('tira').offsetTop+6+'px';
}
Z('tira').addEventListener('click',e=>{const c=e.target.dataset.c;if(c)T.elegir(c)});

/* ---------- fichas al pasar el cursor ---------- */
const caja=(t,c,s='')=>`<div class="h">${t}${s?`<small>${s}</small>`:''}</div><div class="c">${c}</div>`;
const FICHA={d(c){const i=IN(),v=V(c),o=orden(),A=i.anios,p=A.map(a=>V(c,a)),u=p.filter(x=>x!=null);
  if(v==null)return caja(NOM[c],`<b>Sin dato.</b> ${i.sin?i.sin(c):'No hay dato publicado para este año.'}`,`${i.n}, ${et(S.a)}`);
  const lo=Math.min(...u),hi=Math.max(...u),X=j=>14+j*(224/Math.max(1,A.length-1)),Y=z=>hi===lo?20:34-(z-lo)/(hi-lo)*26;
  return caja(NOM[c],`<span class="g">${val(v)}</span> &nbsp;puesto ${o.findIndex(x=>x[0]===c)+1} de ${o.length}${u.length>1?`<svg width="252" height="56" style="display:block;margin:4px 0"><polyline points="${p.map((z,j)=>z!=null?X(j)+','+Y(z):'').join(' ')}" fill="none" stroke="#FC8900" stroke-width="2.5"/>${p.map((z,j)=>z!=null&&(A[j]===S.a||A.length<9)?`<circle cx="${X(j)}" cy="${Y(z)}" r="3.5" fill="${A[j]===S.a?'#FC8900':'#fff'}" stroke="#FC8900" stroke-width="2"/>`:'').join('')}${[0,A.length-1].map(j=>`<text x="${X(j)}" y="53" font-size="11" fill="#5B6880" text-anchor="${j?'end':'start'}">${et(A[j])}</text>`).join('')}</svg>`:'<br>'}${i.ficha?i.ficha(c,S.a):''}<div class="fte">${i.fte}</div>`,`${i.n}, ${et(S.a)}`)},
 t(n){return T.tarjetas.ficha(+n,caja)},
 l(){return caja('Lectura',Z('lectura').firstElementChild.innerHTML)}};
const tip=q('#tip');let tAnt=null;
function ayuda(t,x,y){if(!t){tip.style.opacity=0;tAnt=null;return}
 if(t!==tAnt){const f=t.dataset.f;if(f){const i=f.indexOf(':');tip.innerHTML=FICHA[f.slice(0,i)](f.slice(i+1))}else tip.innerHTML=`<div class="c">${t.dataset.tip}</div>`;tip.classList.toggle('an',!!f&&f[0]==='t');tAnt=t}
 tip.style.opacity=1;const w=tip.offsetWidth,h=tip.offsetHeight;tip.style.left=(x+16+w>innerWidth-8?Math.max(8,x-w-14):x+16)+'px';tip.style.top=Math.max(8,Math.min(y+18,innerHeight-h-8))+'px'}
const conA=t=>t&&t.closest?t.closest('[data-f],[data-tip]'):null;
document.addEventListener('pointermove',e=>{if(e.pointerType!=='touch')ayuda(conA(e.target),e.clientX,e.clientY)});
document.addEventListener('pointerleave',()=>ayuda(null));
document.addEventListener('pointerup',e=>{if(e.pointerType==='touch'){const t=conA(e.target);setTimeout(()=>ayuda(t&&t.isConnected?t:null,e.clientX,e.clientY),60)}});
document.addEventListener('scroll',()=>ayuda(null),true);

/* ---------- línea de tiempo ---------- */
const IP='<svg viewBox="0 0 16 16"><path d="M4 2l10 6-10 6z"/></svg>',IPA='<svg viewBox="0 0 16 16"><path d="M3 2h4v12H3zM9 2h4v12H9z"/></svg>';let reloj=null;
function para(){clearInterval(reloj);reloj=null;Z('play').innerHTML=IP;Z('play').setAttribute('aria-label','Reproducir los años')}
Z('play').onclick=()=>{if(reloj)return para();Z('play').innerHTML=IPA;Z('play').setAttribute('aria-label','Pausar');const A=IN().anios,paso=()=>{pon({a:S.a===A.at(-1)?A[0]:A[A.indexOf(S.a)+1]});if(S.a===A.at(-1))para()};reloj=setInterval(paso,A.length>12?900:1700);paso()};
function anios(){const A=IN().anios,n=A.length,B0=innerWidth<1400&&innerWidth>1020,w=n<9?(B0?44:54):Math.max(B0?20:23,Math.floor((B0?370:430)/n)),el=Z('anios');
 if(el.dataset.x!==A.join()){el.dataset.x=A.join();el.style.setProperty('--w',w+'px');el.innerHTML=A.map((a,j)=>`<button class="${w<24&&(n-1-j)%2?'mudo':''}" data-a="${a}" title="${et(a)}" aria-label="${et(a)}">${w<40?'’'+String(a).slice(2)+(IN().parcial===a?'*':''):et(a)}</button>`).join('')}
 qa('button',el).forEach(b=>b.setAttribute('aria-pressed',+b.dataset.a===S.a));const on=q('[aria-pressed=true]',el);if(on&&el.scrollWidth>el.clientWidth)el.scrollLeft=on.offsetLeft-el.clientWidth/2}
Z('anios').onclick=e=>{const a=e.target.dataset.a;if(a){para();pon({a:+a})}};

/* ---------- estado ---------- */
function dibuja(){
 const v=T.vistas.find(x=>x.k===S.v);ayuda(null);
 qa('button',Z('vistas')).forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===S.v));
 anios();mapa();panel('izq');panel('der');tarjetas();
 const le=uno(v.lectura||T.lectura);if(le.parentNode!==Z('lectura')){le.hidden=false;guarda(Z('lectura'));Z('lectura').append(le);Z('lectura').dataset.f='l:'}
 if(!TOCA&&innerWidth>1020)for(const[z,n]of[[13,3],[12.5,3],[12,4],[11.5,4],[11.5,5],[11,5]]){le.style.fontSize=z+'px';le.style.lineHeight=n>3?1.25:1.35;le.style.webkitLineClamp=n;if(le.scrollHeight<=le.clientHeight+1)break}
 if(document.body.classList.contains('presenta'))Z('ptxt').innerHTML=le.innerHTML;
 manda({est:new URLSearchParams({v:S.v,i:S.i,a:S.a,d:sel(),...(cmp()?{c:cmp()}:{})}).toString(),d:sel()});
}
function tarjetas(){const I=T.tarjetas.inds;[...q('[data-kpis]').children].forEach((t,n)=>{t.dataset.n=n;t.dataset.f='t:'+n;t.tabIndex=0;t.setAttribute('role','button');t.setAttribute('aria-pressed',I[n]===S.i);t.classList.add('kpi')})}
function pon(o){const a0=S.a,i0=S.i;Object.assign(S,o);const A=IN().anios;if(!A.includes(S.a))S.a=S.a>A.at(-1)?A.at(-1):S.a<A[0]||!S.a?ult(S.i):A.filter(x=>x<=S.a).at(-1);
 if(i0!==S.i&&T.alInd)T.alInd(S.i);if(a0!==S.a&&T.alAnio)T.alAnio(S.a);dibuja()}
const ind=(k,o={})=>pon({i:k,a:S.a===ult(S.i)?ult(k):S.a,...o});
function vista(v){para();const x=T.vistas.find(z=>z.k===v);if(x.alAbrir)x.alAbrir();if(x.ind&&x.ind!==S.i)ind(x.ind,{v,a:x.anio||ult(x.ind)});else pon({v})}
Z('vistas').onclick=e=>{const v=e.target.dataset.v;if(v&&v!==S.v)vista(v)};
Z('cuerpo').addEventListener('click',e=>{const p=e.target.closest('[data-p]');if(p){S.p[S.v+p.dataset.p]=p.dataset.k;return panel(p.dataset.p)}
 const k=e.target.closest('.kpi');if(k)toca(+k.dataset.n)});
Z('cuerpo').addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&e.target.matches('.kpi')){e.preventDefault();toca(+e.target.dataset.n)}});
function toca(n){const i=T.tarjetas.inds[n];if(i.startsWith('>')){S.p[S.v+'izq']=i.slice(1);return panel('izq')}if(listaP('der').some(h=>h.k==='evo')&&S.p[S.v+'der']!=='rank')S.p[S.v+'der']='evo';para();ind(i)}

/* ---------- barra ---------- */
T.filtros.forEach(f=>{const l=document.createElement('label');l.className='campo '+(f.cls||'');l.title=f.title;l.innerHTML=f.punto?`<i class="${f.punto}"></i>`:'';l.append(uno(f.nodo));Z('campos').append(l)});
Z('zoom').onclick=()=>{zoom=!zoom;mapa()};Z('casa').onclick=()=>manda({casa:1});
Z('reset').onclick=()=>{para();zoom=false;T.reinicia();S.p={};const v=T.vistas.find(x=>x.k===S.v);pon({i:v.ind||S.i,a:v.anio||ult(v.ind||S.i)})};
const baja=(L,n)=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['﻿'+L.map(r=>r.map(x=>/[";\n]/.test(x=String(x??''))?'"'+x.replace(/"/g,'""')+'"':x).join(';')).join('\r\n')],{type:'text/csv'}));a.download=n;a.click()};
Z('csv').onclick=()=>T.csv?T.csv():baja([['Código',T.terr[0].toUpperCase()+T.terr.slice(1),'Año','Indicador','Valor','Fuente'],...TERR.flatMap(c=>IN().anios.map(a=>[c,NOM[c],et(a),IN().n,V(c,a)==null?'sin dato':String(V(c,a)).replace('.',','),IN().fte]))],`${T.archivo}_${S.i}.csv`);
const dn=Z('notas');dn.innerHTML='<button class="ico" aria-label="Cerrar"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button>';T.notas.map(uno).forEach(n=>{n.hidden=false;dn.append(n)});q('.ico',dn).onclick=()=>dn.close();dn.onclick=e=>{if(e.target===dn)dn.close()};Z('bnotas').onclick=()=>dn.showModal();

/* ---------- presentación ---------- */
let pe=0,prev=null;const enP=()=>document.body.classList.contains('presenta');
function escena(n){pe=Math.max(0,Math.min(T.escenas.length-1,n));const e=T.escenas[pe],x=T.vistas.find(z=>z.k===e.v);if(x.alAbrir)x.alAbrir();if(e.l)S.p[e.v+'izq']=e.l;if(e.r)S.p[e.v+'der']=e.r;pon({v:e.v,i:e.i,a:e.a||ult(e.i)});Z('pn').textContent=`${pe+1} de ${T.escenas.length}`;Z('pant').disabled=!pe;Z('psig').disabled=pe===T.escenas.length-1}
function sale(){if(!enP())return;document.body.classList.remove('presenta');manda({presenta:0});if(document.fullscreenElement)document.exitFullscreen();const x=T.vistas.find(z=>z.k===prev.v);if(x.alAbrir)x.alAbrir();Object.assign(S,{p:prev.p});pon({v:prev.v,i:prev.i,a:prev.a});setTimeout(ajusta,60)}
Z('pres').onclick=()=>{para();prev={...S,p:{...S.p}};document.body.classList.add('presenta');manda({presenta:1});const r=document.documentElement.requestFullscreen;if(r)r.call(document.documentElement).catch(()=>{});escena(0);Z('psig').focus()};
Z('pant').onclick=()=>escena(pe-1);Z('psig').onclick=()=>escena(pe+1);Z('px').onclick=sale;
document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement)sale()});
document.addEventListener('keydown',e=>{if(!enP()){if(e.key==='Escape')Object.values(HOJA).forEach(h=>abre(h,false));return}if(['ArrowRight','PageDown'].includes(e.key)){e.preventDefault();escena(pe+1)}if(['ArrowLeft','PageUp'].includes(e.key)){e.preventDefault();escena(pe-1)}if(e.key==='Escape')sale()});

/* ---------- arranque ---------- */
function ajusta(){if(!innerWidth)return;['izq','der'].forEach(l=>{const H=HOJA[q(`.panel[data-l=${l}]`).dataset.k];if(H)pinta(H)});dibuja()}
let rz;addEventListener('resize',()=>{clearTimeout(rz);rz=setTimeout(ajusta,140)});
addEventListener('message',e=>{if(e.source===parent&&e.data&&e.data.d&&NOM[e.data.d]&&e.data.d!==sel()&&T.comparte)T.elegir(e.data.d)});
const otra=()=>{['izq','der'].forEach(l=>{const H=HOJA[q(`.panel[data-l=${l}]`).dataset.k];if(H&&H.siempre)pinta(H)})};
arma();armaMapa();para();
if(ini.c&&T.comparar&&NOM[ini.c])T.comparar(ini.c);if(ini.d&&(NOM[ini.d]||T.todo&&ini.d===T.todo.c)&&ini.d!==sel())T.elegir(ini.d);
if(VK.includes(ini.v))S.v=ini.v;const v0=T.vistas.find(x=>x.k===S.v);if(v0.alAbrir)v0.alAbrir();S.i=T.inds[ini.i]?ini.i:v0.ind||S.i;S.a=0;pon({a:IN().anios.includes(+ini.a)?+ini.a:v0.anio||ult(S.i)});
if(document.fonts)document.fonts.ready.then(ajusta);
return{S,T,HOJA,dibuja,pon,vista,mapa,V,orden,refresca(){otra();dibuja()},ajusta};
};
