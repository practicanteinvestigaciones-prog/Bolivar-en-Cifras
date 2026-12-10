"use strict";

const datos = JSON.parse(document.getElementById("datos-pib").textContent);
const porId = (id) => document.getElementById(id);
const territorio = porId("territorio");
const anio = porId("anio");
const actividad = porId("actividad");
const ultimoAnio = datos.anios.at(-1);
const valoresIniciales = { territorio: "13", anio: String(ultimoAnio), actividad: "3" };
const formato = (decimales) => new Intl.NumberFormat("es-CO", {
  minimumFractionDigits: decimales,
  maximumFractionDigits: decimales,
});
const entero = formato(0);
const uno = formato(1);
const decimal = formato(2);
const escala = new Intl.NumberFormat("es-CO", { maximumFractionDigits: 3 });
const porcentaje = (valor) => valor == null ? "Sin dato" : decimal.format(valor) + " %";
const pct1 = (valor) => valor == null ? "Sin dato" : uno.format(valor) + " %";
const billones = (milesDeMillones) => "$ " + uno.format(milesDeMillones / 1000) + " billones";
const millones = (pesos) => "$ " + uno.format(pesos / 1e6) + " millones";
const unidadMonetaria = "Miles de millones de pesos";
const periodos = { 2024: "provisional", 2025: "preliminar" };
const fuente = "Fuente · DANE, Cuentas nacionales departamentales.";
const color = { principal: BEC.C.brand, secundaria: BEC.C.serie2, gris: BEC.C.t3, eje: BEC.C.gris, malo: BEC.C.serie2, rejilla: BEC.C.linea };
const tipografia = BEC.FONT;
const caribe = Object.keys(datos.territorios).filter((id) => id !== "00");
const corta = (id) => id === "00" ? "Colombia" : id === "88" ? "San Andrés" : datos.territorios[id];
const nombreActividad = (id) => id === 14 ? "Impuestos netos" : datos.actividades.find((item) => item.id === id)?.corta;
const vistasPorRuta = new Map([
  ["", "caribe"], ["#caribe", "caribe"], ["#panorama", "caribe"], ["#actividades", "caribe"], ["#contexto", "contexto"],
]);
let vista = "";
let secuencia = 0;
const graficos = new Map();
const observador = new ResizeObserver((entradas) => {
  for (const { target } of entradas) graficos.get(target)?.resize();
});

function mediana(valores) {
  const v = valores.filter((x) => x != null && !Number.isNaN(x)).sort((a, b) => a - b);
  if (!v.length) return null;
  const m = Math.floor(v.length / 2);
  return v.length % 2 ? v[m] : (v[m - 1] + v[m]) / 2;
}

function opciones(selector, items) {
  selector.replaceChildren(...items.map(([valor, etiqueta]) => new Option(etiqueta, valor)));
}

function periodo(valor) {
  return periodos[valor] ? valor + " " + periodos[valor] : String(valor);
}

function definir(nodo, titulo, definicion) {
  const boton = nodo.querySelector(".titulo-ayuda");
  const ayuda = nodo.querySelector(".ayuda");
  ayuda.id = "definicion-" + ++secuencia;
  ayuda.textContent = definicion;
  boton.textContent = titulo;
  boton.setAttribute("aria-describedby", ayuda.id);
  const abrir = () => { ayuda.hidden = false; };
  const cerrar = () => { ayuda.hidden = true; };
  boton.addEventListener("mouseenter", abrir);
  boton.addEventListener("mouseleave", cerrar);
  boton.addEventListener("focus", abrir);
  boton.addEventListener("blur", cerrar);
  boton.addEventListener("click", abrir);
  boton.addEventListener("keydown", (evento) => {
    if (evento.key === "Escape") cerrar();
  });
}

// Sección con título, frase de una línea, fila de tarjetas y grilla de paneles.
function seccion(id, titulo, resumen) {
  const nodo = document.createElement("section");
  nodo.className = "seccion";
  nodo.id = "s-" + id;
  nodo.tabIndex = -1;
  nodo.setAttribute("aria-labelledby", "t-" + id);
  nodo.innerHTML = `<div class="seccion-cab"><h2 id="t-${id}"></h2><p></p></div><div class="kpis tarjetas"></div><div class="grilla"></div>`;
  nodo.querySelector("h2").textContent = titulo;
  nodo.querySelector("p").textContent = resumen;
  porId("contenido").append(nodo);
  const enlace = document.createElement("a");
  enlace.href = "#s-" + id;
  enlace.textContent = titulo;
  enlace.addEventListener("click", (evento) => {
    evento.preventDefault();
    nodo.focus({ preventScroll: true });
    const movimientoReducido = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    nodo.scrollIntoView({ behavior: movimientoReducido ? "auto" : "smooth", block: "start" });
  });
  porId("indice").append(enlace);
  return { kpis: nodo.querySelector(".kpis"), grilla: nodo.querySelector(".grilla") };
}

function tarjeta(destino, titulo, valor, detalle, definicion, tendencia) {
  const nodo = porId("tarjeta").content.firstElementChild.cloneNode(true);
  definir(nodo, titulo, definicion);
  contarBEC(nodo.querySelector(".valor"), valor, vista + "/" + titulo);
  nodo.querySelector(".detalle").textContent = detalle;
  const marca = nodo.querySelector(".tendencia");
  if (tendencia) {
    marca.hidden = false;
    marca.textContent = (tendencia.cambio >= 0 ? "▲ " : "▼ ") + tendencia.texto;
    marca.classList.add(tendencia.cambio === 0 ? "neutra" : (tendencia.cambio > 0) === !tendencia.subirEsMalo ? "buena" : "mala");
  }
  destino.append(nodo);
}

