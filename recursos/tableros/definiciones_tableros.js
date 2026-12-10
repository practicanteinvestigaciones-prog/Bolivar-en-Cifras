function definicion(id, titulo, texto) {
  return `<span class="definicion"><button type="button" aria-describedby="${id}">${titulo}</button><span id="${id}" role="tooltip" hidden>${texto}</span></span>`;
}

function activarDefiniciones(titulos) {
  Object.entries(titulos).forEach(([id, texto]) => {
    const encabezado = document.getElementById(id);
    encabezado.innerHTML = definicion(`${id}-def`, encabezado.textContent, texto);
  });
  const principal = document.getElementById('principal');
  const abrir = elemento => { elemento.querySelector('[role="tooltip"]').hidden = false; };
  const cerrar = elemento => { elemento.querySelector('[role="tooltip"]').hidden = true; };
  principal.addEventListener('pointerover', evento => {
    const elemento = evento.target.closest('.definicion');
    if (elemento && evento.pointerType === 'mouse' && !elemento.contains(evento.relatedTarget)) abrir(elemento);
  });
  principal.addEventListener('pointerout', evento => {
    const elemento = evento.target.closest('.definicion');
    if (elemento && evento.pointerType === 'mouse' && !elemento.contains(evento.relatedTarget)) cerrar(elemento);
  });
  principal.addEventListener('focusin', evento => {
    const elemento = evento.target.closest('.definicion');
    if (elemento) abrir(elemento);
  });
  principal.addEventListener('focusout', evento => {
    const elemento = evento.target.closest('.definicion');
    if (elemento) cerrar(elemento);
  });
  document.addEventListener('click', evento => {
    const boton = evento.target.closest('.definicion button');
    principal.querySelectorAll('.definicion').forEach(elemento => {
      if (elemento.contains(boton)) abrir(elemento);
      else cerrar(elemento);
    });
  });
  document.addEventListener('keydown', evento => {
    if (evento.key === 'Escape') principal.querySelectorAll('.definicion').forEach(cerrar);
  });
}
