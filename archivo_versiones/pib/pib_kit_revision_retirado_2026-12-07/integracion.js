/* Capa visual BEC: no contiene fórmulas estadísticas. */
const valoresAnimados = new Map();
const movimientoBEC = matchMedia('(prefers-reduced-motion: reduce)');
const tiemposVistaBEC = Object.freeze({contador:1600, entrada:1800, actualizacion:1100});
let ultimaVistaAnimadaBEC = '';
let actualizandoVistaBEC = false;
const contadoresPendientesBEC = new WeakMap();
const graficosPendientesBEC = new WeakMap();
const contadorVisibleBEC = new IntersectionObserver(entradas => entradas.forEach(({target,isIntersecting}) => {
  if (isIntersecting) { contadoresPendientesBEC.get(target)?.(); contadorVisibleBEC.unobserve(target); }
}), {threshold:.2});
const graficoVisibleBEC = new IntersectionObserver(entradas => entradas.forEach(({target,isIntersecting}) => {
  if (isIntersecting) {
    const grafico = graficosPendientesBEC.get(target);
    if (grafico && !grafico.isDisposed()) {
      const opciones = grafico.getOption();
      target.dataset.animacion = 'iniciada';
      grafico.clear();
      grafico.setOption({...opciones,animation:!movimientoBEC.matches});
      const clave = target.closest('.panel')?.querySelector('.frase.clave:not([hidden])');
      if (clave) BEC.actualizarClave(clave,clave.textContent);
    }
    graficoVisibleBEC.unobserve(target);
  }
}), {threshold:.15});

function iniciarAnimacionesBEC() {
  contadorVisibleBEC.disconnect();
  graficoVisibleBEC.disconnect();
  actualizandoVistaBEC = ultimaVistaAnimadaBEC === vista;
  ultimaVistaAnimadaBEC = vista;
}

function movimientoGraficoBEC() {
  return {...BEC.animacion(),animationDuration:actualizandoVistaBEC ? tiemposVistaBEC.actualizacion : tiemposVistaBEC.entrada,
    animationDurationUpdate:tiemposVistaBEC.actualizacion,animationEasing:'cubicInOut',
    animationDelay:actualizandoVistaBEC ? 0 : i => Math.min(i,18)*35};
}

function registrarAnimacionGraficoBEC(area, grafico) {
  if (movimientoBEC.matches) return;
  grafico.setOption({animation:false});
  area.dataset.animacion = 'pendiente';
  area.closest('.panel')?.querySelector('.frase.clave')?.classList.remove('nuevo');
  graficosPendientesBEC.set(area,grafico);
  graficoVisibleBEC.observe(area);
}
function contrasteBEC(tono) {
  const rgb = tono.startsWith('#') ? tono.slice(1).match(/../g).map(c => parseInt(c,16)) : tono.match(/\d+/g).map(Number);
  const canales = rgb.map(c => {const s=c/255;return s<=.04045?s/12.92:((s+.055)/1.055)**2.4;});
  return canales[0]*.2126+canales[1]*.7152+canales[2]*.0722 > .179 ? '#2D2727' : '#fff';
}
const reveladorBEC = new IntersectionObserver(entradas => entradas.forEach(({target,isIntersecting}) => {
  if (isIntersecting) { target.classList.add('visto'); reveladorBEC.unobserve(target); }
}), {threshold:0});

function contarBEC(elemento, texto, clave) {
  elemento.dataset.valorFinal = texto;
  elemento.dataset.clave = clave;
  elemento.setAttribute('aria-label', texto);
  const partes = texto.match(/^(.*?)([-−]?\d[\d.,]*)(.*)$/);
  if (!partes) { elemento.textContent = texto; return; }
  const fin = Number(partes[2].replace(/\./g,'').replace(',','.').replace('−','-'));
  const decimales = partes[2].split(',')[1]?.length ?? 0;
  const numero = new Intl.NumberFormat('es-CO',{minimumFractionDigits:decimales,maximumFractionDigits:decimales});
  const span = document.createElement('span');
  span.setAttribute('aria-hidden','true');
  elemento.replaceChildren(span);
  span.dataset.actual = valoresAnimados.get(clave) ?? 0;
  valoresAnimados.set(clave,fin);
  const formato = v => v === fin ? texto : partes[1] + numero.format(v) + partes[3];
  if (movimientoBEC.matches) BEC.cuenta(span,fin,formato,tiemposVistaBEC.contador);
  else {
    span.textContent = formato(Number(span.dataset.actual));
    contadoresPendientesBEC.set(elemento,() => BEC.cuenta(span,fin,formato,tiemposVistaBEC.contador));
    contadorVisibleBEC.observe(elemento);
  }
}