function panel(destino, titulo, contexto, definicion, construirGrafico, seleccionar, extra = {}) {
  const nodo = porId("panel").content.firstElementChild.cloneNode(true);
  definir(nodo, titulo, definicion);
  nodo.querySelector(".subtitulo").textContent = contexto;
  if (extra.ancho) nodo.classList.add("ancho");
  if (extra.alto) nodo.classList.add("alto");
  const frase = nodo.querySelector(".frase");
  if (extra.frase) { frase.hidden = false; BEC.actualizarClave(frase, extra.frase); }
  if (extra.nota) {
    const nota = document.createElement("p");
    nota.className = "nota-cobertura";
    nota.textContent = extra.nota;
    nodo.append(nota);
  }
  if (extra.actividad) {
    const chip = document.createElement("p");
    chip.className = "etiqueta-filtro";
    chip.innerHTML = '<span aria-hidden="true">●</span> Actividad seleccionada: <strong></strong>';
    chip.querySelector("strong").textContent = extra.actividad;
    nodo.querySelector(".subtitulo").after(chip);
  }
  destino.append(nodo);
  const area = nodo.querySelector(".grafico");
  if (construirGrafico == null) {
    area.hidden = true;
    const aviso = nodo.querySelector(".sin-datos");
    aviso.hidden = false;
    if (extra.sinDatos) aviso.textContent = extra.sinDatos;
    return;
  }
  const grafico = echarts.init(area);
  graficos.set(area, grafico);
  observador.observe(area);
  const opciones = construirGrafico(area.clientWidth);
  const consultaBEC = prepararInformacionBEC(nodo, area, grafico, opciones, {titulo, contexto, definicion, seleccionar});
  if (opciones.yAxis?.type === "category" && opciones.series?.[0]?.type === "bar") {
    area.style.height = Math.max(area.clientHeight, opciones.yAxis.data.length * (area.clientWidth < 500 ? 42 : 34) + 60) + "px";
  }
  if (opciones.series?.some(s => s.type === "heatmap")) {
    const scroll = document.createElement("div");
    scroll.className = "grafico-scroll";
    scroll.tabIndex = 0;
    scroll.setAttribute("role", "region");
    scroll.setAttribute("aria-label", "Mapa de calor: desplazar para consultar todos los años");
    area.before(scroll); scroll.append(area); area.style.minWidth = "850px";
    opciones.grid.left = 12; opciones.grid.bottom = 80;
    opciones.yAxis.axisLabel = { ...opciones.yAxis.axisLabel, width: 180, overflow: "break", lineHeight: 14 };
  }
  grafico.setOption(opcionesBEC({
    textStyle: { fontFamily: tipografia, color: color.eje },
    aria: { enabled: true, label: { description: titulo + ". " + contexto + "." } },
    ...opciones,
  }, area.clientWidth));
  consultaBEC.iniciar();
  registrarAnimacionGraficoBEC(area, grafico);
  if (opciones.series?.[0]?.type === "treemap") {
    const detalles = document.createElement("details");
    detalles.className = "detalle-actividades";
    const titulo = document.createElement("summary"); titulo.textContent = "Ver nombres y cifras de todas las actividades";
    const lista = document.createElement("ul");
    opciones.series[0].data.forEach(dato => {
      const li = document.createElement("li");
      li.textContent = dato.nombre + ": " + uno.format(dato.peso) + " % del valor agregado · " + (dato.tasa == null ? "Sin tasa de crecimiento" : "Crecimiento real: " + decimal.format(dato.tasa) + " %");
      lista.append(li);
    });
    detalles.append(titulo, lista); nodo.append(detalles);
  }
  if (seleccionar) {
    grafico.on("click", ({ data, name, componentType }) => {
      if (componentType === "series") seleccionar(data?.clave ?? name, data);
    });
  }
}

function serie(nombre, valores, tono, anios = datos.anios) {
  return {
    name: nombre,
    type: "line",
    symbolSize: 5,
    lineStyle: { width: 2.5, color: tono },
    itemStyle: { color: tono },
    emphasis: { focus: "series" },
    data: anios.map((a) => valores?.[a] ?? null),
  };
}

function historico(series, unidad, a, ejeX = datos.anios.map(String)) {
  if (a != null) series[0].markLine = {
    silent: true,
    symbol: "none",
    lineStyle: { color: color.eje, type: "dashed", opacity: .65 },
    label: { show: false },
    data: [{ xAxis: String(a) }],
  };
  return {
    bec: {unidad},
    tooltip: {
      trigger: "axis", confine: true, renderMode: "richText",
      valueFormatter: (valor) => valor == null ? "Sin dato" : decimal.format(valor) + unidad,
    },
    legend: series.length > 1 ? { bottom: 0, textStyle: { color: color.eje } } : undefined,
    grid: { left: 12, right: 20, top: 20, bottom: series.length > 1 ? 52 : 22, containLabel: true },
    xAxis: {
      type: "category", data: ejeX, boundaryGap: false,
      axisLabel: { interval: ejeX.length > 12 ? 3 : 1, hideOverlap: true, showMinLabel: true, showMaxLabel: true },
    },
    yAxis: {
      type: "value", scale: true, splitNumber: 4,
      splitLine: { lineStyle: { color: color.rejilla } },
      axisLabel: { formatter: (valor) => escala.format(valor) + unidad },
    },
    series,
  };
}

function comparacion(filas, activo, unidad, ancho, referencia) {
  const etiquetas = new Map(filas.map((fila) => [fila.corta, fila.nombre]));
  const opcion = {
    bec: {filas, unidad, referencia},
    grid: { left: 10, right: 42, top: referencia ? 24 : 4, bottom: 15, containLabel: true },
    tooltip: {
      trigger: "item", confine: true, renderMode: "richText",
      formatter: ({ name, value }) => etiquetas.get(name) + "\n" + decimal.format(value) + unidad,
    },
    xAxis: {
      type: "value", splitNumber: 4, splitLine: { lineStyle: { color: color.rejilla } },
      axisLabel: { hideOverlap: true, formatter: (valor) => escala.format(valor) + unidad },
    },
    yAxis: {
      type: "category", inverse: true, data: filas.map((f) => f.corta),
      axisTick: { show: false },
      axisLabel: { interval: 0, width: Math.min(160, ancho * .38), overflow: "truncate", ellipsis: "…" },
    },
    series: [{
      type: "bar", barMaxWidth: 18,
      data: filas.map((f) => ({
        value: f.valor, clave: f.id,
        itemStyle: { color: f.id === activo ? color.principal : f.id === "00" ? color.secundaria : color.gris },
      })),
    }],
  };
  if (referencia) opcion.series[0].markLine = {
    silent: true, symbol: "none", lineStyle: { color: color.eje, type: "dashed" },
    label: { show: true, position: "start", formatter: referencia.etiqueta, color: color.eje },
    data: [{ xAxis: referencia.valor }],
  };
  return opcion;
}

function elegirAnio(valor) {
  if (!datos.anios.includes(Number(valor))) return;
  anio.value = valor;
  renderizar();
}

function elegirTerritorio(valor) {
  if (!Object.hasOwn(datos.territorios, valor) || valor === "00") return;
  territorio.value = valor;
  renderizar();
}

function elegirActividad(valor) {
  if (!datos.actividades.some(({ id }) => id === Number(valor))) return;
  actividad.value = String(valor);
  renderizar();
}

// Índice de volumen con 2019 = 100, encadenando las tasas anuales publicadas.
function indice2019(codigo) {
  const tasas = datos.tasas[codigo];
  const indice = { 2019: 100 };
  for (let y = 2020; y <= ultimoAnio; y++) indice[y] = indice[y - 1] * (1 + tasas[y] / 100);
  for (let y = 2019; y > datos.anios[0]; y--) indice[y - 1] = indice[y] / (1 + tasas[y] / 100);
  return indice;
}

// Desviación estándar muestral de tres tasas anuales consecutivas.
function volatilidad(codigo, anios) {
  const tasas = anios.map((y) => datos.tasas[codigo][y]);
  const media = tasas.reduce((s, v) => s + v, 0) / tasas.length;
  return Math.sqrt(tasas.reduce((s, v) => s + (v - media) ** 2, 0) / (tasas.length - 1));
}

// Aporte de cada actividad al crecimiento real, en puntos porcentuales.
// Peso de la actividad en el PIB corriente del año anterior × tasa de crecimiento en volumen de la actividad.
// Los impuestos netos se obtienen como la diferencia frente al crecimiento total del PIB, de modo que la suma es exacta.
function aportes(codigo, a) {
  const previo = datos.vaCorriente[codigo]?.[a - 1];
  const tasas = datos.tasasComparables[codigo]?.[a];
  if (!previo || !tasas || datos.tasas[codigo][a] == null) return null;
  const pibPrevio = datos.pibCorriente[codigo][a - 1];
  const filas = datos.actividades.map((item) => ({
    id: item.id, corta: item.corta, nombre: item.nombre, valor: previo[item.id] / pibPrevio * tasas[item.id],
  }));
  const suma = filas.reduce((s, f) => s + f.valor, 0);
  filas.push({ id: 14, corta: "Impuestos netos", nombre: "Impuestos menos subvenciones sobre los productos (diferencia frente al total)", valor: datos.tasas[codigo][a] - suma });
  return filas.sort((x, y) => y.valor - x.valor);
}

