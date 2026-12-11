const $=i=>document.getElementById(i), QUIETO=matchMedia('(prefers-reduced-motion: reduce)').matches;
const fm=(x,d=1)=>x==null?'—':Number(x).toLocaleString('es-CO',{minimumFractionDigits:d,maximumFractionDigits:d});
const fn=x=>fm(x,0), f$=x=>x==null?'—':'$'+fn(x);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const ACT='Mercado laboral';

/* ---------- los 15 temas: [nombre, icono, filtros que ya usa, paneles de su página, nota] (tomados de las páginas del repositorio y del Drive) ---------- */
const TEMAS=[
 ['Sociales',[
  ['Demografía','<circle cx="8" cy="7" r="3"/><circle cx="17" cy="8.5" r="2.3"/><path d="M2.5 20c0-4 2-6.500 5.500-6.500s5.500 2.500 5.500 6.500M15.500 14c3.500-.4 6 1.700 6 5.500"/>',['Municipio','Año','Sexo'],['Pirámide poblacional','Indicadores por municipio','Evolución de nacimientos y defunciones','Mapa de Bolívar','Pirámide de mortalidad','Defunciones por causa básica y edad']],
  ['Educación','<path d="M2 9l10-5 10 5-10 5zM6 11.500V17c3.500 2.600 8.500 2.600 12 0v-5.500M22 9v6"/>',['Año','Territorio','Sector'],['Acceso y cobertura','Trayectoria escolar','Calidad: pruebas Saber 11','Municipios de Bolívar']],
  [ACT,'<rect x="3" y="8" width="18" height="12" rx="2"/><path d="M9 8V5h6v3M3 13.500h18M12 12.500v2.500"/>'],
  ['Pobreza y condiciones de vida','<path d="M3 11l9-7 9 7M5.500 9.500V20h13V9.500M10 20v-6h4v6"/>',['Año','Territorio','Indicador'],['Pobreza monetaria y desigualdad','¿Cuánto alcanza el ingreso?','Brecha entre hombres y mujeres','Servicios públicos en los hogares','Déficit habitacional','Cabecera y zona rural']],
  ['Salud','<path d="M12 20.500C5 15.500 2.500 12 2.500 8.500A4.700 4.700 0 0 1 12 6.700a4.700 4.700 0 0 1 9.500 1.800c0 3.500-2.500 7-9.500 12zM6 12h3l1.500-3 2.500 5 1.500-2H18"/>',['Departamento','Año','Municipio'],['Aseguramiento','Vacunación','Mortalidad','Capacidad instalada']],
  ['Seguridad','<path d="M12 3l8 3v6c0 4.500-3 7.700-8 9.500C7 19.700 4 16.500 4 12V6zM8.500 12l2.500 2.500 4.500-5"/>',['Municipio','Año','Género','Tipo de arma o medio'],['Mapa por municipio','Ranking por tipo de arma o medio','Perfil de las víctimas','Histórico por año']]]],
 ['Económicos',[
  ['Producto interno bruto','<path d="M3 20h18M4 15l5-5 4 3 7-8M15 5h5v5"/>',['Departamento','Año','Actividad'],null,'Su página aprobada ya está en el repositorio.'],
  ['Costo de vida','<path d="M3 4h2.500l2.500 11h10l2.500-8H6.500"/><circle cx="9.500" cy="19" r="1.500"/><circle cx="17" cy="19" r="1.500"/>',['Ciudad','Año','Mes','Producto'],['Inflación anual, mes a mes','Las 22 ciudades','¿Qué grupos de gasto mueven la inflación?','Precio mayorista por kilo','Toneladas que llegan a la plaza','¿Qué se siembra?','Área sembrada, año a año','Ganado por especie']],
  ['Finanzas públicas','<path d="M3 9.500L12 4l9 5.500zM5 10v8M10 10v8M14 10v8M19 10v8M3 20.500h18"/>',['Año','Acumulado a','Sección de gasto'],['De dónde viene la plata y en qué se paga','Composición','El ritmo del año','Trimestre a trimestre']],
  ['Competitividad','<path d="M7 4h10v5a5 5 0 0 1-10 0zM7 5.500H3.500c0 3 1.200 4.800 3.800 5M17 5.500h3.500c0 3-1.200 4.800-3.800 5M12 14v4M8 20.500h8"/>',['Departamento','Ciudad','Edición'],['Índice departamental','Los 13 pilares','Zoom a un pilar','Índice de ciudades','Compara dos ciudades']],
  ['Construcción','<path d="M6 21V4M6 5h14M6 4l-3 3M16 5v5M13.500 10h5v4h-5zM3 21h8M6 9l5-4"/>',null,['Área aprobada para construcción','Unidades de vivienda aprobadas por tipo','Licencias aprobadas por destino','Variación anual del ICOCED','10 insumos con mayor variación anual','Área censada por estado de la obra'],'En el repositorio está en la carpeta «para revisión».'],
  ['Estructura empresarial','<path d="M4 21V5h9v16M13 10h7v11M7.500 9h2M7.500 13h2M7.500 17h2M16 14h1.500M16 17.500h1.500M2.500 21h19"/>',null,['De cada 100 empresas','Cómo están organizadas','A qué se dedican','Dónde están','Los municipios con más empresas','Qué tan jóvenes son','Cómo ha cambiado'],'La página está en el Drive del equipo; todavía no está en el repositorio.'],
  ['Industria','<path d="M3 21V11l6 3.500V11l6 3.500V4h4.500L21 21zM7 18h1M12 18h1M16.500 18h1"/>',null,null,'Hay datos en el Drive del equipo, pero no se encontró una página.'],
  ['Transporte','<path d="M2.500 6h11v11h-11zM13.500 10H18l3.500 3.500V17h-8"/><circle cx="7" cy="18.500" r="1.800"/><circle cx="17.500" cy="18.500" r="1.800"/>',null,null,'Hay datos en el Drive del equipo, pero no se encontró una página.']]],
 ['Comercio exterior',[
  ['Comercio exterior','<path d="M3 15h18l-2.500 5.500h-13zM6 15v-4h4v4M10 15V8h4v7M14 15v-4h4v4"/>',['Año','Mes','Capítulo','Aduana','País'],['La ruta de los productos','Comercio con el mundo','Exportaciones por país de destino','Quién mueve el comercio','Mes a mes','Top 10 productos más exportados']]]]];
const LT=TEMAS.flatMap(g=>g[1]);

/* ---------- índices de datos ---------- */
const IX={}; D.ind.forEach(r=>IX[r.slice(0,4).join('|')]={v:r[4],li:r[5],ls:r[6],cal:r[7],cam:r[8],sig:r[9],cv:r[10]});
const ind=(i,d=S.d,a=S.a,s=S.s)=>{const r=IX[[d,a,s,i].join('|')];return r&&r.cal!=='no publicar'?r:null};
const NOM=Object.fromEntries(D.dptos), CODS=D.dptos.map(x=>x[0]), AN=D.anios, ULT=AN.at(-1);
const IND={TD:['Desocupación','p','de cada 100 personas que trabajan o buscan trabajo, {v} buscan y no encuentran'],
 Informalidad:['Informalidad','p','de cada 100 personas ocupadas, {v} son informales'],
 Mediana_ingreso_real:['Ingreso mediano','$','la mitad de los ocupados con ingreso gana menos de {v} al mes, en pesos de 2025'],
 TGP:['Participación laboral','p','de cada 100 personas de 15 años y más, {v} trabajan o buscan trabajo'],
 TO:['Ocupación','p','de cada 100 personas de 15 años y más, {v} tienen trabajo']};
const VIS=[['pan','Panorama'],['inf','Informales'],['ram','Ramas'],['ing','Ingreso']];
const val=(k,x)=>x==null?'sin dato':IND[k][1]==='$'?f$(x):fm(x)+' %';
const SX={total:'',mujer:'mujeres',hombre:'hombres'};
const COM='Comercio y reparación de vehículos', CST='Actividades características del turismo (CST)';
const INI={t:'Inicio',v:'pan',i:'TD',d:'13',c:'',a:ULT,s:'total',r:COM,k:'sankey',m:'evo',g:'educacion',u:'ramas',x:'rank',n:'formalidad',y:'calc',z:''};
const PES={k:[['sankey','Flujo (Sankey)'],['barras','Comparar con 2022'],['personas','100 personas']],m:[['evo','Evolución'],['rank','Ranking']],g:[['educacion','Educación'],['sexo','Sexo'],['edad','Edad'],['dominio','Zona'],['posicion','Posición ocupacional']],u:[['ramas','Todas las ramas'],['tur','Turismo']],x:[['rank','Ranking'],['det','1 de cada…']],y:[['calc','Alguien como usted'],['evo','Evolución'],['rank','Ranking']],n:[['formalidad','Formalidad'],['sexo','Sexo'],['educacion','Educación']]};
const pest=k=>`<div class="pest" role="group">${PES[k].map(([v,n])=>`<button data-p="${k}" data-v="${v}" aria-pressed="${S[k]===v}">${n}</button>`).join('')}</div>`;
const S={...INI}; let zoom=false;
try{new URLSearchParams(location.hash.slice(1)).forEach((v,k)=>{
 if(k==='v'&&location.hash.indexOf('t=')<0)S.t=ACT;
 if(k==='a'){if(AN.includes(+v))S.a=+v} else if(k==='d'||k==='c'){if(NOM[v])S[k]=v} else if(k==='i'){if(IND[v])S.i=v}
 else if(k==='v'){if(VIS.some(x=>x[0]===v))S.v=v} else if(k==='s'){if(v in SX)S.s=v} else if(k==='t'){if(v==='Inicio'||LT.some(x=>x[0]===v))S.t=v} else if(k==='z')S.z=v==='1'?'1':''; else if(PES[k]&&PES[k].some(x=>x[0]===v))S[k]=v});if(S.u==='tur')S.r=CST}catch(e){}
if(S.c===S.d)S.c='';

