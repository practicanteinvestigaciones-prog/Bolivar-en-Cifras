// Contrato BEC para el tablero financiero: CSV, selección, ayudas y controles.
function filasCSVFinanzas() {
  const out = [['Vista','Territorio','Año','Trimestre','Periodo','Código','Cuenta','Sección','Indicador','Valor','Unidad','Tipo de dato','Nota']];
  const {y,q,sec}=S, names=new Map(D.codigos.map((c,i)=>[i,[c,D.nombres[i]]]));
  const add=(vista,yy,qq,codigo,cuenta,seccion,indicador,valor,tipo,nota)=>out.push([vista,'Departamento de Bolívar',yy,`T${qq}`,per(yy,qq),codigo,cuenta,seccion,indicador,valor,'pesos corrientes',tipo,nota]);
  // Detalle de cuentas al corte filtrado. Los ingresos permanecen departamentales.
  D.filas.forEach(([i,s,yy,qq,v])=>{
    if(yy!==y||qq>q||(s>=0&&sec!==null&&s!==sec))return;
    const [code,name]=names.get(i)||['',''];
    add('Detalle del corte',yy,qq,code,name,s<0?'No aplica (ingreso departamental)':D.secciones[s],s<0?'Recaudo':'Pagos',v,'Observado',s<0?'Recaudo agregado por cuenta; no está desagregado por sección.':'Pagos acumulados por cuenta y sección presupuestal.');
  });
  // La serie de ritmo muestra los cortes históricos completos aunque el filtro de año
  // seleccione un periodo concreto. Se etiqueta como vista para evitar sumar universos.
  D.disponibles.forEach(([yy,qq])=>{
    for(const code of ['1','2']){
      const sections=code==='1'?[null]:(sec===null?D.secciones.map((_,i)=>i):[sec]);
      for(const s of sections){const v=V(code,yy,qq,s);if(v===null)continue;
        add('Ritmo anual · acumulado',yy,qq,code,code==='1'?'Ingresos':'Gastos',s===null?'Total departamental':D.secciones[s],code==='1'?'Recaudo acumulado':'Pagos acumulados',v,'Observado','Serie histórica completa disponible en el gráfico; no limitada al año seleccionado.');
        const prior=qq===1?null:V(code,yy,qq-1,s),flow=qq===1?v:(prior===null?null:v-prior);
        add('Flujo trimestral derivado',yy,qq,code,code==='1'?'Ingresos':'Gastos',s===null?'Total departamental':D.secciones[s],code==='1'?'Recaudo trimestral':'Pagos trimestrales',flow,'Derivado','Diferencia entre acumulados consecutivos; T1 es el acumulado a marzo. Los faltantes no se sustituyen por cero y los negativos se conservan.');
      }
    }
  });
  const p=chR&&chR.__pr;
  if(p){const code=S.ritmo==='ing'?'1':'2',s=code==='1'?null:sec;
    p.puntos.forEach((v,i)=>{if(i+1<=p.qm||v===null)return;add('Ritmo anual · proyección propia',y,i+1,code,code==='1'?'Ingresos':'Gastos',s===null?'Total departamental':D.secciones[s],code==='1'?'Recaudo acumulado proyectado':'Pagos acumulados proyectados',v,'Estimación propia','Cálculo propio con el avance estacional promedio de años completos; no es un pronóstico oficial.');});
    if(p.bajo!=null&&p.alto!=null){add('Ritmo anual · rango de proyección',y,4,code,code==='1'?'Ingresos':'Gastos',s===null?'Total departamental':D.secciones[s],'Límite inferior',p.bajo,'Estimación propia','Rango estacional calculado con años de referencia; no es un intervalo oficial.');add('Ritmo anual · rango de proyección',y,4,code,code==='1'?'Ingresos':'Gastos',s===null?'Total departamental':D.secciones[s],'Límite superior',p.alto,'Estimación propia','Rango estacional calculado con años de referencia; no es un intervalo oficial.');}
  }
  const quote=v=>'"'+String(v??'').replace(/"/g,'""')+'"';
  return '\ufeff'+out.map(r=>r.map(quote).join(';')).join('\r\n');
}

document.getElementById('bec-csv').addEventListener('click',()=>{
  const blob=new Blob([filasCSVFinanzas()],{type:'text/csv;charset=utf-8'}),url=URL.createObjectURL(blob),a=document.createElement('a');
  a.href=url;a.download=`finanzas_publicas_${S.y}_T${S.q}.csv`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});
document.getElementById('bec-reset').addEventListener('click',restablecer);

const idsClaves=[['sankey','clave-sankey'],['treemap','clave-tree'],['ritmo','clave-ritmo'],['heat','clave-heat']];
function actualizarClavesFinanzas(){
  const periodo=per(S.y,S.q)+(parcial(S.y,S.q)?' (año parcial)':''),fmt=v=>v==null?'sin dato':'$ '+new Intl.NumberFormat('es-CO',{maximumFractionDigits:0}).format(v)+' pesos corrientes';
  const ingreso=V('1',S.y,S.q),gasto=V('2',S.y,S.q,S.sec),sec=S.sec===null?'todas las secciones':D.secciones[S.sec];
  const textos={
    sankey:`Al corte ${periodo}, el recaudo departamental es ${fmt(ingreso)} y los pagos ${fmt(gasto)} para ${sec}. Los ingresos no se desagregan por sección.`,
    treemap:`Composición de ${S.tree==='ing'?'recaudo':'pagos'} a ${periodo}; el tamaño muestra el monto acumulado de cada cuenta.`,
    ritmo:`Serie acumulada por trimestre. El año ${ULT_Y} está incompleto; el cierre estimado y su rango son cálculos propios, no un pronóstico oficial.`,
    heat:'Flujo trimestral calculado como diferencia entre acumulados consecutivos. Se conservan los valores negativos que resultan de correcciones en la fuente.'
  };
  for(const [chart,id] of idsClaves)BEC.actualizarClave(document.getElementById(id),textos[chart]);
}

function instalarAccesibilidadFinanzas(){
  for(const [id,key] of idsClaves){
    const el=document.getElementById(id),chart=echarts.getInstanceByDom(el);if(!el||!chart)continue;
    el.tabIndex=0;el.setAttribute('aria-describedby',key);el.setAttribute('aria-keyshortcuts','ArrowLeft ArrowRight Home End');
    chart.on('mouseover',p=>{const name=p.name||p.seriesName;if(!name)return;const value=typeof p.value==='number'?' · $ '+new Intl.NumberFormat('es-CO',{maximumFractionDigits:0}).format(p.value)+' pesos corrientes':'';BEC.actualizarClave(document.getElementById(key),`${name} · ${per(S.y,S.q)}${value}. Selección vigente: ${S.sec===null?'todas las secciones':D.secciones[S.sec]}.`);});
    chart.on('globalout',actualizarClavesFinanzas);
    el.addEventListener('keydown',e=>{if(!['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return;const s=chart.getOption().series?.[0],data=s?.data||[];if(!data.length)return;e.preventDefault();let n=Number(el.dataset.focusIndex||0);n=e.key==='Home'?0:e.key==='End'?data.length-1:e.key==='ArrowRight'?(n+1)%data.length:(n+data.length-1)%data.length;el.dataset.focusIndex=n;chart.dispatchAction({type:'showTip',seriesIndex:0,dataIndex:n});const d=data[n],name=d?.name||s?.name||'Elemento del gráfico',value=typeof d?.value==='number'?' · $ '+new Intl.NumberFormat('es-CO',{maximumFractionDigits:0}).format(d.value)+' pesos corrientes':'';BEC.actualizarClave(document.getElementById(key),`${name} · ${per(S.y,S.q)}${value}. Usa los filtros para modificar el periodo y la sección.`);});
  }
}

// Conservar los tooltips y acciones de ECharts, aplicando formato y tiempos del kit.
function adaptarEstiloGraficosFinanzas(){
  for(const chart of [chS,chM,chR,chH])if(chart&&!chart.__becEstilo){
    const original=chart.setOption.bind(chart);chart.setOption=(o,...args)=>{
      const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
      const next={...o,textStyle:{fontFamily:'IBM Plex Sans, sans-serif',...(o.textStyle||{})},animation:reduce?false:(o.animation??true),animationDuration:o.animationDuration??1000,animationDurationUpdate:reduce?0:700,animationEasing:'cubicOut',animationEasingUpdate:'cubicInOut'};
      if(o.tooltip)next.tooltip={...o.tooltip,confine:true,backgroundColor:'#FFF4E6',borderColor:'#FC8900',borderWidth:1,padding:10,textStyle:{fontFamily:'IBM Plex Sans, sans-serif',color:'#2D2727',fontSize:12},extraCssText:'max-width:300px;white-space:normal;box-shadow:0 10px 26px #0b37772e'};
      return original(next,...args);
    };chart.__becEstilo=true;
  }
}
function actualizarInterfazFinanzas(){actualizarClavesFinanzas();adaptarEstiloGraficosFinanzas();instalarAccesibilidadFinanzas();}
const renderOriginalFinanzas=render;
render=function(){renderOriginalFinanzas();actualizarInterfazFinanzas();};
document.addEventListener('click',e=>{if(e.target.closest('.tab'))setTimeout(actualizarInterfazFinanzas,30);});
BEC.init();actualizarInterfazFinanzas();
matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change',()=>{document.querySelectorAll('.revela').forEach(e=>e.classList.add('visto'));actualizarInterfazFinanzas();});
