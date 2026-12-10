
(() => {
  const cabecera = document.getElementById("cabecera-sitio");
  const cerrarMenus = () => {
    cabecera.querySelectorAll("details[open]").forEach(menu => { menu.open = false; });
  };
  document.addEventListener("click", evento => {
    if (!evento.target.closest("#cabecera-sitio nav details") ||
        evento.target.closest("#cabecera-sitio nav a")) {
      cerrarMenus();
    }
  });
  window.addEventListener("hashchange", cerrarMenus);
  document.addEventListener("keydown", evento => {
    if (evento.key !== "Escape") return;
    const menu = cabecera.querySelector("details[open]");
    if (menu) {
      menu.open = false;
      menu.querySelector("summary").focus();
    }
  });
})();