/* ---------- fichas al pasar el cursor (mismo contenido del tablero aprobado) ---------- */
const caja=(t,c,s='')=>`<div class="h">${t}${s?`<small>${s}</small>`:''}</div><div class="c">${c}</div>`, T=s=>` data-tip="${esc(s)}"`;
const PET='Población en edad de trabajar',FT='Fuerza de trabajo',FFT='Fuera de la fuerza de trabajo',OC='Ocupados',DE='Desocupados',FO='Ocupados formales',INF='Ocupados informales';
const SKT={[FT]:'trabajan o buscan trabajo',[OC]:'trabajan',[FO]:'trabajan con empleo formal',[INF]:'trabajan en la informalidad',[DE]:'buscan trabajo y no lo encuentran',[FFT]:'ni trabajan ni buscan trabajo'};
const FICHA={
 k(k){const r=ind(k),f=DEFS[k==='TO'?'OCU':k],n={TO:'OCU',TD:'DES'}[k],z=n&&ind(n);
  return caja(`${IND[k][0]}: ${val(k,r&&r.v)}`,`${r?`En ${NOM[S.d]}, ${IND[k][2].replace('{v}',`<b>${IND[k][1]==='$'?f$(r.v):fm(r.v)}</b>`)}.${z?` Son <b>${fn(z.v)}</b> personas.`:''}${r.cam!=null?`<br>Frente a ${S.a-1}: ${cambio(k,r).replace(/(, no signif| frente).*/,'')}${r.sig==null?'':r.sig?', cambio estadísticamente significativo':', cambio que no supera el margen de error'}.`:''}`:'Sin dato.'}<div class="sep"><b>${f.t}.</b> ${f.o}</div>${k==='TO'?'':`<div class="res"><b>En resumen:</b> ${f.e}</div>`}<div class="fte">${f.f}</div>`,`${S.a}${S.s==='total'?'':', '+SX[S.s]}`)},
 sk(n){if(n===PET)return caja(n,`<b>${fn(sk(FT)[1]+sk(FFT)[1])}</b> personas de 15 años y más en ${NOM[S.d]} (${S.a}).`);
  const r=sk(n),r0=S.a!==AN[0]&&sk(n,S.d,AN[0]),v=CODS.map(c=>[c,sk(n,c)]).filter(x=>x[1]).sort((p,q)=>q[1][0]-p[1][0]),c=S.c&&sk(n,S.c);
  return caja(n,`Son <b>${fn(r[1])}</b> personas que ${SKT[n]}.<div class="sep">${r0?`En ${AN[0]} eran ${fm(r0[0])} de cada 100.<br>`:''}Puesto <b>${v.findIndex(x=>x[0]===S.d)+1}</b> de ${v.length} departamentos, de mayor a menor (mediana: ${fm(v[Math.floor(v.length/2)][1][0])}).${c?`<br><span class="x">${NOM[S.c]}: ${fm(c[0])} de cada 100</span>`:''}</div>`)},
 ar(x){const[o,t]=x.split('>'),a=o===PET?100:sk(o)[0];return caja(`${o} → ${t}`,`De cada 100 personas en «${o.toLowerCase()}», <b>${fm(100*sk(t)[0]/a)}</b> están en «${t.toLowerCase()}».`)},
 ba(x){const[n,y]=x.split('>'),r=sk(n,S.d,+y),z=+y!==AN[0]&&sk(n,S.d,AN[0]),g=q=>q<0?'−':'+';return caja(`${n}, ${y}`,`Son <b>${fn(r[1])}</b> personas.${z?`<div class="sep">Frente a ${AN[0]}: ${g(r[0]-z[0])}${fm(Math.abs(r[0]-z[0]))} de cada 100 y ${g(r[1]-z[1])}${fn(Math.abs(r[1]-z[1]))} personas (sin prueba de significancia).</div>`:''}`)},
 d(c){if(S.t!==ACT)return caja(NOM[c]||'Territorio elegido',NOM[c]?'Se conserva al cambiar de tema.':'');if(!NOM[c])return caja('Fuera de la cobertura del tablero','Sin anexo departamental del DANE.');
  const r=md(c),o=orden();if(!r)return caja(NOM[c],'Sin dato publicable.',mn()+', '+S.a);
  const p=AN.map(y=>md(c,y)),v=p.filter(Boolean).map(z=>z.v),lo=Math.min(...v),hi=Math.max(...v),X=i=>18+i*62,Y=z=>hi===lo?20:34-(z-lo)/(hi-lo)*26,l=RL.map(q=>[q,ram(q,c)]).filter(q=>q[1]).sort((a,b)=>b[1].v-a[1].v)[0];
  return caja(NOM[c],`<span class="g">${mv(r.v)}</span> &nbsp;puesto ${o.findIndex(x=>x[0]===c)+1} de ${o.length}${r.li==null?'':`<br>Margen de error: ${mv(r.li)} a ${mv(r.ls)}`}
  <svg width="222" height="56" style="display:block;margin:4px 0"><polyline points="${p.map((z,i)=>z?X(i)+','+Y(z.v):'').join(' ')}" fill="none" stroke="#FC8900" stroke-width="2.5"/>${p.map((z,i)=>z?`<circle cx="${X(i)}" cy="${Y(z.v)}" r="3.5" fill="${AN[i]===S.a?'#FC8900':'#fff'}" stroke="#FC8900" stroke-width="2"/>`:'').join('')}${AN.map((y,i)=>`<text x="${X(i)}" y="53" font-size="11" fill="#5B6880" text-anchor="middle">${y}</text>`).join('')}</svg>
  ${l?`<div class="res" style="margin-top:0"><b>Dato clave:</b> su mayor fuente de empleo es <b>${nr(l[0])}</b>, con 1 de cada ${Math.max(1,Math.round(100/l[1].v))} ocupados (${fm(l[1].v)} %).</div>`:''}
  <div style="margin-top:8px">${['TD','Informalidad','Mediana_ingreso_real'].filter(q=>enR()||q!==S.i).map(q=>{const z=ind(q,c);return`${IND[q][0]}: <b>${val(q,z&&z.v)}</b>`}).join('<br>')}</div>`,`${mn()}, ${S.a}`)}
};
const tip=$('tip');let tAnt=null;
function ayuda(t,x,y){if(!t){tip.style.opacity=0;tAnt=null;return}
 if(t!==tAnt){const f=t.dataset.f;if(f){const i=f.indexOf(':');tip.innerHTML=FICHA[f.slice(0,i)](f.slice(i+1))}else tip.innerHTML=`<div class="c">${t.dataset.tip}</div>`;tip.classList.toggle('an',!!f&&f.startsWith('k:'));tAnt=t}
 tip.style.opacity=1;const w=tip.offsetWidth,h=tip.offsetHeight;tip.style.left=(x+16+w>innerWidth-8?Math.max(8,x-w-14):x+16)+'px';tip.style.top=Math.max(8,Math.min(y+18,innerHeight-h-8))+'px'}
const conA=t=>t&&t.closest?t.closest('[data-f],[data-tip]'):null;
document.addEventListener('pointermove',e=>{if(e.pointerType!=='touch')ayuda(conA(e.target),e.clientX,e.clientY)});
document.addEventListener('pointerup',e=>{if(e.pointerType==='touch'){const t=conA(e.target);setTimeout(()=>ayuda(t&&t.isConnected?t:null,e.clientX,e.clientY),60)}});
document.addEventListener('scroll',()=>ayuda(null),true);

/* ---------- transiciones: cada figura pasa de donde estaba a donde queda ---------- */
const cur={},corre={};
function anima(id,fin,pinta,desde){cancelAnimationFrame(corre[id]);const ini=cur[id]&&cur[id].length===fin.length?cur[id]:desde;
 const fija=()=>{cur[id]=fin;pinta(fin)};if(QUIETO||!ini||ini.every((x,i)=>x===fin[i]))return fija();
 const a=fin.map((x,i)=>ini[i]==null?x:ini[i]),t0=performance.now(),paso=t=>{const k=Math.min(1,Math.max(0,(t-t0)/750)),e=1-(1-k)**3;if(k===1)return fija();cur[id]=fin.map((x,i)=>x==null?null:a[i]+(x-a[i])*e);pinta(cur[id]);corre[id]=requestAnimationFrame(paso)};paso(t0)}

/* ---------- mapa ---------- */
const K=Math.PI/180, my=la=>Math.log(Math.tan(Math.PI/4+la*K/2))/K;
const trazo=g=>g.coordinates.map(p=>p.map(r=>'M'+r.map(([x,y])=>x.toFixed(3)+' '+(-my(y)).toFixed(3)).join('L')+'Z').join('')).join('');
const VB=[-79.3,-12.8,12.7,17.2];
function armaMapa(){
 const ps=D.geo.map(f=>({c:f[0],p:trazo(f[1])})), cont=ps.filter(x=>x.c!=='88'), sai=ps.find(x=>x.c==='88');
 $('lienzo').innerHTML=`<svg viewBox="${VB.join(' ')}" preserveAspectRatio="xMidYMid meet" role="img" aria-label="Mapa de Colombia por departamento"><g id="capas">${cont.map(x=>`<path data-c="${x.c}" class="${NOM[x.c]?'si':'no'}" d="${x.p}"/>`).join('')}</g><g id="sai"></g></svg>`;
 const g=$('sai');g.innerHTML=`<path class="no" d="${sai.p}" data-tip="San Andrés y Providencia: sin dato departamental en esta encuesta"/>`;
 const b=g.getBBox(),k=1.1/Math.max(b.width,b.height);g.insertAdjacentHTML('afterbegin',`<rect x="${b.x-.25/k}" y="${b.y-.2/k}" width="${b.width+.5/k}" height="${b.height+.4/k}" rx="${.12/k}"/>`);g.setAttribute('transform',`translate(${-79-b.x*k} ${-12.3-b.y*k}) scale(${k})`);
 $('capas').addEventListener('click',e=>{const c=e.target.dataset.c;if(NOM[c]&&S.t===ACT)pon({d:c})});
}
function rgb(t){const s=[[29,74,142],[78,124,196],[143,180,236],[222,234,252]];t=Math.max(0,Math.min(.9999,t))*3;const i=t|0,f=t-i;return`rgb(${s[i].map((v,j)=>Math.round(v+(s[i+1][j]-v)*f))})`}
// la escala abarca todos los años: un cambio de color entre años es un cambio de verdad en la cifra
const enR=()=>S.v==='ram', md=(c,y=S.a)=>enR()?ram(S.r,c,y):ind(S.i,c,y), mv=x=>enR()?(x==null?'sin dato':fm(x)+' %'):val(S.i,x), mn=()=>enR()?nr(S.r)+', % de los ocupados':IND[S.i][0]+(S.s==='total'?'':' de '+SX[S.s]);
const dom=()=>{let a=1e12,b=-1e12;CODS.forEach(c=>AN.forEach(y=>{const r=md(c,y);if(r){a=Math.min(a,r.v);b=Math.max(b,r.v)}}));return[a,b]};
const orden=()=>CODS.map(c=>[c,md(c)]).filter(x=>x[1]).sort((a,b)=>b[1].v-a[1].v);
function mapa(){
 $('fuente').textContent='Fuente: DANE, GEIH 2022-2025. Cálculos: Investigaciones Económicas, CCC.';
 const on=S.t===ACT,[a,b]=dom(),o=orden();
 document.querySelectorAll('#capas path').forEach(p=>{const c=p.dataset.c,r=on&&NOM[c]?md(c):null;
  p.classList.toggle('sel',c===S.d);p.classList.toggle('cmp',on&&c===S.c);
  p.style.fill=!NOM[c]?'':c===S.d?'var(--nar)':r?rgb((r.v-a)/(b-a)):'rgba(157,189,240,.16)';
  if(on||c===S.d)p.dataset.f='d:'+c;else delete p.dataset.f});
 const pa=$('capas').querySelector(`[data-c="${S.d}"]`),pc=on&&S.c&&$('capas').querySelector(`[data-c="${S.c}"]`);
 if(pc)pa.parentNode.append(pc);pa.parentNode.append(pa);
 if(zoom){const q=pa.getBBox(),k=Math.min(VB[2]/q.width,VB[3]/q.height)*.62,cx=q.x+q.width/2,cy=q.y+q.height/2;$('capas').style.transform=`translate(${VB[0]+VB[2]/2-cx*k}px,${VB[1]+VB[3]/2-cy*k}px) scale(${k})`}
 else $('capas').style.transform='none';
 $('sai').style.opacity=zoom?0:1;$('b-zoom').textContent=zoom?'Ver todo el país':'Acercar a '+NOM[S.d];
 $('tira').hidden=$('fuente').hidden=!on;
 if(!on){$('m-t').textContent='El mapa se queda';$('m-s').textContent='El territorio elegido se conserva al cambiar de tema.';return}
 $('m-t').textContent=mn()+', '+S.a;$('m-s').textContent=matchMedia('(hover:none)').matches?'Toque un departamento para elegirlo.':'Pase el cursor para ver la ficha; haga clic para elegir.';
 const W=$('tira').clientWidth-36,x=v=>8+(v-a)/(b-a)*(W-16),n=o.findIndex(z=>z[0]===S.d)+1,yo=md(S.d),ot=S.c&&md(S.c);
 const anc=z=>z<80?'start':z>W-80?'end':'middle', med=z=>z<80?0:z>W-80?W:z;
 $('tira').innerHTML=`<div class="et"><span>De menor a mayor</span><span>Puesto <b>${n||'—'}</b> de ${o.length}</span></div>
 <svg viewBox="0 0 ${W} 74" role="img" aria-label="Posición de ${NOM[S.d]} entre los ${o.length} departamentos"><defs><linearGradient id="esc">${[0,1,2,3].map(i=>`<stop offset="${i/3}" stop-color="${rgb(i/3)}"/>`).join('')}</linearGradient></defs>
 <rect x="8" y="33" width="${W-16}" height="6" rx="3" fill="url(#esc)" opacity=".55"/>
 ${o.filter(z=>z[0]!==S.d&&z[0]!==S.c).map(([c,r])=>`<circle cx="${x(r.v)}" cy="36" r="5" fill="${rgb((r.v-a)/(b-a))}" stroke="#04275A" stroke-width="1.3" data-c="${c}" data-f="d:${c}"/>`).join('')}
 ${ot?`<circle cx="${x(ot.v)}" cy="36" r="7" fill="#04275A" stroke="var(--cian)" stroke-width="3" data-c="${S.c}" data-f="d:${S.c}"/><text x="${med(x(ot.v))}" y="57" text-anchor="${anc(x(ot.v))}" style="fill:var(--cian)">${NOM[S.c]} ${mv(ot.v)}</text>`:''}
 ${yo?`<circle cx="${x(yo.v)}" cy="36" r="8" fill="var(--nar)" stroke="#fff" stroke-width="2" data-f="d:${S.d}"/><text x="${med(x(yo.v))}" y="21" text-anchor="${anc(x(yo.v))}">${NOM[S.d]} ${mv(yo.v)}</text>`:''}
 <text class="eje" x="8" y="72">${mv(a)}</text><text class="eje" x="${W-8}" y="72" text-anchor="end">${mv(b)}</text></svg>`;
}
$('tira').addEventListener('click',e=>{const c=e.target.dataset.c;if(c)pon({d:c})});

