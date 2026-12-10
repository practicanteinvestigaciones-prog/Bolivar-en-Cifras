/* Adaptación visual y de interacción; los cálculos originales se conservan. */
const KIT_CHARTS = new Set();
const KIT_PANEL = {evo:'tEvo',rank:'tRank',heat:'tDiv',cascada:'tDiv',precio:'tPrecio',abast:'tAbast',agro:'tAgro',agroEvo:'tAgroEvo'};
const KIT_LECTURA = {
  evo:'La variación anual compara cada mes con el mismo mes del año anterior; la línea discontinua es una tendencia calculada, no un pronóstico.',
  rank:'El puesto 1 corresponde a la inflación anual más alta. La mediana es la referencia central de las ciudades con dato.',
  heat:'La celda expresa variación anual, no cambio mensual. Los valores vacíos son ausencia de dato.',
  cascada:'Los aportes en puntos porcentuales se suman para explicar la inflación anual, con diferencias de redondeo.',
  precio:'Precio mayorista en pesos corrientes por kilogramo; el rango mensual no es un intervalo de confianza. La tendencia no es dato observado.',
  abast:'El abastecimiento corresponde al total de la plaza, sin separación por producto. Cada celda es un mes.',
  agro:'El área sembrada se expresa en hectáreas; el tamaño representa participación dentro del departamento.',
  agroEvo:'Compara hectáreas sembradas por grupo entre años. El filtro Año resalta un periodo y conserva la serie.',
  pec:'Cada especie tiene su propia escala. Sin dato no equivale a cero; el último censo puede estar incompleto.'
};
function textoKit(html) {
  const box=document.createElement('div'); box.innerHTML=String(html).replace(/<br\s*\/?\s*>/gi,'\n');
  return box.textContent.trim();
}
function periodoKit() { return S.tema==='agro' ? String(S.yb) : MES[S.m-1]+' '+S.y; }
function territorioKit() { return S.tema==='agro' ? D.deptos[S.dep] : S.tema==='baz' ? 'Bazurto, Cartagena' : nomC(S.c); }
function claveKit(id,texto) {
  const title=KIT_PANEL[id] || 'tPec', panel=$('panel-'+title);
  if(!panel)return;
  let box=panel.querySelector('.clave');
  if(!box){box=document.createElement('p');box.className='clave';box.setAttribute('role','status');box.setAttribute('aria-live','polite');panel.append(box);}
  BEC.actualizarClave(box,texto);
}
function crearGraficoKit(elemento) {
  const id=elemento.id, pec=id.startsWith('pe') && id!=='precio';
  const chart=pec ? echarts['init'](elemento,null,{renderer:'canvas'}) : BEC.grafico(elemento,{});
  if(!pec)KIT_CHARTS.add(chart);
  const set=chart.setOption.bind(chart);
  chart.setOption=(options,...args)=>{
    const initial=!chart.__kitDibujado;
    options={...options,...BEC.animacion(),textStyle:{fontFamily:BEC.FONT},animationDuration:initial?1000:700,animationDurationUpdate:700};
    if(id==='abast' && options.series)options.series.forEach(s=>{s.label={...s.label,show:innerWidth>700};});
    if(matchMedia('(prefers-reduced-motion: reduce)').matches)options.animation=false;
    const original=options.tooltip?.formatter;
    if(typeof original==='function')options.tooltip={...options.tooltip,confine:true,backgroundColor:'#FFF4E6',borderColor:BEC.C.acento,borderRadius:12,padding:0,
      formatter:params=>{
        const raw=textoKit(original(params)), key=pec?'pec':id;
        const title=KIT_PANEL[id] || 'tPec', heading=$('panel-'+title)?.querySelector('h2');
        const label=heading?.querySelector('button')?.textContent || heading?.textContent || id;
        const desc=heading?.querySelector('[role=tooltip]')?.textContent || '';
        const point=Array.isArray(params)?params[0]:params;
        let periodo=periodoKit();
        if(id==='evo'||id==='precio'){const i=point.dataIndex;periodo=MES[i%12]+' '+((id==='evo'?A0:D.p0)+Math.floor(i/12));}
        else if(id==='heat'&&Array.isArray(point.value))periodo=MES[point.value[0]%12]+' '+(A0+Math.floor(point.value[0]/12));
        else if(id==='abast'&&Array.isArray(point.value))periodo=MES[point.value[0]]+' '+(D.b0+point.value[1]);
        else if(id==='agroEvo'||pec)periodo=point.axisValueLabel||point.name||periodo;
        const interpretation=KIT_LECTURA[key] || '';
        claveKit(id,territorioKit()+' · '+raw+'. '+interpretation);
        return BEC.tooltip({titulo:label,periodo:String(periodo),valor:raw,descripcion:desc,interpretacion:interpretation});
      }};
    // Conservar la vista del tooltip entre actualizaciones evita callbacks
    // pendientes contra un nodo que ECharts ya destruyó con notMerge=true.
    if(args[0]===true && options.series){options.graphic=options.graphic??[];args[0]={notMerge:false,replaceMerge:['series','graphic']};}
    set(options,...args);chart.__kitDibujado=true;
  };
  elemento.tabIndex=0;elemento.setAttribute('role','application');
  elemento.setAttribute('aria-description','Flechas para consultar datos, Inicio y Fin para los extremos, '+(['rank','evo','heat','abast','agroEvo'].includes(id)?'Enter para seleccionar, ':'')+'Escape para cerrar. Descarga el detalle en CSV.');
  let selected=0;
  elemento.addEventListener('keydown',e=>{
    if(e.key==='Escape'){chart.dispatchAction({type:'hideTip'});return;}
    if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Home','End','Enter'].includes(e.key))return;
    const opt=chart.getOption(), series=opt.series||[];
    let si=series.findIndex(s=>['ciudad','Promedio','v'].includes(s.name));
    if(si<0)si=series.findIndex(s=>!s.silent && s.data?.length);
    if(si<0)return;
    const entries=series[si].data;if(!entries?.length)return;
    e.preventDefault();
    selected=e.key==='Home'?0:e.key==='End'?entries.length-1:e.key==='ArrowLeft'||e.key==='ArrowUp'?(selected+entries.length-1)%entries.length:e.key==='Enter'?selected:(selected+1)%entries.length;
    const row=entries[selected],value=row?.value??row;
    if(e.key==='Enter') {
      if(id==='rank' && chart.__orden?.[selected]){S.c=chart.__orden[selected][0];render();}
      else if(id==='evo' && selected<NM){S.y=A0+Math.floor(selected/12);S.m=selected%12+1;render();}
      else if(id==='heat' && Array.isArray(value)){S.y=A0+Math.floor(value[0]/12);S.m=value[0]%12+1;render();}
      else if(id==='abast' && Array.isArray(value)){S.y=D.b0+value[1];S.m=value[0]+1;render();}
      else if(id==='agroEvo'){S.yb=+opt.xAxis[0].data[selected];render();}
      return;
    }
    chart.dispatchAction({type:'showTip',seriesIndex:si,dataIndex:selected});
  });
  return chart;
}