function opcionesBEC(opciones, ancho) {
  const animacion = movimientoGraficoBEC();
  const fuentes = {fontFamily:BEC.FONT,color:BEC.C.gris,fontSize:12};
  opciones.textStyle = {...fuentes,...opciones.textStyle};
  opciones.color = [BEC.C.brand,BEC.C.serie2,BEC.C.t1,BEC.C.neg,BEC.C.t2,BEC.C.t3];
  if (opciones.tooltip) opciones.tooltip.textStyle = {...fuentes,color:BEC.C.texto};
  if (opciones.legend) { opciones.legend.type = 'scroll'; opciones.legend.textStyle = fuentes; }
  for (const key of ['xAxis','yAxis']) {
    const ejes = opciones[key] ? (Array.isArray(opciones[key]) ? opciones[key] : [opciones[key]]) : [];
    for (const eje of ejes) {
      eje.axisLabel = {...fuentes,...eje.axisLabel};
      eje.nameTextStyle = {...fuentes,...eje.nameTextStyle};
      if (eje.type === 'value' && ancho < 500) eje.splitNumber = 3;
      if (eje.type === 'category' && key === 'yAxis') {
        eje.axisLabel = {...eje.axisLabel,width:ancho < 500 ? 106 : 180,overflow:'break',lineHeight:14};
      }
    }
  }
  if (ancho < 500 && opciones.series?.[0]?.type === 'bar' && opciones.xAxis?.type === 'value') {
    const minimo = opciones.xAxis.min;
    opciones.xAxis.min = rango => {
      const base = typeof minimo === 'function' ? minimo(rango) : minimo ?? Math.min(0,rango.min);
      return rango.min < 0 ? Math.min(base,rango.min-(rango.max-rango.min)*.65) : base;
    };
  }
  return {...opciones,...animacion};
}

function finalizarVistaBEC() {
  compactarAnioBEC();
  // Cartagena solo ilustra Bolívar; los otros departamentos usan el fondo abstracto del kit.
  document.querySelector('.paisaje').toggleAttribute('hidden', vista !== 'contexto' && territorio.value !== '13');
  reveladorBEC.disconnect();
  document.querySelectorAll('.seccion').forEach(seccion => {
    if (!movimientoBEC.matches) { seccion.classList.add('revela'); reveladorBEC.observe(seccion); }
  });
}

const filtrosCompactosBEC = matchMedia('(max-width:620px)');
function compactarAnioBEC() {
  const selector = document.getElementById('anio');
  for (const opcion of selector.options) {
    const completo = periodo(Number(opcion.value));
    opcion.label = filtrosCompactosBEC.matches ? opcion.value : completo;
    opcion.setAttribute('aria-label', completo);
  }
  selector.title = periodo(Number(selector.value));
}
filtrosCompactosBEC.addEventListener('change', compactarAnioBEC);

movimientoBEC.addEventListener('change',() => {
  document.querySelectorAll('.revela').forEach(s => s.classList.add('visto'));
  for (const grafico of graficos.values()) grafico.setOption(movimientoGraficoBEC());
  if (movimientoBEC.matches) {
    graficoVisibleBEC.disconnect();
    contadorVisibleBEC.disconnect();
    document.querySelectorAll('.grafico[data-animacion]').forEach(el => el.dataset.animacion = 'iniciada');
    document.querySelectorAll('.valor').forEach(el => el.replaceChildren(Object.assign(document.createElement('span'), {textContent:el.dataset.valorFinal})));
  }
});

addEventListener('load', () => document.fonts.ready.then(() => { for (const grafico of graficos.values()) grafico.resize(); }));