/* ---------- indicadores ---------- */
function chispa(k,on){const p=AN.map(y=>ind(k,S.d,y)),v=p.filter(Boolean).map(r=>r.v),a=Math.min(...v),b=Math.max(...v),y=r=>22-(r.v-a)/((b-a)||1)*18,x=i=>3+i*17;
 const i=AN.indexOf(S.a);
 return`<svg viewBox="0 0 58 26" aria-hidden="true"><polyline points="${p.map((r,j)=>r?x(j)+','+y(r):'').join(' ')}" fill="none" stroke="${on?'#9DBDF0':'#A9BAD5'}" stroke-width="2" stroke-linejoin="round"/>${p[i]?`<circle cx="${x(i)}" cy="${y(p[i])}" r="4" fill="var(--nar)" stroke="${on?'#0B3777':'#fff'}" stroke-width="2"/>`:''}</svg>`}
function cambio(k,r){if(!r)return'';if(r.cam==null)return'Primer año de la serie';
 const t=IND[k][1]==='$'?(r.cam<0?'−$':'+$')+fn(Math.abs(r.cam)):(r.cam<0?'−':'+')+fm(Math.abs(r.cam))+' p. p.';
 return t+(r.sig===false?', no significativo':` frente a ${S.a-1}`)}
function kpis(){return`<div class="kpis" role="group" aria-label="Indicador del mapa">${Object.keys(IND).map(k=>{const r=ind(k),c=S.c&&ind(k,S.c),on=!enR()&&k===S.i;
 return`<button class="kpi${IND[k][1]==='$'?' largo':''}" data-i="${k}" aria-pressed="${on}" data-f="k:${k}"><span class="n">${IND[k][0]}</span><span class="v">${val(k,r&&r.v)}</span><span class="c">${c?`<span class="x">${NOM[S.c]}: ${val(k,c.v)}</span>`:cambio(k,r)}</span>${IND[k][1]==='$'?'':chispa(k,on)}</button>`}).join('')}</div>`}

/* ---------- 100 personas ---------- */
const EST=['Ocupados formales','Ocupados informales','Desocupados','Fuera de la fuerza de trabajo'];
const SK={};D.sk.forEach(r=>SK[r.slice(0,4).join('|')]=[r[4],r[5]]);
const sk=(t,d=S.d,a=S.a)=>SK[[d,a,S.s,t].join('|')];
// redondeo por mayor residuo: las cuatro partes suman exactamente 100
function cien(d){const v=EST.map(t=>sk(t,d)[0]),e=v.map(Math.floor);let f=100-e.reduce((a,b)=>a+b);v.map((x,i)=>[x-e[i],i]).sort((a,b)=>b[0]-a[0]).slice(0,f).forEach(x=>e[x[1]]++);return e}
const ESTL=[['Formales','var(--navy)','tienen empleo formal'],['Informales','var(--nar)','tienen empleo informal'],['Desocupados','','buscan trabajo y no encuentran'],['No trabajan ni buscan','#BCC7D8','están fuera de la fuerza de trabajo: por ejemplo, estudian, se dedican al hogar o están pensionadas']];
let perPrev=null;
function apila(el,W,n,nc){
 const N=14,u=W/N,h=u*1.55,pos=[];let y=0,mk='';
 EST.forEach((t,i)=>{const r=sk(t);mk+=`<g class="zona" data-e="${i}" data-f="sk:${t}"><text class="n" x="0" y="${y+24}">${n[i]}</text><text class="l" x="36" y="${y+14}">${ESTL[i][0]}</text><text class="m" x="36" y="${y+28}">${fn(r[1])} personas</text>${nc?`<circle cx="${W-32}" cy="${y+18}" r="4.500" fill="none" stroke="var(--verde)" stroke-width="2.500"/><text class="k" x="${W-22}" y="${y+22}">${nc[i]}</text>`:''}</g>`;
  for(let j=0;j<n[i];j++)pos.push({g:i,x:(j%N)*u,y:y+36+Math.floor(j/N)*h});y+=36+Math.ceil(n[i]/N)*h+12});
 el.style.minHeight=el.style.height=y+'px';pinta(el,W,y,mk,pos,u,h,n)}
function personas(){
 const el=$('g-per');if(!el)return;const W=el.clientWidth,H=el.clientHeight,n=cien(S.d),nc=S.c?cien(S.c):null;
 const arr=40,aba=S.c?86:66,alto=H-arr-aba,GAP=20,MIN=[66,78,88,136];
 let m=null;for(let f=3;f<=14;f++){const cols=n.map(x=>Math.ceil(x/f)),anch=u=>cols.reduce((s,c,i)=>s+Math.max(c*u,MIN[i]),0)+GAP*3;
  let u=alto/f*.62;if(anch(u)>W){let lo=2,hi=u;for(let i=0;i<24;i++){const q=(lo+hi)/2;anch(q)>W?hi=q:lo=q}u=lo}
  if(!m||u>m.u)m={u,f,cols}}
 if(W<480)return apila(el,W,n,nc);
 const u=m.u,h=u/.62,w=m.cols.map((c,i)=>Math.max(c*u,MIN[i])),tot=w.reduce((a,b)=>a+b)+GAP*3,y0=arr+Math.max(0,(alto-h*m.f)/2);
 let x=Math.max(0,(W-tot)/2);const xs=w.map(q=>{const z=x;x+=q+GAP;return z}),pos=[];
 n.forEach((q,g)=>{for(let j=0;j<q;j++){const c=Math.floor(j/m.f),r=j%m.f;pos.push({g,x:xs[g]+c*u,y:y0+(m.f-1-r)*h})}});
 const yb=y0+m.f*h,oc=sk('Ocupados'),a0=xs[0],b0=xs[1]+w[1];
 const marco=`<path class="llave" d="M${a0} ${y0-4}v-6h${b0-a0}v6"/><text class="llt" x="${a0}" y="${y0-17}">${fm(oc[0])} de cada 100 trabajan</text>`+EST.map((t,i)=>{const r=sk(t);
  return`<g class="zona" data-e="${i}" data-f="sk:${t}"><rect x="${xs[i]-6}" y="${y0-4}" width="${w[i]+12}" height="${yb-y0+aba}" fill="transparent"/><text class="n" x="${xs[i]}" y="${yb+26}">${n[i]}</text><text class="l" x="${xs[i]}" y="${yb+43}">${ESTL[i][0]}</text><text class="m" x="${xs[i]}" y="${yb+58}">${fn(r[1])}</text>${nc?`<circle cx="${xs[i]+6}" cy="${yb+72}" r="4.500" fill="none" stroke="var(--verde)" stroke-width="2.500"/><text class="k" x="${xs[i]+17}" y="${yb+76}">${nc[i]}</text>`:''}</g>`}).join('');
 pinta(el,W,H,marco,pos,u,h,n);
}
function pinta(el,W,H,marco,pos,u,h,n){
 let sv=el.querySelector('svg');
 if(!sv){el.innerHTML=`<svg role="img"><g class="mk"></g><g style="pointer-events:none">${pos.map(()=>`<g class="per"><use href="#pers"/></g>`).join('')}</g></svg>`;sv=el.firstChild}
 sv.setAttribute('viewBox',`0 0 ${W} ${H}`);sv.setAttribute('aria-label',`De cada 100 personas en edad de trabajar en ${NOM[S.d]}: ${EST.map((t,i)=>n[i]+' '+t.toLowerCase()).join(', ')}`);sv.querySelector('.mk').innerHTML=marco;
 const ini=perPrev;
 [...sv.querySelectorAll('.per')].forEach((g,i)=>{const p=pos[i],us=g.firstChild,hu=p.g===2,dl=QUIETO?'':(i%25)*9+'ms';
  if(!g.dataset.ok){g.dataset.ok=1;const q=ini?ini[i]:{x:W/2,y:H};g.style.transition='none';g.style.transform=`translate(${q.x}px,${q.y}px)`;g.getBoundingClientRect();g.style.transition=''}
  g.style.transitionDelay=dl;g.style.transform=`translate(${p.x}px,${p.y}px)`;us.setAttribute('width',u*.94);us.setAttribute('height',h*.92);
  us.style.fill=hu?'#fff':ESTL[p.g][1];us.style.stroke=hu?'var(--nar2)':'none';us.style.strokeWidth=hu?2:0});
 perPrev=pos;
}

