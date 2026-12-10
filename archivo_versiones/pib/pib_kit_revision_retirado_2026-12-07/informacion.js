/* Información por elemento: misma lectura con ratón, toque y controles nativos. */
function prepararInformacionBEC(nodo, area, grafico, opciones, contextoPanel) {
  const {titulo, contexto, definicion, seleccionar} = contextoPanel;
  const meta = opciones.bec ?? {};
  delete opciones.bec;
  const territorioActivo = vista === 'contexto' ? 'Bolívar' : datos.territorios[territorio.value];
  const numero = v => v == null || v === '-' || !Number.isFinite(Number(v)) ? 'Sin dato' : decimal.format(Number(v));
  const valido = v => v != null && v !== '-' && Number.isFinite(Number(v));
  const cambio = (v, previo, unidad, periodoPrevio) => !valido(v) || !valido(previo) ? 'No hay un dato previo comparable; no se infiere un cambio.' :
    Math.abs(v-previo) < .005 ? 'Se mantiene frente a ' + periodoPrevio + ' al redondear a dos decimales.' :
    (v > previo ? 'Subió ' : 'Bajó ') + numero(Math.abs(v-previo)) + ' ' + unidad + ' frente a ' + periodoPrevio + '.';
  const escape = texto => String(texto).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const registros = [];
  const periodoContexto = meta.periodo ?? (contexto.match(/\b\d{4}-[IV]+\b/)?.[0]) ?? (contexto.match(/\b\d{4}–\d{4}\b/)?.[0]) ?? (contexto.match(/\b\d{4}\b/)?.[0]) ?? anio.value;
  opciones.series.forEach((serie, si) => serie.data.forEach((dato, di) => {
    const tipo = serie.type;
    const valor = dato && typeof dato === 'object' && !Array.isArray(dato) ? dato.value : dato;
    const fila = meta.filas?.[di];
    let lugar = territorioActivo, periodoDato = String(periodoContexto), indicador = titulo, unidad = meta.unidad?.trim() || '', descripcion = definicion.split(' Selecciona')[0], interpretacion = '';
    let nombre = fila?.corta ?? dato?.name ?? '';
    let cifra = valor;
    if (tipo === 'line') {
      periodoDato = String(opciones.xAxis.data[di]);
      nombre = periodoDato;
      lugar = serie.name;
      const corriente = /PIB en .*corrientes/.test(contexto);
      const indice = /Índice de producción real/.test(contexto);
      const participacion = /Participación/.test(contexto);
      indicador = corriente ? 'PIB a precios corrientes' : indice ? 'Índice de producción real' : participacion ? 'Participación en el PIB corriente de Colombia' : 'Crecimiento real de la economía';
      unidad = corriente ? 'miles de millones de pesos corrientes' : indice ? 'índice (2019 = 100)' : '%';
      const previo = serie.data[di-1];
      if (!valido(valor)) interpretacion = 'No hay dato para este periodo. No se infiere crecimiento.';
      else if (corriente) {
        interpretacion = (valido(previo) && previo !== 0 ? cambio((valor / previo - 1)*100,0,'%',opciones.xAxis.data[di-1]) : 'No hay un dato previo comparable para calcular el cambio nominal.') + ' Los cambios a precios corrientes combinan cantidades y precios; no miden crecimiento real.';
      } else if (indice) {
        interpretacion = valor === 100 ? 'La producción real está en el nivel de 2019.' : 'La producción real está ' + numero(Math.abs(valor-100)) + ' % ' + (valor > 100 ? 'por encima' : 'por debajo') + ' de 2019.';
      } else if (participacion) {
        interpretacion = 'De cada $ 100 del PIB corriente nacional, Bolívar generó $ ' + numero(valor) + '. ' + cambio(valor, previo, 'puntos porcentuales', opciones.xAxis.data[di-1]);
      } else {
        const base = periodoDato.includes('-') ? 'al mismo trimestre del año anterior' : 'al año anterior';
        interpretacion = 'La producción real ' + (valor < 0 ? 'disminuyó ' : valor > 0 ? 'aumentó ' : 'no cambió: ') + numero(Math.abs(valor)) + ' % frente ' + base + '. ' + cambio(valor, previo, 'puntos porcentuales en la tasa', opciones.xAxis.data[di-1]);
      }
    } else if (tipo === 'bar') {
      nombre = fila?.corta ?? opciones.yAxis.data[di];
      const territorial = fila && Object.hasOwn(datos.territorios, String(fila.id)) && typeof fila.id === 'string';
      if (territorial) lugar = fila.nombre;
      else indicador = fila?.nombre ?? nombre;
      if (/veces el peso|1 = pesa/.test(contexto)) {
        unidad = 'veces el peso nacional';
        interpretacion = !valido(valor) ? 'Sin dato comparable.' : 'Esta actividad pesa ' + numero(valor) + ' veces lo que pesa en Colombia: ' + numero(fila.pesoTerritorio) + ' % del valor agregado en ' + territorioActivo + ' y ' + numero(fila.pesoCol) + ' % en el país.';
      } else if (/aportó cada actividad/.test(contexto)) {
        unidad = 'puntos porcentuales';
        interpretacion = 'Esta actividad ' + (valor < 0 ? 'restó ' : 'aportó ') + numero(Math.abs(valor)) + ' puntos porcentuales al crecimiento real total. Es un aporte, no su tasa de crecimiento.';
      } else if (/estable es/.test(titulo)) {
        unidad = 'puntos porcentuales';
        interpretacion = 'La dispersión de sus tasas reales fue de ' + numero(valor) + ' puntos porcentuales en esta ventana; una cifra menor significa tasas más cercanas entre sí.';
      } else {
        unidad = '%';
        interpretacion = valido(valor) ? 'La producción real ' + (valor === 0 ? 'no cambió: ' : valor < 0 ? 'disminuyó ' : 'aumentó ') + numero(Math.abs(valor)) + ' % frente ' + (periodoDato.includes('-') ? 'al mismo trimestre del año anterior.' : 'al año anterior.') : 'No hay dato para este periodo.';
      }
      if (meta.filas && valido(valor)) {
        const comparables = meta.filas.filter(f => valido(f.valor));
        const posicion = 1 + comparables.filter(f => f.valor > valor).length;
        interpretacion += ' Ocupa la posición ' + posicion + ' de ' + comparables.length + ' valores mostrados (de mayor a menor).';
      }
      if (meta.referencia && valido(valor)) interpretacion += Math.abs(valor-meta.referencia.valor) < .005 ? ' Coincide con la mediana del Caribe al redondear a dos decimales.' : ' Se sitúa ' + numero(Math.abs(valor-meta.referencia.valor)) + ' ' + (unidad === '%' ? 'puntos porcentuales' : unidad) + (valor > meta.referencia.valor ? ' por encima de' : ' por debajo de') + ' la mediana del Caribe.';
    } else if (tipo === 'treemap') {
      nombre = dato.nombre; indicador = nombre + ' · Valor agregado'; unidad = 'miles de millones de pesos corrientes';
      interpretacion = 'Genera el ' + numero(dato.peso) + ' % del valor agregado de ' + lugar + '. ' + (valido(dato.tasa) ? 'Su producción real ' + (dato.tasa === 0 ? 'no cambió: ' : dato.tasa < 0 ? 'cayó ' : 'creció ') + numero(Math.abs(dato.tasa)) + ' % frente al año anterior.' : 'No hay tasa real comparable para este periodo.') + ' El tamaño representa pesos corrientes; el color representa crecimiento real.';
    } else if (tipo === 'scatter') {
      lugar = dato.nombre; nombre = lugar; indicador = 'PIB por habitante y pobreza multidimensional';
      cifra = numero(valor[0]) + ' millones de pesos corrientes por habitante; ' + numero(valor[1]) + ' % de personas en pobreza'; unidad = '';
      interpretacion = 'El PIB por habitante representa producción promedio, no ingreso personal. La pobreza mide carencias de los hogares; la posición conjunta de los dos indicadores no prueba una relación causal.';
    } else if (tipo === 'heatmap') {
      periodoDato = String(dato.anio); nombre = opciones.yAxis.data[valor[1]]; indicador = nombre + ' · crecimiento real'; cifra = valor[2]; unidad = '%';
      interpretacion = valido(cifra) ? 'La actividad ' + (cifra < 0 ? 'cayó ' : 'creció ') + numero(Math.abs(cifra)) + ' % en volumen frente al año anterior.' : 'No hay tasa comparable; no se infiere un cambio.';
    }
    if (!interpretacion) interpretacion = 'No hay una comparación válida para este elemento.';
    const etiquetaPeriodo = /^\d{4}$/.test(periodoDato) ? periodo(Number(periodoDato)) : periodoDato;
    const identidad = lugar + ' · ' + etiquetaPeriodo + ' · ' + indicador + ': ' + (typeof cifra === 'string' && tipo === 'scatter' ? cifra : numero(cifra)) + (unidad ? ' ' + unidad : '');
    registros.push({si,di,dato,nombre,identidad,descripcion,interpretacion});
  }));
  const html = (r, compacto = false) => {
    const descripcion = compacto ? r.descripcion.split(/(?<=[.!?])\s+/u)[0] : r.descripcion;
    return '<div class="tooltip-bec' + (compacto ? ' clave flotante-clave' : '') + '"><strong>' + escape(r.identidad) + '</strong><p>' + escape(descripcion) + '</p><p>' + escape(r.interpretacion) + '</p></div>';
  };
  // ECharts antepone un nodo raíz virtual al treemap: su índice no coincide
  // con la posición del dato original. La clave de actividad es estable.
  const registroEvento = p => registros.find(r => r.si === p.seriesIndex &&
    (opciones.series[r.si].type === 'treemap' && p.data?.clave != null ? r.dato.clave === p.data.clave : r.di === p.dataIndex));
  const indiceEvento = r => opciones.series[r.si].type === 'treemap' ? r.di + 1 : r.di;
  opciones.tooltip = {...opciones.tooltip, trigger:'item',triggerOn:'mousemove|click',renderMode:'html', confine:true, enterable:false,
    formatter: p => {const r=registroEvento(p);return r ? html(r, true) : 'Sin dato';},
    padding:0,borderWidth:0,backgroundColor:'transparent',
    extraCssText:'white-space:normal;max-width:calc(100% - 12px);box-shadow:none;',textStyle:{fontFamily:BEC.FONT}};
  const detalles = document.createElement('details'); detalles.className = 'consulta-grafico';
  const resumen = document.createElement('summary'); resumen.textContent = 'Explorar los datos del gráfico';
  const etiqueta = document.createElement('label'); etiqueta.textContent = 'Dato: ';
  const selector = document.createElement('select'); selector.setAttribute('aria-label','Dato de '+titulo);
  registros.forEach((r,i) => selector.add(new Option(r.identidad,i)));
  const lectura = document.createElement('div'); lectura.className='lectura-dato'; lectura.setAttribute('role','status'); lectura.setAttribute('aria-live','polite');
  const boton = document.createElement('button'); boton.className='btn'; boton.type='button'; boton.textContent='Aplicar selección al tablero'; boton.hidden=!seleccionar;
  const mostrar = r => {if(!r)return; lectura.innerHTML=html(r);selector.value=String(registros.indexOf(r));};
  selector.addEventListener('change',()=>{const r=registros[Number(selector.value)];mostrar(r);grafico.dispatchAction({type:'showTip',seriesIndex:r.si,dataIndex:indiceEvento(r)});});
  boton.addEventListener('click',()=>{const r=registros[Number(selector.value)];seleccionar(r.dato?.clave ?? r.nombre,r.dato);});
  detalles.addEventListener('keydown',e=>{if(e.key==='Escape'){detalles.open=false;grafico.dispatchAction({type:'hideTip'});resumen.focus();}});
  etiqueta.append(selector);detalles.append(resumen,etiqueta,lectura,boton);nodo.append(detalles);mostrar(registros[0]);
  return {iniciar(){grafico.on('mouseover',p=>mostrar(registroEvento(p)));grafico.on('click',p=>mostrar(registroEvento(p)));}};
}
