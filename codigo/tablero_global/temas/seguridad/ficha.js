/* Seguridad: ficha de la plantilla estándar. Conteos, tasas, gráficas y textos son los de seguridad.html (contar, cobertura, tasa, actualizar…). */
{
const G=id=>document.getElementById(id);let AZ=null,listo=false;
// cada título con ayuda recibe la «i» de la plantilla; su texto pasa a la ficha del panel
const titulo=(id,tx)=>{const b=G('nombre-'+id),h=b.closest('h2'),a=G('ayuda-'+id);h.textContent=tx||b.textContent;const i=document.createElement('button');i.className='bi';i.type='button';i.textContent='i';i.title='Qué muestra y cómo se calcula';h.append(i);const p=document.createElement('div');p.className='fi';p.append(...a.childNodes);G('contexto-'+id).after(p);p.id='fi-'+id;return h};
const hH=titulo('historico'),hR=titulo('ranking'),hP=titulo('edad');const pal=G('ayuda-mapa').textContent;document.body.append(G('lectura-grafico'));
const IX=Object.fromEntries(municipios.map(([c],i)=>[c,i])),memo={};
// casos y tasa de cada municipio en cualquier año, con los filtros vigentes y las mismas funciones del tablero
const filas=a=>{const g=G('genero').value,m=G('arma').value,k=[delito,g,m,a].join();return memo[k]??=(()=>{const F=[[delito,datos[delito]]],p=cobertura(F,a),hay=Object.values(p).some(Boolean),L=contar(F,a,p,g,m),t=hay?agrega(L).casos:null;return{hay,p,v:L.map((x,i)=>{const c=hay?x.casos:null;return{casos:c,tasa:tasa(c,(poblacion[a]??{})[municipios[i][0]])}}),casos:t,tasa:tasa(t,habitantesEn(poblacion[a]??{},'todos'))}})()};
const val=k=>(c,a)=>c==='todos'?filas(a)[k]:filas(a).v[IX[c]]?.[k];
const ANIOS=[...anios].sort(),UL=ANIOS.at(-1),per=cobertura([['homicidios',datos.homicidios]],UL).homicidios,parcial=per&&per.fin!==1231?UL:null;
const dom=k=>a=>[0,Math.max(1,...municipios.map(([c])=>val(k)(c,a)).filter(Number.isFinite))];
const ficha=(c,a)=>{const x=filas(a).v[IX[c]],T=filas(a),F=[[delito,datos[delito]]],ant=mismaVentana(T.p,cobertura(F,a-1)),pv=Object.values(ant).some(Boolean)?contar(F,a-1,ant,G('genero').value,G('arma').value)[IX[c]].casos:null;
 return`${delitos[delito].nombre}: <b>${texto(x.casos)}</b> casos<br>Tasa por 100.000 habitantes: <b>${decimal(x.tasa)}</b> (Bolívar: ${decimal(T.tasa)})<br>Mismo tramo de ${a-1}: <b>${texto(pv)}</b> casos<br>Población proyectada: <b>${texto((poblacion[a]??{})[c])}</b>${T.casos?`<div class="res">Reúne el <b>${porcentaje(x.casos/T.casos*100)}</b> de los casos de Bolívar.</div>`:''}`};
const fte='Policía Nacional, Estadística Delictiva; DANE, proyecciones de población', np=parcial?`${fechaCorta(per.inicio)} a ${fechaCorta(per.fin)}`:'';
const sinD=()=>'Sin cobertura para esta selección.';
const inds={
 tasa:{n:'Tasa por 100.000 habitantes',anios:ANIOS,parcial,nparcial:np,v:val('tasa'),f:decimal,dom:dom('tasa'),ref:{n:'Bolívar',v:a=>val('tasa')('todos',a)},fte,ficha,sin:sinD},
 casos:{n:'Casos registrados',anios:ANIOS,parcial,nparcial:np,v:val('casos'),f:x=>texto(x),dom:dom('casos'),raiz:1,fte,ficha,sin:sinD}};
// el mapa original se reemplaza por el mapa azul: recibe el mismo aviso de que algo cambió
let espera=false;window.mostrarMapa=()=>{if(!AZ||espera)return;espera=true;Promise.resolve().then(()=>{espera=false;const a=+G('anio').value;if(a!==AZ.S.a)AZ.S.a=a;charts.edad?.setOption({xAxis:{splitNumber:3,axisLabel:{hideOverlap:true,fontSize:11}}});AZ.dibuja()})};
const abre=d=>()=>{if(delito===d)return;delito=d;opcionesArma();nombra();actualizar()};
const nombra=()=>{const n=delitos[delito].nombre;inds.tasa.n=`Tasa de ${n.toLowerCase()} por 100.000 habitantes`;inds.casos.n=`${n}, casos registrados`;const s=G('az-ind');if(s&&s.options.length){s.options[0].text=inds.tasa.n;s.options[1].text=inds.casos.n}};nombra();
const it=(k,t,h,b,d)=>({k,t,h,b,d,pinta:()=>{}});
const izq=[it('historico','Año por año',hH,['#zona-historico'],['#contexto-historico','#instruccion-historico','#fi-historico']),it('medio','Arma o medio',hR,['#ranking'],['#nota-ranking','#contexto-ranking','#fi-ranking'])],der=[it('perfil','Quiénes',hP,['#leyenda-edad','#edad'],['#nota-edad','#contexto-edad','#fi-edad']),'evo','rank'];
const nt=document.createElement('div');nt.innerHTML=`<h2>Fuente y método</h2><p>${fte}; Marco Geoestadístico Nacional 2025.</p><h3>Mapa por municipio</h3><p>${escapar(pal)}</p>`+['casos','tasa','medio'].map(k=>'<h3></h3><p></p>').join('')+'<h3>Qué incluye la descarga</h3><p></p>';document.getElementById('original').append(nt);nt.id='nt-seg';
const ps=nt.querySelectorAll('h3+p'),alDia=()=>{['casos','tasa','medio'].forEach((k,i)=>{const b=document.querySelector(`[aria-describedby="ayuda-kpi-${k}"]`);ps[i+1].previousElementSibling.textContent=k==='tasa'?'Tasa por 100.000 habitantes':b.textContent;ps[i+1].textContent=G('ayuda-kpi-'+k).textContent});ps[4].textContent=G('ayuda-descargar').textContent};alDia();G('az-bnotas').addEventListener('click',alDia,true);
AZ=ARMAZON({titulo:'Seguridad',archivo:'seguridad',terr:'municipio',terrs:'municipios',mapaAria:'Mapa de Bolívar por municipio',verTodo:'Ver todo Bolívar',acerca:.45,
 geo:geo.features.filter(f=>nombres[f.properties.cod_divipola]).map(f=>({c:f.properties.cod_divipola,n:nombres[f.properties.cod_divipola],g:f.geometry})),todo:{c:'todos',n:'Bolívar'},
 sel:()=>G('municipio').value,elegir(c){elegirMunicipio(c);actualizar()},
 reinicia(){const d=delito;G('arma').replaceChildren();iniciarFiltros();delito=d;opcionesArma();actualizar()},
 alAnio(a){if(+G('anio').value!==a){G('anio').value=a;actualizar()}},alInd(i){medidaMapa=i},
 filtros:[{nodo:'.selector-municipio',punto:' ',title:'Municipio'},{nodo:'#genero',title:'Género'},{nodo:'#arma',title:'Tipo de arma o medio'}],
 tarjetas:{nodo:'#kpis',inds:['casos','tasa','>medio'],ficha(n,caja){const t=G('kpis').children[n];return caja(t.querySelector('button').textContent+': '+t.querySelector('.valor').textContent,[...t.querySelectorAll('.detalle')].map(x=>x.textContent).join('<br>')+`<div class="sep">${t.querySelector('.ayuda').innerHTML}</div><div class="fte">${fte}</div>`)}},
 inds,lectura:'#resumen',vistas:[['homicidios','Homicidios'],['hurtos','Hurtos'],['extorsiones','Extorsiones']].map(([k,n])=>({k,n,ind:'tasa',alAbrir:abre(k),izq,der})),
 cubierto:['#resumen','#mapa','#ficha-mapa','#nota-paleta','#contexto-mapa','.subtitulo','.tablar *'],notas:['#nt-seg'],csv:descargarCSV,
 escenas:[['homicidios','perfil'],['hurtos','perfil'],['extorsiones','perfil']].flatMap(([v,r])=>[{v,i:'tasa',l:'historico',r:'rank'},{v,i:'casos',l:'medio',r}])});
const g=G('genero').options[0];g.text='Todos los géneros';
window.AZ=AZ;
}