/* ---------- flujo (Sankey) y comparación con el primer año ---------- */
function sankey(){
 const el=$('g-sk');if(!el)return;const W=el.clientWidth,H=el.clientHeight,m=W<440,N=[FT,FFT,OC,DE,FO,INF],FI=[FO,INF,DE,FFT],cc=S.c?Object.fromEntries(N.map(n=>[n,sk(n,S.c)[0]])):null;
 anima('sk',N.map(n=>sk(n)[0]),z=>{const v=Object.fromEntries(N.map((n,i)=>[n,z[i]]));
  // cintas de grosor proporcional al ancho: en un panel casi cuadrado sobra alto y se reparte como aire entre destinos
  const am=W>760,nw=m?10:12,R=m?104:am?232:146,x=[0,.33,.67,1].map(q=>2+q*(W-R-nw-2)),c={[PET]:'#0B3777',[FT]:'#2F5E9E',[OC]:'#6F95CF',[FO]:'#0B3777',[INF]:'#FC8900',[DE]:'#D96A00',[FFT]:'#9AA4B2'};
  const g0=m?20:24,T=m?14:am&&x[1]>215?34:40,k=Math.min((H-T-3*g0-8)/100,W*.0048),G=Math.min(m?44:68,(H-T-8-100*k)/3),y0=T+(H-T-8-100*k-3*G)/2;
  const n={};let y=y0;FI.forEach(e=>{n[e]={x:x[3],y,h:v[e]*k};y+=v[e]*k+G});n[OC]={x:x[2],y:y0+G*.5,h:v[OC]*k};n[FT]={x:x[1],y:y0+G*.8,h:v[FT]*k};n[PET]={x:x[0],y:y0+G*1.3,h:100*k};
  const sal={},cinta=(o,d,g)=>{const a=n[o],b=n[d],h=b.h,y0=a.y+(sal[o]||0),y1=b.y,x0=a.x+nw,x1=b.x,q=(x0+x1)/2;sal[o]=(sal[o]||0)+h;return`<path class="lk" data-f="ar:${o}>${d}" fill="url(#${g})" d="M${x0} ${y0}C${q} ${y0} ${q} ${y1} ${x1} ${y1}V${y1+h}C${q} ${y1+h} ${q} ${y0+h} ${x0} ${y0+h}Z"/>`};
  const gr=(i,a,b)=>`<linearGradient id="${i}"><stop stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>`;
  // rótulos de los destinos: centrados en su barra, pero nunca a menos distancia de la que ocupan
  const nl=e=>m?(e===FFT?3:e===DE?1:2):am?1:e===FFT?2:1,al=e=>(am?27:23)+nl(e)*15,ty={};let pb=-1e9;FI.forEach(e=>{ty[e]=Math.max(n[e].y+n[e].h/2-al(e)/2,pb);pb=ty[e]+al(e)});let lim=H+2;[...FI].reverse().forEach(e=>{ty[e]=Math.min(ty[e],lim-al(e));lim=ty[e]});
  // los tres pasos intermedios se rotulan encima de su barra; los destinos, al lado
  const et=(d,l)=>{const b=n[d],ult=FI.includes(d),ls=m&&!ult?[]:l,iz=d===PET,tx=ult?b.x+nw+10:iz?b.x:b.x+nw,yn=ult?ty[d]+18:b.y-9-ls.length*15,w=ult?W-tx+8:am?150:112;
   return`<g class="nd" data-f="sk:${d}"><rect x="${ult||iz?tx-4:tx-w+4}" y="${yn-19}" width="${w}" height="${26+ls.length*16}" fill="transparent"/><rect x="${b.x}" y="${b.y}" width="${nw}" height="${Math.max(2,b.h)}" rx="3" fill="${c[d]}"/><g text-anchor="${ult||iz?'start':'end'}"><text class="n1"${m&&!ult?' style="font-size:15px"':am?' style="font-size:23px"':''} x="${tx}" y="${yn}">${iz?100:fm(v[d])}${cc&&!iz&&!(m&&!ult)?`<tspan class="n3" dx="7">${fm(cc[d])}</tspan>`:''}</text>${ls.map((q,i)=>`<text class="n2"${am?' style="font-size:14px"':''} x="${tx}" y="${yn+16+i*15}">${q}</text>`).join('')}</g></g>`};
  el.innerHTML=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="De cada 100 personas en edad de trabajar: ${FI.map(e=>fm(sk(e)[0])+' '+e.toLowerCase()).join(', ')}"><defs>${gr('ga','#0B3777','#6F95CF')+gr('gf','#6F95CF','#0B3777')+gr('gi','#6F95CF','#FC8900')+gr('gd','#2F5E9E','#D96A00')+gr('gn','#8FA3C2','#B4BCC8')}</defs>
  ${cinta(PET,FT,'ga')+cinta(PET,FFT,'gn')+cinta(FT,OC,'ga')+cinta(FT,DE,'gd')+cinta(OC,FO,'gf')+cinta(OC,INF,'gi')}
  ${et(PET,x[1]>215?['Edad de trabajar']:['Edad de','trabajar'])+et(FT,x[1]>215?['Fuerza de trabajo']:['Fuerza','de trabajo'])+et(OC,['Ocupados'])+et(FO,['Ocupados formales'].flatMap(q=>m?q.split(' '):q))+et(INF,['Ocupados informales'].flatMap(q=>m?q.split(' '):q))+et(DE,['Desocupados'])+et(FFT,m?['Fuera de la','fuerza de','trabajo']:am?['Fuera de la fuerza de trabajo']:['Fuera de la fuerza','de trabajo'])}</svg>`});
}
const COLF=['#0B3777','#FC8900;color:#04275A','#fff;border:3px solid #D96A00;color:#B85700','#BCC7D8;color:#04275A'];
const apiladas=()=>`<div class="apil">${(S.a===AN[0]?[AN[0]]:[AN[0],S.a]).map(y=>`<div class="fl"><span>${y}</span><div class="tr">${EST.map((e,j)=>{const r=sk(e,S.d,y)[0];return`<i data-f="ba:${e}>${y}" style="width:${r}%;background:${COLF[j]}${j===2?';font-size:13px':''}">${r>=(j===2?5.4:4)?fm(r):''}</i>`}).join('')}</div></div>`).join('')}</div><div class="ley">${EST.map((e,j)=>`<span><i style="background:${COLF[j]}"></i>${e}</span>`).join('')}</div>`;

/* ---------- gráficas de la derecha: evolución y ranking, con transición ---------- */
function serie(){
 const el=$('g-ser');if(!el)return;const W=el.clientWidth,H=el.clientHeight,k=S.i,p=AN.map(y=>ind(k,S.d,y)),q=S.c?AN.map(y=>ind(k,S.c,y)):[],dos=q.some(Boolean);
 const all=[...p,...q].filter(Boolean);if(!all.length){el.innerHTML='';return}let a=Math.min(...all.map(r=>r.li)),b=Math.max(...all.map(r=>r.ls));const z=(b-a)*.16;a-=z;b+=z*1.4;
 const x=i=>30+i*(W-60)/(AN.length-1),Y=v=>H-26-(v-a)/(b-a)*(H-40),cor=v=>IND[k][1]==='$'?'$'+fn(v/1000)+' mil':fm(v)+' %',ia=AN.indexOf(S.a);
 const px=(l,o)=>AN.flatMap((_,i)=>{const r=l[i]||(o&&o[i]);return r?[Y(r.v),Y(r.li),Y(r.ls)]:[null,null,null]}),base=H-30;
 // se animan las posiciones en pantalla: sirve igual al cambiar de año, departamento, sexo, comparación o indicador
 anima('ser',[...px(p),...px(dos?q:p,p),x(ia)],g=>{const P=i=>p[i]&&{v:g[i*3],li:g[i*3+1],ls:g[i*3+2]},O=i=>q[i]&&{v:g[12+i*3],li:g[13+i*3],ls:g[14+i*3]},I=[0,1,2,3],xa=g[24];
  const ban=(f,c,o)=>{const t=I.filter(f);return t.length?`<path d="M${t.map(i=>x(i)+' '+f(i).ls).join('L')}L${[...t].reverse().map(i=>x(i)+' '+f(i).li).join('L')}Z" fill="${c}" opacity="${o}"/>`:''},lin=(f,c)=>`<polyline points="${I.filter(f).map(i=>x(i)+','+f(i).v).join(' ')}" fill="none" stroke="${c}" stroke-width="3" stroke-linejoin="round"/>`;
  el.innerHTML=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${IND[k][0]} en ${NOM[S.d]}: ${AN.map((t,i)=>t+', '+val(k,p[i]&&p[i].v)).join('; ')}"><line x1="${xa}" x2="${xa}" y1="0" y2="${H-22}" stroke="var(--nar)" stroke-width="1.500" stroke-dasharray="3 4"/><line x1="10" x2="${W-10}" y1="${H-22}" y2="${H-22}" stroke="#DDE3EC"/>
  ${dos?ban(O,'#117A88',.1)+lin(O,'#117A88'):''}${ban(P,'#6F95CF',.25)}${lin(P,'#0B3777')}
  ${dos?I.filter(O).map(i=>`<circle cx="${x(i)}" cy="${O(i).v}" r="4.500" fill="#fff" stroke="#117A88" stroke-width="2.500"/>`).join(''):''}
  ${O(3)?`<text class="txk" x="${x(3)+20}" y="${O(3).v+(p[3]&&q[3].v<p[3].v?21:-12)}" text-anchor="end">${cor(q[3].v)}</text>`:''}
  ${I.filter(P).map(i=>{const r=p[i],ab=(q[i]&&q[i].v>r.v)||(!dos&&i&&i<3&&p[i-1]&&p[i+1]&&p[i-1].v>r.v&&p[i+1].v>r.v),on=i===ia;return`<circle cx="${x(i)}" cy="${P(i).v}" r="${on?7:5}" fill="${on?'var(--nar)':'#0B3777'}" stroke="#fff" stroke-width="2"/><text x="${x(i)}" y="${P(i).v+(ab?25:-14)}" text-anchor="middle" font-size="13.500" font-weight="${on?700:600}" fill="#0B3777" stroke="#fff" stroke-width="3" paint-order="stroke">${cor(r.v)}</text>`}).join('')}
  ${AN.map((t,i)=>`<text x="${x(i)}" y="${H-5}" text-anchor="middle" font-size="12.500" fill="#5B6880" font-weight="${i===ia?700:400}">${t}</text><rect data-a="${t}" x="${x(i)-30}" y="0" width="60" height="${H}" fill="transparent" style="cursor:pointer"${p[i]?T(`<b>${NOM[S.d]}, ${t}: ${val(k,p[i].v)}</b><br>Margen de error: ${val(k,p[i].li)} a ${val(k,p[i].ls)}${p[i].cv!=null?`<br>CV ${fm(p[i].cv)} % (${p[i].cal})`:''}${q[i]?`<br><span class="x">${NOM[S.c]}: ${val(k,q[i].v)}</span>`:''}`):''}/>`).join('')}</svg>`},[...Array(24).fill(base),x(ia)]);
 el.onclick=e=>{const t=e.target.dataset.a;if(t){para();pon({a:+t})}};
}
// los 23 departamentos: puntos con margen de error (indicadores) o barras (ramas); al cambiar, cada fila se desliza a su nuevo puesto
function ranking(){
 const el=$('g-rk');if(!el)return;const o=orden(),W=el.clientWidth-8,h=Math.max(18.5,(el.clientHeight-2)/o.length),H=h*o.length,bar=enR(),X0=144,X1=W-(S.i==='Mediana_ingreso_real'&&!bar?74:50);
 const lo=bar?0:Math.min(...o.map(x=>x[1].li)),hi=Math.max(...o.map(x=>bar?x[1].v:x[1].ls)),x=v=>X0+(v-lo)/(hi-lo)*(X1-X0),fs=Math.min(13,h*.66),pos=Object.fromEntries(o.map((z,i)=>[z[0],i]));
 const fin=CODS.flatMap(c=>{const i=pos[c];if(i==null)return[null,null,null,null];const r=o[i][1];return[(i+.5)*h,x(r.v),bar?X0:x(r.li),bar?x(r.v):x(r.ls)]});
 anima('rk',fin,g=>{el.innerHTML=`<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Los departamentos, de mayor a menor">${CODS.map((c,j)=>{const i=pos[c];if(i==null)return'';const [y,v,a,b]=g.slice(j*4,j*4+4),r=o[i][1],yo=c===S.d,ot=c===S.c,co=yo?'#FC8900':ot?'#117A88':bar?'#C3D2E8':'#0B3777';return`<g data-c="${c}" data-f="d:${c}"><rect x="0" y="${y-h/2}" width="${W}" height="${h}" rx="5" fill="${yo?'#FFF4E5':'transparent'}"/><text x="4" y="${y+fs*.36}" font-size="${fs}" fill="${yo?'#0B3777':'#22304A'}" font-weight="${yo||ot?700:400}">${i+1}. ${NOM[c]}</text>${bar?`<rect x="${X0}" y="${y-h*.29}" width="${Math.max(0,b-X0)}" height="${h*.58}" rx="3" fill="${co}"/>`:`<line x1="${a}" x2="${b}" y1="${y}" y2="${y}" stroke="${yo?'#FFCF94':'#C3CFE0'}" stroke-width="4" stroke-linecap="round"/><circle cx="${v}" cy="${y}" r="${yo?6:4.500}" fill="${co}"/>`}${bar||yo||ot?`<text x="${bar?b+6:W-2}" y="${y+fs*.36}" font-size="${fs}" font-weight="${yo||ot?700:600}" text-anchor="${bar?'start':'end'}" fill="${ot?'#117A88':'#0B3777'}">${bar?fm(r.v):mv(r.v)}</text>`:''}</g>`}).join('')}</svg>`});
 const y=(pos[S.d]+.5)*h;el.scrollTop=y>el.clientHeight-h?y-el.clientHeight/2:0;
 el.onclick=e=>{const c=e.target.closest('[data-c]');if(c)pon({d:c.dataset.c})};
}
const derecha=(p='m')=>{const n=IND[S.i][0],rk=S[p]==='rank',inf=!rk&&S.i==='Informalidad'&&S.d==='13';
 return`<section class="panel"><h2>${n}, ${rk?S.a:AN[0]+' a '+ULT}</h2>${pest(p)}<p class="s">${rk?'De mayor a menor. La barra fina es el margen de error.':`${NOM[S.d]}${S.s==='total'||S.v==='inf'?'':', '+SX[S.s]}${S.c?` <b style="color:var(--verde)">y ${NOM[S.c]}</b>`:''}. La banda es el margen de error.`}</p><div class="lz" id="${rk?'g-rk':'g-ser'}" style="margin-top:6px"></div>${inf?`<p class="aviso">${AVISO}</p>`:''}</section>`};

