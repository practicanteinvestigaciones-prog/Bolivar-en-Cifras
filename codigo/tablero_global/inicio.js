if(location.search==='?ventana')document.documentElement.classList.add('ventana');
/* ---------- portada: mapa, título y menú abierto; el dato de cada tema se lee al pasar por el menú. Cifras leídas de las páginas aprobadas (datos_inicio.py) ---------- */
const CASA='Inicio', H=INICIO, ul=t=>H[t].s.at(-1)[1], p0=t=>H[t].s[0];
const PORT={ // [cifra, qué es, frase, fuente, palabras para buscar]
 'Demografía':[fn(ul('Demografía')),'habitantes, 2026',`En 2026, el DANE proyecta <b>${fn(ul('Demografía'))}</b> habitantes en Bolívar.`,'DANE, proyecciones de población','poblacion habitantes municipios nacimientos defunciones edad juventud envejecimiento mortalidad'],
 'Educación':[fm(ul('Educación'))+' %','cobertura neta, 2025',`En 2025, la cobertura neta fue de <b>${fm(ul('Educación'))} %</b>: niños y jóvenes de 5 a 16 años matriculados en el nivel que les corresponde.`,'Ministerio de Educación Nacional, SINEB','colegios matricula cobertura desercion saber 11 icfes estudiantes'],
 'Mercado laboral':[fm(ind('TD','13',ULT,'total').v)+' %','desocupación, 2025',`En 2025, de cada 100 personas que trabajan o buscan trabajo en Bolívar, <b>${fm(ind('TD','13',ULT,'total').v)}</b> buscan y no encuentran.`,'DANE, GEIH; cálculos de Investigaciones Económicas, CCC','empleo desempleo informalidad salario ingreso ocupados trabajo'],
 'Pobreza y condiciones de vida':[fm(ul('Pobreza y condiciones de vida'))+' %','en pobreza monetaria, 2025',`Entre 2021 y 2025, la pobreza monetaria pasó de ${fm(p0('Pobreza y condiciones de vida')[1])} % a <b>${fm(ul('Pobreza y condiciones de vida'))} %</b> de las personas.`,'DANE, pobreza monetaria','gini desigualdad servicios publicos vivienda deficit acueducto energia'],
 'Salud':[fn(ul('Salud'))+' %','en el régimen subsidiado, 2025',`En 2025, <b>${fn(ul('Salud'))} de cada 100</b> afiliados al sistema de salud estaban en el régimen subsidiado.`,'Ministerio de Salud, BDUA','afiliados vacunacion mortalidad hospitales camas eps aseguramiento'],
 'Seguridad':[fn(ul('Seguridad')),'homicidios, ene. a ago. 2026',`Entre enero y agosto de 2026 hubo <b>${fn(ul('Seguridad'))}</b> homicidios en Bolívar, ${H.Seguridad.s.at(-2)[1]-ul('Seguridad')} menos que en los mismos meses de 2025.`,'Policía Nacional, Estadística Delictiva','homicidio hurto extorsion delitos victimas'],
 'Producto interno bruto':['$'+fm(ul('Producto interno bruto')),'billones de pesos, 2025 (preliminar)',`En 2025, Bolívar produjo <b>$${fm(ul('Producto interno bruto'))} billones</b> a precios corrientes (dato preliminar).`,'DANE, cuentas nacionales departamentales','pib economia crecimiento sectores produccion caribe'],
 'Costo de vida':[fm(ul('Costo de vida'),2)+' %','inflación anual de Cartagena, ago. 2026',`En agosto de 2026, los precios en Cartagena estaban <b>${fm(ul('Costo de vida'),2)} %</b> por encima de los de un año antes.`,'DANE, IPC','inflacion precios alimentos bazurto cultivos ganado ipc'],
 'Finanzas públicas':['$'+fn(ul('Finanzas públicas')),'miles de millones recaudados, ene. a jun. 2026',`Entre enero y junio de 2026, el departamento recaudó <b>$${fn(ul('Finanzas públicas'))} mil millones</b> (pesos corrientes).`,'Contaduría General de la Nación, CUIPO y CHIP','impuestos recaudo gasto ingresos gobernacion presupuesto transferencias'],
 'Competitividad':['Puesto '+H.Competitividad.puesto,'de 33 departamentos, 2026',`En 2026, Bolívar ocupó el puesto <b>${H.Competitividad.puesto} de 33</b> en el Índice Departamental de Competitividad, con ${fm(ul('Competitividad'),2)} de 10 puntos.`,'Consejo Privado de Competitividad y Universidad del Rosario','idc icc indice ciudades pilares innovacion'],
 'Construcción':[fn(ul('Construcción')),'m² licenciados, 2025',`En 2025 se licenciaron <b>${fn(ul('Construcción'))} m²</b> para construir en Bolívar.`,'DANE, Licencias de Construcción (ELIC)','licencias vivienda vis cemento icoced obras edificaciones'],
 'Estructura empresarial':[null,'En preparación',null,null,'empresas negocios mipymes sectores'],
 'Industria':[null,'En preparación',null,null,'manufactura fabricas produccion'],
 'Transporte':[null,'En preparación',null,null,'carga pasajeros vias puertos aeropuerto'],
 'Comercio exterior':[1,'',`En 2025, Bolívar exportó <b>US$ ${fn(ul('Comercio exterior'))} millones</b> (FOB) e importó <b>US$ ${fn(H['Comercio exterior'].m.at(-1)[1])} millones</b> (CIF).`,'DIAN','exportaciones importaciones balanza dolares paises productos puerto aduana']};
