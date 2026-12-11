/* Ejemplo mínimo de la ficha de un tema. Copie la carpeta _ejemplo con otro nombre y reemplace cada parte.
   El tablero original ya está en la página, oculto; aquí se dice qué pieza va en cada lugar de la plantilla. */
{
const G=id=>document.getElementById(id), num=x=>Math.round(x).toLocaleString('es-CO',{useGrouping:'always'}), pct=x=>(x>0?'+':'')+x.toLocaleString('es-CO',{minimumFractionDigits:1,maximumFractionDigits:1})+' %';
const todos=a=>Object.keys(D.mun).reduce((s,c)=>s+D.pob[c][a],0), pob=(c,a)=>c==='todos'?todos(a):D.pob[c]?.[a];
const cambio=(c,a)=>a===D.anios[0]?null:(pob(c,a)/pob(c,a-1)-1)*100;
let mun='todos', anio=D.anios.at(-1), AZ=null;
G('f-mun').innerHTML='<option value="todos">Todo Bolívar</option>'+Object.entries(D.mun).map(([c,n])=>`<option value="${c}">${n}</option>`).join('');

// 1) lo que en un tablero real ya hace el código original: escribir tarjetas, lectura y gráficas
const grafica=echarts.init(G('g-barras'));
function barras(){grafica.setOption({grid:{left:8,right:8,top:16,bottom:4,containLabel:true},tooltip:{trigger:'axis',valueFormatter:num},xAxis:{type:'category',data:D.anios},yAxis:{type:'value',axisLabel:{formatter:num}},
 series:[{type:'bar',name:'Habitantes',data:D.anios.map(a=>({value:pob(mun,a),itemStyle:{color:a===anio?'#FC8900':'#6F95CF',borderRadius:[4,4,0,0]}}))}]})}
function textos(){const n=mun==='todos'?'Bolívar':D.mun[mun],v=cambio(mun,anio);G('t-pob').textContent=num(pob(mun,anio));G('t-anio').textContent=anio;G('t-var').textContent=v==null?'Sin dato':pct(v);
 G('lectura').innerHTML=`En ${anio}, el DANE proyecta <b>${num(pob(mun,anio))}</b> habitantes en ${n}.`;G('f-mun').value=mun}
function cambiar(){textos();barras();if(AZ)AZ.dibuja()}
G('f-mun').onchange=e=>{mun=e.target.value;cambiar()};textos();

// 2) la ficha: qué va en cada lugar
const fte='DANE, proyecciones de población';
AZ=ARMAZON({
 titulo:'Demografía', archivo:'ejemplo', terr:'municipio', terrs:'municipios', mapaAria:'Mapa de Bolívar por municipio', verTodo:'Ver todo Bolívar', acerca:.45,
 geo:D.geo.features.map(f=>({c:f.properties.cod_divipola,n:D.mun[f.properties.cod_divipola],g:f.geometry})), todo:{c:'todos',n:'Bolívar'},
 sel:()=>mun, elegir(c){mun=c;cambiar()}, reinicia(){mun='todos';cambiar()}, alAnio(a){anio=a;textos();barras()},
 filtros:[{nodo:'#f-mun',punto:' ',title:'Municipio'}],
 tarjetas:{nodo:'#tarjetas',inds:['pob','var'],ficha:(n,caja)=>caja(['Habitantes','Cambio en un año'][n],['Población proyectada por el DANE.','Variación de la población frente al año anterior.'][n]+`<div class="fte">${fte}</div>`)},
 inds:{
  pob:{n:'Habitantes',anios:D.anios,v:pob,f:num,raiz:1,fte},
  var:{n:'Cambio de la población en un año',anios:D.anios.slice(1),v:cambio,f:pct,fte,ref:{n:'Bolívar',v:a=>cambio('todos',a)}}},
 lectura:'#lectura',
 vistas:[{k:'pob',n:'Población',ind:'pob',
  izq:[{k:'barras',t:'Año por año',h:'#original [data-i=barras]',b:['#g-barras'],d:['#nota-barras','#fi-barras'],pinta:barras}],
  der:['evo','rank']}],
 notas:['#s-notas'],
 escenas:[{v:'pob',i:'pob',l:'barras',r:'rank'},{v:'pob',i:'var',l:'barras',r:'evo'}]});
window.AZ=AZ;
}