function especializacion(codigo, a) {
  const va = datos.vaCorriente[codigo][a];
  const nacional = datos.vaCorriente["00"][a];
  return datos.actividades.map((item) => {
    const pesoTerritorio = va[item.id] / va[13] * 100;
    const pesoCol = nacional[item.id] / nacional[13] * 100;
    return { id: item.id, corta: item.corta, nombre: item.nombre, valor: pesoTerritorio / pesoCol, pesoTerritorio, pesoCol };
  }).sort((x, y) => y.valor - x.valor);
}

function vocacion(filas, activo, ancho, nombre) {
  const opcion = comparacion(filas, activo, "", ancho);
  const porCorta = new Map(filas.map((fila) => [fila.corta, fila]));
  opcion.tooltip.formatter = ({ name }) => {
    const fila = porCorta.get(name);
    return fila.nombre + "\n" + decimal.format(fila.valor) + " veces el peso nacional\n" +
      decimal.format(fila.pesoTerritorio) + " % en " + nombre + " · " + decimal.format(fila.pesoCol) + " % en Colombia";
  };
  opcion.series[0].markLine = {
    silent: true, symbol: "none", label: { show: true, formatter: "Igual al país", color: color.eje, position: "start" },
    lineStyle: { color: color.eje, type: "dashed" }, data: [{ xAxis: 1 }],
  };
  opcion.grid.top = 22;
  return opcion;
}

function dispersion(a) {
  const puntos = ["00", ...caribe].map((id) => ({
    id, nombre: corta(id),
    value: [datos.perCapita[id][a] / 1e6, datos.ipm[a][id]],
  }));
  return {
    bec: {periodo:a},
    grid: { left: 12, right: 28, top: 28, bottom: 34, containLabel: true },
    tooltip: {
      trigger: "item", confine: true, renderMode: "richText",
      formatter: ({ data }) => data.nombre + "\nPIB per cápita: " + decimal.format(data.value[0]) + " millones\nPobreza multidimensional: " + decimal.format(data.value[1]) + " %",
    },
    xAxis: { type: "value", name: "PIB per cápita (millones de pesos)", nameLocation: "middle", nameGap: 26, scale: true, splitNumber: 5, splitLine: { lineStyle: { color: color.rejilla } } },
    yAxis: { type: "value", name: "Pobreza (%)", nameTextStyle: { align: "left" }, min: 0, splitLine: { lineStyle: { color: color.rejilla } }, axisLabel: { formatter: (v) => entero.format(v) + " %" } },
    series: [{
      type: "scatter", symbolSize: 14,
      labelLayout: { hideOverlap: true },
      data: puntos.map((p) => ({
        ...p, symbolSize: p.id === "13" ? 18 : 13,
        itemStyle: { color: p.id === "13" ? color.principal : p.id === "00" ? color.secundaria : color.gris },
        label: { show: true, position: p.value[0] > 38 ? "left" : "right", formatter: p.nombre, color: p.id === "13" ? color.principal : color.eje, fontWeight: p.id === "13" ? 700 : 400 },
      })),
    }],
  };
}

// Mismo cálculo de intensidad; azul si crece, naranja si cae, según el kit.
function tonoCrecimiento(valor) {
  if (valor == null) return "#d3d8df";
  const t = Math.min(Math.abs(valor) / 10, 1);
  const mezclar = (a, b) => a.map((c, i) => Math.round(c + (b[i] - c) * t));
  const base = [237, 242, 249];
  const rgb = valor >= 0 ? mezclar(base, [11, 55, 119]) : mezclar(base, [217, 106, 0]);
  return "rgb(" + rgb.join(",") + ")";
}

function mapaDeBloques(codigo, a, activo) {
  const va = datos.vaCorriente[codigo][a];
  const tasas = datos.tasasComparables[codigo][a];
  const total = va[13];
  return {
    tooltip: {
      confine: true, renderMode: "richText",
      formatter: ({ data }) => data.nombre + "\n" + decimal.format(data.value) + " miles de millones de pesos (" + decimal.format(data.peso) + " % del valor agregado)\n" +
        (data.tasa == null ? "Sin tasa de crecimiento para el primer año" : "Crecimiento real: " + decimal.format(data.tasa) + " %"),
    },
    series: [{
      type: "treemap", roam: false, nodeClick: false, breadcrumb: { show: false },
      width: "100%", height: "100%", top: 0, left: 0, squareRatio: 1.2,
      itemStyle: { borderColor: "#fff", borderWidth: 2, gapWidth: 2 },
      label: {
        show: true, overflow: "truncate", lineHeight: 16,
        formatter: ({ data }) => data.corta + "\n" + uno.format(data.peso) + " %",
        color: "#151a3b", fontSize: 13,
      },
      upperLabel: { show: false },
      data: datos.actividades.map((item) => {
        const tasa = tasas?.[item.id] ?? null;
        return {
          name: item.corta, corta: item.corta, nombre: item.nombre, clave: item.id,
          value: va[item.id], peso: va[item.id] / total * 100, tasa,
          itemStyle: {
            color: tonoCrecimiento(tasa),
            ...(item.id === activo ? { borderColor: color.principal, borderWidth: 4 } : {}),
          },
          label: { color: contrasteBEC(tonoCrecimiento(tasa)), fontWeight: item.id === activo ? 700 : 400 },
        };
      }),
    }],
  };
}

function mapaDeCalor(codigo, activo, a) {
  const anios = datos.anios.slice(1).map(String);
  const filas = datos.actividades.map((item) => item.corta);
  const valores = [];
  datos.actividades.forEach((item, fila) => {
    anios.forEach((y, columna) => {
      const v = datos.tasasComparables[codigo][y]?.[item.id];
      valores.push({ value: [columna, fila, v == null ? "-" : v], clave: item.id, anio: y });
    });
  });
  return {
    tooltip: {
      confine: true, renderMode: "richText",
      formatter: ({ data }) => filas[data.value[1]] + " · " + data.anio + "\n" + (data.value[2] === "-" ? "Sin dato" : "Crecimiento real: " + decimal.format(data.value[2]) + " %"),
    },
    grid: { left: 12, right: 12, top: 8, bottom: 58, containLabel: true },
    xAxis: { type: "category", data: anios, axisTick: { show: false }, splitArea: { show: false }, axisLabel: { interval: 1, hideOverlap: true } },
    yAxis: {
      type: "category", data: filas, inverse: true, axisTick: { show: false },
      axisLabel: {
        formatter: (valor) => valor === nombreActividad(activo) ? "{activo|" + valor + "}" : valor,
        rich: { activo: { fontWeight: 700, color: color.principal } },
      },
    },
    visualMap: {
      type: "piecewise", orient: "horizontal", left: "center", bottom: 0, itemWidth: 14, itemHeight: 10, itemGap: 10,
      textStyle: { color: color.eje, fontSize: 11 },
      pieces: [
        { lt: -10, label: "Cae más de 10 %", color: tonoCrecimiento(-10) },
        { gte: -10, lt: -3, label: "Cae 3 a 10 %", color: tonoCrecimiento(-6) },
        { gte: -3, lt: 0, label: "Cae hasta 3 %", color: tonoCrecimiento(-2) },
        { gte: 0, lt: 3, label: "Crece hasta 3 %", color: tonoCrecimiento(2) },
        { gte: 3, lt: 10, label: "Crece 3 a 10 %", color: tonoCrecimiento(6) },
        { gte: 10, label: "Crece más de 10 %", color: tonoCrecimiento(10) },
      ],
    },
    series: [{
      type: "heatmap", data: valores,
      itemStyle: { borderColor: "#fff", borderWidth: 1.5 },
      emphasis: { itemStyle: { borderColor: color.principal, borderWidth: 2 } },
      markArea: {
        silent: true, itemStyle: { color: "transparent", borderColor: color.principal, borderWidth: 1.5, borderType: "dashed" },
        data: [[{ xAxis: String(a) }, { xAxis: String(a) }]],
      },
    }],
  };
}

