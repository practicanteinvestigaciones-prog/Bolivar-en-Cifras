/* Filtro tipo tabla dinámica de Excel: botón con el nombre del filtro y lo elegido; al abrirlo, un buscador y la lista.
   Una opción (departamento) o varias con casillas, «Seleccionar todo», Aceptar y Cancelar (municipios en Dinámica empresarial).
   Uso: const f=Filtro(nodo,{etq:'Departamento',opciones:[[valor,nombre]],multi:false,ninguno:'Ninguno',alElegir:v=>{}}); f.pon(valor); f.inhabilita([valores]) */
function Filtro(el,o){
 const sin=s=>String(s).normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase(),E=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
 const N=Object.fromEntries(o.opciones),pl=o.plural||'elegidos';let val=o.multi?new Set(o.valor||[]):o.valor??'',tmp=null,off=new Set();
 el.classList.add('flt');el.innerHTML=`<button type="button" class="flt-b" aria-haspopup="listbox" aria-expanded="false"><span class="flt-e">${E(o.etq)}:</span><b></b><svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2.500 4.500 6 8l3.500-3.500"/></svg></button>
 <div class="flt-p" hidden><input type="search" placeholder="Buscar…" aria-label="Buscar en ${E(o.etq)}" autocomplete="off"><div class="flt-l" role="listbox"${o.multi?' aria-multiselectable="true"':''}></div><p class="flt-0" hidden>Ningún resultado</p>${o.multi?'<div class="flt-a"><button type="button" class="ok">Aceptar</button><button type="button" class="no">Cancelar</button></div>':''}</div>`;
 const b=el.querySelector('.flt-b'),p=el.querySelector('.flt-p'),q=el.querySelector('input'),L=el.querySelector('.flt-l'),Z=el.querySelector('.flt-0');
 const rot=()=>{let t;if(!o.multi)t=val?N[val]:(o.ninguno||'—');else{const n=val.size;t=!n?(o.ninguno||'ninguno'):n===o.opciones.length?'todos':n<=2?[...val].map(v=>N[v]).join(', '):`${n} ${pl}`}b.querySelector('b').textContent=t;b.title=`${o.etq}: ${t}`};
 const lista=()=>{const f=sin(q.value.trim()),vis=o.opciones.filter(([v,n])=>!f||sin(n).includes(f));
  if(o.multi){const sel=tmp,all=vis.length&&vis.every(([v])=>sel.has(v));
   L.innerHTML=(vis.length?`<label class="flt-o todo"><input type="checkbox"${all?' checked':''} data-todo>${f?'(Seleccionar todos los resultados)':'(Seleccionar todo)'}</label>`:'')+vis.map(([v,n])=>`<label class="flt-o" role="option" aria-selected="${sel.has(v)}"><input type="checkbox" value="${E(v)}"${sel.has(v)?' checked':''}>${E(n)}</label>`).join('')}
  else L.innerHTML=(o.ninguno&&!f?`<button type="button" class="flt-o" role="option" data-v="" aria-selected="${!val}">${E(o.ninguno)}</button>`:'')+vis.map(([v,n])=>`<button type="button" class="flt-o" role="option" data-v="${E(v)}" aria-selected="${v===val}"${off.has(v)?' disabled':''}>${E(n)}</button>`).join('');
  Z.hidden=!!vis.length};
 const abre=()=>{document.querySelectorAll('.flt-p:not([hidden])').forEach(x=>x!==p&&x.closest('.flt').cierra());tmp=o.multi?new Set(val):null;q.value='';lista();p.hidden=false;p.style.left=p.style.right='';if(innerWidth>1020&&p.getBoundingClientRect().left<8){p.style.left='0';p.style.right='auto'}b.setAttribute('aria-expanded','true');q.focus();
  const s=L.querySelector('[aria-selected=true]');if(s)s.scrollIntoView({block:'nearest'})};
 const cierra=(foco)=>{if(p.hidden)return;p.hidden=true;b.setAttribute('aria-expanded','false');if(foco)b.focus()};el.cierra=cierra;
 const elige=v=>{cierra(true);if(v!==val){val=v;rot();o.alElegir(v)}};
 const acepta=()=>{const a=[...tmp].sort(),c=[...val].sort();cierra(true);if(a.join()!==c.join()){val=new Set(a);rot();o.alElegir([...val])}};
 b.onclick=()=>p.hidden?abre():cierra();q.oninput=lista;
 L.onclick=e=>{if(o.multi)return;const x=e.target.closest('[data-v]');if(x&&!x.disabled)elige(x.dataset.v)};
 L.onchange=e=>{const c=e.target;if(c.dataset.todo!=null){const f=sin(q.value.trim());o.opciones.filter(([v,n])=>!f||sin(n).includes(f)).forEach(([v])=>c.checked?tmp.add(v):tmp.delete(v))}else c.checked?tmp.add(c.value):tmp.delete(c.value);const y=L.scrollTop;lista();L.scrollTop=y};
 if(o.multi){el.querySelector('.ok').onclick=acepta;el.querySelector('.no').onclick=()=>cierra(true)}
 p.addEventListener('keydown',e=>{const it=[...L.querySelectorAll('.flt-o:not([disabled])')].map(x=>x.matches('label')?x.querySelector('input'):x),i=it.indexOf(document.activeElement);
  if(e.key==='Escape'){e.preventDefault();e.stopPropagation();cierra(true)}
  else if(e.key==='ArrowDown'){e.preventDefault();(it[i+1]||it[0])?.focus()}else if(e.key==='ArrowUp'){e.preventDefault();i<=0?q.focus():it[i-1].focus()}
  else if(e.key==='Enter'&&document.activeElement===q){e.preventDefault();if(o.multi)acepta();else{const v=it.find(x=>x.dataset.v);if(v)elige(v.dataset.v)}}});
 document.addEventListener('pointerdown',e=>{if(!el.contains(e.target))cierra()});
 rot();return{pon(v){val=o.multi?new Set(v):v;rot()},inhabilita(v){off=new Set(v)},el}}
