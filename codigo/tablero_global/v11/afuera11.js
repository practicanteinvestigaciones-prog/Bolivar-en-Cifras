/* ---------- v11: los temas que corren en su propio marco usan las mismas migas y el mismo buscador ---------- */
let m11t=null;
function menu11(t,k,x,y){cierraM();if(!k)return;const f=MAR[t];if(!f)return;
 if(k==='casa')return abrir(CASA);
 const g=grupoDe(t),L=k==='g'?GRP.map((n,i)=>[n,i===g,`data-g9="${i}"`,'']):TEMAS[g][1].map(z=>[z[0],z[0]===t,`data-t9="${esc(z[0])}"`,prep(z[0])?'<em>En preparación</em>':'']);
 if(k==='t')L.push(['← Volver al inicio',false,'data-casa9 class="m9-casa"','']);
 const m=menu9=document.createElement('div');m.className='m9';m.setAttribute('role','menu');m11t=[t,k];
 m.innerHTML=`<p>${k==='g'?'Ir a otro grupo':'Otros temas de '+GRP[g]}</p>`+L.map(([n,on,a,e])=>`<button type="button" role="menuitem" ${a}${on?' aria-current="true"':''}>${esc(n)}${e}</button>`).join('');
 document.body.append(m);const r=f.getBoundingClientRect();m.style.left=Math.max(8,Math.min(r.left+x,innerWidth-m.offsetWidth-8))+'px';m.style.top=r.top+y+6+'px';
 (m.querySelector('[aria-current]')||m.querySelector('button')).focus();
 m.onclick=ev=>{const o=ev.target.closest('button');if(!o)return;cierraM();if(o.hasAttribute('data-casa9'))return abrir(CASA);if(o.dataset.t9!=null){if(o.dataset.t9!==S.t)abrir(o.dataset.t9)}else{abrir(CASA);grupo(+o.dataset.g9)}};
 m.onkeydown=ev=>{const it=[...m.querySelectorAll('button')],i=it.indexOf(document.activeElement);
  if(ev.key==='Escape'){ev.preventDefault();ev.stopPropagation();const t0=m11t;m11t=null;cierraM();m11t=t0;avisa11(true)}else if(ev.key==='ArrowDown'){ev.preventDefault();(it[i+1]||it[0]).focus()}else if(ev.key==='ArrowUp'){ev.preventDefault();(it[i-1]||it.at(-1)).focus()}else if(ev.key==='Tab'){cierraM();avisa11()}}}
function avisa11(foco){if(!m11t)return;const [t,k]=m11t;m11t=null;if(MAR[t]){MAR[t].contentWindow.postMessage({m11cerro:k,foco:!!foco},'*');if(foco)MAR[t].focus()}}
{const c0=cierraM;cierraM=function(){const habia=!!menu9;c0();if(habia&&m11t)avisa11()}}
addEventListener('message',e=>{const x=e.data,t=x&&x.bec;if(!t||!MAR[t]||e.source!==MAR[t].contentWindow)return;
 if(x.bus11)return abreBus();
 if('m11' in x)menu11(t,x.m11,x.r?x.r[0]:0,x.r?x.r[1]:0)});