// Crecimiento real acumulado de una actividad entre el primer año de la serie y el año elegido:
// se encadenan las tasas anuales en volumen: (1 + g2006) × (1 + g2007) × … × (1 + gAño) − 1.
function crecimientoAcumulado(codigo, idActividad, a) {
  let factor = 1;
  for (const y of datos.anios.filter((y) => y > datos.anios[0] && y <= a)) {
    const g = datos.tasasComparables[codigo][y]?.[idActividad];
    if (g == null) return null;
    factor *= 1 + g / 100;
  }
  return (factor - 1) * 100;
}

function rankingCrecimiento(filas, activo, ancho) {
  const opcion = comparacion(filas, activo, " %", ancho);
  opcion.series[0].data = filas.map((f) => ({
    value: f.valor, clave: f.id,
    itemStyle: { color: f.valor >= 0 ? color.principal : color.malo, opacity: f.id === activo ? 1 : .9,
      ...(f.id === activo ? { borderColor: color.principal, borderWidth: 2 } : {}) },
    label: { show: true, position: f.valor >= 0 ? "right" : "left", formatter: (f.valor > 0 ? "+" : "") + uno.format(f.valor) + " %",
      color: f.id === activo ? color.principal : color.eje, opacity: 1, fontWeight: f.id === activo ? 700 : 400 },
  }));
  opcion.grid.right = 56;
  opcion.grid.left = 10;
  opcion.xAxis.min = (v) => Math.min(0, Math.floor(v.min / 5) * 5);
  return opcion;
}

const conItaed = ["08", "13", "20", "44"];

function crecimientoTrimestral(clave) {
  const indice = datos.itaed.series[clave];
  const resultado = {};
  datos.itaed.periodos.forEach((p, i) => {
    if (i >= 4) resultado[p] = (indice[i] / indice[i - 4] - 1) * 100;
  });
  return resultado;
}

function titular(texto) {
  porId("resumen").textContent = texto;
}

