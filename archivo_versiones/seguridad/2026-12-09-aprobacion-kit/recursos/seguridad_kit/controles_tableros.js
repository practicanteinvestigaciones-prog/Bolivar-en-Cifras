const escalaMunicipal = ["#F5F7FB", "#A9C3E8", "#6F95CF", "#2F5E9E", "#0B3777"];
const municipioSinDato = "#DDE3EC";
const bordeMunicipio = "#2D2727";

/**
 * Combobox accesible de municipios (patrón WAI-ARIA combobox con listbox).
 * @param {HTMLInputElement} campo    input visible (role=combobox)
 * @param {HTMLUListElement} lista    ul role=listbox, con id propio
 * @param {HTMLInputElement} oculto   input type=hidden que guarda el código elegido
 * @param {Array<[string,string]>} opciones  [[codigo, nombre], ...]; la PRIMERA es "todo Bolívar" y es el valor inicial
 * @param {(codigo:string)=>void} [alElegir]  se llama solo cuando la persona confirma una opción (clic o Enter)
 * @returns {(codigo:string)=>void} elegir: fija valor y texto sin llamar a alElegir (uso programático)
 */
function comboboxMunicipal({ campo, lista, oculto, opciones, alElegir }) {
  const normalizar = (nombre) => nombre.toLocaleLowerCase("es-CO").normalize("NFD").replace(/\p{M}/gu, "").trim();
  const items = opciones.map(([codigo, nombre]) => ({ codigo: String(codigo), nombre, clave: normalizar(nombre) }));
  const nombreDe = (codigo) => (items.find((item) => item.codigo === codigo) ?? items[0]).nombre;
  let coincidencias = [];
  let activa = -1;

  function cerrar() {
    lista.hidden = true;
    campo.setAttribute("aria-expanded", "false");
    campo.removeAttribute("aria-activedescendant");
  }

  function elegir(codigo) {
    oculto.value = String(codigo);
    campo.value = nombreDe(oculto.value);
    cerrar();
  }

  function confirmar(codigo) {
    elegir(codigo);
    if (alElegir) alElegir(oculto.value);
  }

  function mostrarOpciones(consulta) {
    const filtro = normalizar(consulta);
    coincidencias = items.filter(({ clave }) => clave.includes(filtro));
    activa = -1;
    campo.removeAttribute("aria-activedescendant");
    lista.replaceChildren(...coincidencias.map(({ codigo, nombre }, i) => {
      const opcion = document.createElement("li");
      opcion.id = lista.id + "-opcion-" + i;
      opcion.setAttribute("role", "option");
      opcion.setAttribute("aria-selected", "false");
      opcion.dataset.codigo = codigo;
      opcion.textContent = nombre;
      return opcion;
    }));
    if (!coincidencias.length) {
      const nada = document.createElement("li");
      nada.className = "sin-coincidencias";
      nada.setAttribute("role", "option");
      nada.setAttribute("aria-disabled", "true");
      nada.textContent = "No se encontraron municipios.";
      lista.append(nada);
    }
    lista.hidden = false;
    campo.setAttribute("aria-expanded", "true");
  }

  campo.addEventListener("focus", () => { mostrarOpciones(""); campo.select(); });
  campo.addEventListener("click", () => { if (lista.hidden) { mostrarOpciones(""); campo.select(); } });
  campo.addEventListener("input", () => mostrarOpciones(campo.value));
  campo.addEventListener("blur", () => elegir(oculto.value));
  lista.addEventListener("mousedown", (evento) => evento.preventDefault());
  lista.addEventListener("click", (evento) => {
    const opcion = evento.target.closest("[data-codigo]");
    if (opcion) confirmar(opcion.dataset.codigo);
  });
  campo.addEventListener("keydown", (evento) => {
    if (evento.key === "Escape") { elegir(oculto.value); return; }
    if (evento.key === "Enter" && !lista.hidden) {
      evento.preventDefault();
      const exacta = coincidencias.find(({ clave }) => clave === normalizar(campo.value));
      const opcion = activa >= 0 ? coincidencias[activa] : exacta ?? (coincidencias.length === 1 ? coincidencias[0] : null);
      if (opcion) confirmar(opcion.codigo);
      return;
    }
    if (evento.key !== "ArrowDown" && evento.key !== "ArrowUp") return;
    evento.preventDefault();
    if (lista.hidden) mostrarOpciones("");
    if (!coincidencias.length) return;
    if (activa >= 0) lista.children[activa].setAttribute("aria-selected", "false");
    activa = evento.key === "ArrowDown" ? Math.min(activa + 1, coincidencias.length - 1) :
      activa < 0 ? coincidencias.length - 1 : Math.max(activa - 1, 0);
    const opcion = lista.children[activa];
    opcion.setAttribute("aria-selected", "true");
    campo.setAttribute("aria-activedescendant", opcion.id);
    opcion.scrollIntoView({ block: "nearest" });
  });
  elegir(items[0].codigo);
  return elegir;
}
