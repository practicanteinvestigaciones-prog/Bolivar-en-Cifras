/* Solo demostración. Reemplazar estas series por datos reales del siguiente tablero. */
addEventListener('DOMContentLoaded',()=>{
  BEC.init();let variante=false;
  function graficos(){
    const common={tooltip:{trigger:'axis'},grid:{left:30,right:28,top:40,bottom:30,containLabel:true}};
    BEC.grafico('g-barras',{...common,title:{text:'Distribución ilustrativa',textStyle:{fontSize:13,color:BEC.C.brand}},
      xAxis:{type:'value',splitLine:{lineStyle:{color:BEC.C.linea}}},yAxis:{type:'category',data:['Grupo A','Grupo B','Grupo C','Grupo D'],axisLine:{show:false},axisTick:{show:false}},
      series:[{type:'bar',data:variante?[46,72,54,35]:[38,65,49,26],barMaxWidth:28,itemStyle:{color:BEC.C.brand,borderRadius:[0,5,5,0]},label:{show:true,position:'right',color:BEC.C.brand}}]});
    BEC.grafico('g-linea',{...common,title:{text:'Evolución ilustrativa',textStyle:{fontSize:13,color:BEC.C.brand}},
      xAxis:{type:'category',data:['Periodo 1','Periodo 2','Periodo 3','Periodo 4'],axisLabel:{color:BEC.C.gris},axisLine:{lineStyle:{color:BEC.C.linea}}},
      yAxis:{type:'value',splitLine:{lineStyle:{color:BEC.C.linea}}},series:[{type:'line',data:variante?[28,52,44,68]:[24,36,48,57],symbolSize:8,lineStyle:{width:3,color:BEC.C.acento},itemStyle:{color:BEC.C.acento},areaStyle:{color:'rgba(252,137,0,.09)'}}]});
  }
  function actualizar(){variante=!variante;
    document.querySelectorAll('[data-meta]').forEach(el=>BEC.cuenta(el,Number(el.dataset.meta)*(variante?1.1:1)));
    BEC.cuenta(document.getElementById('contador'),variante?1280:920);
    BEC.puntos(document.getElementById('puntos'),12,variante?4:2);
    BEC.actualizarClave(document.getElementById('clave-demo'),variante?'Ejemplo actualizado: el contenido cambia y la identidad visual permanece.':'Segundo estado ilustrativo: mismo diseño, otros valores.');graficos();
  }
  document.getElementById('animar').addEventListener('click',actualizar);
  document.getElementById('repetir').addEventListener('click',actualizar);
  document.getElementById('restablecerFiltros').addEventListener('click',()=>{
    document.getElementById('territorio').selectedIndex=0;document.getElementById('periodo').selectedIndex=0;
    document.getElementById('h-dpto').textContent=document.getElementById('territorio').value;actualizar();
  });
  document.getElementById('descargarCsv').addEventListener('click',()=>{
    const q=x=>'"'+String(x).replaceAll('"','""')+'"';
    const filas=[['Indicador','Territorio','Periodo','Valor','Unidad'],...Array.from(document.querySelectorAll('.tarjeta'),c=>[
      c.querySelector('.et')?.textContent.trim()||'',document.getElementById('territorio').value,document.getElementById('periodo').value,
      c.querySelector('.v')?.textContent.trim()||'',c.querySelector('.p')?.textContent.trim()||''
    ])];
    const blob=new Blob(['\ufeff'+filas.map(f=>f.map(q).join(';')).join('\r\n')],{type:'text/csv;charset=utf-8'});
    const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='ejemplo-kit-datos-ficticios.csv';a.click();URL.revokeObjectURL(a.href);
  });
  document.getElementById('periodo').addEventListener('change',actualizar);
  document.getElementById('territorio').addEventListener('change',e=>document.getElementById('h-dpto').textContent=e.target.value);
  document.querySelectorAll('.pestanas button').forEach(b=>b.addEventListener('click',()=>{
    b.parentElement.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
  }));
  document.getElementById('graficos').addEventListener('bec:visible',graficos);
  actualizar();
});