// ---------- Pestaña «El Caribe» ----------
function vistaCaribe(a) {
  const codigo = territorio.value;
  const nombre = datos.territorios[codigo];
  const cortoNombre = corta(codigo);
  const idActividad = Number(actividad.value);
  const rama = datos.actividades.find(({ id }) => id === idActividad);
  const pib = datos.pibCorriente[codigo];
  const pibCaribe = caribe.reduce((s, id) => s + datos.pibCorriente[id][a], 0);
  const tasa = datos.tasas[codigo][a];
  const inicioCrecimiento = datos.anios[1];
  const corteCrecimiento = Math.max(a, inicioCrecimiento);
  const tasaCorte = datos.tasas[codigo][corteCrecimiento];
  const notaCrecimiento = "Tasas de crecimiento disponibles desde " + inicioCrecimiento + ".";
  const anterior = a - 1;
  const hayAnterior = datos.anios.includes(anterior);
  const medianaCrec = mediana(caribe.map((id) => datos.tasas[id][corteCrecimiento]));
  const medianaPc = mediana(caribe.map((id) => datos.perCapita[id][a]));
  const aniosPobreza = Object.keys(datos.ipm).map(Number);
  const inicioPobreza = Math.min(...aniosPobreza);
  const cortePobreza = Math.max(inicioPobreza, Math.min(a, Math.max(...aniosPobreza)));
  const pobreza = datos.ipm[cortePobreza];
  const medianaIpm = mediana(caribe.map((id) => pobreza[id]));

  titular(cortoNombre + " · " + periodo(a) + ". El departamento generó el " + pct1(pib[a] / pibCaribe * 100) +
    " de todo lo que produjo el Caribe." + (tasa == null ? "" : " Frente al año anterior, su economía " +
      (tasa >= 0 ? "creció " : "se redujo ") + pct1(Math.abs(tasa)) + " al descontar el efecto de los precios."));

  const s1 = seccion("cifras", "Cifras clave", "Lo esencial del año, comparado con Colombia y con la mediana de los ocho departamentos del Caribe.");
  tarjeta(s1.kpis, "Producto interno bruto", billones(pib[a]),
    entero.format(pib[a]) + " miles de millones de pesos corrientes · " + uno.format(pib[a] / pibCaribe * 100) + " % del Caribe",
    "Valor de la producción final del territorio medido a los precios de cada año. Dato del DANE. La participación en el Caribe es el PIB del departamento ÷ la suma del PIB de los ocho departamentos × 100.",
    hayAnterior ? { cambio: pib[a] / pib[anterior] - 1, texto: uno.format((pib[a] / pib[anterior] - 1) * 100) + " % frente a " + anterior + " (precios corrientes)" } : null);
  const pc = datos.perCapita[codigo];
  tarjeta(s1.kpis, "PIB per cápita", millones(pc[a]),
    "Unos $ " + entero.format(Math.round(pc[a] / 12 / 1000) * 1000) + " al mes por persona · Colombia: " + millones(datos.perCapita["00"][a]) + " · Mediana del Caribe: " + millones(medianaPc),
    "PIB a precios corrientes dividido por la población del mismo territorio y año. Dato del DANE. No equivale al ingreso de las personas: es lo que tocaría a cada habitante si la producción se repartiera por igual. El valor mensual es el anual ÷ 12. La mediana del Caribe es el valor del medio de los ocho departamentos ordenados.",
    hayAnterior ? { cambio: pc[a] / pc[anterior] - 1, texto: uno.format((pc[a] / pc[anterior] - 1) * 100) + " % frente a " + anterior } : null);
  tarjeta(s1.kpis, "Crecimiento real", pct1(tasaCorte),
    "Colombia: " + pct1(datos.tasas["00"][corteCrecimiento]) + " · Mediana del Caribe: " + pct1(medianaCrec) +
    (a === corteCrecimiento ? "" : " · " + etiquetaCortePib(a, corteCrecimiento) + ". " + notaCrecimiento),
    "Cambio porcentual anual del PIB en volumen (sin el efecto de los precios). Cálculo: (PIB en volumen del año ÷ PIB en volumen del año anterior − 1) × 100.",
    tasa != null && datos.tasas[codigo][anterior] != null ? { cambio: tasa - datos.tasas[codigo][anterior], texto: uno.format(Math.abs(tasa - datos.tasas[codigo][anterior])) + " pp frente a " + anterior } : null);
  tarjeta(s1.kpis, "Pobreza multidimensional", pct1(pobreza[codigo]),
    "Colombia: " + pct1(pobreza["00"]) + " · Mediana del Caribe: " + pct1(medianaIpm) +
    (a === cortePobreza ? "" : " · " + etiquetaCortePib(a, cortePobreza) + ". Datos disponibles desde " + inicioPobreza + "."),
    "Porcentaje de personas en hogares con privaciones en al menos el 33 % de 15 indicadores de educación, niñez y juventud, trabajo, salud y vivienda. Dato del DANE (Encuesta Nacional de Calidad de Vida).",
    a === cortePobreza && datos.ipm[anterior] ? { cambio: pobreza[codigo] - datos.ipm[anterior][codigo], subirEsMalo: true, texto: uno.format(Math.abs(pobreza[codigo] - datos.ipm[anterior][codigo])) + " pp frente a " + anterior } : null);

  // Crecimiento
  const s2 = seccion("crecimiento", "¿Cuánto crece?", "La economía en el tiempo y frente a sus vecinos del Caribe.");
  const veces = pib[a] / pib[datos.anios[0]];
  const indice = indice2019(codigo);
  panel(s2.grilla, "¿Cómo ha crecido la economía desde " + datos.anios[0] + "?", nombre + " · Año seleccionado: " + periodo(a) + " · PIB en " + unidadMonetaria.toLowerCase() + " corrientes",
    "Serie del PIB medido a los precios de cada año. Los cambios reflejan tanto las cantidades producidas como los precios. Selecciona un punto para cambiar de año.",
    () => historico([serie(cortoNombre, pib, color.principal)], "", a), elegirAnio,
    { frase: a === datos.anios[0] ? "" : "Entre " + datos.anios[0] + " y " + a + " el PIB de " + cortoNombre + " se multiplicó por " + uno.format(veces) + " a precios corrientes; descontando los precios, su producción real es " + uno.format(indice[a] / indice[datos.anios[0]]) + " veces la de " + datos.anios[0] + "." });
  const ranking = caribe.map((id) => ({ id, corta: corta(id), nombre: datos.territorios[id], valor: datos.tasas[id][corteCrecimiento] }))
    .sort((x, y) => y.valor - x.valor);
  const puesto = ranking.findIndex((f) => f.id === codigo) + 1;
  panel(s2.grilla, "¿Quién creció más en el Caribe?", etiquetaCortePib(a, corteCrecimiento) + " · Crecimiento real de la economía frente al año anterior (%)",
    "Compara la variación anual del PIB en volumen de los ocho departamentos del Caribe. La línea punteada es la mediana regional. Selecciona una barra para explorar un departamento.",
    (ancho) => comparacion(ranking, codigo, " %", ancho, { valor: medianaCrec, etiqueta: "Mediana" }), elegirTerritorio,
    { frase: "En " + corteCrecimiento + ", " + cortoNombre + " ocupó el puesto " + puesto + " de 8 en crecimiento. La mediana del Caribe fue " + pct1(medianaCrec) + ".",
      nota: notaCrecimiento });

  // De qué vive
  const s3 = seccion("vocacion", "¿De qué vive " + cortoNombre + "?", "El tamaño de cada actividad en la economía y en qué se diferencia del país.");
  const va = datos.vaCorriente[codigo][a];
  const mayor = datos.actividades.map((item) => ({ ...item, valor: va[item.id] })).sort((x, y) => y.valor - x.valor)[0];
  panel(s3.grilla, "¿Qué produce " + cortoNombre + "?", "El tamaño de cada bloque indica el peso de la actividad · " + periodo(a) +
    (a === corteCrecimiento ? " · Azul: creció. Naranja: cayó." : ""),
    "Cada bloque es una actividad: su tamaño es el valor agregado a precios corrientes y su color indica si creció (azul) o cayó (naranja) en volumen frente al año anterior. Cálculo del peso: valor agregado de la actividad ÷ valor agregado total × 100. Selecciona un bloque para elegir la actividad.",
    () => mapaDeBloques(codigo, a, idActividad), elegirActividad,
    { ancho: true, actividad: rama.corta, nota: a === corteCrecimiento ? "" : notaCrecimiento, frase: mayor.corta + " es la actividad más grande de " + cortoNombre + ": " + uno.format(mayor.valor / va[13] * 100) + " % del valor agregado en " + a + "." });
  const filasVocacion = especializacion(codigo, a);
  const top = filasVocacion[0];
  panel(s3.grilla, "¿En qué se diferencia del país?", "1 = pesa lo mismo que en Colombia; 2 = pesa el doble · " + nombre + " · " + periodo(a),
    "Compara el peso de cada actividad en el departamento con su peso en el país. Un valor de 1 indica el mismo peso; 2, el doble. Cálculo: (valor agregado de la actividad ÷ valor agregado total del departamento) ÷ (lo mismo para Colombia), a precios corrientes. Selecciona una barra para elegir la actividad.",
    (ancho) => vocacion(filasVocacion, idActividad, ancho, cortoNombre), elegirActividad,
    { actividad: rama.corta, frase: "En " + cortoNombre + ", " + top.corta.toLowerCase() + " pesa " + uno.format(top.valor) + " veces lo que pesa en el país (" + uno.format(top.pesoTerritorio) + " % frente a " + uno.format(top.pesoCol) + " %)." });
  const filasAporte = aportes(codigo, corteCrecimiento);
  const actividadesAporte = filasAporte?.filter((f) => f.id !== 14) ?? [];
  const motor = tasaCorte >= 0 ? actividadesAporte[0] : actividadesAporte.at(-1);
  panel(s3.grilla, "¿Qué actividades empujaron o frenaron la economía?", "Puntos de crecimiento que aportó cada actividad · " + nombre + " · " + etiquetaCortePib(a, corteCrecimiento),
    "Cuántos puntos del crecimiento real del PIB aportó cada actividad; las barras a la izquierda restaron. Cálculo: peso de la actividad en el PIB corriente del año anterior × crecimiento real de la actividad. Los impuestos netos son la diferencia frente al crecimiento total, así que la suma de las barras es exactamente la tasa del PIB. Selecciona una barra para elegir la actividad.",
    (ancho) => comparacion(filasAporte, idActividad, " pp", ancho), elegirActividad,
    { actividad: rama.corta, frase: tasaCorte >= 0
        ? motor.corta + " fue la actividad que más empujó: aportó " + decimal.format(motor.valor) + " de los " + decimal.format(tasaCorte) + " puntos de crecimiento."
        : motor.corta + " fue la actividad que más frenó: restó " + decimal.format(Math.abs(motor.valor)) + " puntos a una economía que cayó " + decimal.format(Math.abs(tasaCorte)) + " %.",
      nota: notaCrecimiento });

  // Sectores en el tiempo
  const s4 = seccion("sectores", "¿Qué sectores jalan y cuáles frenan?", "Cuánto creció o cayó cada actividad en el año elegido, descontando el efecto de los precios.");
  const tasasAnio = datos.tasasComparables[codigo][corteCrecimiento];
  const filasRanking = tasasAnio ? datos.actividades.map((item) => ({ id: item.id, corta: item.corta, nombre: item.nombre, valor: tasasAnio[item.id] }))
    .filter((f) => f.valor != null).sort((x, y) => y.valor - x.valor) : [];
  const lider = filasRanking[0];
  const colero = filasRanking.at(-1);
  const elegida = filasRanking.find((f) => f.id === idActividad);
  const conSigno = (v) => (v > 0 ? "+" : "") + uno.format(v) + " %";
  const cayeron = filasRanking.filter((f) => f.valor < 0).length;
  panel(s4.grilla, "¿Qué actividades crecieron más en " + corteCrecimiento + "?", nombre + " · " + etiquetaCortePib(a, corteCrecimiento) + " · Frente a " + (corteCrecimiento - 1) + " (%)",
    "Cuánto creció o cayó la producción de cada actividad en el año elegido frente al año anterior, sin contar el efecto de los precios. Verde azulado: creció; terracota: cayó. El DANE publica esta tasa en el Cuadro 2 de resultados por actividad económica. Se calcula como (valor agregado en volumen del año ÷ valor agregado en volumen del año anterior − 1) × 100. Cambia el año en el filtro de arriba para ver otro año. Selecciona una barra para elegir la actividad.",
    filasRanking.length ? (ancho) => rankingCrecimiento(filasRanking, idActividad, ancho) : null, elegirActividad,
    { ancho: true, actividad: rama.corta,
      frase: filasRanking.length ? "En " + corteCrecimiento + ", " + lider.corta.toLowerCase() + " fue la actividad que más creció en " + cortoNombre + " (" + conSigno(lider.valor) + ") y " + colero.corta.toLowerCase() + " la que " + (colero.valor < 0 ? "más cayó" : "menos creció") + " (" + conSigno(colero.valor) + ")." +
        (cayeron ? " " + cayeron + (cayeron === 1 ? " actividad cayó" : " actividades cayeron") + "." : " Todas las actividades crecieron.") +
        (elegida && elegida !== lider && elegida !== colero ? " " + elegida.corta + ": " + conSigno(elegida.valor) + "." : "") : "",
      nota: "El tablero ordena las tasas publicadas por el DANE en el Cuadro 2. Cada tasa compara el valor agregado en volumen de una actividad con el del año anterior. " + notaCrecimiento });

  // Cómo va 2026
  const ultimo = datos.itaed.periodos.at(-1);
  const trimestres = datos.itaed.periodos.slice(4);
  const nacional = crecimientoTrimestral("00");
  const tieneItaed = conItaed.includes(codigo);
  const s5 = seccion("2026", "¿Cómo va " + ultimo.slice(0, 4) + "?", "Este seguimiento muestra el último corte trimestral publicado por el DANE. El filtro de año se aplica a las secciones anuales.");
  if (tieneItaed) {
    const propio = crecimientoTrimestral(codigo);
    panel(s5.grilla, "¿Cómo le va a la economía de " + cortoNombre + " trimestre a trimestre?", "Toda la economía, no por actividad · Crecimiento frente al mismo trimestre del año anterior (%)",
      "Indicador Trimestral de Actividad Económica Departamental (ITAED) del DANE. Mide la economía completa del departamento; el DANE no lo publica por actividad, por eso el filtro de actividad no lo cambia. Cálculo: (índice del trimestre ÷ índice del mismo trimestre del año anterior − 1) × 100. Las cifras de 2024 a 2026 son provisionales o preliminares.",
      () => historico([serie(cortoNombre, propio, color.principal, trimestres), serie("Colombia", nacional, color.secundaria, trimestres)], " %", null, trimestres), null,
      { frase: "Entre " + { I: "enero y marzo", II: "abril y junio", III: "julio y septiembre", IV: "octubre y diciembre" }[ultimo.split("-")[1]] + " de " + ultimo.slice(0, 4) + ", la economía de " + cortoNombre + " creció " + pct1(propio[ultimo]) + " frente al mismo periodo del año anterior; la de Colombia, " + pct1(nacional[ultimo]) + "." });
  } else {
    const anual = Object.fromEntries(datos.anios.filter((y) => y >= 2015).map((y) => [y, datos.tasas[codigo][y]]));
    const nacionalAnual = Object.fromEntries(datos.anios.filter((y) => y >= 2015).map((y) => [y, datos.tasas["00"][y]]));
    const ejeAnual = datos.anios.filter((y) => y >= 2015).map(String);
    panel(s5.grilla, "¿Cómo le va a la economía de " + cortoNombre + " año a año?", "Toda la economía · Crecimiento real frente al año anterior (%) · último dato: " + periodo(ultimoAnio),
      "El DANE todavía no publica el indicador trimestral de " + nombre + " por separado: lo incluye en un grupo con otros departamentos del país, que no sirve para describir a uno solo. Por eso aquí se muestra el crecimiento anual del PIB en volumen, cuyo último dato es " + periodo(ultimoAnio) + ".",
      () => historico([serie(cortoNombre, anual, color.principal, ejeAnual), serie("Colombia", nacionalAnual, color.secundaria, ejeAnual)], " %", null, ejeAnual), null,
      { frase: "El DANE aún no publica el dato trimestral de " + cortoNombre + ". Su último dato anual: creció " + pct1(datos.tasas[codigo][ultimoAnio]) + " en " + ultimoAnio + " (Colombia: " + pct1(datos.tasas["00"][ultimoAnio]) + ")." });
  }
  const filasTrim = [...conItaed, "00"].map((id) => ({ id, corta: corta(id), nombre: datos.territorios[id], valor: crecimientoTrimestral(id)[ultimo] }))
    .sort((x, y) => y.valor - x.valor);
  panel(s5.grilla, "¿Cómo les fue en el último trimestre?", ultimo + " · Crecimiento frente al mismo trimestre del año anterior (%)",
    "Último trimestre publicado por el DANE para los departamentos del Caribe que tienen dato trimestral propio (Atlántico, Bolívar, Cesar y La Guajira) y para Colombia. Selecciona una barra para explorar ese departamento.",
    (ancho) => comparacion(filasTrim, tieneItaed ? codigo : null, " %", ancho), (id) => { if (id !== "00") elegirTerritorio(id); },
    { frase: tieneItaed ? cortoNombre + " ocupa el puesto " + (filasTrim.filter((f) => f.id !== "00").findIndex((f) => f.id === codigo) + 1) + " de 4 entre los departamentos del Caribe con dato trimestral." : cortoNombre + " no aparece porque el DANE todavía no publica su dato trimestral por separado." });

  porId("fuentes").textContent = fuente + " PIB por departamento y por habitante, valor agregado por actividad, Indicador Trimestral de Actividad Económica Departamental (ITAED) y Pobreza multidimensional departamental. Medianas, participaciones, especialización y aportes al crecimiento: cálculos propios.";
}

