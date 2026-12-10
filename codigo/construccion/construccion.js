(() => {
  'use strict';
  const D = window.CONSTRUCCION_DATA || {};
  const C = BEC.C;
  const MONTHS = ['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre'];
  const tabs = ['licencias','costos','edificaciones'];
  const defaults = {
    licencias:{year:'2025',municipality:'Todos',stratum:'Todos',destination:'Todos',modality:'Todas',vis:'Todos'},
    costos:{year:'2025',month:'12',domain:'Cartagena AU*',group:'Todos'},
    edificaciones:{year:'2025',municipality:'Todos',stratum:'Todos',destination:'Todos',state:'Todos'}
  };
  const state = structuredClone(defaults);
  let active = 'licencias';
  const charts = new Map();
  const money = (n,d=0) => Number(n||0).toLocaleString('es-CO',{minimumFractionDigits:d,maximumFractionDigits:d});
  const value = n => Number.isFinite(Number(n)) ? Number(n) : 0;
  const unique = (rows,key) => [...new Set(rows.map(r=>r[key]).filter(Boolean))].sort((a,b)=>a.localeCompare(b,'es'));
  const yearList = rows => [...new Set(rows.map(r=>String(r.year)))].sort((a,b)=>Number(b)-Number(a));
  const setFilterOptions = (key,values,selected,placeholder='Todos') => {
    const select=document.getElementById(`filter-${key}`);if(!select)return;
    const list=values.map(v=>String(v));
    if(!list.includes(String(selected))) selected=list[0]||'';
    select.innerHTML='';
    for(const v of list){const o=document.createElement('option');o.value=v;o.textContent=v==='Todos'?placeholder:v;select.append(o);}
    select.value=String(selected);
    state[active][key]=String(selected);
  };
  function buildFilters(){
    const box=document.getElementById('dynamicFilters');box.replaceChildren();
    const make=(key,label,opts,placeholder='Todos')=>{
      const wrap=document.createElement('label');wrap.append(document.createTextNode(label));
      const select=document.createElement('select');select.id=`filter-${key}`;select.setAttribute('aria-label',label);
      for(const opt of opts){const o=document.createElement('option');o.value=String(opt);o.textContent=opt==='Todos'?placeholder:String(opt);select.append(o);}
      select.value=state[active][key] ?? String(opts[0] ?? '');
      select.addEventListener('change',()=>{state[active][key]=select.value;render();});
      wrap.append(select);box.append(wrap);
    };
    if(active==='licencias'){
      make('year', 'Año', yearList(D.licenses)); make('municipality','Municipio',['Todos',...unique(D.licenses,'municipality')]);
      make('stratum','Estrato',['Todos',...unique(D.licenses,'stratum')]); make('destination','Destino',['Todos',...unique(D.licenses,'destination')]);
      make('modality','Modalidad',['Todas',...unique(D.licenses,'modality')]); make('vis','VIS / No VIS',['Todos',...unique(D.licenses,'vis')]);
      document.getElementById('filterHelp').textContent='ELIC no registra estado de obra; se ofrecen modalidad y clasificación VIS/No VIS.';
    } else if(active==='costos'){
      make('year','Hasta año',yearList(D.index));
      const yr=Number(state.costos.year);
      const months=[...new Set(D.index.filter(r=>r.year===yr).map(r=>String(r.month)))].sort((a,b)=>Number(a)-Number(b));
      const monthOpts=months.map(m=>`${m.padStart(2,'0')} · ${MONTHS[Number(m)-1]}`);
      const monthWrap=document.createElement('label');monthWrap.append(document.createTextNode('Mes'));const ms=document.createElement('select');ms.id='filter-month';ms.setAttribute('aria-label','Mes');
      months.forEach(m=>{const o=document.createElement('option');o.value=m;o.textContent=MONTHS[Number(m)-1];ms.append(o);});
      if(!months.includes(String(state.costos.month)))state.costos.month=months.at(-1)||'1';ms.value=state.costos.month;
      ms.addEventListener('change',()=>{state.costos.month=ms.value;render();});monthWrap.append(ms);box.append(monthWrap);
      make('domain','Dominio geográfico',unique(D.index,'domain'));
      make('group','Grupo de costos',['Todos',...unique(D.costDetails,'group')]);
      document.getElementById('filterHelp').textContent='El mes define los desgloses por grupo e insumo; la serie mensual llega hasta ese corte. “Hasta año” conserva la serie histórica.';
    } else {
      make('year','Año',yearList(D.buildings)); make('municipality','Municipio',['Todos',...unique(D.buildings,'municipality')]);
      make('stratum','Estrato',['Todos',...unique(D.buildings,'stratum')]); make('state','Estado de obra',['Todos',...unique(D.buildings,'state')]);
      make('destination','Destino',['Todos',...unique(D.buildings,'destination')]);
      document.getElementById('filterHelp').textContent='El CEED cubre tres municipios y toma el IV trimestre como corte anual. “Área en proceso” fija el estado en Proceso.';
    }
  }
  function filterRows(rows,keys,skip=[]){
    return rows.filter(r=>keys.every(k=>skip.includes(k)||state[active][k]==='Todos'||state[active][k]==='Todas'||String(r[k])===String(state[active][k])));
  }
  const selectedYear = () => Number(state[active].year);
  function setKpis(id,items){
    const el=document.getElementById(id);el.innerHTML=items.map(x=>`<article class="tarjeta"><div class="et">${x.label}</div><div class="v ${x.small?'metric-small':''}">${x.val}</div><div class="p">${x.note}</div></article>`).join('');
  }
  function putChart(id,option){
    const el=document.getElementById(id);if(!el)return;
    let chart=charts.get(id);if(!chart){chart=BEC.grafico(el,option);charts.set(id,chart);}else chart.setOption(option,true);
  }
  const baseAxis={axisLine:{lineStyle:{color:'#DDE3EC'}},axisTick:{show:false},axisLabel:{color:'#66728A',fontSize:11},splitLine:{lineStyle:{color:'#EDF0F5'}}};
  const tip=(name,period,val,unit,desc,interpret)=>BEC.tooltip({titulo:name,periodo:period,valor:val,unidad:unit,definicion:desc,descripcion:desc,interpretacion:interpret,fuente:'DANE · '+(active==='licencias'?'ELIC':active==='costos'?'ICOCED':'CEED')});
  const bySum=(rows,key,metric)=>{const m=new Map();for(const r of rows)m.set(r[key],(m.get(r[key])||0)+value(r[metric]));return [...m].map(([name,val])=>({name,val})).sort((a,b)=>b.val-a.val);};
  function renderLicenses(){
    const y=selectedYear();const rows=filterRows(D.licenses,['year','municipality','stratum','destination','modality','vis']);
    const area=rows.reduce((s,r)=>s+value(r.area_m2),0),units=rows.reduce((s,r)=>s+value(r.housing_units),0),lic=rows.reduce((s,r)=>s+value(r.licenses),0);
    setKpis('kpisLicencias',[{label:'Área aprobada',val:money(area),note:`m² · ${y}${y===2026?' · corte parcial':''}`},{label:'Unidades de vivienda',val:money(units),note:`unidades · ${y}`},{label:'Licencias aprobadas',val:money(lic),note:`licencias · ${y}`}]);
    const warning=document.getElementById('partialWarning');warning.hidden=y!==2026;warning.textContent='ELIC 2026 tiene menos registros que años completos. La tabla procesada no conserva el mes del último corte; interpreta este valor como parcial y confirma el periodo de publicación en el anexo DANE.';
    const destinations=bySum(rows,'destination','area_m2').slice(0,15).reverse();
    putChart('chartLicArea',{grid:{left:130,right:25,top:22,bottom:30},tooltip:{trigger:'axis',formatter:p=>tip(p[0].name,y,money(p[0].value),'m²','Área aprobada para construcción.','La clasificación por destino permite comparar los usos con mayor superficie aprobada.')},xAxis:{type:'value',...baseAxis,axisLabel:{...baseAxis.axisLabel,formatter:v=>money(v/1000,0)+' mil'}},yAxis:{type:'category',data:destinations.map(x=>x.name),axisLabel:{...baseAxis.axisLabel,width:118,overflow:'truncate'}},series:[{type:'bar',data:destinations.map(x=>x.val),barMaxWidth:25,itemStyle:{color:C.brand,borderRadius:[0,5,5,0]},label:{show:true,position:'right',color:C.gris,fontSize:10,formatter:p=>money(p.value)} }]});
    BEC.actualizarClave(document.getElementById('keyLicArea'),`En ${y}, el área aprobada suma ${money(area)} m² para la selección. El gráfico muestra los destinos con mayor área.`);
    const housing=rows.filter(r=>r.destination.toLocaleLowerCase('es')==='vivienda');
    const vis=bySum(housing,'vis','housing_units').reverse();
    putChart('chartLicVivienda',{grid:{left:105,right:22,top:24,bottom:30},tooltip:{trigger:'axis',formatter:p=>tip(p[0].name,y,money(p[0].value),'unidades','Unidades de vivienda aprobadas según clasificación VIS.','La fuente separa VIP, VIS, No VIS y los registros sin clasificación VIS aplicable.')},xAxis:{type:'value',...baseAxis},yAxis:{type:'category',data:vis.map(x=>x.name),axisLabel:{...baseAxis.axisLabel,width:95,overflow:'truncate'}},series:[{type:'bar',data:vis.map((x,i)=>({value:x.val,itemStyle:{color:[C.brand,C.t1,C.acento,C.t2,C.neg][i%5]}})),barMaxWidth:26,itemStyle:{borderRadius:[0,5,5,0]},label:{show:true,position:'right',color:C.gris,formatter:p=>money(p.value)}}]});
    BEC.actualizarClave(document.getElementById('keyLicVivienda'),`Las categorías de vivienda suman ${money(units)} unidades en la selección. El gráfico desglosa únicamente los registros con destino Vivienda.`);
    const licenseBy=bySum(rows,'destination','licenses').slice(0,12).reverse();
    putChart('chartLicDestino',{grid:{left:130,right:30,top:22,bottom:30},tooltip:{trigger:'axis',formatter:p=>tip(p[0].name,y,money(p[0].value),'licencias','Licencias aprobadas agrupadas por destino.','El volumen por destino describe el uso autorizado, no la obra efectivamente iniciada.')},xAxis:{type:'value',...baseAxis},yAxis:{type:'category',data:licenseBy.map(x=>x.name),axisLabel:{...baseAxis.axisLabel,width:118,overflow:'truncate'}},series:[{type:'bar',data:licenseBy.map(x=>x.val),barMaxWidth:25,itemStyle:{color:C.acento,borderRadius:[0,5,5,0]},label:{show:true,position:'right',color:C.gris,formatter:p=>money(p.value)}}]});
    BEC.actualizarClave(document.getElementById('keyLicDestino'),`El destino con más licencias en la selección es ${licenseBy.at(-1)?.name||'sin registros'} (${money(licenseBy.at(-1)?.val||0)}).`);
  }
  function annualChanges(){
    const byKey=new Map(D.index.map(r=>[`${r.domain}|${r.year}|${r.month}`,r.index]));
    return D.index.map(r=>{const prev=byKey.get(`${r.domain}|${r.year-1}|${r.month}`);return {...r,annualChange:prev&&r.index!=null?100*(r.index/prev-1):null};});
  }
  function renderCosts(){
    const y=selectedYear(),m=Number(state.costos.month),domain=state.costos.domain;
    const allDomain=D.index.filter(r=>r.domain===domain);
    const historical=annualChanges().filter(r=>r.domain===domain&&(r.year<y||(r.year===y&&r.month<=m)));
    const latest=historical.filter(r=>r.year===y&&r.month===m&&r.annualChange!=null);
    const mean=latest.length?latest.reduce((s,r)=>s+r.annualChange,0)/latest.length:null;
    setKpis('kpisCostos',[{label:'Variación anual',val:mean==null?'—':`${money(mean,2)} %`,note:`${MONTHS[m-1]} ${y} · ${domain}`},{label:'Índice de referencia',val:money(allDomain.filter(r=>r.year===y&&r.month===m).reduce((s,r)=>s+value(r.index),0)/(allDomain.filter(r=>r.year===y&&r.month===m).length||1),2),note:`número índice · ${MONTHS[m-1]} ${y}`},{label:'Dominios disponibles',val:money(unique(D.index,'domain').length),note:'dominios geográficos ICOCED'}]);
    const warning=document.getElementById('costsWarning');warning.textContent='La variación anual del índice se calcula como (índice del mes / índice del mismo mes del año anterior − 1) × 100. Para grupos e insumos se usa “Anual” del archivo DANE; el grupo se estima como promedio ponderado por el peso publicado de cada insumo y requiere validación metodológica antes de tratarse como agregado oficial.';
    const grouped=new Map();for(const r of historical){if(r.annualChange==null)continue;const key=`${r.year}-${String(r.month).padStart(2,'0')}`;if(!grouped.has(key))grouped.set(key,{period:key,value:r.annualChange});}
    const trend=[...grouped.values()].sort((a,b)=>a.period.localeCompare(b.period));
    putChart('chartCostTotal',{grid:{left:55,right:22,top:28,bottom:48},tooltip:{trigger:'axis',formatter:p=>tip(domain,p[0].axisValue,`${money(p[0].value,2)}%`,'','Variación anual del número índice ICOCED.','Se compara cada mes con el mismo mes del año anterior.')},xAxis:{type:'category',data:trend.map(x=>x.period),...baseAxis,axisLabel:{...baseAxis.axisLabel,rotate:35,interval:Math.max(0,Math.floor(trend.length/12)-1)}},yAxis:{type:'value',...baseAxis,axisLabel:{...baseAxis.axisLabel,formatter:v=>`${money(v,1)}%`}},series:[{type:'line',data:trend.map(x=>x.value),smooth:.18,symbol:'circle',symbolSize:5,lineStyle:{color:C.brand,width:3},itemStyle:{color:C.acento,borderColor:'#fff',borderWidth:2},areaStyle:{color:'rgba(111,149,207,.16)'},connectNulls:false}]});
    BEC.actualizarClave(document.getElementById('keyCostTotal'),mean==null?`No hay comparación interanual disponible para ${MONTHS[m-1]} ${y}.`: `En ${domain}, la variación anual de ${MONTHS[m-1]} ${y} es ${money(mean,2)} %${latest.length>1?' en promedio entre dominios':''}.`);
    const detail=D.costDetails.filter(r=>r.year===y&&r.month===m&&r.domain===domain&&(state.costos.group==='Todos'||r.group===state.costos.group));
    const groupWeights=new Map();
    for(const r of detail){if(!r.group||r.group==='Total'||r.annual==null||r.weight==null)continue;const x=groupWeights.get(r.group)||{weighted:0,weight:0};x.weighted+=r.annual*r.weight;x.weight+=r.weight;groupWeights.set(r.group,x);}
    const groups=[...groupWeights].filter(([,x])=>x.weight>0).map(([name,x])=>({name,val:x.weighted/x.weight})).sort((a,b)=>a.name.localeCompare(b.name,'es'));
    putChart('chartCostGroup',{grid:{left:120,right:24,top:22,bottom:28},tooltip:{trigger:'axis',formatter:p=>tip(p[0].name,`${MONTHS[m-1]} ${y}`,`${money(p[0].value,2)}%`,'','Variación anual reportada para el grupo de costos.','No sumar porcentajes entre grupos; compárelos como variaciones independientes.')},xAxis:{type:'value',...baseAxis,axisLabel:{...baseAxis.axisLabel,formatter:v=>`${money(v,0)}%`}},yAxis:{type:'category',data:groups.map(x=>x.name),axisLabel:{...baseAxis.axisLabel,width:110,overflow:'truncate'}},series:[{type:'bar',data:groups.map(x=>x.val),barMaxWidth:25,itemStyle:{color:C.t1,borderRadius:[0,5,5,0]},label:{show:true,position:'right',formatter:p=>`${money(p.value,1)}%`,color:C.gris,fontSize:10}}]});
    BEC.actualizarClave(document.getElementById('keyCostGroup'),groups.length?`En ${MONTHS[m-1]} ${y}, el grupo con mayor variación es ${groups.reduce((a,b)=>a.val>b.val?a:b).name}.`:'No hay grupos con dato para la selección.');
    const ranked=detail.filter(r=>r.input&&r.input.toLowerCase()!=='total'&&Number.isFinite(r.annual)).sort((a,b)=>b.annual-a.annual).slice(0,10).reverse().map(r=>({...r,label:`${r.input} · ${r.group}`}));
    putChart('chartCostInputs',{grid:{left:125,right:30,top:20,bottom:26},tooltip:{trigger:'axis',formatter:p=>{const r=ranked.find(x=>x.label===p[0].name);return tip(r?.input||p[0].name,`${MONTHS[m-1]} ${y}`,`${money(p[0].value,2)}%`,'',`Grupo: ${r?.group||''}. Peso publicado: ${money(r?.weight,3)} %.`,`El ranking es por variación anual; una variación alta no implica por sí sola el mayor aporte al índice.`);}},xAxis:{type:'value',...baseAxis,axisLabel:{...baseAxis.axisLabel,formatter:v=>`${money(v,0)}%`}},yAxis:{type:'category',data:ranked.map(x=>x.label),axisLabel:{...baseAxis.axisLabel,width:118,overflow:'truncate'}},series:[{type:'bar',data:ranked.map(x=>x.annual),barMaxWidth:22,itemStyle:{color:C.acento,borderRadius:[0,5,5,0]},label:{show:true,position:'right',formatter:p=>`${money(p.value,1)}%`,color:C.gris,fontSize:10}}]});
    BEC.actualizarClave(document.getElementById('keyCostInputs'),ranked.length?`El mayor aumento corresponde a ${ranked.at(-1).input} (${money(ranked.at(-1).annual,2)} %). El orden no representa contribución ponderada.`:'No hay insumos con dato para la selección.');
  }
  function renderBuildings(){
    const y=selectedYear(),rows=filterRows(D.buildings,['year','municipality','stratum','destination','state']);
    const area=rows.reduce((s,r)=>s+value(r.area_m2),0),works=rows.length,units=rows.reduce((s,r)=>s+value(r.units),0);
    setKpis('kpisEdificaciones',[{label:'Área censada',val:money(area),note:`m² · IV trimestre ${y}`},{label:'Obras censadas',val:money(works),note:`registros de obra · ${y}`},{label:'Unidades en obras',val:money(units),note:`unidades reportadas · ${y}`}]);
    const warning=document.getElementById('partialWarning');warning.hidden=true;
    const hist=D.buildings.filter(r=>(state.edificaciones.municipality==='Todos'||r.municipality===state.edificaciones.municipality)&&(state.edificaciones.stratum==='Todos'||r.stratum===state.edificaciones.stratum)&&(state.edificaciones.destination==='Todos'||r.destination===state.edificaciones.destination)&&(state.edificaciones.state==='Todos'||r.state===state.edificaciones.state)&&r.year<=y);
    const years=[...new Set(hist.map(r=>r.year))].sort((a,b)=>a-b);const series=unique(hist,'municipality');
    putChart('chartEdArea',{grid:{left:62,right:18,top:22,bottom:40},legend:{bottom:0,textStyle:{color:C.gris}},tooltip:{trigger:'axis',formatter:p=>p.map(x=>tip(x.seriesName,x.axisValue,money(x.value),'m²','Área construida del censo de edificaciones en el IV trimestre.','CEED cubre los municipios observados por la fuente; no equivale a área licenciada.')).join('<br>')},xAxis:{type:'category',data:years,...baseAxis},yAxis:{type:'value',...baseAxis,axisLabel:{...baseAxis.axisLabel,formatter:v=>`${money(v/1e6,1)} M`}},series:series.map((n,i)=>({name:n,type:'line',data:years.map(yr=>hist.filter(r=>r.year===yr&&r.municipality===n).reduce((s,r)=>s+value(r.area_m2),0)),smooth:.16,symbol:'circle',symbolSize:5,lineStyle:{width:2.5},itemStyle:{color:[C.brand,C.acento,C.t1][i%3]}}))});
    BEC.actualizarClave(document.getElementById('keyEdArea'),`El área censada en ${y} suma ${money(area)} m² en los municipios y categorías seleccionados. La serie compara cortes del IV trimestre.`);
    const statuses=bySum(rows,'state','area_m2');
    putChart('chartEdState',{grid:{left:145,right:28,top:22,bottom:26},tooltip:{trigger:'axis',formatter:p=>tip(p[0].name,y,money(p[0].value),'m²','Área censada agrupada por el estado de la obra.','Los estados son categorías distintas del ciclo observado por CEED.')},xAxis:{type:'value',...baseAxis,axisLabel:{...baseAxis.axisLabel,formatter:v=>money(v/1000,0)+' mil'}},yAxis:{type:'category',data:statuses.map(x=>x.name),axisLabel:{...baseAxis.axisLabel,width:130,overflow:'truncate'}},series:[{type:'bar',data:statuses.map((x,i)=>({value:x.val,itemStyle:{color:[C.brand,C.t1,C.t2,C.acento,C.serie2,C.neg][i%6]}})),barMaxWidth:24,itemStyle:{borderRadius:[0,5,5,0]},label:{show:true,position:'right',color:C.gris,fontSize:10,formatter:p=>money(p.value)}}]});
    BEC.actualizarClave(document.getElementById('keyEdState'),statuses.length?`El estado con mayor área censada es ${statuses[0].name} (${money(statuses[0].val)} m²).`:'No hay área registrada para la selección.');
    const process=rows.filter(r=>r.state==='Proceso');const dest=bySum(process,'destination','area_m2');
    putChart('chartEdProcess',{grid:{left:120,right:28,top:22,bottom:26},tooltip:{trigger:'axis',formatter:p=>tip(p[0].name,y,money(p[0].value),'m²','Área censada de obras en estado Proceso, agrupada por destino.','El estado se fija en Proceso para esta visualización; no representa el área de todas las obras.')},xAxis:{type:'value',...baseAxis,axisLabel:{...baseAxis.axisLabel,formatter:v=>money(v/1000,0)+' mil'}},yAxis:{type:'category',data:dest.map(x=>x.name),axisLabel:{...baseAxis.axisLabel,width:110,overflow:'truncate'}},series:[{type:'bar',data:dest.map(x=>x.val),barMaxWidth:23,itemStyle:{color:C.neg,borderRadius:[0,5,5,0]},label:{show:true,position:'right',color:C.gris,fontSize:10,formatter:p=>money(p.value)}}]});
    BEC.actualizarClave(document.getElementById('keyEdProcess'),`Las obras en estado Proceso suman ${money(process.reduce((s,r)=>s+value(r.area_m2),0))} m² para la selección. Se desglosan por destino.`);
  }
  function render(){
    buildFilters();
    if(active==='licencias')renderLicenses();else if(active==='costos')renderCosts();else renderBuildings();
    if(window.BEC?.actualizarClave){/* Callouts above are refreshed with the selected values. */}
  }
  function setActive(name){
    active=name;
    document.querySelectorAll('[data-tab]').forEach(b=>{const on=b.dataset.tab===name;b.setAttribute('aria-selected',String(on));b.tabIndex=on?0:-1;});
    document.querySelectorAll('.section-view').forEach(p=>{p.hidden=p.dataset.view!==name;});
    document.querySelectorAll('.tab-link').forEach(a=>{const on=a.dataset.target===name;a.classList.toggle('activo',on);if(on)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');});
    document.getElementById('partialWarning').hidden=true;
    render();
    document.querySelector('.construction-tabs').scrollIntoView({block:'nearest',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});
  }
  function csvEscape(v){const s=v==null?'':String(v);return `"${s.replaceAll('"','""')}"`;}
  function download(){
    let rows=[],filename=`construccion_${active}_${state[active].year}.csv`;
    if(active==='licencias'){
      rows=filterRows(D.licenses,['year','municipality','stratum','destination','modality','vis']).map(r=>({Fuente:'DANE · ELIC',Año:r.year,Municipio:r.municipality,Código_DIVIPOLA:r.code,Estrato:r.stratum,Destino:r.destination,Modalidad:r.modality,Clasificación_VIS:r.vis,Indicador:'Área aprobada',Valor:r.area_m2,Unidad:'m²',Unidades_vivienda:r.housing_units,Licencias:r.licenses}));
    } else if(active==='edificaciones'){
      rows=filterRows(D.buildings,['year','municipality','stratum','destination','state']).map(r=>({Fuente:'DANE · CEED',Año:r.year,Periodo:'IV trimestre',Municipio:r.municipality,Código_DIVIPOLA:r.code,Estrato:r.stratum,Destino:r.destination,Estado_obra:r.state,Cambio_estado:r.movement,Formulario:r.form,Área_censada_m2:r.area_m2,Unidades:r.units}));
    } else {
      const y=Number(state.costos.year),m=Number(state.costos.month),domain=state.costos.domain,group=state.costos.group;
      const trend=annualChanges().filter(r=>r.domain===domain&&(r.year<y||(r.year===y&&r.month<=m)));
      rows=trend.map(r=>({Fuente:'DANE · ICOCED',Tipo_registro:'Índice y variación anual',Año:r.year,Mes:MONTHS[r.month-1],Dominio_geográfico:r.domain,Grupo_costos:'',Insumo:'',Variación_anual_pct:r.annualChange,Índice:r.index,Peso_pct:''}));
      rows.push(...D.costDetails.filter(r=>r.year===y&&r.month===m&&r.domain===domain&&(group==='Todos'||r.group===group)).map(r=>({Fuente:'DANE · ICOCED',Tipo_registro:'Grupo e insumo',Año:r.year,Mes:MONTHS[r.month-1],Dominio_geográfico:r.domain,Grupo_costos:r.group,Insumo:r.input,Variación_anual_pct:r.annual,Índice:r.index,Peso_pct:r.weight})));
    }
    if(!rows.length){alert('No hay registros para descargar con estos filtros.');return;}
    const keys=[...new Set(rows.flatMap(Object.keys))];const csv='\ufeff'+[keys.map(csvEscape).join(';'),...rows.map(r=>keys.map(k=>csvEscape(r[k])).join(';'))].join('\r\n');
    const url=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download=filename;a.click();URL.revokeObjectURL(url);
  }
  function init(){
    BEC.init();
    document.querySelectorAll('[data-tab]').forEach(b=>b.addEventListener('click',()=>setActive(b.dataset.tab)));
    document.querySelectorAll('.tab-link').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();setActive(a.dataset.target);}));
    document.getElementById('downloadCsv').addEventListener('click',download);
    document.getElementById('resetFilters').addEventListener('click',()=>{state[active]=structuredClone(defaults[active]);render();});
    render();
  }
  document.addEventListener('DOMContentLoaded',init,{once:true});
})();