/* ---------- vistas ---------- */
const AVISO='<b>Léase con cuidado.</b> Cerca de la mitad de la caída de la informalidad en Bolívar entre 2022 y 2025 son trabajadores por cuenta propia que el DANE clasifica como formales porque la empresa donde trabajan está registrada en la Cámara de Comercio; la mayoría no cotiza a pensión. <button data-notas>Ver la nota</button>';
const RE={};D.ret.forEach(r=>RE[r.slice(0,4).join('|')]={v:r[4],li:r[5],ls:r[6],cal:r[7],part:r[8]});
const ret=(c,g,d=S.d)=>{const r=RE[[d,S.a,c,g].join('|')];return r&&r.cal!=='no publicar'?r:null};
const CORTES={sexo:['Sexo',['Hombres','Mujeres']],dominio:['Zona',['Capital','Resto de cabeceras','Centros poblados y rural disperso']],edad:['Edad',['15-28','29-45','46-64','65 y más']],
 educacion:['Nivel educativo',['Hasta primaria','Secundaria y media','Técnica o tecnológica','Universitaria','Posgrado']],posicion:['Tipo de trabajo',['Trabajador familiar sin remuneración','Jornalero o peón','Empleado doméstico','Cuenta propia','Patrón o empleador','Empleado particular','Empleado del gobierno']]};
const ALI={'Centros poblados y rural disperso':'Zona rural','Trabajador familiar sin remuneración':'Familiar sin pago','15-28':'15 a 28 años','29-45':'29 a 45 años','46-64':'46 a 64 años','Patrón o empleador':'Patrón'};
const RA={};D.ram.forEach(r=>RA[r.slice(0,3).join('|')]={v:r[3],n:r[4],cv:r[5],cal:r[6]});
const ram=(r,d=S.d,a=S.a)=>{const z=RA[[d,a,r].join('|')];return z&&z.cal&&z.cal!=='no publicar'?z:null};
const RL=Object.keys(D.corto), nr=r=>r===CST?'Actividades del turismo':D.corto[r];
const IG={};D.ing.forEach(r=>IG[r.slice(0,4).join('|')]={v:r[4],cv:r[5],n:r[6],cal:r[7]});
const ing=(c,g,d=S.d)=>{const r=IG[[d,S.a,c,g].join('|')];return r&&r.cal!=='no publicar'?r:null};
const PROPIO={inf:'Informalidad',ing:'Mediana_ingreso_real'};
const Q={s:'mujer',e:'29-45',u:'Secundaria y media',f:'Formal'};
const LC=()=>S.c?`<span><i class="q"></i>${NOM[S.c]}</span>`:'';
const DOS='minmax(0,1.62fr) minmax(0,1fr)';

