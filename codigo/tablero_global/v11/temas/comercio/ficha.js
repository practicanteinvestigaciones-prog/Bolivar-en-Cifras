/* Comercio exterior: ficha de la plantilla estándar. Cifras, gráficas y textos son los de comercio_exterior.html (D, X, S, render…).
   El mapa de la plantilla es de municipios de Bolívar y este tablero es por país: el tema va sin mapa grande y el mapamundi
   del tablero queda como panel. Los datos se cargan después (cargarDetalle descomprime el detalle): todo espera a render. */
{
const G=id=>document.getElementById(id);let AZ=null,quieto=false;
const id=(n,k)=>{if(n)n.id=k;return'#'+k};
const titulo=(k,s)=>{const h=s.querySelector(':scope>h2'),sub=s.querySelector(':scope>p.sub'),p=document.createElement('div');p.className='fi';p.id='fi-'+k;
 if(sub){p.append(sub)}const i=document.createElement('button');i.className='bi';i.type='button';i.textContent='i';i.title='Qué muestra y cómo se calcula';h.append(i);if(!h.id)h.id='h-'+k;h.after(p);return h};
const it=(k,t,h,b,d,c)=>({k,t,h,b,d:(d||[]).filter(x=>x&&document.querySelector(x)),c,pinta:()=>{}});
const sR=G('ruta-productos'),sM=G('mapas-paises'),sE=G('empresas'),sS=G('evolucion-mensual'),sP=G('productos-top');
id(sR.querySelector('.scroll'),'rutaW');id(sM.querySelector('.tabs'),'ctlMapa');id([...sM.querySelectorAll('.nota-rank')].pop(),'nMapaNE');
id(sE.querySelector('.tabs'),'ctlEmp');id(sS.querySelector('.leyenda'),'leySerie');id(sP.querySelector('.tabs'),'ctlProd');
const hR=titulo('rut',sR),hM=titulo('mun',sM),hE=titulo('emp',sE),hS=titulo('mes',sS),hP=titulo('pro',sP);
const izq1=[it('rut','Ruta de los productos',hR,['#rutaW','#datoRuta'],['#fi-rut','#ayudaSankey']),it('mes','Mes a mes',hS,['#leySerie','#serie','#datoMensual'],['#periodoSerie','#fi-mes','#ayudaSerie'])];
const der1=[it('pro','Productos',hP,['#topProductos','#datoProductos'],['#subProductos','#fi-pro','#ayudaTopProductos'],['#ctlProd'])];
const izq2=[it('mun','Comercio con el mundo',hM,['#tituloMapa','#mapaComercio','#datoMapa'],['#coberturaMapa','#fi-mun','#ayudaMapa','#nMapaNE'],['#ctlMapa'])];
const der2=[it('emp','Quién mueve el comercio',hE,['#rank','#datoEmpresas'],['#notaRank','#fi-emp'],['#ctlEmp'])];
// indicadores: los de las tarjetas (la plantilla los usa para la línea de tiempo; no hay mapa)
const AN=[];for(let y=Y0;y<=ULT;y++)AN.push(y);
const ind=n=>({n,anios:AN,def:anioIni,v:()=>null,f:v=>String(v),fte:'DIAN, valores en dólares (US$)'});
const inds={exp:ind('Exportaciones'),imp:ind('Importaciones'),bal:ind('Balanza comercial'),cob:ind('Cobertura')};
// lectura del pie: las cifras de las tarjetas, en una frase (no calcula nada nuevo)
const lec=document.createElement('p');lec.id='lec-cex';G('principal').append(lec);
const frase=()=>{const t=[...G('kpis').querySelectorAll('.kpi')];if(t.length<3)return lec.textContent='';const v=k=>{const e=t[k].querySelector('.v');return e?e.textContent.replace(/\s+/g,' ').trim():''};
 lec.innerHTML=`${esc(etiquetaPeriodo(S.y).replace(/^./,c=>c.toUpperCase()))}: Bolívar exportó <b>${esc(v(0))}</b> (FOB) e importó <b>${esc(v(1))}</b> (CIF); balanza comercial <b>${esc(v(2))}</b>.`};
const r0=render;render=function(...x){const o=r0.apply(this,x);setTimeout(frase,950);if(AZ&&!quieto){if(AN.includes(S.y))AZ.S.a=S.y;AZ.dibuja()}return o};
const nt=document.createElement('div');nt.id='nt-cex';nt.append(G('principal').querySelector('footer'));G('principal').append(nt);
AZ=ARMAZON({titulo:'Comercio exterior',archivo:'comercio_exterior',terr:'país',terrs:'países',geo:[],
 todo:{c:'',n:'Bolívar'},sel:()=>'',elegir(){},
 reinicia(){quieto=true;G('limpiar').click();S.y=anioIni;render();quieto=false},
 alAnio(a){if(!X)return;if(S.y!==a){S.y=a;if(S.m>corteDe(S.y))S.m=null;quieto=true;render();quieto=false}},alInd(){},
 filtros:[{nodo:'#fMes',title:'Mes'},{nodo:'#fProd',title:'Capítulo'},{nodo:'#fPais',title:'País'},{nodo:'#fAduana',title:'Aduana'}],
 tarjetas:{nodo:'#kpis',inds:['exp','imp','bal','cob'],ficha(n,caja){const t=G('kpis').children[n],d=t.querySelector('.kpi-def');
  return caja(t.querySelector('.kpi-title').textContent+': '+t.querySelector('.v').textContent,[...t.querySelectorAll('.d')].map(x=>x.textContent).join('<br>')+(d?`<div class="sep">${d.querySelector('summary')?d.innerHTML.replace(/<summary[\s\S]*?<\/summary>/,''):d.innerHTML}</div>`:'')+'<div class="fte">DIAN, valores en dólares (US$)</div>')}},
 inds,lectura:'#lec-cex',
 vistas:[{k:'productos',n:'Productos y meses',ind:'exp',alAbrir(){},izq:izq1,der:der1},{k:'mundo',n:'Países y empresas',ind:'exp',alAbrir(){},izq:izq2,der:der2}],
 cubierto:['.portada *','.lateral *','.filtros *','#corte','#kpis *','.card *','.fila2 *'],
 notas:['#nt-cex'],csv:()=>G('descargarCSV').click(),
 escenas:[{v:'productos',i:'exp',l:'rut',r:'pro'},{v:'productos',i:'imp',l:'mes',r:'pro'},{v:'mundo',i:'exp',l:'mun',r:'emp'}]});
window.AZ=AZ;if(window.X)render();
}
