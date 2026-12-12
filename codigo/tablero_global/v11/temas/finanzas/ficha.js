/* Finanzas públicas: ficha de la plantilla estándar. Cifras, gráficas y textos son los de finanzas_publicas.html (D, S, V, render…).
   Son las cuentas de la Gobernación de Bolívar (una sola entidad): el tema va sin mapa. */
{
const G=id=>document.getElementById(id);let AZ=null,quieto=false;
const id=(n,k)=>{if(n)n.id=k;return'#'+k};
// título del panel: su h2 con la «i»; el subtítulo pasa a la ficha del panel
const titulo=(k,s)=>{const h=s.querySelector('h2'),sub=h.parentElement.querySelector(':scope>p.sub'),p=document.createElement('div');p.className='fi';p.id='fi-'+k;
 if(sub)p.append(sub);const i=document.createElement('button');i.className='bi';i.type='button';i.textContent='i';i.title='Qué muestra y cómo se calcula';h.append(i);h.after(p);return h};
const it=(k,t,h,b,d,c)=>({k,t,h,b,d:(d||[]).filter(x=>x&&document.querySelector(x)),c,pinta:()=>{}});
const sP=G('panorama'),sC=G('composicion'),sR=G('ritmo-anual'),sH=G('flujo-trimestral');
id(sP.querySelector('.scroll'),'sankeyW');id(sC.querySelector('.scroll'),'treeW');id(sR.querySelector('.scroll'),'ritmoW');id(sH.querySelector('.scroll'),'heatW');
id(sC.querySelector('.tabs'),'ctlTree');id(sR.querySelector('.tabs'),'ctlRitmo');id(sH.querySelector('.leyenda'),'leyHeat');
const izq1=[it('san','De dónde viene y en qué se paga',titulo('san',sP),['#clave-sankey','#sankeyW'],['#fi-san'])];
const der1=[it('tre','Composición',titulo('tre',sC),['#miga','#clave-tree','#treeW'],['#fi-tre'],['#ctlTree'])];
const izq2=[it('rit','El ritmo del año',titulo('rit',sR),['#statsRitmo','#leyRitmo','#clave-ritmo','#ritmoW'],['#notaRitmo','#fi-rit'],['#ctlRitmo'])];
const der2=[it('hea','Trimestre a trimestre',titulo('hea',sH),['#clave-heat','#leyHeat','#heatW'],['#notaHeat','#fi-hea'])];
// indicadores: los de las tarjetas (la plantilla los usa para la línea de tiempo; no hay mapa)
const ind=n=>({n,anios:ANIOS,v:()=>null,f:v=>String(v),fte:'Contaduría General de la Nación (CUIPO y CHIP)'});
const inds={ing:ind('Ingresos (recaudo)'),gas:ind('Gastos (pagos)'),k3:ind('Indicador'),k4:ind('Indicador'),k5:ind('Indicador'),k6:ind('Indicador')};
// lectura del pie: la frase del tablero para el diagrama de flujo, con el corte elegido
const lec=document.createElement('p');lec.id='lec-fin';G('principal').append(lec);
const frase=()=>{const t=G('clave-sankey');lec.textContent=t?t.textContent:''};
const r0=render;render=function(...x){const o=r0.apply(this,x);frase();if(AZ&&!quieto){if(ANIOS.includes(S.y))AZ.S.a=S.y;AZ.dibuja()}return o};
const nt=document.createElement('div'),fu=G('fuente');nt.id='nt-fin';fu.hidden=false;nt.append(fu);nt.append(document.querySelector('.tablero-bec footer')||'');G('principal').append(nt);
AZ=ARMAZON({titulo:'Finanzas públicas',archivo:'finanzas_publicas',terr:'sección',terrs:'secciones',geo:[],
 todo:{c:'',n:'Gobernación de Bolívar'},sel:()=>'',elegir(){},
 reinicia(){quieto=true;restablecer();quieto=false},
 alAnio(a){if(S.y===a)return;S.y=a;const qs=[1,2,3,4].filter(q=>DISP.has(S.y+'|'+q));if(!qs.includes(S.q))S.q=qs[qs.length-1];quieto=true;render();quieto=false},alInd(){},
 filtros:[{nodo:'#fCorte',title:'Acumulado a'},{nodo:'#fSec',title:'Sección de gasto'}],
 tarjetas:{nodo:'#kpis',get inds(){return['ing','gas','k3','k4','k5','k6'].slice(0,G('kpis').children.length)},
  ficha(n,caja){const t=G('kpis').children[n],d=t.querySelector('.def');return caja(t.querySelector('h2').textContent+': '+(t.querySelector('.v')||{textContent:''}).textContent,[...t.querySelectorAll('.d')].map(x=>x.textContent).join('<br>')+(d?`<div class="sep">${d.innerHTML}</div>`:'')+'<div class="fte">Contaduría General de la Nación (CUIPO y CHIP)</div>')}},
 inds,lectura:'#lec-fin',
 vistas:[{k:'panorama',n:'Panorama',ind:'ing',alAbrir(){},izq:izq1,der:der1},{k:'tiempo',n:'En el tiempo',ind:'ing',alAbrir(){},izq:izq2,der:der2}],
 cubierto:['.portada *','#indice *','.barra *','.lead','.kpis *','.panel *','.fila2 *','.desliza','details.datos *'],
 notas:['#nt-fin'],csv:()=>G('bec-csv').click(),
 escenas:[{v:'panorama',i:'ing',l:'san',r:'tre'},{v:'tiempo',i:'gas',l:'rit',r:'hea'}]});
window.AZ=AZ;render();
}