// ---------- Pestaña «Bolívar en contexto» ----------
function vistaContexto(a) {
  const pibCaribe = caribe.reduce((suma, id) => suma + datos.pibCorriente[id][a], 0);
  const poblacion = (id) => datos.pibCorriente[id][a] * 1e9 / datos.perCapita[id][a];
  const poblacionCaribe = caribe.reduce((suma, id) => suma + poblacion(id), 0);
  const pesoCaribe = datos.pibCorriente["13"][a] / pibCaribe * 100;
  const pesoPoblacion = poblacion("13") / poblacionCaribe * 100;
  const aniosMunicipales = Object.keys(datos.valorMunicipal).map(Number);
  const inicioMunicipal = Math.min(...aniosMunicipales);
  const corteMunicipal = Math.max(inicioMunicipal, Math.min(a, Math.max(...aniosMunicipales)));
  const valoresMunicipales = datos.valorMunicipal[corteMunicipal];
  const totalMunicipal = Object.values(valoresMunicipales).reduce((s, v) => s + v, 0);
  const indices = { 13: indice2019("13"), "00": indice2019("00") };
  const relPc = datos.perCapita["13"][a] / datos.perCapita["00"][a] * 100;
  const pobreza = datos.ipm[a];
  const aniosPobreza = Object.keys(datos.ipm).map(Number);
  const inicioPobreza = Math.min(...aniosPobreza);
  const cortePobreza = Math.max(inicioPobreza, Math.min(a, Math.max(...aniosPobreza)));
  const pobrezaComparada = datos.ipm[cortePobreza];

  titular("Bolívar · " + periodo(a) + ". El departamento generó el " + pct1(pesoCaribe) + " de todo lo que produjo el Caribe. En Bolívar vivía el " + pct1(pesoPoblacion) +
    " de la población de la región." + (pobreza ? " El " + pct1(pobreza["13"]) + " de sus habitantes vivía en hogares con carencias en aspectos como educación, salud o vivienda." : ""));

  const s1 = seccion("cifras-bolivar", "Cifras clave", "Bolívar · " + periodo(a));
  const puestoCaribe = 1 + caribe.filter((id) => datos.pibCorriente[id][a] > datos.pibCorriente["13"][a]).length;
  tarjeta(s1.kpis, "Peso en el Caribe", pct1(pesoCaribe), "Puesto " + puestoCaribe + " de " + caribe.length + " por tamaño de su economía",
    "Participación de Bolívar en la producción regional a precios corrientes. Cálculo: PIB de Bolívar ÷ suma del PIB de los ocho departamentos del Caribe × 100.");
  tarjeta(s1.kpis, "Producción por habitante frente al país", pct1(relPc), "Por cada $ 100 que produce un colombiano promedio, un bolivarense produce $ " + entero.format(relPc),
    "Cuánto produce un habitante de Bolívar frente al promedio nacional. Cálculo: PIB per cápita de Bolívar ÷ PIB per cápita de Colombia × 100.");
  tarjeta(s1.kpis, "Peso de Cartagena", pct1(valoresMunicipales["13001"] / totalMunicipal * 100),
    "Del valor agregado de Bolívar · " + etiquetaCortePib(a, corteMunicipal),
    "Parte del valor agregado de los 46 municipios que se genera en Cartagena. Cálculo: valor agregado de Cartagena ÷ suma del valor agregado municipal de Bolívar × 100, a precios corrientes.");
  const diferencia2019 = indices["13"][a] - 100;
  const lectura2019 = diferencia2019 === 0 ? "Nivel del año base" :
    decimal.format(Math.abs(diferencia2019)) + (diferencia2019 > 0 ? " % por encima de 2019" : " % por debajo de 2019");
  tarjeta(s1.kpis, "Actividad frente a 2019", uno.format(indices["13"][a]), lectura2019 + " · Colombia: " + uno.format(indices["00"][a]),
    "Nivel del PIB en volumen comparado con 2019, el último año antes de la pandemia. Un valor mayor que 100 indica que la economía produce más que en 2019. Cálculo: se encadenan las tasas de crecimiento anual en volumen publicadas por el DANE partiendo de 2019 = 100.");

  const s2 = seccion("pais", "Bolívar en el país", "Su peso en la economía nacional y lo que esa producción significa para la gente.");
  const pesoNacional = Object.fromEntries(datos.anios.map((y) => [y, datos.pibCorriente["13"][y] / datos.pibCorriente["00"][y] * 100]));
  panel(s2.grilla, "¿Cuánto pesa Bolívar en la economía del país?", periodo(a) + " · Participación en el PIB corriente de Colombia (%)",
    "Porcentaje del PIB de Colombia que se produce en Bolívar. Cálculo: PIB corriente de Bolívar ÷ PIB corriente de Colombia × 100. Selecciona un punto para cambiar de año.",
    () => historico([serie("Bolívar", pesoNacional, color.principal)], " %", a), elegirAnio,
    { frase: "En " + a + ", Bolívar aportó el " + porcentaje(pesoNacional[a]) + " del PIB corriente nacional." });
  panel(s2.grilla, "¿Cómo se comparan la producción y la pobreza?", etiquetaCortePib(a, cortePobreza) + " · PIB per cápita y pobreza multidimensional",
    "Cada punto representa un territorio. El eje horizontal muestra el PIB por habitante y el vertical muestra el porcentaje de personas en pobreza multidimensional.",
    () => dispersion(cortePobreza), null,
    { frase: "En " + cortePobreza + ", el PIB por habitante fue de " + millones(datos.perCapita["13"][cortePobreza]) + " en Bolívar y " + millones(datos.perCapita["08"][cortePobreza]) + " en Atlántico. La pobreza multidimensional fue del " + pct1(pobrezaComparada["13"]) + " y del " + pct1(pobrezaComparada["08"]) + ", respectivamente.",
      nota: "Datos de pobreza multidimensional disponibles desde " + inicioPobreza + "." });

  const s3 = seccion("territorio", "¿Dónde se produce en Bolívar?", "La economía del departamento, municipio por municipio.");
  mapaMunicipalPib(s3.grilla, a, { inicio: inicioMunicipal, corte: corteMunicipal, valores: valoresMunicipales, total: totalMunicipal });

  const s4 = seccion("resiliencia", "Caídas y recuperación", "Cómo resiste Bolívar los golpes y qué tan estable es su crecimiento.");
  const desdeIndice = (codigo) => Object.fromEntries(datos.anios.map((y) => [y, indices[codigo][y]]));
  const recuperacion = datos.anios.find((y) => y > 2020 && indices["13"][y] >= 100);
  panel(s4.grilla, "¿Cuánto tardó Bolívar en recuperarse de la pandemia?", "Año seleccionado: " + periodo(a) + " · Índice de producción real (2019 = 100)",
    "Compara el nivel de actividad de cada año con el de 2019. Permite ver cuánto cayó la economía en 2020 y cuándo recuperó su nivel previo. Cálculo: tasas anuales en volumen encadenadas con 2019 = 100. Selecciona un punto para cambiar de año.",
    () => historico([serie("Bolívar", desdeIndice("13"), color.principal), serie("Colombia", desdeIndice("00"), color.secundaria)], "", a), elegirAnio,
    { frase: "En " + a + ", el índice fue de " + uno.format(indices["13"][a]) + " en Bolívar y de " + uno.format(indices["00"][a]) + " en Colombia." +
      (recuperacion && a >= recuperacion ? " Bolívar recuperó su nivel de 2019 en " + recuperacion + "." : "") });
  const inicioVolatilidad = Math.max(2008, Math.min(a, ultimoAnio - 2));
  const aniosVolatilidad = [inicioVolatilidad, inicioVolatilidad + 1, inicioVolatilidad + 2];
  const filasVolatilidad = ["00", ...caribe].map((id) => ({ id, corta: corta(id), nombre: corta(id), valor: volatilidad(id, aniosVolatilidad) }))
    .sort((x, y) => y.valor - x.valor);
  const volBolivar = filasVolatilidad.find(({ id }) => id === "13").valor;
  const volColombia = filasVolatilidad.find(({ id }) => id === "00").valor;
  const medianaVol = mediana(filasVolatilidad.filter(({ id }) => id !== "00").map(({ valor }) => valor));
  panel(s4.grilla, "¿Qué tan estable es el crecimiento?", inicioVolatilidad + "–" + aniosVolatilidad.at(-1) + " · Variación de las tasas de crecimiento (puntos porcentuales)",
    "Se calcula la desviación estándar muestral de tres tasas anuales consecutivas del PIB en volumen. Una barra más corta indica tasas más cercanas entre sí. La línea punteada muestra la mediana de los ocho departamentos del Caribe.",
    (ancho) => comparacion(filasVolatilidad, "13", " pp", ancho, { valor: medianaVol, etiqueta: "Mediana" }), null,
    { frase: "En estos tres años, la dispersión del crecimiento fue de " + decimal.format(volBolivar) + " puntos porcentuales en Bolívar y de " + decimal.format(volColombia) + " en Colombia.",
      nota: (inicioVolatilidad === a ? "" : "Año seleccionado: " + a + ". Se muestra la ventana completa más cercana. ") +
        "La primera ventana disponible en este gráfico es 2008–2010." });

  porId("fuentes").textContent = fuente + " PIB por departamento y por habitante, valor agregado por municipio y Marco Geoestadístico Nacional. DANE, Pobreza multidimensional departamental (Encuesta Nacional de Calidad de Vida). Participaciones, índice 2019 = 100 y volatilidad: cálculos propios.";
}