const V={
 pan(){const K=S.k,Z=K==='sankey'&&S.z==='1';
  return{g:Z?'minmax(0,1fr)':DOS,h:`<section class="panel"><h2>Si en ${NOM[S.d]} hubiera 100 personas en edad de trabajar</h2><div class="cab2">${pest('k')}${K==='sankey'?`<button class="amp" data-z="${Z?'':'1'}" aria-expanded="${Z}"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="${Z?'M6.500 2v4.500H2M9.500 14V9.500H14':'M9.500 2H14v4.500M6.500 14H2V9.500'}"/></svg>${Z?'Reducir':'Ampliar'}</button>`:''}</div><p class="s">${S.a}${S.s==='total'?'':', solo '+SX[S.s]}. Es una foto de cada año: no sigue a las mismas personas.${S.c&&K==='sankey'?` <b style="color:var(--verde)">En verde, ${NOM[S.c]}.</b>`:''}</p>${K==='sankey'?'<div class="lz" id="g-sk" style="margin-top:8px"></div>':K==='personas'?'<div class="lz" id="g-per"></div>':apiladas()}</section>${Z?'':derecha()}`,
  f(){if(K==='sankey')sankey();if(K==='personas')personas();serie();ranking()}}},
 inf(){const tot=ret('total','Total'),c=S.g;
  const L=CORTES[c][1].filter(g=>RE[[S.d,S.a,c,g].join('|')]);if(c==='posicion')L.sort((a,b)=>{const v=g=>{const r=ret(c,g);return r?r.v:-1};return v(b)-v(a)});
  const fila=g=>{const r=ret(c,g),o=S.c&&ret(c,g,S.c),def=r&&/definici/.test(r.cal);
   return`<div class="fila"${T(r?`<b>${g}: ${fm(r.v)} % informales</b>${def?`<br>${r.cal[0].toUpperCase()+r.cal.slice(1)}`:`<br>Margen de error: ${fm(Math.max(0,r.li))} a ${fm(Math.min(100,r.ls))} %`}<br>Son el ${fm(r.part)} % de todos los informales${o?`<br><span class="x">${NOM[S.c]}: ${fm(o.v)} %</span>`:''}`:`<b>${g}</b><br>Sin dato (CV mayor de 15 %)`)}><span>${ALI[g]||g}</span><span class="b">${tot?`<i class="ref" style="left:${tot.v}%"></i>`:''}${r?`${def||r.li==null?'':`<i class="ic" style="left:${Math.max(0,r.li)}%;width:${Math.min(100,r.ls)-Math.max(0,r.li)}%"></i>`}${o?`<i class="co" style="left:${o.v}%"></i>`:''}<i class="pt${tot&&r.v>tot.v?' a':''}" style="left:${r.v}%"></i>`:''}</span><b>${r?fn(r.v):'<span class="sd">s. d.</span>'}</b></div>`};
  return{g:DOS,h:`<section class="panel"><h2>De cada 100 ocupados de cada grupo, cuántos son informales</h2>${pest('g')}<p class="s">${NOM[S.d]}, ${S.a}, hombres y mujeres.</p><div class="filas">${L.map(fila).join('')}</div>
  <div class="ley"><span><i style="background:var(--nar)"></i>Más que el total</span><span><i style="background:var(--navy)"></i>Menos</span><span><i class="r"></i>Total: ${tot?fm(tot.v):'—'}</span>${LC()}${L.some(g=>!ret(c,g))?'<span>s. d.: sin dato publicable</span>':''}</div></section>${derecha()}`,f(){serie();ranking()}}},
 ram(){const tur=S.u==='tur',L=RL.map(r=>[r,ram(r)]).filter(x=>x[1]).sort((a,b)=>b[1].v-a[1].v),om=RL.filter(r=>!ram(r)).map(nr),pr=S.a!==AN[0];
  if(tur)S.r=CST;else if(!L.some(x=>x[0]===S.r))S.r=L[0][0];
  const z=ram(S.r),rk=CODS.map(c=>[c,ram(S.r,c)]).filter(x=>x[1]).sort((a,b)=>b[1].v-a[1].v),ps=rk.findIndex(x=>x[0]===S.d)+1,sig=(p,q)=>p.cv!=null&&q.cv!=null&&Math.abs(p.v-q.v)>1.96*Math.hypot(p.cv*p.v/100,q.cv*q.v/100);
  let izq;
  if(tur){const G=D.tur.filter(r=>r[0]===S.d&&r[1]===S.a).map(r=>[r[2],r[4]==='no publicar'||r[4]==='sin dato'?null:r[3]]).sort((a,b)=>(b[1]??-1)-(a[1]??-1)),mx=Math.max(1,...G.map(g=>g[1]||0)),an=pr&&ram(CST,S.d,S.a-1),d=z&&an?z.v-an.v:null;
   izq=`<section class="panel"><h2>Ocupados en actividades características del turismo</h2>${pest('u')}<div style="display:flex;align-items:center;gap:16px;margin-top:4px"><p class="cifra" style="font-size:40px">${z?fm(z.v)+' %':'s. d.'}</p><p class="s" style="font-size:13.5px">${z?`de los ocupados: ${fn(z.n)} personas en ${S.a}${d==null?'':`<br>${d<0?'−':'+'}${fm(Math.abs(d))} p. p. frente a ${S.a-1}${sig(z,an)?'':', no significativo'}`}`:'Sin dato publicable'}</p></div>
   <div class="filas">${G.map(([g,v])=>`<div class="fila" style="flex-basis:52px;grid-template-columns:172px minmax(0,1fr) 58px"${T(`<b>${g}</b><br>${v==null?'Sin dato publicable':fm(v)+' % de los ocupados en estas actividades'}`)}><span>${g}</span><span class="barr"><i class="f" style="width:${v==null?0:v/mx*100}%;background:var(--navy)"></i></span><b>${v==null?'<span class="sd">s. d.</span>':fm(v)+' %'}</b></div>`).join('')}</div>
   <p class="aviso"><b>No equivale a «empleo turístico».</b> Reúne actividades que ya están en las ramas (como transporte de pasajeros y comidas), y la encuesta no separa si atienden a turistas o a residentes.</p></section>`}
  else{const mx=Math.max(...L.flatMap(([r,q])=>[q.v,(pr&&ram(r,S.d,AN[0])||q).v,(S.c&&ram(r,S.c)||q).v]))*1.04;
   const fila=([r,z])=>{const p=pr&&ram(r,S.d,AN[0]),o=S.c&&ram(r,S.c),dl=p?z.v-p.v:null;
    return`<button class="rama" data-r="${esc(r)}" aria-pressed="${r===S.r}"${T(`<b>${r}</b><br>${fm(z.v)} % de los ocupados: ${fn(z.n)} personas${p?`<br>En ${AN[0]}: ${fm(p.v)} % (cambio sin prueba de significancia)`:''}${o?`<br><span class="x">${NOM[S.c]}: ${fm(o.v)} %</span>`:''}`)}><span>${nr(r)}</span><span class="barr"><i class="f" style="width:${z.v/mx*100}%"></i>${p?`<i class="t" style="left:${p.v/mx*100}%"></i>`:''}${o?`<i class="co" style="left:${o.v/mx*100}%"></i>`:''}</span><span><b>${fm(z.v)} %</b> ${dl==null?'':`<small>${dl<0?'−':'+'}${fm(Math.abs(dl))}</small>`}</span></button>`};
   izq=`<section class="panel"><h2>En qué trabaja la gente</h2>${pest('u')}<p class="s">${NOM[S.d]}, ${S.a}, % de los ocupados${pr?` y cambio frente a ${AN[0]}`:''}. Elija una actividad.</p><div class="bloque" style="flex:1;margin-top:6px">${L.map(fila).join('')}</div>
   <div class="ley">${pr?`<span><i class="t"></i>Valor en ${AN[0]}</span>`:''}${LC()}${om.length?`<span>Sin dato publicable: ${om.join(', ').toLowerCase()}</span>`:''}</div></section>`}
  let der='<p class="s">Sin dato publicable.</p>';if(z&&S.x==='det'){const n=Math.max(1,Math.round(100/z.v)),cam=pr?L.map(([r,q])=>{const p=ram(r,S.d,AN[0]);return p&&sig(q,p)?[r,q.v-p.v]:null}).filter(Boolean).sort((a,b)=>b[1]-a[1]):[],up=cam[0]&&cam[0][1]>0?cam[0]:null,dn=cam.length&&cam.at(-1)[1]<0?cam.at(-1):null;
   der=`<div class="det"><div class="gente" aria-hidden="true">${'<svg viewBox="0 0 20 33"><use href="#pers"/></svg>'.repeat(Math.min(n,30))}</div><p><b>1 de cada ${n}</b> ocupados trabaja aquí: ${fm(z.v)} %, ${fn(z.n)} personas en ${S.a}.</p><p class="gr">Por el peso de esta actividad en el empleo ocupa el puesto ${ps} de ${rk.length}.</p>${pr&&!tur?`<p class="gr">${!up&&!dn?`Frente a ${AN[0]}, ninguna rama cambió su peso en el empleo de forma estadísticamente significativa.`:`Frente a ${AN[0]}${up?`, la rama que más ganó peso es <b>${nr(up[0])}</b> (+${fm(up[1])} p. p.)`:''}${dn?`${up?' y la que más perdió':', la que más perdió peso es'} <b>${nr(dn[0])}</b> (−${fm(-dn[1])} p. p.)`:''}. Cambios significativos al 95 %.`}</p>`:''}</div>`}
  else if(z)der=`<p class="s">Puesto ${ps} de ${rk.length}. Porcentaje de los ocupados.</p><div class="lz" id="g-rk" style="margin-top:6px"></div>`;
  return{g:DOS,h:`${izq}<section class="panel"><h2>${nr(S.r)}${!tur&&S.r===L[0][0]?', la rama que más empleo da':''}</h2>${pest('x')}${der}</section>`,f(){ranking()}}},
 ing(){const G={formalidad:['Formal','Informal'],sexo:['Hombres','Mujeres'],educacion:CORTES.educacion[1]},c=S.n,sm=D.smmlv[S.a];
  const vs=G[c].flatMap(x=>[ing(c,x),S.c&&ing(c,x,S.c)]).filter(Boolean).map(r=>r.v),mx=Math.max(...vs,sm)*1.03;
  const fila=g=>{const r=ing(c,g),o=S.c&&ing(c,g,S.c);return`<div class="fila" style="flex-basis:92px;grid-template-columns:152px minmax(0,1fr) 88px"${T(r?`<b>${g}: ${f$(r.v)}</b><br>La mitad gana menos de esa cifra al mes<br>${fn(r.v/sm*100)} % del salario mínimo de ${S.a}<br>CV ${fm(r.cv)} % · ${fn(r.n)} encuestas${o?`<br><span class="x">${NOM[S.c]}: ${f$(o.v)}</span>`:''}`:`<b>${g}</b><br>Muy pocas encuestas: el dato no es publicable`)}><span>${g}</span><span class="barr" style="max-height:40px;height:52%"><i class="f" style="width:${r?r.v/mx*100:0}%;background:${r&&r.v>=sm?'var(--navy)':'var(--nar)'}"></i><i class="ref" style="left:${sm/mx*100}%;top:-12px;bottom:-12px"></i>${o?`<i class="co" style="left:${o.v/mx*100}%"></i>`:''}</span><b>${r?f$(r.v):'<span class="sd">s. d.</span>'}</b></div>`};
  const q=D.calc.find(r=>r[0]===S.d&&r[1]===Q.s&&r[2]===Q.e&&r[3]===Q.u&&r[4]===Q.f),op=(k,l)=>l.map(x=>{const[v,t]=Array.isArray(x)?x:[x,x];return`<option value="${v}"${Q[k]===v?' selected':''}>${t}</option>`}).join('');
  return{g:DOS,h:`<section class="panel"><h2>Ingreso laboral: cuánto gana la mitad de la gente al mes</h2>${pest('n')}<p class="s">${NOM[S.d]}, ${S.a}. Mediana del ingreso laboral mensual, en pesos de 2025.</p><div class="filas">${G[c].map(fila).join('')}</div>
  <div class="ley"><span><i class="r"></i>Salario mínimo de ${S.a}: ${f$(sm)}${S.a===2025?'':' en pesos de 2025'}</span><span><i style="background:var(--navy)"></i>Igual o más</span><span><i style="background:var(--nar)"></i>Menos</span>${LC()}</div></section>
  ${S.y!=='calc'?derecha('y'):`<section class="panel"><h2>¿Cuánto gana alguien como usted?</h2>${pest('y')}<p class="s">Personas ocupadas en ${NOM[S.d]}, 2024 y 2025 juntos, en pesos de 2025.</p><div class="calc"><label>Sexo<select data-q="s">${op('s',[['mujer','Mujer'],['hombre','Hombre']])}</select></label><label>Edad<select data-q="e">${op('e',[['15-28','15 a 28 años'],['29-45','29 a 45 años'],['46-64','46 a 64 años'],'65 y más'])}</select></label><label>Educación<select data-q="u">${op('u',D.calc_edu)}</select></label><label>Empleo<select data-q="f">${op('f',['Formal','Informal'])}</select></label></div>
  <div class="resu" aria-live="polite">${q&&q[9]?`<p class="s">La mitad gana menos de</p><p class="cifra">${f$(q[5])}</p><p class="frase">Entre ${f$(q[6])} y ${f$(q[7])} con 95 % de confianza, según ${fn(q[8])} encuestas.</p>`:'<p class="cifra" style="font-size:22px">Sin dato publicable</p><p class="frase">Hay muy pocas encuestas con ese perfil en este departamento. Pruebe con otra edad o nivel educativo.</p>'}</div></section>`}`,f(){serie();ranking()}}}
};

