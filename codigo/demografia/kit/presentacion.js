// Lecturas visibles del kit. Usa las mismas funciones y cifras del tablero.
(() => {
  function clave(id, ancla) {
    const el=document.createElement('p');el.id=id;el.className='clave';
    el.setAttribute('role','status');el.setAttribute('aria-live','polite');
    $(ancla).insertAdjacentElement('beforebegin',el);return el;
  }
  const piramide=clave('clave-piramide','piramide');
  const mapa=clave('clave-mapa-poblacion','botones-mapa');
  const serie=clave('clave-serie','instruccion-serie');
  const mapaVital=clave('clave-mapa-vital','grafico-vital');
  // El resumen del mapa queda fuera del área que contiene las fichas flotantes.
  const zona=mapaVital.closest('.zona-mapa');if(zona)zona.before(mapaVital);
  const mortalidad=clave('clave-mortalidad','lectura-mortalidad');
  const causas=clave('clave-causas','lectura-causas');
  $('lectura-mortalidad').classList.add('sr-only');
  $('lectura-causas').classList.add('sr-only');
  function escribir(el,t) {if(el.textContent!==t)BEC.actualizarClave(el,t);}
  escribir(piramide,poblacion.definicion);
  escribir(mortalidad,$('ayuda-piramide-mortalidad').textContent);
  escribir(causas,$('ayuda-causas').textContent);

  function lecturaMapa(el,indicador) {escribir(el,indicador.definicion);}
  const mapasOriginal=renderizarMapas;
  renderizarMapas=function(y,s,elegido) {
    const resultado=mapasOriginal(y,s,elegido),indicador=opcionesMapas[claveMapaPoblacion];
    lecturaMapa(mapa,indicador);
    return resultado;
  };
  const vitalOriginal=renderizarMapaVital;
  renderizarMapaVital=function(y,s,elegido) {
    const resultado=vitalOriginal(y,s,elegido),indicador=indicadorMapaVital;
    lecturaMapa(mapaVital,indicador);
    return resultado;
  };
  const serieOriginal=renderizarVitales;
  renderizarVitales=function(seleccion,y,s,c,lugar,sexoTexto) {
    const resultado=serieOriginal(seleccion,y,s,c,lugar,sexoTexto);
    escribir(serie,hechosVitales.map(m=>m.definicion).join(' '));
    return resultado;
  };
  // Sin ocultar la matriz de causas: es la visualización principal de ese panel.
})();