const MUN=H._muni,MT=MUN.reduce((a,m)=>a+m[2],0),MO=[...MUN].sort((a,b)=>b[2]-a[2]),ML0=Math.log(MO.at(-1)[2]),ML1=Math.log(MO[1][2]);
FICHA.m=c=>{const m=MUN.find(x=>x[0]===c);return caja(m[1],`<span class="g">${fn(m[2])}</span> habitantes<div class="sep">Puesto <b>${MO.indexOf(m)+1}</b> de ${MUN.length} municipios.<br>Reúne ${fm(m[2]/MT*100)} de cada 100 habitantes de Bolívar.</div><div class="fte">DANE, proyecciones de población</div>`,'Población proyectada, '+H._anio_muni)};
function mapaCasa(){
 if(!$('bol')){$('lienzo').insertAdjacentHTML('beforeend',`<svg id="bol" role="img" aria-label="Mapa de Bolívar por municipio: población proyectada en ${H._anio_muni}">${MUN.map(m=>`<path data-f="m:${m[0]}" class="mu" style="fill:${m[0]==='13001'?'var(--nar)':rgb((Math.log(m[2])-ML0)/(ML1-ML0))}" d="${m[3]}"/>`).join('')}</svg>`);const q=$('bol').getBBox();$('bol').setAttribute('viewBox',`${q.x-10} ${q.y-10} ${q.width+20} ${q.height+20}`)}
 $('m-t').textContent='Población de Bolívar, '+H._anio_muni;$('m-s').textContent=matchMedia('(hover:none)').matches?'Toque un municipio para ver su población.':'Pase el cursor por un municipio.';
 $('fuente').textContent='Fuente: DANE, proyecciones de población.';$('tira').hidden=$('fuente').hidden=false;
 $('tira').innerHTML=`<div class="casa"><p><b>${fn(MT)}</b> habitantes en ${MUN.length} municipios</p><p><i></i>Cartagena reúne ${fn(MO[0][2]/MT*100)} de cada 100</p><div class="esc"><span>${fn(MO.at(-1)[2])}</span><u style="background:linear-gradient(90deg,${[0,1,2,3].map(i=>rgb(i/3))})"></u><span>${fn(MO[1][2])}</span></div></div>`;
}
const SALUDO=`<p class="q">${LT.length} temas sociales, económicos y de comercio exterior del departamento.</p><p class="el"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 12H4m6-6l-6 6 6 6"/></svg><span>Elija un tema en el menú</span></p>`;
function dice(t){const e=$('dice');if(!e)return;const x=t&&PORT[t];e.innerHTML=!x?SALUDO:`<h2>${t}</h2><p class="q">${x[2]||x[1]+'.'}</p>${x[3]?`<p class="fu">${x[3]}</p>`:''}`}
function casa(){
 if(!document.querySelector('.porta')){$('cuerpo').innerHTML=`<div class="porta"><div class="tx"><p class="ti">Bolívar<br><em>en Cifras</em></p><div id="dice"></div></div>${$('pai').innerHTML}<button class="ico" data-full title="Pantalla completa" aria-label="Pantalla completa"><svg viewBox="0 0 24 24"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></button></div>`}
 mapaCasa();dice(null);
}
// del inicio a un tema y de vuelta: cambio suave
function abrir(t){para();const d=()=>pon({t});if(QUIETO||!document.startViewTransition)return d();document.startViewTransition(d)}
$('temas').addEventListener('pointerover',e=>{if(S.t===CASA&&e.pointerType!=='touch'){const b=e.target.closest('.tema');if(b)dice(b.dataset.t)}});
$('temas').addEventListener('pointerleave',()=>{if(S.t===CASA)dice(null)});
$('temas').addEventListener('focusin',e=>{if(S.t===CASA&&e.target.matches('.tema:focus-visible'))dice(e.target.dataset.t)});
$('b-casa').onclick=()=>abrir(CASA);
$('cuerpo').addEventListener('click',e=>{if(!e.target.closest('[data-full]'))return;if(document.fullscreenElement)document.exitFullscreen();else if(document.fullscreenEnabled)document.documentElement.requestFullscreen();else open(location.href,'_blank')});

