/* Demografía: ficha de la plantilla estándar. Cifras, gráficas y textos son los de poblacion.html (resumir, poblacion, indices, hechosVitales, tasasVitales…). */
{
const G=id=>document.getElementById(id);let AZ=null,quieto=false;
// cada título con ayuda recibe la «i» de la plantilla; su texto pasa a la ficha del panel
const titulo=id=>{const h=G(id),b=h.querySelector('.titulo-ayuda'),a=h.querySelector('.ayuda'),p=document.createElement('div');p.className='fi';p.id='fi-'+id;
 if(a){a.classList.remove('ayuda');a.removeAttribute('role');p.append(a)}h.textContent=b?b.textContent:h.textContent;
 const i=document.createElement('button');i.className='bi';i.type='button';i.textContent='i';i.title='Qué muestra y cómo se calcula';h.append(i);h.after(p);return h};
const hPir=titulo('titulo-piramide'),hSer=titulo('titulo-serie'),hMor=titulo('titulo-mortalidad'),hCau=titulo('titulo-causas');
G('titulo-mapas').closest('section').querySelector('.cabecera-mapas').hidden=true;
G('panel-vitales').querySelector('.leyenda').id='leyenda-serie';
G('resumen').className='resumen-filtros';
// valores de cada municipio y año con las mismas funciones del tablero; «todos» es Bolívar completo
const memo={},res=(c,a,s)=>{const k=c+'|'+a+'|'+s;return k in memo?memo[k]:(memo[k]=resumir(c==='todos'?codigos:[c],a,s))};
const ANP=[...datos.anios],ANV=datos.anios.filter(a=>a<=ultimoVital),pv=corteVital(ultimoVital)?ultimoVital:null,npv=pv?periodoCorte(corteVital(pv)):'';
const FP='DANE, proyecciones de población',FV='DANE, Estadísticas Vitales; proyecciones de población';
const fila=(m,r)=>`${m.nombre}: <b>${valorIndicador(m.calcular(r),m)}</b>`;
const fichaP=k=>(c,a)=>{const r=res(c,a,sexo.value);if(!r)return'';const T=res('todos',a,sexo.value),m=opcionesP[k],v=m.calcular(r),b=m.calcular(T);
 const l=v==null?'':m===poblacion?`Equivale al <b>${mostrar(cociente(v,b,100),decimal)} %</b> de la población proyectada de Bolívar para la misma selección.`:`En Bolívar, el índice es de ${valorIndicador(b,m)}.`;
 return Object.entries(opcionesP).filter(([x])=>x!==k).map(([,o])=>fila(o,r)).join('<br>')+(l?`<div class="res">${l}</div>`:'')};
const fichaV=(c,a)=>{const r=res(c,a,sexo.value),t=res(c,a,'');if(!r)return'';return hechosVitales.map(m=>`${m.nombre}: <b>${mostrar(r[m.clave])}</b>`).concat(tasasVitales.map(m=>`${m.boton}: <b>${formatoMapaVital(m,m.calcular(t))}</b>`)).join('<br>')};
const opcionesP={poblacion,...indices};
const inds={};
for(const [k,m] of Object.entries(opcionesP))inds[k]={n:m.nombre+(k==='poblacion'?'':' ('+m.lectura+')'),anios:ANP,v:(c,a)=>{const r=res(c,a,sexo.value);return r?m.calcular(r):null},f:x=>valorIndicador(x,m),fte:FP,ficha:fichaP(k),
 ...(k==='poblacion'?{raiz:1}:{ref:{n:'Bolívar',v:a=>{const r=res('todos',a,sexo.value);return r?m.calcular(r):null}}})};
inds.poblacion.n='Población proyectada';
for(const m of hechosVitales)inds[m.clave]={n:m.nombre,anios:ANV,parcial:pv,nparcial:npv,def:ultimoVital,v:(c,a)=>{const r=res(c,a,sexo.value);return r?r[m.clave]:null},f:x=>mostrar(x),raiz:1,fte:FV,ficha:fichaV,sin:()=>'Sin registros para esta selección.'};
for(const m of tasasVitales)inds[m.clave]={n:m.nombre+' (por cada 1.000 habitantes)',anios:ANV,parcial:pv,nparcial:npv,def:ultimoVital,v:(c,a)=>{const r=res(c,a,'');return r?m.calcular(r):null},f:x=>formatoMapaVital(m,x),fte:FV,ficha:fichaV,
 ref:{n:'Bolívar',v:a=>{const r=res('todos',a,'');return r?m.calcular(r):null}},sin:()=>'Sin registros para esta selección.'};
// lo que el tablero dibuja también lo ve la plantilla
const r0=renderizar;renderizar=function(...x){const o=r0.apply(this,x);if(AZ&&!quieto){const a=+anio.value;if(AZ.T.inds[AZ.S.i].anios.includes(a))AZ.S.a=a;AZ.dibuja()}return o};
const abre=s=>()=>{if(seccion===s&&window.SECCION_BEC===s)return;window.SECCION_BEC=s;quieto=true;cambiarSeccion();quieto=false};
const it=(k,t,h,b,d,c)=>({k,t,h,b,d,c,pinta:()=>{}});
const izqP=[it('piramide','Pirámide',hPir,['.leyendas-piramide','#piramide'],['#detalle-piramide','#fi-titulo-piramide','#clave-piramide'],['.comparacion-piramide','#reproduccion-piramide'])];
const izqV=[it('serie','Año por año',hSer,['#leyenda-serie','.zona-serie'],['#detalle-serie','#fi-titulo-serie','#clave-serie','#instruccion-serie']),
 it('mortalidad','Pirámide de mortalidad',hMor,['#leyenda-mortalidad','#piramide-mortalidad'],['#contexto-mortalidad','#fi-titulo-mortalidad','#clave-mortalidad','#lectura-mortalidad'],['#reproduccion-mortalidad']),
 it('causas','Causas',hCau,['#matriz-causas','#escala-causas'],['#contexto-causas','#fi-titulo-causas','#clave-causas','#lectura-causas','#ayuda-desplazamiento-causas'],['#modo-causas'])];
// fuente, método y definiciones: los textos del tablero
const nt=document.createElement('div');nt.id='nt-dem';
nt.innerHTML='<h2>Fuente y método</h2><p></p>'+[poblacion,...Object.values(indices),...hechosVitales,...tasasVitales].map(m=>`<h3>${texto(m.nombre)}</h3><p>${texto(m.definicion)}</p>`).join('')+'<h3>Qué incluye la descarga</h3><p></p>';
nt.querySelector('p').append(...[...G('fuentes-bec').children].map(p=>{const x=p.cloneNode(true);x.hidden=false;return x}));nt.lastChild.textContent=G('ayuda-descarga-csv').textContent;G('original').append(nt);
AZ=ARMAZON({titulo:'Demografía',archivo:'demografia',terr:'municipio',terrs:'municipios',mapaAria:'Mapa de Bolívar por municipio',verTodo:'Ver todo Bolívar',acerca:.45,
 geo:datos.geo.features.map(f=>({c:f.properties.cod_divipola,n:datos.municipios[f.properties.cod_divipola]||f.properties.nombre,g:f.geometry})),todo:{c:'todos',n:'Bolívar'},
 sel:()=>municipio.value||'todos',elegir(c){elegirMunicipio(c==='todos'?'':c);renderizar()},
 reinicia(){quieto=true;G('reiniciar').click();quieto=false},
 alAnio(a){if(+anio.value!==a){reiniciarReproduccionActiva();anio.value=a;quieto=true;renderizar();quieto=false}},
 filtros:[{nodo:'.selector-municipio',punto:' ',title:'Municipio'},{nodo:'#sexo',title:'Sexo'}],
 tarjetas:{nodo:'#tarjetas',get inds(){return seccion==='poblacion'?['poblacion','dependencia','juventud','envejecimiento','friz']:['nac','def','natalidad','mortalidad']},
  ficha(n,caja){const t=G('tarjetas').children[n];return caja(t.querySelector('.titulo-ayuda').textContent+': '+t.querySelector('.valor').textContent,t.querySelector('.ayuda').innerHTML+`<div class="fte">${seccion==='poblacion'?FP:FV}</div>`)}},
 inds,lectura:'#resumen',
 vistas:[{k:'poblacion',n:'Población',ind:'poblacion',alAbrir:abre('poblacion'),izq:izqP,der:['evo','rank']},{k:'vitales',n:'Nacimientos y defunciones',ind:'natalidad',anio:ultimoVital,alAbrir:abre('vitales'),izq:izqV,der:['evo','rank']}],
 cubierto:['#resumen','#periodo','#graficos-sin-red','#grafico-poblacion','#ficha-mapa-poblacion','#nota-paleta-poblacion','#contexto-mapas','#botones-mapa','#clave-mapa-poblacion','#grafico-vital','#ficha-mapa-vital','#mapa-vital-sin-datos','#botones-vitales','#clave-mapa-vital','#fuentes-bec *','.subtitulo'],
 notas:['#nt-dem'],csv:descargarCSV,
 escenas:[{v:'poblacion',i:'poblacion',l:'piramide',r:'rank'},{v:'poblacion',i:'envejecimiento',l:'piramide',r:'evo'},{v:'vitales',i:'natalidad',l:'serie',r:'rank'},{v:'vitales',i:'mortalidad',l:'mortalidad',r:'evo'},{v:'vitales',i:'def',l:'causas',r:'rank'}]});
window.AZ=AZ;
}
