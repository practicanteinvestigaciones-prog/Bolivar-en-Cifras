/* Producto interno bruto: ficha de la plantilla estándar. Cifras, gráficas y textos son los de pib.html (datos, vistaCaribe, vistaContexto…).
   pib.js rehace sus gráficas en cada cambio: las dibuja en #contenido (fuera de la vista, con un ancho de panel) y aquí
   se reparten en los paneles de la plantilla. Sin mapa grande: el departamento se compara con el Caribe y el mapa
   municipal del tablero queda como panel. */
{
const G=id=>document.getElementById(id);let AZ=null;
// taller: #contenido se dibuja fuera de la vista para que las gráficas calculen su diseño con un ancho real
const taller=document.createElement('div');taller.className='tablero-bec pib-taller';taller.setAttribute('aria-hidden','true');taller.append(G('contenido'));document.body.append(taller);
const kp=document.createElement('div');kp.id='kpis-pib';kp.className='kpis tarjetas';G('principal').append(kp);
// paneles: [clave, pestaña, sección de pib.js, posición del panel en su sección]
const P={caribe:[['cre','Cómo ha crecido','s-crecimiento',0,'izq'],['voc','Qué produce','s-vocacion',0,'izq'],['sec','Sectores','s-sectores',0,'izq'],['tri','2026 trimestral','s-2026',0,'izq'],
  ['qui','Quién creció más','s-crecimiento',1,'der'],['dif','Frente al país','s-vocacion',1,'der'],['emp','Qué empujó','s-vocacion',2,'der'],['ult','Último trimestre','s-2026',1,'der']],
 contexto:[['mun','Municipios','s-territorio',0,'izq'],['pes','Peso en el país','s-pais',0,'izq'],['rec','Recuperación','s-resiliencia',0,'izq'],
  ['pob','Producción y pobreza','s-pais',1,'der'],['est','Estabilidad','s-resiliencia',1,'der']]};
const hold=document.createElement('div');hold.hidden=true;G('principal').append(hold);
const IT={};Object.values(P).flat().forEach(([k,t])=>{const h=document.createElement('h2');h.id='h-'+k;h.append(t);const i=document.createElement('button');i.className='bi';i.type='button';i.textContent='i';h.append(i);
 const s=document.createElement('div');s.id='pib-'+k;s.className='pib-slot';hold.append(h,s);IT[k]={k,t,h:'#h-'+k,b:['#pib-'+k],d:[],pinta:()=>{}}});
const lado=(v,l)=>P[v].filter(x=>x[4]===l).map(x=>IT[x[0]]);
// después de cada dibujo de pib.js: tarjetas y paneles a su sitio, títulos con el año del dibujo
const reparte=()=>{const c=G('contenido');kp.replaceChildren(...c.querySelectorAll('.seccion .kpis>.tarjeta'));
 Object.entries(P).forEach(([v,l])=>{if(v!==vista)l.forEach(([k])=>G('pib-'+k).replaceChildren())});const L={};(P[vista]||[]).forEach(([,,s])=>{if(!L[s]){const x=c.querySelector('#'+s);L[s]=x?[...x.querySelectorAll('.grilla>.panel')]:[]}});
 (P[vista]||[]).forEach(([k,,s,n])=>{const sl=G('pib-'+k),p=L[s][n];sl.replaceChildren();if(!p)return;sl.append(p);
  const h=G('h-'+k),t=p.querySelector('h3 .titulo-ayuda');if(t&&h.firstChild.nodeType===3)h.firstChild.textContent=t.textContent});
 if(AZ){if(datos.anios.includes(+anio.value))AZ.S.a=+anio.value;AZ.dibuja()}};
new MutationObserver(reparte).observe(G('contenido'),{childList:true});
const ind=n=>({n,anios:datos.anios,def:ultimoAnio,v:()=>null,f:v=>String(v),fte:'DANE, Cuentas nacionales departamentales'});
const inds={k0:ind('Indicador'),k1:ind('Indicador'),k2:ind('Indicador'),k3:ind('Indicador')};
const ponVista=k=>{if(vista===k)return;vista=k;G('campo-territorio').hidden=G('campo-actividad').hidden=k!=='caribe';renderizar()};
AZ=ARMAZON({titulo:'Producto interno bruto',archivo:'pib',terr:'departamento',terrs:'departamentos',geo:[],
 todo:{c:'13',n:'Bolívar'},sel:()=>vista==='caribe'?territorio.value:'13',nombre:c=>datos.territorios[c],elegir(c){elegirTerritorio(c)},
 reinicia(){restablecer();renderizar()},
 alAnio(a){if(+anio.value!==a)elegirAnio(String(a))},alInd(){},
 filtros:[{nodo:'#territorio',title:'Departamento'},{nodo:'#actividad',title:'Actividad'}],
 tarjetas:{nodo:'#kpis-pib',get inds(){return['k0','k1','k2','k3'].slice(0,kp.children.length)},
  ficha(n,caja){const t=kp.children[n],a=t.querySelector('.ayuda'),b=t.querySelector('.titulo-ayuda');return caja((b?b.textContent:'')+': '+t.querySelector('.valor').textContent,
   (t.querySelector('.tendencia:not([hidden])')?t.querySelector('.tendencia').textContent+'<br>':'')+t.querySelector('.detalle').textContent+(a?`<div class="sep">${a.textContent}</div>`:'')+'<div class="fte">DANE, Cuentas nacionales departamentales</div>')}},
 inds,lectura:'#resumen',
 vistas:[{k:'caribe',n:'El Caribe',ind:'k0',alAbrir(){ponVista('caribe')},izq:lado('caribe','izq'),der:lado('caribe','der')},
  {k:'contexto',n:'Bolívar en contexto',ind:'k0',alAbrir(){ponVista('contexto')},izq:lado('contexto','izq'),der:lado('contexto','der')}],
 cubierto:['.portada *','.lateral *','.pestanas *','.filtros *','#contenido *','template *'],
 notas:['.fuentes-tablero'],csv:()=>G('descargar').click(),
 escenas:[{v:'caribe',i:'k0',l:'cre',r:'qui'},{v:'contexto',i:'k0',l:'mun',r:'pob'}]});
[['#territorio','caribe'],['#actividad','caribe']].forEach(([s,v])=>{const l=document.querySelector(s).closest('label');if(l)l.dataset.en=v});
window.AZ=AZ;reparte();
}
