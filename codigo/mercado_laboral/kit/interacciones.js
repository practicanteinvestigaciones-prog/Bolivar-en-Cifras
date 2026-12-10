// CSV completo: diferencia la selección de las comparaciones históricas.
function csvSeleccion() {
  const {d,a,s}=st(), filas=[];
  const add=(vista,periodo,sexo,dimension,grupo,indicador,valor,unidad,li,ls,cv,calidad,n,extra={})=>filas.push({vista,cod_divipola:d,departamento:nomD(d),periodo,sexo,dimension,grupo,indicador,valor,unidad,li_ic95:li,ls_ic95:ls,cv_pct:cv,calidad,n,...extra});
  const unidad=i=>i==='Mediana_ingreso_real'?'COP de 2025':['PET','FT','OCU','DES','FFT'].includes(i)?'personas':'%';
  for(const r of D.indicadores.filter(r=>r.d===d&&r.s===s))
    add(r.a===a?'Selección':'Serie histórica',r.a,r.s,'indicador',r.i,NOMIND[r.i]||r.i,r.est,unidad(r.i),r.li,r.ls,r.cv,r.calidad,null,{cambio_vs_anterior:r.cambio,cambio_significativo:r.sig});
  for(const r of D.indicadores.filter(r=>r.d!==d&&r.a===a&&r.s===s))
    add('Comparación departamental',r.a,r.s,'indicador',r.i,NOMIND[r.i]||r.i,r.est,unidad(r.i),r.li,r.ls,r.cv,r.calidad,null,{cod_divipola:r.d,departamento:nomD(r.d)});
  for(const r of D.sankey.filter(r=>r.d===d&&r.s===s&&(r.a===a||r.a===anios[0]))) {
    const v=r.a===a?'Composición seleccionada':'Composición de referencia';
    add(v,r.a,r.s,'origen → destino',r.o+' → '+r.t,'Composición',r.v,'por 100 personas',null,null,null,r.calidad,null);
    add(v,r.a,r.s,'origen → destino',r.o+' → '+r.t,'Población',r.p,'personas',null,null,null,r.calidad,null);
  }
  // Estos módulos usan ambos sexos, independientemente del selector general.
  const aR=D.retrato_anios.includes(a)?a:D.retrato_anios.filter(x=>x<=a).at(-1)||D.retrato_anios[0];
  for(const r of D.retrato.filter(r=>r.d===d&&r.a===aR)) {
    add('Retrato informal',r.a,'total',r.c,r.g,'Proporción informal',r.v,'%',r.li,r.ls,null,r.cal,null);
    add('Retrato informal',r.a,'total',r.c,r.g,'Participación en informales',r.part,'%',null,null,null,r.cal,null);
  }
  for(const r of D.ramas.filter(r=>r.d===d)) {
    add(r.a===a?'Ramas seleccionadas':'Ramas históricas',r.a,'total','rama',r.r,'Participación de ocupados',r.pct,'%',null,null,r.cv,r.cal,null);
    add(r.a===a?'Ramas seleccionadas':'Ramas históricas',r.a,'total','rama',r.r,'Ocupados',r.ocu,'personas',null,null,r.cv,r.cal,null);
  }
  for(const r of D.turismo_grupos.filter(r=>r.d===d&&r.a===a)) add('Actividades características del turismo',r.a,'total','grupo',r.g,'Participación',r.pct,'%',null,null,null,r.cal,null);
  for(const r of D.ingreso.filter(r=>r.d===d&&r.a===a)) add('Ingreso por grupo',r.a,'total',r.c,r.g,'Ingreso mediano',r.v,'COP de 2025',null,null,r.cv,r.cal,r.n);
  for(const r of D.calc.filter(r=>r.d===d)) add('Perfiles calculadora','2024–2025',r.s,'perfil',[r.e,r.u,r.f].join(' / '),'Ingreso mediano',r.ok?r.v:null,'COP de 2025',r.ok?r.li:null,r.ok?r.ls:null,null,r.ok?'publicable':'no publicar',r.n,{edad:r.e,educacion:r.u,formalidad:r.f});
  const campos=[...new Set(filas.flatMap(r=>Object.keys(r)))];
  const q=v=>{if(v==null)return ''; const t=typeof v==='number'?String(v).replace('.',','):String(v);return '"'+t.replace(/"/g,'""')+'"';};
  const texto='\ufeff'+[campos.map(q).join(';'),...filas.map(r=>campos.map(k=>q(r[k])).join(';'))].join('\r\n');
  const url=URL.createObjectURL(new Blob([texto],{type:'text/csv;charset=utf-8'}));
  const el=document.createElement('a');el.href=url;el.download=`mercado_laboral_${d}_${a}_${s}.csv`;el.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
$('bec-csv').addEventListener('click',csvSeleccion);
$('bec-reset').addEventListener('click',()=>{
  $('f-dpto').value='13';$('f-anio').value=anios.at(-1);$('f-sexo').value='total';
  for(const [id,k] of [['p-sk','sankey'],['p-evol','TD'],['p-ingreso','formalidad']]) {
    const b=$(id).querySelector(`[data-k="${k}"]`)||$(id).querySelector('button');if(b)b.click();
  }
  $('c-sexo').value='mujer';$('c-edad').value='29-45';$('c-edu').value='Secundaria y media';$('c-form').value='Formal';mapZoom=false;
  $('det-tur').open=false;todo();guardaURL();
});

// Aplicar el tratamiento del kit también a los tooltips originales.
for(const [id,c] of Object.entries(charts)) {
  const original=c.setOption.bind(c);
  c.setOption=(o,...r)=>{
    if(o.tooltip)o.tooltip={...o.tooltip,confine:true,backgroundColor:'#FFF4E6',borderColor:'#FC8900',borderWidth:1,padding:10,textStyle:{fontFamily:FONT,color:'#2D2727',fontSize:12},extraCssText:'max-width:300px;white-space:normal;box-shadow:0 10px 26px #0b37772e'};
    return original(o,...r);
  };
}
// El contenedor nunca conserva un ancho mínimo impuesto por el canvas anterior.
new ResizeObserver(()=>{for(const c of Object.values(charts))c.resize();}).observe($('principal'));
matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change',e=>{
  QUIETO=e.matches;ANIM={...ANIM,animation:!QUIETO};
  if(QUIETO)document.querySelectorAll('.revela').forEach(x=>x.classList.add('visto'));
  document.querySelectorAll('.paisaje .capa').forEach(x=>x.style.transform='none');todo();
});
todo();