/* ---------- dato clave ---------- */
function lectura(){
 const d=NOM[S.d];
 if(S.v==='pan'){const r=ind(S.i),o=orden(),p=o.findIndex(x=>x[0]===S.d)+1,ci=S.c&&ind(S.i,S.c);if(!r)return'Sin dato publicable para esta selección.';
  let t=`En ${d}, en ${S.a}${S.s==='total'?'':` (solo ${SX[S.s]})`}, ${IND[S.i][2].replace('{v}',`<b>${IND[S.i][1]==='$'?f$(r.v):fm(r.v)}</b>`)}. Es el puesto <b>${p}</b> de ${o.length}, de mayor a menor.`;
  if(ci)t+=` En ${NOM[S.c]} el valor es <b>${val(S.i,ci.v)}</b>${r.li>ci.ls||r.ls<ci.li?'':'; los márgenes de error se cruzan y la diferencia puede no ser real'}.`;
  else if(r.sig!=null)t+=r.sig?` El cambio frente a ${S.a-1} es estadísticamente significativo.`:` El cambio frente a ${S.a-1} no supera el margen de error.`;
  return t}
 if(S.v==='inf'){const a=ret('educacion','Hasta primaria'),b=ret('educacion','Universitaria'),c=ret('posicion','Cuenta propia'),e=ret('posicion','Empleado particular');
  return`En ${d}, en ${S.a}, ${a&&b?`con estudios hasta primaria <b>${fn(a.v)}</b> de cada 100 ocupados son informales; con universitarios, <b>${fn(b.v)}</b>.`:''} ${c?`Por cuenta propia lo son <b>${fn(c.v)}</b> de cada 100${e?`; en empresas particulares, <b>${fn(e.v)}</b>`:''}.`:''}`}
 if(S.v==='ram'&&S.u==='tur'){const z=ram(CST),o=orden();return z?`En ${d}, en ${S.a}, <b>${fm(z.v)}</b> de cada 100 ocupados trabajan en actividades características del turismo. Es el puesto <b>${o.findIndex(x=>x[0]===S.d)+1}</b> de ${o.length}, de mayor a menor.`:'Sin dato publicable para esta selección.'}
 if(S.v==='ram'){const L=RL.map(r=>[r,ram(r)]).filter(x=>x[1]).sort((a,b)=>b[1].v-a[1].v).slice(0,3),n=L.map(x=>`<b>${nr(x[0]).toLowerCase()}</b> (${fm(x[1].v)} %)`);
  return`En ${d}, en ${S.a}, ${n[0]}, ${n[1]} y ${n[2]} reúnen el <b>${fn(L.reduce((s,x)=>s+x[1].v,0))} %</b> del empleo.`}
 const f=ing('formalidad','Formal'),i=ing('formalidad','Informal'),sm=D.smmlv[S.a];
 return f&&i?`En ${d}, en ${S.a}, la mitad de los informales gana menos de <b>${f$(i.v)}</b> al mes. Por cada 100 pesos del ingreso mediano formal (${f$(f.v)}), el informal recibe <b>${fn(i.v/f.v*100)}</b>. Equivale al <b>${fn(i.v/sm*100)} %</b> del salario mínimo.`:'Sin dato publicable para esta selección.';
}