// ---------- Descarga de datos ----------
function filasDatos() {
  const filas = [["Tabla", "Territorio", "Periodo", "Variable", "Valor", "Unidad"]];
  const nombre = (id) => id === "resto" ? "Resto" : datos.territorios[id] ?? id;
  const agregar = (tabla, id, periodoTxt, variable, valor, unidad) => {
    if (valor == null) return;
    filas.push([tabla, nombre(id), periodoTxt, variable, decimal.format(valor).replace(/\./g, ""), unidad]);
  };
  for (const [id, serieId] of Object.entries(datos.pibCorriente)) for (const [y, v] of Object.entries(serieId)) agregar("PIB a precios corrientes", id, y, "PIB", v, "Miles de millones de pesos");
  for (const [id, serieId] of Object.entries(datos.perCapita)) for (const [y, v] of Object.entries(serieId)) agregar("PIB per cápita", id, y, "PIB per cápita", v, "Pesos");
  for (const [id, serieId] of Object.entries(datos.tasas)) for (const [y, v] of Object.entries(serieId)) agregar("Crecimiento del PIB en volumen", id, y, "PIB", v, "%");
  for (const [id, serieId] of Object.entries(datos.vaCorriente)) for (const [y, ramas] of Object.entries(serieId)) for (const [k, v] of Object.entries(ramas))
    agregar("Valor agregado a precios corrientes", id, y, k === "13" ? "Valor agregado total" : k === "14" ? "Impuestos netos" : nombreActividad(Number(k)), v, "Miles de millones de pesos");
  for (const [id, serieId] of Object.entries(datos.tasasComparables)) for (const [y, ramas] of Object.entries(serieId)) for (const [k, v] of Object.entries(ramas))
    agregar("Crecimiento del valor agregado en volumen", id, y, nombreActividad(Number(k)), v, "%");
  for (const [y, terr] of Object.entries(datos.ipm)) for (const [id, v] of Object.entries(terr)) if (id !== "caribe") agregar("Pobreza multidimensional", id, y, "Incidencia", v, "% de personas");
  const municipios = new Map(datos.municipios);
  for (const [y, terr] of Object.entries(datos.valorMunicipal)) for (const [id, v] of Object.entries(terr))
    filas.push(["Valor agregado municipal", municipios.get(id) + " (" + id + ")", y, "Valor agregado", decimal.format(v).replace(/\./g, ""), "Miles de millones de pesos"]);
  for (const [id, valores] of Object.entries(datos.itaed.series)) valores.forEach((v, i) => agregar("ITAED (índice 2015 = 100)", id, datos.itaed.periodos[i], "Índice", v, "Índice"));
  return filas;
}

