// La lectura completa sigue disponible en la ayuda; el frente usa el patrón KPI.
new MutationObserver(() => {
  $('tarjetas').querySelectorAll('.kpi').forEach((card,i) => {
    const detalles=card.querySelectorAll('.detalle'),ayuda=card.querySelector('.ayuda');
    if(!detalles.length||!ayuda)return;
    const lectura=document.createElement('span');lectura.className='lectura-completa';
    lectura.textContent=detalles[0].textContent;ayuda.append(lectura);
    const y=Number(anio.value),esPoblacion=seccion==='poblacion';
    const unidades=esPoblacion?['personas','por cada 100 de 15–64 años','% de la población','por cada 100 menores de 15 años','por cada 100 de 30–49 años']:['nacimientos','defunciones no fetales','por cada 1.000 habitantes','por cada 1.000 habitantes'];
    detalles[0].textContent=(esPoblacion?y:anioVital(y))+' · '+unidades[i];
    if(detalles[1]){
      const cambio=document.createElement('span');cambio.className='lectura-completa';cambio.textContent=detalles[1].textContent;ayuda.append(cambio);
      detalles[1].classList.add('chip');
      detalles[1].textContent=detalles[1].textContent.replace(' puntos porcentuales',' p. p.').replace(' frente a ',' vs ');
    }
  });
}).observe($('tarjetas'),{childList:true});
