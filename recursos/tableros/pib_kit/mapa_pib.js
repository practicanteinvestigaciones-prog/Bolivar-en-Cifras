"use strict";

let municipioPib = "";

function restablecerMapaPib() {
  municipioPib = "";
}

function etiquetaCortePib(anioSeleccionado, corte) {
  if (corte === anioSeleccionado) return periodo(corte);
  const disponible = corte < anioSeleccionado ? "último dato disponible" : "primer dato disponible";
  return periodo(corte) + " · " + disponible + " (año seleccionado: " + anioSeleccionado + ")";
}

function mapaMunicipalPib(destino, a, { inicio, corte, valores, total }) {
  const nombreMapa = "municipios-bolivar";
  const municipios = new Map(datos.municipios);
  const ranking = Object.entries(valores).sort(([, x], [, y]) => y - x);
  const posiciones = new Map(ranking.map(([id], i) => [id, i + 1]));
  const minimo = ranking.at(-1)[1];
  const maximo = ranking[0][1];
  const unidad = "Miles de millones de pesos corrientes";
  const titulo = "¿Cuánto aporta cada municipio a la economía de Bolívar?";
  const contexto = "Bolívar · " + etiquetaCortePib(a, corte);
  const previo = datos.valorMunicipal[corte - 1];
  const totalPrevio = previo ? Object.values(previo).reduce((suma, valor) => suma + valor, 0) : 0;
  const participacionMediana = mediana(ranking.map(([, valor]) => valor / total * 100));
  const otros = ranking.slice(9);
  const participacionOtros = otros.reduce((suma, [, valor]) => suma + valor, 0) / total * 100;

  const nodo = porId("panel").content.firstElementChild.cloneNode(true);
  nodo.classList.add("ancho");
  definir(nodo, titulo, "El valor agregado es la producción menos el consumo intermedio. Los colores muestran el monto a precios corrientes. La participación de cada municipio se calcula al dividir su valor agregado por la suma de los municipios de Bolívar.");
  nodo.querySelector(".subtitulo").textContent = contexto;
  nodo.querySelector(".frase").remove();
  nodo.querySelector(".grafico").insertAdjacentHTML("beforebegin", `
    <div class="campo-mapa-pib">
      <label for="buscar-municipio-pib">Municipio</label>
      <div class="selector-municipio">
        <input id="municipio-pib" type="hidden">
        <input class="busqueda-municipio" id="buscar-municipio-pib" type="text" role="combobox"
          aria-autocomplete="list" aria-expanded="false" aria-controls="resultados-municipio-pib"
          placeholder="Buscar municipio" autocomplete="off">
        <ul class="resultados-municipio" id="resultados-municipio-pib" role="listbox" aria-label="Municipios de Bolívar" hidden></ul>
      </div>
    </div>
    <div class="zona-mapa-pib">
      <div class="ficha-mapa-pib" id="ficha-mapa-pib" aria-live="polite" hidden>
        <h3></h3><strong></strong><p></p><p class="comparacion-mapa-pib"></p><p class="descripcion-mapa-pib">Valor agregado: producción menos consumo intermedio. Los montos están a precios corrientes; su variación no mide crecimiento real.</p>
      </div>
      <div class="mapa-y-leyenda-pib">
        <div class="grafico" id="grafico-mapa-pib" role="img" aria-describedby="nota-mapa-pib"></div>
        <p class="nota-cobertura" id="nota-mapa-pib">Los tonos más oscuros indican valores agregados mayores. Escala logarítmica.</p>
      </div>
      <div class="lectura-mapa-pib">
        <h3>Municipios con mayor participación</h3>
        <ol class="ranking-mapa-pib" id="ranking-mapa-pib"></ol>
        <p class="nota-cobertura" id="resto-mapa-pib"></p>
      </div>
    </div>
    <p class="nota-cobertura" id="cobertura-mapa-pib"></p>`);
  nodo.querySelector(".grafico:not([id])").remove();
  nodo.querySelector(".sin-datos").remove();
  destino.append(nodo);

  const area = porId("grafico-mapa-pib");
  area.setAttribute("aria-label", titulo + " " + contexto);
  porId("cobertura-mapa-pib").textContent = "Datos de valor agregado municipal disponibles desde " + inicio + ".";
  porId("resto-mapa-pib").textContent = "Otros " + otros.length + " municipios · " + porcentaje(participacionOtros);
  const ficha = porId("ficha-mapa-pib");
  const lista = porId("ranking-mapa-pib");
  for (const [id, valor] of ranking.slice(0, 9)) {
    const fila = document.createElement("li");
    const boton = document.createElement("button");
    boton.type = "button";
    boton.dataset.codigo = id;
    boton.innerHTML = "<span></span><strong></strong>";
    boton.firstElementChild.textContent = municipios.get(id);
    boton.lastElementChild.textContent = porcentaje(valor / total * 100);
    boton.addEventListener("click", () => fijarMunicipio(id));
    fila.append(boton);
    lista.append(fila);
  }

  const elegir = comboboxMunicipal({
    campo: porId("buscar-municipio-pib"),
    lista: porId("resultados-municipio-pib"),
    oculto: porId("municipio-pib"),
    opciones: [["", "Bolívar completo"], ...municipios],
    alElegir: seleccionar,
  });

  if (!echarts.getMap(nombreMapa)) echarts.registerMap(nombreMapa, datos.geo);
  const grafico = echarts.init(area);
  graficos.set(area, grafico);
  observador.observe(area);
  grafico.setOption({
    ...movimientoGraficoBEC(),
    textStyle: { fontFamily: tipografia, color: color.eje },
    tooltip: {trigger:"item", triggerOn:"mousemove|click", renderMode:"html", confine:true, enterable:false, padding:0, borderWidth:0, backgroundColor:"transparent", extraCssText:"white-space:normal;max-width:calc(100% - 12px);box-shadow:none", formatter: ({name}) => {
      if (!municipios.has(name)) return "Sin dato";
      mostrarMunicipio(name);
      return '<div class="tooltip-bec clave flotante-clave">' + ficha.innerHTML + '</div>';
    }},
    visualMap: {
      min: Math.log1p(minimo), max: Math.log1p(maximo),
      itemWidth: 13, itemHeight: 65, orient: "horizontal", left: "center", bottom: 2,
      text: [decimal.format(maximo), decimal.format(minimo)], calculable: false,
      inRange: { color: escalaMunicipal }, outOfRange: { color: municipioSinDato },
    },
    series: [{
      type: "map", map: nombreMapa, nameProperty: "cod_divipola", selectedMode: false,
      layoutCenter: ["50%", "46%"], layoutSize: "86%",
      itemStyle: { borderColor: "#fff", borderWidth: 1, areaColor: municipioSinDato },
      emphasis: { label: { show: false }, itemStyle: { borderColor: bordeMunicipio, borderWidth: 2 } },
    }],
  });
  grafico.on("click", "series", ({ name }) => {
    if (municipios.has(name)) fijarMunicipio(name);
  });
  grafico.on("mouseover", "series", ({ name }) => {
    if (municipios.has(name)) mostrarMunicipio(name);
  });
  grafico.on("mouseout", "series", () => mostrarMunicipio(municipioPib));
  nodo.addEventListener("keydown", (evento) => {
    if (evento.key === "Escape" && !ficha.hidden && evento.target.getAttribute("aria-expanded") !== "true") {
      fijarMunicipio("");
    }
  }, true);

  function mostrarMunicipio(codigo) {
    ficha.hidden = !codigo;
    if (!codigo) return;
    const valor = valores[codigo];
    ficha.querySelector("h3").textContent = municipios.get(codigo) + " · " + periodo(corte);
    ficha.querySelector("strong").textContent = valor == null ? "Sin dato" : decimal.format(valor);
    const lectura = ficha.querySelector("p");
    const comparacion = ficha.querySelector(".comparacion-mapa-pib");
    if (valor == null) {
      lectura.textContent = "Valor agregado municipal · " + unidad;
      comparacion.textContent = "No hay dato para este periodo. No se infiere un cambio ni una posición.";
    } else {
      const participacion = valor / total * 100;
      lectura.textContent = unidad + ". El municipio generó el " + porcentaje(participacion) +
        " del valor agregado de Bolívar. Puesto " + posiciones.get(codigo) + " de " + ranking.length + ".";
      if (previo?.[codigo] != null && totalPrevio > 0) {
        const diferencia = participacion - previo[codigo] / totalPrevio * 100;
        comparacion.textContent = Math.abs(diferencia) < .005 ?
          "Su participación se mantuvo frente a " + (corte - 1) + " al redondear a dos decimales." :
          "Su participación " + (diferencia > 0 ? "subió " : "bajó ") + decimal.format(Math.abs(diferencia)) +
          " puntos porcentuales frente a " + (corte - 1) + ".";
      } else {
        comparacion.textContent = "No hay dato previo comparable para medir el cambio de participación. La participación mediana de los municipios de Bolívar fue del " + porcentaje(participacionMediana) + ".";
      }
    }
  }

  function fijarMunicipio(codigo) {
    elegir(codigo);
    seleccionar(codigo);
  }

  function seleccionar(codigo) {
    municipioPib = codigo;
    mostrarMunicipio(codigo);
    for (const boton of lista.querySelectorAll("button")) {
      boton.setAttribute("aria-pressed", String(boton.dataset.codigo === codigo));
    }
    grafico.setOption({ series: [{
      data: [...municipios.keys()].map((id) => ({
        name: id, value: valores[id] == null ? "-" : Math.log1p(valores[id]),
        itemStyle: {
          ...(valores[id] == null ? { areaColor: municipioSinDato } : {}),
          ...(id === codigo ? { borderColor: bordeMunicipio, borderWidth: 2.5 } : {}),
        },
      })),
    }] });
  }

  fijarMunicipio(municipioPib);
  registrarAnimacionGraficoBEC(area, grafico);
}