function descargarDatos() {
  const filas = filasDatos();
  const csv = "﻿" + filas.map((f) => f.map((c) => /[;"\n]/.test(String(c)) ? '"' + String(c).replace(/"/g, '""') + '"' : c).join(";")).join("\r\n");
  const enlace = document.createElement("a");
  enlace.href = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
  enlace.download = "pib-bolivar-en-cifras-datos.csv";
  document.body.append(enlace);
  enlace.click();
  enlace.remove();
  setTimeout(() => URL.revokeObjectURL(enlace.href), 1000);
}

// ---------- Índice de secciones: resalta la sección visible ----------
const vigia = new IntersectionObserver((entradas) => {
  for (const entrada of entradas) {
    if (!entrada.isIntersecting) continue;
    porId("indice").querySelectorAll("a").forEach((a) => {
      if (a.getAttribute("href") === "#" + entrada.target.id) a.setAttribute("aria-current", "true");
      else a.removeAttribute("aria-current");
    });
  }
}, { rootMargin: "-35% 0px -55% 0px" });

function renderizar() {
  iniciarAnimacionesBEC();
  document.querySelectorAll(".valor[data-clave]").forEach(el => {
    const actual = el.querySelector("[data-actual]");
    if (actual) valoresAnimados.set(el.dataset.clave, Number(actual.dataset.actual));
  });
  observador.disconnect();
  vigia.disconnect();
  for (const grafico of graficos.values()) grafico.dispose();
  graficos.clear();
  porId("contenido").replaceChildren();
  porId("indice").replaceChildren();
  const a = Number(anio.value);
  if (vista === "contexto") vistaContexto(a);
  else vistaCaribe(a);
  porId("contenido").querySelectorAll(".seccion").forEach((s) => vigia.observe(s));
  finalizarVistaBEC();
}

function abrirVista() {
  const siguiente = vistasPorRuta.get(location.hash) ?? (vista || "caribe");
  if (vista === siguiente) return;
  vista = siguiente;
  porId("campo-territorio").hidden = vista !== "caribe";
  porId("campo-actividad").hidden = vista !== "caribe";
  document.querySelectorAll("[data-vista]").forEach((enlace) => {
    if (enlace.dataset.vista === vista) enlace.setAttribute("aria-current", "page");
    else enlace.removeAttribute("aria-current");
  });
  renderizar();
  window.scrollTo({ top: 0 });
}

function restablecer() {
  territorio.value = valoresIniciales.territorio;
  anio.value = valoresIniciales.anio;
  actividad.value = valoresIniciales.actividad;
  restablecerMapaPib();
}

opciones(territorio, [
  ["13", datos.territorios["13"]],
  ...Object.entries(datos.territorios).filter(([id]) => id !== "13" && id !== "00"),
]);
opciones(anio, datos.anios.toReversed().map((a) => [a, periodo(a)]));
opciones(actividad, datos.actividades.map(({ id, corta }) => [id, corta]));
restablecer();
for (const selector of [territorio, anio, actividad]) selector.addEventListener("change", renderizar);
porId("reiniciar").addEventListener("click", () => {
  restablecer();
  renderizar();
});
porId("descargar").addEventListener("click", descargarDatos);
window.addEventListener("hashchange", abrirVista);
abrirVista();
BEC.init();

