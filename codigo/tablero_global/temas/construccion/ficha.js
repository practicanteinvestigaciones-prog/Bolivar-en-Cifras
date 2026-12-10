/* Construcción: ficha de la plantilla estándar. Todas las gráficas, textos y cálculos son los de construccion_v10 (D, DIBUJA, setDep…). */
{
const G=id=>document.getElementById(id), cambia=id=>G(id).dispatchEvent(new Event('change')), O=document.getElementById('original');
Object.keys(TABS).forEach(k=>{TABS[k]=[]}); // el armazón decide qué se dibuja
const titulo=(txt,antes)=>{const h=document.createElement('h3');h.className='st';h.textContent=txt;G(antes).before(h);return h};
const hR=titulo('Los municipios con más área licenciada','g-mpio-rank');
const fi=(k,...o)=>['#fi-'+k,'.leer[data-k="'+k+'"]',...o].filter(s=>typeof s!=='string'||O.querySelector(s));
const it=(k,t,s,g,o={})=>({k,t,h:`#original [data-i="${k}"]`,b:['#'+g],pinta:()=>DIBUJA[s](),...o,d:fi(k,...(o.d||[]))});
const N=t=>({nota:t}), ctrl=id=>`.ctrl:has(#${id})`;
const suma=(t,f)=>{const m={};t.forEach(r=>{if(r.c==null)return;const k=r.c+r.a,v=f(r);if(v==null)return;m[k]=(m[k]||0)+v});return(c,a)=>m[c+a]};
const anual=suma(D.elic_dpto_anual,r=>r.area), cemA=suma(D.cem,r=>r.t), fiv=suma(D.fivi.filter(r=>r.med==='numero'),r=>r.tot);
const ob={};D.ceed_areas.forEach(r=>{ob[r.k+r.a]=(ob[r.k+r.a]||0)+r.ini});
const ultimo=(t,k)=>{const m={};t.forEach(r=>{if(r.va==null)return;const i=r[k]+'|'+r.a,n=r.m||r.t;if(!m[i]||n>m[i].n)m[i]={n,v:r.va}});return(x,a)=>(m[x+'|'+a]||{}).v}, ic=ultimo(D.icoced,'d'), iv=ultimo(D.ipvn,'n');
const rango=(a,b)=>Array.from({length:b-a+1},(_,i)=>a+i), m2=x=>fmtN(x)+' m²', fila=(t,v)=>`${t}: <b>${v}</b><br>`;
const P=(c,a)=>D.pib.find(r=>r.c===c&&r.a===a), L=(c,a)=>D.elic_dpto_anual.find(r=>r.c===c&&r.a===a), E=(c,a)=>D.emp.find(r=>r.c===c&&r.a===a);
const inds={
 pib:{n:'Construcción, % del PIB departamental',anios:rango(2005,2025),v:(c,a)=>(P(c,a)||{}).pct,f:x=>fmt(x)+' %',ref:{n:'Colombia',v:a=>P('00',a).pct},fte:'DANE, cuentas departamentales (2024 provisional, 2025 preliminar)',
  ficha:(c,a)=>{const p=P(c,a);return(p.cr==null?'':fila('Crecimiento real',fmtV(p.cr)))+fila('De la construcción del país',fmt(p.nac,2)+' %')}},
 lic:{n:'Área licenciada (m²)',anios:rango(2019,UA),def:UA-1,parcial:UA,nparcial:`enero a ${MESL[UM-1]}`,raiz:1,v:anual,f:m2,fc:miles,fte:'DANE, Licencias de Construcción (ELIC); suma de los meses publicados',
  ficha:(c,a)=>{const r=L(c,a);return fila('De vivienda',fmt(100*r.viv/r.area,0)+' % del área')+fila('Viviendas licenciadas',fmtN(r.und))}},
 obr:{n:'Área iniciada en el área urbana (m²)',anios:rango(2021,2026),def:2025,parcial:2026,nparcial:'I a III trimestre',raiz:1,v:(c,a)=>AREA[c]&&ob[AREA[c]+a],f:m2,fc:miles,fte:'DANE, Censo de Edificaciones (CEED); suma de los trimestres publicados',
  ficha:c=>fila('Área urbana que mide el DANE',nomA[AREA[c]]),sin:()=>'El Censo de Edificaciones no mide este departamento.'},
 cem:{n:'Cemento despachado (toneladas)',anios:rango(2010,CA),def:CA-1,parcial:CA,nparcial:`enero a ${MESL[CM-1]}`,raiz:1,v:cemA,f:x=>fmtN(x/1000)+' mil t',fc:x=>fmtN(x/1000)+' mil',fte:'DANE, Estadísticas de Cemento Gris (ECG); suma de los meses publicados',ficha:c=>cemTxt(c)?`Nota: ${cemTxt(c)}.`:'',sin:()=>'El DANE lo publica dentro de «Resto».'},
 cos:{n:'Costo de construir, variación anual',anios:rango(2023,2026),parcial:2026,nparcial:'octubre; los demás años, diciembre',v:(c,a)=>ICO[c]&&ic(ICO[c],a),f:fmtV,ref:{n:'Total nacional',v:a=>ic('Total',a)??null},fte:'DANE, ICOCED, todas las edificaciones',ficha:c=>fila('Ciudad que mide el DANE',sinSufijo(ICO[c])),sin:()=>'El DANE no mide costos en este departamento.'},
 pre:{n:'Precio de la vivienda nueva, variación anual',anios:rango(2017,2026),parcial:2026,nparcial:'III trimestre; los demás años, IV',v:(c,a)=>IPV[c]&&iv(IPV[c],a),f:fmtV,ref:{n:'Total nacional',v:a=>iv('Total',a)??null},fte:'DANE, Índice de Precios de la Vivienda Nueva (IPVN)',ficha:c=>fila('Ciudad que mide el DANE',sinSufijo(IPV[c])),sin:()=>'El DANE no mide precios en este departamento.'},
 ocu:{n:'Ocupados en construcción',anios:rango(2015,2025),raiz:1,v:(c,a)=>(E(c,a)||{}).ocu,f:ocuR,fte:'DANE, GEIH (encuesta, cifra aproximada)',ficha:(c,a)=>{const e=E(c,a);return fila('De los ocupados',fmt(e.pct)+' %')+(e.inf==null?'':fila('Son informales',fmt(e.inf,0)+' %'))},sin:()=>'La GEIH no publica este departamento por separado.'},
 fiv:{n:'Créditos de vivienda (número)',anios:rango(2015,2026),def:FIVI_U,parcial:2026,nparcial:'I a III trimestre',raiz:1,v:fiv,f:fmtN,fte:'DANE, Financiación de Vivienda (FIVI), por departamento de solicitud; suma de los trimestres publicados',sin:()=>'El DANE lo publica dentro de «Resto».'}};
// Empleo: una sola gráfica (ocupados); la informalidad queda como frase y sus cuatro años en «Ver todo»
O.querySelector('[data-i="emp"]').firstChild.textContent='Ocupados en construcción';
G('g-emp').insertAdjacentHTML('afterend','<p id="inf-emp"></p>');G('enc-emp').insertAdjacentHTML('afterend','<span id="inf-anios"></span>');
{const n=G('enc-emp').parentNode,x=n.firstChild,i=x.data.indexOf('. ')+1,r=document.createElement('span');r.className='resto';r.append(x.splitText(i),G('enc-emp'),G('inf-anios'));n.append(r)} // a la vista, la primera frase completa; el resto, en «Ver todo»
const peso=DIBUJA['s-peso'];DIBUJA['s-peso']=()=>{peso();const em=D.emp.filter(r=>r.c===B).sort((a,b)=>a.a-b.a),x=em.filter(r=>r.inf!=null),u=x.at(-1),c=charts['g-emp'];
 G('inf-emp').hidden=!u;G('inf-emp').innerHTML=u?`De cada 100 ocupados en construcción, <b>${fmt(u.inf,0)}</b> son informales (${u.a}).`:'';
 G('inf-anios').textContent=x.length?' Informalidad por año: '+x.map(r=>`${r.a}, ${fmt(r.inf)} %`).join('; ')+'.':'';
 if(!em.length||!c)return;const o=c.getOption();if(o.series.length<2)return;
 c.setOption({...o,title:[],grid:[{left:8,right:8,top:24,bottom:4,containLabel:true}],xAxis:[o.xAxis[0]],yAxis:[o.yAxis[0]],series:[o.series[0]]},{notMerge:true})};
let AZ=null;
AZ=ARMAZON({titulo:'Construcción',archivo:'construccion',terr:'departamento',terrs:'departamentos',mapaAria:'Mapa de Colombia por departamento',verTodo:'Ver todo el país',comparte:true,
 geo:D.geo_dpto.features.filter(f=>NOMB[f.properties.name]).map(f=>({c:f.properties.name,n:nomD(f.properties.name),g:f.geometry})),isla:'88',vb:[-79.3,-12.8,12.7,17.2],
 sel:()=>B,cmp:()=>G('f-comp').value,
 elegir(c){if(c===B||!NOMB[c])return;G('f-dep').value=c;cambia('f-dep')},comparar(c){G('f-comp').value=c;cambia('f-comp')},
 reinicia(){['f-cas-m','f-dur-s'].forEach(i=>{G(i).selectedIndex=0;cambia(i)});G('f-comp').value='08';if(B!=='13')this.elegir('13');G('f-comp').value='08';cambia('f-comp')},
 alAnio(a){if([...G('f-a2').options].some(o=>+o.value===a)&&+G('f-a2').value!==a){G('f-a2').value=a;cambia('f-a2')}},
 filtros:[{nodo:'#f-dep',punto:' ',title:'Departamento'},{nodo:'#f-comp',punto:'c',title:'Comparar con otro departamento'}],
 tarjetas:{nodo:'#tarjetas',inds:['lic','obr','cem','cos','pre','ocu'],ficha(n,caja){const t=G('tarjetas').children[n],d=DEFS[TDEF[n]];return caja(t.querySelector('.et').firstChild.textContent+': '+t.querySelector('.v').textContent,`${t.querySelector('.p').textContent}<br>${[...t.querySelectorAll('.chip,.eq')].map(x=>x.textContent).join('<br>')}<div class="sep"><b>${d.t}.</b> ${d.o}</div><div class="res"><b>En resumen:</b> ${d.e}</div><div class="fte">${d.f}</div>`)}},
 inds,lectura:'#lead',
 vistas:[
  {k:'pan',n:'Panorama',ind:'pib',lectura:'#lead',izq:[it('reloj','Reloj del ciclo','s-reloj','g-reloj',{c:[ctrl('p-reloj')],d:['#k-reloj',N('Método tipo'),N('Hasta cinco')]}),it('pib','Peso en el PIB','s-peso','g-pib',{d:['#k-peso','.sub:has(#sub-peso)']}),it('pibcr','Crecimiento','s-peso','g-pibcr'),{...it('comp','Cara a cara','s-peso','t-comp'),b:['.tabla-scroll:has(#t-comp)']}],der:[{...it('emp','Empleo','s-peso','g-emp',{d:['.nota:has(#enc-emp)']}),b:['#g-emp','#inf-emp']},'evo','rank']},
  {k:'lic',n:'Licencias',ind:'lic',lectura:'#k-lic',izq:[it('licmes','Mes a mes','s-lic','g-lic-mes',{d:['.sub:has(#corte-lic)']}),it('licvis','VIS y VIP','s-lic','g-lic-vis',{d:[N('VIP: vivienda')]}),it('licdest','Otros destinos','s-lic','g-lic-dest'),it('liclarga','Desde 2005','s-lic','g-lic-larga',{d:['#nota-larga']}),it('licdpto','Departamentos','s-lic','g-lic-dpto',{alto:680})],der:[{...it('casitas','De cada 100','s-lic','casitas',{c:[{et:'Municipio',nodo:'#f-cas-m'}]}),b:['#casitas','#ley-cas','#txt-cas']},'evo','rank']},
  {k:'mun',n:'Municipios',ind:'lic',lectura:'#k-lic',izq:[{...it('mpio','Mapa municipal','s-lic','g-mapa-mpio',{c:['#t-mpio']}),b:['.dos:has(#g-mapa-mpio)']},{...it('mrank','Ranking municipal','s-lic','g-mpio-rank'),h:hR}],der:['evo','rank']},
  {k:'obr',n:'Obras',ind:'obr',lectura:'#k-obras',izq:[{...it('embudo','El viaje de 100 m²','s-obras','g-embudo',{d:[N('Cálculo propio con dos'),N('DANE, Censo de Edificaciones (CEED)')]}),b:['.dos:has(#g-embudo)']},it('obrastrim','Por trimestre','s-obras','g-obras-trim',{d:[N('Desde el II trimestre')]}),{...it('km','Cuánto tarda','s-obras','g-km',{c:[{et:'Tipo de obra',nodo:'#f-dur-s'},{et:'Comparar con',nodo:'#f-dur-k'}],d:[N('Ejercicio propio')]}),b:['.dos:has(#g-km)']},it('obrasareas','Ciudades','s-obras','g-obras-areas',{alto:500})],der:[it('obrasvis','Viviendas','s-obras','g-obras-vis',{d:[N('* Año incompleto')]}),'evo','rank']},
  {k:'ins',n:'Insumos',ind:'cem',lectura:'#k-ins',izq:[it('calor','Cemento, mes a mes','s-ins','g-cem-calor',{d:['#av-cem',N('DANE, Estadísticas de Cemento')]}),it('race','La carrera','s-ins','g-cem-race',{c:[ctrl('p-race')],d:[N('Solo los 19')]}),it('conc','Concreto','s-ins','g-conc',{d:[N('Desde enero de 2024')]})],der:[it('canal','Quién lo compra','s-ins','g-cem-canal',{d:['#nota-canal']}),'evo','rank']},
  {k:'cos',n:'Costos',ind:'cos',lectura:'#k-costos',izq:[it('tijera','La tijera','s-costos','g-tijera',{d:[N('El costo es el de'),N('DANE, Índice de Costos')]}),it('cont','Qué lo empujó','s-costos','g-cont'),it('insumos','Insumos','s-costos','g-insumos'),it('icorank','Ciudades','s-costos','g-icoced-rank',{c:[{et:'Comparar con',nodo:'#f-ciu3'}]}),it('ipvn','Vivienda nueva','s-costos','g-ipvn',{c:[{et:'Comparar con',nodo:'#f-ciu3'}]})],der:[{...it('calc','Calculadora','s-costos','c-res',{d:[N('Actualiza un presupuesto')]}),b:['.calc-c','#c-res']},'evo','rank']},
  {k:'cre',n:'Créditos',ind:'fiv',lectura:'#k-fin',izq:[it('fivi','Por trimestre','s-fin','g-fivi',{d:[N('DANE, Estadísticas de Financiación')]}),it('credprom','Crédito promedio','s-fin','g-credprom',{alto:680})],der:['evo','rank']}],
 cubierto:['#g-mapa-pib','[data-i=mapapib]','#fi-mapapib','.leer[data-k=mapapib]'], // ese mapa ahora es el mapa azul
 notas:['#s-notas'],
 escenas:[{v:'pan',i:'pib',l:'pib',r:'emp'},{v:'lic',i:'lic',l:'licmes',r:'casitas'},{v:'obr',i:'obr',l:'embudo',r:'rank'},{v:'ins',i:'cem',l:'calor',r:'canal'},{v:'cos',i:'cos',l:'tijera',r:'rank'},{v:'cre',i:'fiv',l:'fivi',r:'rank'}]});
G('f-dep').addEventListener('change',()=>AZ.ajusta());
G('f-comp').addEventListener('change',()=>{cambia('f-dep3');AZ.dibuja()});
window.AZ=AZ;
}
