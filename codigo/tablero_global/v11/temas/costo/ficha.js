/* Costo de vida: ficha de la plantilla estándar. Cifras, gráficas y textos son los de costo_de_vida.html (D, S, render…).
   Tres vistas, las tres pestañas del tablero: Inflación (22 ciudades), Bazurto (Cartagena) y Cultivos y ganado (por departamento).
   Sin mapa grande: la inflación es por ciudad y lo agropecuario por departamento del Caribe. */
{
const G=id=>document.getElementById(id);let AZ=null,quieto=false;
// el panel entero del tablero es el cuerpo de la pestaña (así sus «Dato clave» siguen apareciendo donde los escribe la página);
// su título pasa a la cabecera y la definición, a la ficha «Cómo leerlo»
const panel=(k,t,pid,ctl)=>{const s=G('panel-'+pid),h=G(pid),b=h.querySelector('.definicion button'),tip=h.querySelector('[role=tooltip]'),f=document.createElement('div');
 f.className='fi';f.id='fi-'+k;if(tip)f.textContent=tip.textContent;s.before(f);
 const nh=document.createElement('h2');nh.id='h-'+k;nh.textContent=b?b.textContent:h.textContent;const i=document.createElement('button');i.className='bi';i.type='button';i.textContent='i';nh.append(i);
 h.hidden=true;s.before(nh);s.classList.add('cdv-cuerpo');return{k,t,h:'#h-'+k,b:['#panel-'+pid],d:['#fi-'+k],c:ctl,pinta:()=>{}}};

const V={ipc:{izq:[panel('ime','Mes a mes','tEvo'),panel('div','Grupos de gasto','tDiv')],der:[panel('ciu','Las 22 ciudades','tRank')]},
 baz:{izq:[panel('pre','Precio por kilo','tPrecio')],der:[panel('aba','Toneladas','tAbast')]},
 agro:{izq:[panel('agr','Qué se siembra','tAgro'),panel('pec','Ganado','tPec')],der:[panel('age','Año a año','tAgroEvo')]}};
// tarjetas: las tres franjas del tablero en un solo sitio; se ve la de la vista abierta
const kp=document.createElement('div');kp.id='kpis-cdv';G('principal').prepend(kp);kp.append(G('kpis'),G('kpisBaz'),G('kpisAgro'));
const franja=()=>G(S.tema==='baz'?'kpisBaz':S.tema==='agro'?'kpisAgro':'kpis');
const fran=()=>['kpis','kpisBaz','kpisAgro'].forEach(id=>G(id).hidden=G(id)!==franja());
const ANI={ipc:()=>{const a=[];for(let y=A0;y<=UY;y++)a.push(y);return a},baz:()=>{const a=[];for(let y=D.b0;y<=BY;y++)a.push(y);return a},agro:()=>aniosB().slice().sort((a,b)=>a-b)};
const ind=(n,t,f)=>({n,get anios(){return ANI[t]()},get def(){return t==='agro'?S.yb:t==='baz'?BY:UY},v:()=>null,f:v=>String(v),fte:f});
const inds={ipc:ind('Inflación anual','ipc','DANE, IPC'),baz:ind('Precio mayorista','baz','DANE, SIPSA'),agro:ind('Área sembrada','agro','UPRA y ICA'),k:ind('Indicador','ipc','DANE')};
const r0=render;render=function(...x){const o=r0.apply(this,x);fran();if(AZ&&!quieto){const a=S.tema==='agro'?S.yb:S.y;if(AZ.S.v!==S.tema){AZ.S.v=S.tema;AZ.S.i=S.tema}AZ.S.a=a;AZ.dibuja()}return o};
const ponTema=t=>{if(S.tema===t)return;S.tema=t;quieto=true;render();quieto=false};
fran();
AZ=ARMAZON({titulo:'Costo de vida',archivo:'costo_de_vida',terr:'territorio',terrs:'territorios',geo:[],
 todo:{c:'',n:'Cartagena'},sel:()=>'',nombre:()=>territorioKit(),elegir(){},
 reinicia(){quieto=true;restablecer();quieto=false},
 alAnio(a){quieto=true;if(S.tema==='agro'){if(S.yb!==a){S.yb=a;render()}}else if(S.y!==a){S.y=a;const [LY,LM]=lim();if(a===LY&&S.m>LM)S.m=LM;render()}quieto=false},alInd(){},
 filtros:[{nodo:'#fCiudad',title:'Ciudad'},{nodo:'#fProd',title:'Producto'},{nodo:'#fDep',title:'Departamento'},{nodo:'#fMes',title:'Mes'}],
 tarjetas:{nodo:'#kpis-cdv',get inds(){return Array(franja().querySelectorAll(':scope>.kpi').length).fill(S.tema)},
  ficha(n,caja){const t=franja().querySelectorAll(':scope>.kpi')[n],b=t.querySelector('h2 .definicion button'),tip=t.querySelector('h2 [role=tooltip]'),v=t.querySelector('.v');
   return caja((b?b.textContent:t.querySelector('h2').textContent)+': '+(v?v.textContent:''),[...t.children].filter(x=>!x.matches('h2,.v')).map(x=>x.textContent).join('<br>')+(tip?`<div class="sep">${tip.textContent}</div>`:''))}},
 inds,lectura:'#resumen',
 vistas:[{k:'ipc',n:'Inflación',ind:'ipc',sinMapa:true,alAbrir(){ponTema('ipc')},...V.ipc},{k:'baz',n:'Bazurto',ind:'baz',sinMapa:true,alAbrir(){ponTema('baz')},...V.baz},
  {k:'agro',n:'Cultivos y ganado',ind:'agro',sinMapa:true,alAbrir(){ponTema('agro')},...V.agro}],
 cubierto:['.portada *','.lateral *','.barra *','#kpis-cdv *','.panel *','.fila2 *','details.datos *','footer[aria-label="Fuentes del tablero"] *'],
 notas:['footer[aria-label="Fuentes del tablero"]'],csv:()=>G('descargarKit').click(),
 escenas:[{v:'ipc',i:'ipc',l:'ime',r:'ciu'},{v:'baz',i:'baz',l:'pre',r:'aba'},{v:'agro',i:'agro',l:'agr',r:'age'}]});
const en={fCiudad:'ipc',fProd:'baz',fDep:'agro',fMes:'ipc baz'};Object.entries(en).forEach(([k,v])=>{const l=G(k)&&G(k).closest('label');if(l)l.dataset.en=v});
window.AZ=AZ;render();
}