/* ---------- pintar ---------- */
let antes='';
const IS_='#cuerpo :is(.fila,.rama,.tr) i';
function dibuja(){
 const ex=!!EXT[S.t];document.querySelector('.app').classList.toggle('ext',ex);if(ex)return externo(S.t);document.querySelectorAll('#marcos iframe').forEach(f=>f.classList.remove('ve'));
 const on=S.t===ACT,t=LT.find(x=>x[0]===S.t);ayuda(null);
 document.querySelector('.app').classList.toggle('fuera',!on&&S.t!==CASA);const ca=S.t===CASA;document.querySelector('.app').classList.toggle('casa',ca);$('titulo').textContent=ca?'Bolívar en Cifras':S.t;$('vistas').hidden=$('filtros').hidden=!on;$('pie').hidden=!on;$('b-casa').hidden=ca;document.querySelector('.mapa').setAttribute('aria-label',ca?'Mapa de Bolívar por municipio':'Mapa de departamentos');
 document.querySelectorAll('.tema,.marca').forEach(b=>b.setAttribute('aria-current',b.dataset.t===S.t));
 const hs=new URLSearchParams(on?{v:S.v,i:S.i,d:S.d,c:S.c,a:S.a,s:S.s,...Object.fromEntries(Object.keys(PES).filter(k=>S[k]!==INI[k]).map(k=>[k,S[k]])),...(S.z?{z:'1'}:{})}:{t:S.t});try{history.replaceState(null,'','#'+hs)}catch(e){}
 if(ca){antes='';perPrev=null;return casa()}
 $('f-d').value=S.d;$('f-c').value=S.c;[...$('f-c').options].forEach(o=>o.disabled=o.value===S.d);
 document.querySelectorAll('#f-s button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.s===S.s));
 document.querySelectorAll('#vistas button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===S.v));
 document.querySelectorAll('#anios button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.a===S.a));
 const x=on?V[S.v]():null;
 mapa();
 if(!on){antes='';perPrev=null;$('cuerpo').innerHTML=`<div class="plano"><div class="cab"><h2>Así entraría ${esc(S.t)}</h2><p>Por ahora tienen datos Mercado laboral, Construcción y Seguridad. ${t[3]?'Estos son los paneles que el tema ya tiene en su página y que se organizarían en esta misma pantalla.':'Falta definir qué paneles llevaría en esta pantalla.'} ${t[4]||''}</p>${t[2]?`<div class="chips">Filtros que ya usa: ${t[2].map(x=>`<span>${x}</span>`).join('')}</div>`:''}</div><div class="huecos">${(t[3]||[]).map(x=>`<div class="hueco">${x}</div>`).join('')}</div></div>`;return}
 const fa=document.activeElement&&document.activeElement.closest('#cuerpo')?{...document.activeElement.dataset}:null;
 const per=S.v==='pan'&&antes==='pan'?$('g-per'):null;
 const est=()=>[...document.querySelectorAll(IS_)].map(i=>[i.className.split(' ')[0],i.style.left,i.style.width]);
 const viejas=antes===S.v&&!QUIETO?est():null;
 $('cuerpo').innerHTML=kpis()+`<div class="vista" style="grid-template-columns:${x.g}">${x.h}</div>`;
 if(per&&$('g-per'))$('g-per').replaceWith(per);
 // las barras y los puntos se deslizan desde su valor anterior
 if(viejas){const nv=[...document.querySelectorAll(IS_)],f=est();if(f.length===viejas.length&&f.every((z,k)=>z[0]===viejas[k][0])){
  nv.forEach((i,k)=>{i.style.transition='none';i.style.left=viejas[k][1];i.style.width=viejas[k][2]});$('cuerpo').getBoundingClientRect();nv.forEach((i,k)=>{i.style.transition='';i.style.left=f[k][1];i.style.width=f[k][2]})}
  else if(!viejas.length||nv.length){nv.forEach(i=>{i.style.transition='none';if(i.style.width)i.style.width=0;if(i.matches('.pt,.co,.ic'))i.style.left=0});$('cuerpo').getBoundingClientRect();nv.forEach((i,k)=>{i.style.transition='';i.style.left=f[k][1];i.style.width=f[k][2]})}}
 if(x.f)x.f();antes=S.v;
 if(fa){const k=['p','i','r','q','z'].find(k=>fa[k]!=null);if(k){const e=[...document.querySelectorAll(`#cuerpo [data-${k}]`)].find(e=>(k==='z'||e.dataset[k]===fa[k])&&(k!=='p'||e.dataset.v===fa.v));if(e)e.focus({preventScroll:true})}}
 $('lectura').innerHTML=lectura();
}
/* ---------- temas integrados: cada tablero vive en su marco, con la misma plantilla ---------- */
const EXT=/*__EXT__*/{}, // {título del menú: carpeta en temas/}; lo escribe construir.py
 MAR={},ESTX={},INI0=new URLSearchParams(location.hash.slice(1)),abreT=async id=>{const b=atob(document.getElementById(id).textContent.trim()),u=Uint8Array.from(b,c=>c.charCodeAt(0));return new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).text()};
if(EXT[INI0.get('t')])ESTX[INI0.get('t')]=location.hash.slice(1);
function marcaT(t){document.querySelectorAll('.tema,.marca').forEach(b=>b.setAttribute('aria-current',b.dataset.t===t));const b=document.querySelector(`.tema[data-t="${t}"]`),r=b&&b.closest('.rail');if(r&&innerWidth<1021)for(const e of[r,r.querySelector('nav')])if(e&&e.scrollWidth>e.clientWidth)e.scrollLeft+=b.getBoundingClientRect().left-innerWidth/2+60}
const urlT=t=>{try{const u=new URLSearchParams(ESTX[t]||'');u.delete('t');history.replaceState(null,'','#t='+encodeURIComponent(t)+(u.size?'&'+u:''))}catch(e){}};
async function externo(t){
 antes='';perPrev=null;ayuda(null);document.querySelector('.app').classList.remove('casa','fuera');marcaT(t);urlT(t);
 document.querySelectorAll('#marcos iframe').forEach(f=>f.classList.toggle('ve',f===MAR[t]));
 if(MAR[t]){MAR[t].contentWindow.postMessage({d:S.d},'*');return}
 const f=MAR[t]=document.createElement('iframe');f.title=t;f.allow='fullscreen *';f.allowFullscreen=true;f.className='ve';
 const c=document.createElement('p');c.className='cargando';c.textContent='Abriendo '+t+'…';$('marcos').append(c,f);
 try{const [h,e]=await Promise.all([abreT('tema-'+EXT[t]),abreT('tema-echarts')]),i=Object.fromEntries(new URLSearchParams(ESTX[t]||''));if(!i.d)i.d=S.d; // el departamento elegido pasa de un tema a otro; si el tema no tiene ese código, lo ignora
 
  const pone=(s,m,x)=>{const k=s.indexOf(m);return s.slice(0,k)+x+s.slice(k+m.length)};
  let s=pone(h,'/*__FUENTES__*/',$('css-f').textContent);s=pone(s,'/*__ESTILOS__*/',$('css-e').textContent);s=pone(s,'/*__ECHARTS__*/',e);s=pone(s,'/*__INICIAL__*/null',JSON.stringify(i).replace(/</g,'\\u003c'));
  f.onload=()=>c.remove();f.srcdoc=s}
 catch(x){c.textContent='Este navegador no pudo abrir el tema. Actualícelo o use una versión reciente de Edge, Chrome, Firefox o Safari.';f.remove();delete MAR[t]}
}
addEventListener('message',e=>{const t=e.data&&e.data.bec;if(!t||!MAR[t]||e.source!==MAR[t].contentWindow)return;const x=e.data;
 if(x.casa)return abrir(CASA);if('presenta'in x)document.querySelector('.app').classList.toggle('lleno',!!x.presenta);
 if(x.est){ESTX[t]=x.est;if(NOM[x.d]){S.d=x.d;if(S.c===S.d)S.c=''}if(S.t===t)urlT(t)}});
function pon(o){if(o.d&&o.d===(o.c??S.c))o.c='';Object.assign(S,o);dibuja()}

/*__CASA__*/
/* ---------- arranque y eventos ---------- */
let reloj=null;
$('temas').innerHTML=`<button class="marca" data-t="Inicio" aria-label="Inicio"><svg viewBox="0 0 36 36" aria-hidden="true"><rect width="36" height="36" rx="9" fill="#0B3777"/><rect x="8" y="19" width="5" height="9" rx="1" fill="#F25100"/><rect x="15.500" y="14" width="5" height="14" rx="1" fill="#FC8900"/><rect x="23" y="8" width="5" height="20" rx="1" fill="#FFB600"/></svg><span>Bolívar <em>en Cifras</em></span></button>`+TEMAS.map(([g,l])=>`<div class="grupo">${g}</div>`+l.map(t=>`<button class="tema" data-t="${t[0]}" aria-label="${t[0]}"><svg viewBox="0 0 24 24" aria-hidden="true">${t[1]}</svg><span>${t[0]}</span></button>`).join('')).join('');
$('temas').onclick=e=>{const b=e.target.closest('.tema,.marca');if(b&&b.dataset.t!==S.t){abrir(b.dataset.t);if(e.detail)b.blur()}};
$('vistas').innerHTML=VIS.map(([k,t])=>`<button data-v="${k}">${t}</button>`).join('');$('vistas').onclick=e=>{const v=e.target.dataset.v;if(v)pon({v,i:PROPIO[v]||S.i})};
$('f-d').innerHTML=D.dptos.map(([c,n])=>`<option value="${c}">${n}</option>`).join('');$('f-c').innerHTML='<option value="">Comparar</option>'+$('f-d').innerHTML;
$('f-d').onchange=e=>pon({d:e.target.value});$('f-c').onchange=e=>pon({c:e.target.value});
$('f-s').onclick=e=>{const s=e.target.dataset.s;if(s)pon({s})};
$('b-reset').onclick=()=>{para();zoom=false;pon({...INI,t:S.t,v:S.v,i:PROPIO[S.v]||INI.i})};
$('b-zoom').onclick=()=>{zoom=!zoom;mapa()};
$('anios').innerHTML=AN.map(a=>`<button data-a="${a}">${a}</button>`).join('');$('anios').onclick=e=>{const a=e.target.dataset.a;if(a){para();pon({a:+a})}};
$('cuerpo').addEventListener('click',e=>{const t=e.target;if(t.closest('[data-notas]'))return notas();const za=t.closest('[data-z]');if(za)return pon({z:za.dataset.z});const pe=t.closest('[data-p]');if(pe){const o={[pe.dataset.p]:pe.dataset.v};if(pe.dataset.p==='u')o.r=pe.dataset.v==='tur'?CST:INI.r;return pon(o)}const k=t.closest('.kpi');if(k)return pon({i:k.dataset.i,v:S.v==='pan'||PROPIO[S.v]===k.dataset.i?S.v:'pan'});const r=t.closest('[data-r]');if(r)return pon({r:r.dataset.r});
 const z=t.closest('[data-e]');if(z)pon([{i:'Informalidad',v:'inf'},{i:'Informalidad',v:'inf'},{i:'TD'},{i:'TGP'}][z.dataset.e])});
$('cuerpo').addEventListener('change',e=>{const q=e.target.dataset.q;if(q){Q[q]=e.target.value;dibuja()}});
const IP='<svg viewBox="0 0 16 16"><path d="M4 2l10 6-10 6z"/></svg>',IPA='<svg viewBox="0 0 16 16"><path d="M3 2h4v12H3zM9 2h4v12H9z"/></svg>';
function para(){clearInterval(reloj);reloj=null;$('b-play').innerHTML=IP;$('b-play').setAttribute('aria-label','Reproducir los años')}
$('b-play').onclick=()=>{if(reloj)return para();$('b-play').innerHTML=IPA;$('b-play').setAttribute('aria-label','Pausar');
 const paso=()=>{pon({a:S.a===ULT?AN[0]:AN[AN.indexOf(S.a)+1]});if(S.a===ULT)para()};reloj=setInterval(paso,1900);paso()};
const NT={PET:PET,FT:FT,OCU:OC,DES:DE,FFT:FFT,TGP:'Tasa global de participación (%)',TO:'Tasa de ocupación (%)',TD:'Tasa de desocupación (%)',Informalidad:'Informalidad (%)',Mediana_ingreso_real:'Ingreso laboral mediano (pesos de 2025)'};
const tabla=()=>`<details><summary>Ver los indicadores de ${NOM[S.d]} en tabla${S.s==='total'?'':' ('+SX[S.s]+')'}</summary><div style="overflow-x:auto"><table><thead><tr><th>Indicador</th>${AN.map(y=>`<th>${y}</th>`).join('')}<th>CV ${ULT}</th></tr></thead><tbody>${Object.keys(NT).map(k=>{const u=ind(k,S.d,ULT);return`<tr><td>${NT[k]}</td>${AN.map(y=>{const r=ind(k,S.d,y);return`<td>${!r||r.v==null?'sin dato':k==='Mediana_ingreso_real'?f$(r.v):/^(PET|FT|OCU|DES|FFT)$/.test(k)?fn(r.v):fm(r.v)}</td>`}).join('')}<td>${u&&u.cv!=null?fm(u.cv)+' %':'—'}</td></tr>`}).join('')}</tbody></table></div><button class="baja">Descargar los 23 departamentos (CSV)</button></details>`;
function baja(L,n){const u=URL.createObjectURL(new Blob(['\ufeff'+L.map(r=>r.map(x=>`"${String(x??'').replace(/"/g,'""')}"`).join(';')).join('\r\n')],{type:'text/csv;charset=utf-8'})),l=document.createElement('a');l.href=u;l.download=n;l.click();setTimeout(()=>URL.revokeObjectURL(u),2000)}
function csv23(){const nf=x=>x==null?'':String(x).replace('.',',');baja([['cod_divipola','departamento','año','sexo','indicador_codigo','indicador','estimacion','li_ic95','ls_ic95','cv_pct','calidad','cambio_vs_año_anterior','cambio_significativo','fuente'],...D.ind.map(r=>[r[0],NOM[r[0]],r[1],r[2],r[3],NT[r[3]]||r[3],nf(r[4]),nf(r[5]),nf(r[6]),nf(r[10]),r[7]||'',nf(r[8]),r[9]==null?'':r[9]?'sí':'no','DANE, GEIH; cálculos del Área de Investigaciones Económicas, CCC'])],'mercado_laboral_23_departamentos_2022-2025.csv')}
function notas(){$('notas').innerHTML=`<button class="ico" aria-label="Cerrar"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button><h2 id="nt">Fuente, método y definiciones</h2>${tabla()}${D.notas}`;$('notas').showModal();$('notas').scrollTop=0}
$('b-notas').onclick=notas;$('notas').onclick=e=>{if(e.target.closest('.baja'))return csv23();if(e.target===$('notas')||e.target.closest('.ico'))$('notas').close()};
$('b-csv').onclick=()=>{const nf=x=>x==null?'':String(x).replace('.',','),FU='DANE, GEIH; cálculos del Área de Investigaciones Económicas, CCC',L=[['departamento','año','sexo','vista','grupo','indicador','valor','ic95_inf','ic95_sup','calidad','fuente']],ok=c=>c&&c!=='no publicar';
 [S.d,S.c].filter(Boolean).forEach(d=>{
  D.ind.filter(r=>r[0]===d&&r[2]===S.s&&r[7]!=='no publicar').forEach(r=>L.push([NOM[d],r[1],S.s,'indicadores','',r[3],nf(r[4]),nf(r[5]),nf(r[6]),r[7]||'',FU]));
  D.ret.filter(r=>r[0]===d&&r[1]===S.a&&ok(r[7])&&r[3]!=='Otro').forEach(r=>L.push([NOM[d],S.a,'total','informales por grupo',r[2]+': '+r[3],'% informal',nf(r[4]),nf(r[5]),nf(r[6]),r[7],FU]));
  D.ram.filter(r=>r[0]===d&&r[1]===S.a&&ok(r[6])).forEach(r=>L.push([NOM[d],S.a,'total','ramas',r[2],'% de ocupados',nf(r[3]),'','',r[6],FU]));
  D.ing.filter(r=>r[0]===d&&r[1]===S.a&&ok(r[7])).forEach(r=>L.push([NOM[d],S.a,'total','ingreso',r[2]+': '+r[3],'mediana mensual, pesos de 2025',nf(r[4]),'','',r[7],FU]))});
  D.tur.filter(r=>r[0]===S.d&&r[1]===S.a&&ok(r[4])).forEach(r=>L.push([NOM[S.d],S.a,'total','turismo',r[2],'% de los ocupados en actividades del turismo',nf(r[3]),'','',r[4],FU]));
 baja(L,`mercado_laboral_${NOM[S.d]}_${S.a}.csv`)};

/* ---------- presentación: seis ideas con el departamento elegido ---------- */
const ESC=[{v:'pan',i:'TGP',a:AN[0],k:'personas',m:'evo'},{v:'pan',i:'TD',a:ULT,k:'sankey',m:'evo'},{v:'pan',i:'Informalidad',a:ULT,k:'barras',m:'evo'},{v:'inf',i:'Informalidad',a:ULT},{v:'ram',i:'TO',a:ULT,u:'ramas',r:COM},{v:'ing',i:'Mediana_ingreso_real',a:ULT}];let pe=0,prev=null;
const enP=()=>document.body.classList.contains('presenta');
function escena(n){pe=Math.max(0,Math.min(ESC.length-1,n));pon({...ESC[pe],s:'total',z:''});$('p-txt').innerHTML=lectura();$('p-n').textContent=`${pe+1} de ${ESC.length}`;$('p-ant').disabled=!pe;$('p-sig').disabled=pe===ESC.length-1}
function sale(){if(!enP())return;document.body.classList.remove('presenta');if(document.fullscreenElement)document.exitFullscreen();pon(prev)}
$('b-pres').onclick=()=>{para();prev={...S};document.body.classList.add('presenta');const r=document.documentElement.requestFullscreen;if(r)r.call(document.documentElement).catch(()=>{});escena(0);$('p-sig').focus()};
$('p-ant').onclick=()=>escena(pe-1);$('p-sig').onclick=()=>escena(pe+1);$('p-x').onclick=sale;
document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement)sale()});
document.addEventListener('keydown',e=>{if(!enP()){if(e.key==='Escape'&&S.z&&!document.querySelector('dialog[open]'))pon({z:''});return}if(['ArrowRight','PageDown'].includes(e.key)){e.preventDefault();escena(pe+1)}if(['ArrowLeft','PageUp'].includes(e.key)){e.preventDefault();escena(pe-1)}if(e.key==='Escape')sale()});
let rz;addEventListener('resize',()=>{clearTimeout(rz);rz=setTimeout(()=>{if(EXT[S.t])return;dibuja();if(enP())$('p-txt').innerHTML=lectura()},120)});
armaMapa();para();dibuja();if(document.fonts)document.fonts.ready.then(dibuja);