function filasCsvKit() {
  const out=[];
  const put=(vista,territorio,periodo,indicador,valor,unidad,dim='',codigo='',tipo='Observación',municipio='')=>out.push([vista,territorio,periodo,dim,codigo,municipio,indicador,valor,unidad,tipo]);
  const copy=(k,vista,territorio,dimensionCols,measures,periodOf)=>{
    const result=datos(k);if(!result)return;
    for(const row of result[2])for(const [col,indicador,unidad] of measures){
      const value=row[col];if(value==='')continue;
      put(vista,territorio,periodOf(row),indicador,value,unidad,dimensionCols.map(i=>row[i]??'').join(' · '),'',/Tendencia/.test(indicador)?'Tendencia calculada; no es dato':'Observación');
    }
  };
  if(S.tema==='ipc'){
    copy('evo','Serie histórica IPC',nomC(S.c),[],[[1,'Inflación anual','%'],[2,'Mínimo ciudades','%'],[3,'Máximo ciudades','%'],[4,'Tendencia IPC','%']],r=>r[0]);
    const ranks=ranking(S.y,S.m);
    D.ciudades.forEach((c,i)=>{put('Comparación de ciudades',c[1],periodoKit(),'Inflación anual',ipc(i,S.y,S.m),'%','',c[0]);put('Comparación de ciudades',c[1],periodoKit(),'Puesto entre ciudades',ranks.r[i]??null,'puesto','',c[0]);});
    for(let d=0;d<D.divisiones.length;d++)for(let i=0;i<NM;i++){
      const period=(A0+Math.floor(i/12))+'-'+String(i%12+1).padStart(2,'0');
      put('Divisiones históricas',nomC(S.c),period,'Variación anual',D.var[S.c][d][i]??null,'%',DIVN[d],DIVC[d]);
      put('Divisiones históricas',nomC(S.c),period,'Contribución',D.con[S.c][d][i]??null,'pp',DIVN[d],DIVC[d]);
    }
  }else if(S.tema==='baz'){
    const product=D.articulos.find(a=>a[0]===S.prod)?.[1]||'';
    const r=datos('precio');
    if(r)for(const row of r[2])for(const [col,name]of [[1,'Promedio'],[2,'Mínimo'],[3,'Máximo'],[4,'Tendencia de precio']]){
      if(row[col]==='')continue;
      put('Serie histórica de precios','Bazurto, Cartagena',row[0],name,row[col],'COP/kg',product,String(S.prod),col===4?'Tendencia calculada; no es dato':'Observación');
    }
    copy('abast','Abastecimiento histórico','Bazurto, Cartagena',[],[[2,'Abastecimiento total de la plaza','t']],r=>r[0]+'-'+String(MES.indexOf(r[1])+1).padStart(2,'0'));
  }else{
    const territory=D.deptos[S.dep];
    for(const [year,mun,crop,sem,cos,prod]of D.agro){if(year!==S.yb||!mun.startsWith(S.dep))continue;
      const [name,group]=D.cultivos[crop]||[String(crop),''];
      for(const [metric,value,unit]of [['Área sembrada',sem,'ha'],['Área cosechada',cos,'ha'],['Producción',prod,'t']])put('Detalle agrícola del año',territory,year,metric,value,unit,group+' · '+name,String(crop),'Observación',mun);
    }
    copy('agro','Resumen agrícola por cultivo',territory,[0,1],[[2,'Área sembrada','ha'],[3,'Área cosechada','ha'],[4,'Producción','t'],[5,'Rendimiento','t/ha']],()=>S.yb);
    copy('agroEvo','Serie histórica agrícola',territory,[1],[[2,'Área sembrada','ha']],r=>r[0]);
    for(const [year,mun,species,value]of D.pecuario){if(!mun.startsWith(S.dep))continue;put('Detalle pecuario histórico',territory,year,'Inventario pecuario',value,'cabezas',D.especies[species],String(species),'Observación',mun);}
  }
  return out;
}
function descargarKit(){descargarCSV('costo_de_vida_'+S.tema,['Vista','Territorio','Periodo','Clasificación','Código','Código municipio','Indicador','Valor','Unidad','Tipo de dato'],filasCsvKit());}
$('descargarKit').onclick=descargarKit;
const renderOriginalKit=render;
render=function(){
  for(const chart of [...KIT_CHARTS,...pecCharts])if(!chart.isDisposed())chart.dispatchAction({type:'hideTip'});
  renderOriginalKit();
  for(const el of document.querySelectorAll('.kpis .v:not(.na)')){
    const node=el.firstChild;
    if(node?.nodeType!==Node.TEXT_NODE)continue;
    const match=node.textContent.match(/^(\s*[$]?\s*[+−±-]?)([\d.,]+)(\s*)$/);
    if(!match)continue;
    const number=Number(match[2].replace(/\./g,'').replace(',','.'));
    if(!Number.isFinite(number))continue;
    const decimals=match[2].includes(',')?match[2].split(',')[1].length:0;
    const span=document.createElement('span');node.replaceWith(span);
    BEC.cuenta(span,number,v=>match[1]+miles(v,decimals)+match[3]);
  }
  $('territorioKit').textContent=territorioKit();
  document.querySelector('.tablero-bec').dataset.vista=S.tema;
  for(const el of document.querySelectorAll('.panel [role=application]'))el.setAttribute('aria-label',(el.getAttribute('aria-label') || 'Inventario de '+(el.closest('.mini')?.querySelector('h3')?.textContent || 'ganado')).replace('Las cifras están en la tabla de abajo.','Consulta el detalle mediante Descargar CSV.'));
  const active=S.tema==='ipc'?['evo','rank',S.dv==='info'?'cascada':S.dv==='casc'?'cascada':'heat']:S.tema==='baz'?['precio','abast']:['agro','agroEvo','pec'];
  for(const id of active){
    let value='';
    if(id==='evo')value='Inflación anual de '+nomC(S.c)+': '+pct(ipc(S.c,S.y,S.m))+'.';
    else if(id==='rank'){const r=ranking(S.y,S.m);value=esAgregado(S.c)?'El agregado Otras áreas urbanas se excluye del ranking.':nomC(S.c)+' ocupa el puesto '+(r.r[S.c]??'sin dato')+' de '+r.n+' ciudades.';}
    else if(id==='cascada'||id==='heat'){const t=topDivision(S.c,S.y,S.m);value=t?'El grupo con mayor aporte es '+DIVN[t[0]]+': '+pp(t[1])+'.':'No hay aportes por división para este periodo.';}
    else if(id==='precio'){const v=D.precios[S.prod][0][(S.y-D.p0)*12+S.m-1];value='Precio promedio de '+D.articulos.find(a=>a[0]===S.prod)?.[1]+': '+(v==null?'sin dato':'$ '+miles(v)+'/kg')+'.';}
    else if(id==='abast'){const v=abast(S.y,S.m);value='Abastecimiento total: '+(v==null?'sin dato':miles(v)+' t')+'.';}
    else if(id==='agro'){const r=agroResumen(S.dep,S.yb);value=r.filas?'Área sembrada: '+miles(r.sem)+' ha.':'Sin cultivos registrados para este año.';}
    else if(id==='agroEvo')value='Se destaca el año '+S.yb+' dentro de la serie histórica del departamento.';
    else value='El detalle conserva las especies y los años disponibles del departamento.';
    claveKit(id,territorioKit()+' · '+periodoKit()+'. '+value+' '+KIT_LECTURA[id]);
  }
};
matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change',()=>render());
