"""Genera una copia de revisión de Demografía con el kit BEC, sin tocar el aprobado."""
import hashlib
import json
import re
import shutil
import sys
from html import escape, unescape
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parents[2]
PROJECT = SITE.parent
KIT = SITE / "kit_diseno_bolivar_en_cifras"
SOURCE = SITE / "archivo_versiones/demografia/2026-12-08-aprobacion-kit/fuentes_originales/poblacion_aprobada_antes_kit.html"
DEST = SITE / "tableros/aprobados/sociales/demografia/poblacion.html"
RES = SITE / "recursos/tableros/demografia_kit"


def add_dashboard_interactions(html):
    """Añade lecturas accesibles y CSV a la copia, sin modificar sus cálculos."""
    def once(source, old, new, label):
        if old not in source:
            raise ValueError(f"No se pudo integrar {label}: cambió el punto de inserción")
        return source.replace(old, new, 1)

    # Download and reset remain at opposite ends of the shared filter container.
    reset = '<button id="reiniciar" type="button" aria-label="Restablecer filtros" title="Restablecer filtros">'
    download = '''<button id="descargar-csv" type="button" aria-label="Descargar CSV completo de la vista activa" aria-describedby="ayuda-descarga-csv" title="Descargar CSV completo de la vista activa"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12m0 0 4-4m-4 4-4-4"/><path d="M5 15v4a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-4"/></svg><span class="sr-only" id="ayuda-descarga-csv">Incluye todos los años de las series visibles bajo los filtros de municipio y sexo; añade los detalles del año activo para mapas, pirámides y causas. Exporta todos los registros disponibles, no solo las filas mostradas en pantalla.</span></button>'''
    html = once(html, reset, download + "\n    " + reset, "botón CSV")

    # Card definitions retain their source wording, now styled as the same compact key card.
    html = once(html,
        "'<article class=\"kpi\"><h2 class=\"con-ayuda\"><button class=\"titulo-ayuda\" type=\"button\" aria-describedby=\"ayuda-' + id + '\">' +\n    titulo + '</button><span class=\"ayuda\" role=\"tooltip\" id=\"ayuda-' + id + '\">' + texto(definicion) +\n    '</span></h2><p class=\"valor\">' + valor + '</p><p class=\"detalle\">' + lectura + '</p>' +",
        "'<article class=\"kpi\"><h2 class=\"con-ayuda\"><button class=\"titulo-ayuda\" type=\"button\" aria-expanded=\"false\" aria-describedby=\"ayuda-' + id + '\">' +\n    titulo + '</button><span class=\"ayuda\" role=\"tooltip\" id=\"ayuda-' + id + '\"><strong class=\"ayuda-titulo\">Dato clave</strong><span class=\"ayuda-etiqueta\">Definición formal</span><br>' + texto(definicion) +\n    '</span></h2><p class=\"valor\">' + valor + '</p><p class=\"detalle\">' + lectura + '</p>' +",
        "definiciones KPI")

    # Shared tooltip builder plus a live region for keyboard traversal of chart points.
    txt_anchor = 'const texto = (valor) => String(valor).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll(\'"\', "&quot;");'
    tip_helpers = '''
function tooltipGrafico(id, campos) {
  if (document.activeElement === $(id)) {
    const live = $(id + "-lectura-teclado");
    if (live) live.textContent = [campos.titulo, campos.periodo, campos.valor, campos.unidad,
      campos.descripcion, campos.interpretacion].filter(Boolean).join(". ");
  }
  return tooltipFormal(campos.definicion || campos.descripcion);
}
function tooltipFormal(definicion) {
  const segura=String(definicion ?? "").replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;");
  return '<div class="tooltip-bec" role="note"><span class="tooltip-bec__tag">Dato clave</span><p><b>Definici?n formal:</b> '+segura+'</p></div>';
}
function prepararTooltipCelda() {
  const root = $("principal"), tip = document.createElement("div");
  tip.id = "tooltip-celda-bec"; tip.className = "tooltip-celda-bec"; tip.setAttribute("role", "tooltip"); tip.setAttribute("aria-live", "polite"); tip.hidden = true; root.append(tip);
  let activo = null;
  const ocultar = (celda) => { if (celda) celda.removeAttribute("aria-describedby"); tip.hidden = true; activo = null; };
  const mostrarCelda = (celda) => {
    if (!celda?.hasAttribute("data-bec-tip")) return;
    activo = celda; tip.innerHTML = tooltipFormal(celda.dataset.becDefinicion);
    tip.hidden = false; celda.setAttribute("aria-describedby", tip.id);
    const r = celda.getBoundingClientRect(), w = Math.min(310, innerWidth - 24);
    tip.style.left = Math.max(12, Math.min(r.left, innerWidth - w - 12)) + "px";
    tip.style.top = (r.bottom + 8 + 170 < innerHeight ? r.bottom + 8 : Math.max(8, r.top - 170)) + "px";
  };
  root.addEventListener("pointerover", e => { const c=e.target.closest("td[data-bec-tip]"); if(c) mostrarCelda(c); });
  root.addEventListener("pointerout", e => { const c=e.target.closest("td[data-bec-tip]"); if(c && !c.contains(e.relatedTarget)) ocultar(c); });
  root.addEventListener("focusin", e => { const c=e.target.closest("td[data-bec-tip]"); if(c) mostrarCelda(c); });
  root.addEventListener("focusout", e => { const c=e.target.closest("td[data-bec-tip]"); if(c && !c.contains(e.relatedTarget)) ocultar(c); });
  root.addEventListener("click", e => { const c=e.target.closest("td[data-bec-tip]"); if(c) mostrarCelda(c); });
  root.addEventListener("keydown", e => { if(e.key === "Escape" && activo) ocultar(activo); });
}
function conectarAyudasKpi() {
  const cards = $("tarjetas");
  cards.addEventListener("click", e => {
    const b=e.target.closest(".titulo-ayuda"); if(!b) return;
    const opened=b.getAttribute("aria-expanded") === "true";
    b.setAttribute("aria-expanded", String(!opened));
    if(opened) b.blur();
  });
  cards.addEventListener("focusout", e => { const b=e.target.closest(".titulo-ayuda"); if(b) b.setAttribute("aria-expanded","false"); });
  cards.addEventListener("keydown", e => { if(e.key === "Escape"){const b=e.target.closest(".titulo-ayuda");if(b){b.setAttribute("aria-expanded","false");b.blur();}} });
}
'''
    html = once(html, txt_anchor, txt_anchor + tip_helpers, "ayudantes de tooltip")

    # Charts become keyboard traversable: arrows/Home/End reveal the same point tooltip.
    old_prepare = '''  const grafico = graficos[id] = echarts.init($(id), "becDemografia");
  new ResizeObserver(() => {
    if ($(id).clientWidth) grafico.resize();
  }).observe($(id));
  if (alPulsar) grafico.on("click", alPulsar);'''
    new_prepare = r'''  const elemento = $(id), grafico = graficos[id] = echarts.init(elemento, "becDemografia");
  elemento.tabIndex = 0;
  elemento.setAttribute("aria-keyshortcuts", "ArrowLeft ArrowRight ArrowUp ArrowDown Home End");
  const live = document.createElement("span"); live.id = id + "-lectura-teclado"; live.className = "sr-only"; live.setAttribute("aria-live", "polite"); elemento.insertAdjacentElement("afterend", live);
  elemento.setAttribute("aria-describedby", [elemento.getAttribute("aria-describedby"), live.id].filter(Boolean).join(" "));
  let indiceTeclado = 0;
  const mostrarPunto = () => {
    grafico.dispatchAction({type:"showTip",seriesIndex:0,dataIndex:indiceTeclado});
    const option=grafico.getOption(), serie=option.series?.[0], tip=option.tooltip?.[0];
    if(serie?.type==="map" && typeof tip?.formatter==="function"){
      const punto=serie.data?.[indiceTeclado];
      if(punto){const html=tip.formatter({...punto,dataIndex:indiceTeclado,name:punto.name});live.textContent=String(html).replace(/<[^>]*>/g," ").replace(/&nbsp;/g," ").replace(/&amp;/g,"&").replace(/\s+/g," ").trim();}
    }
  };
  elemento.addEventListener("focus", mostrarPunto);
  elemento.addEventListener("keydown", e => {
    const option=grafico.getOption(), serie=option.series?.[0], n=serie?.data?.length ?? 0;
    if(!n) return;
    if(e.key === "Home"){indiceTeclado=0;} else if(e.key === "End"){indiceTeclado=n-1;}
    else if(["ArrowRight","ArrowDown"].includes(e.key)){indiceTeclado=(indiceTeclado+1)%n;}
    else if(["ArrowLeft","ArrowUp"].includes(e.key)){indiceTeclado=(indiceTeclado+n-1)%n;}
    else return;
    e.preventDefault(); mostrarPunto();
  });
  new ResizeObserver(() => { if (elemento.clientWidth) grafico.resize(); }).observe(elemento);
  if (alPulsar) grafico.on("click", alPulsar);'''
    html = once(html, old_prepare, new_prepare, "navegación de gráficos por teclado")

    # Pyramids: contextual sex, age, value, share, and comparison where that comparison exists.
    old_pyramid_tip = re.compile(r'formatter: \(items\) => texto\(items\[0\]\.name\) \+\s+items\.map\(\(item\) => "<br>" \+ item\.marker \+ item\.seriesName \+ ".*?" \+ mostrar\(Math\.abs\(item\.value\)\)\)\.join\(""\)')
    new_pyramid_tip = '''formatter: (items) => {
      if (!items?.length) return "";
      const indice = items[0].dataIndex, grupo = items[0].name;
      const valores = items.map(item => item.seriesName + ": " + mostrar(Math.abs(item.value)) + " personas").join("; ");
      const lecturas = items.map(item => {
        const sexoIndice = item.seriesName.startsWith("Hombres") ? 0 : 1;
        const valor = Math.abs(item.value), totalGrupo = sumar(r.grupos[indice].slice(0,2));
        let lectura = totalGrupo ? "Representa " + mostrar(cociente(valor,totalGrupo,100),decimal) + " % de las personas de este grupo de edad." : "No hay base comparable para calcular la proporción del grupo.";
        if (previo?.grupos?.[indice]) {
          const actual = r.grupos[indice][sexoIndice], anterior = previo.grupos[indice][sexoIndice], delta = actual - anterior;
          const pct = cociente(delta,anterior,100);
          lectura += " Frente a " + comparar + ", " + (delta > 0 ? "aumentó " : delta < 0 ? "disminuyó " : "se mantuvo") + (delta ? mostrar(Math.abs(delta)) + " personas" + (pct === null ? "" : " (" + mostrar(Math.abs(pct),decimal) + " %)" ) : " en este grupo y sexo") + ".";
        }
        return lectura;
      }).join(" ");
      return tooltipGrafico("piramide", {titulo:"Pirámide poblacional · " + grupo, periodo:lugar + " · " + y + (previo ? " frente a " + comparar : "") + " · " + sexoTexto,
        valor:valores, descripcion:poblacion.definicion, interpretacion:lecturas, fuente:"DANE · Proyecciones de población"});
    }'''
    html, coincidencias = old_pyramid_tip.subn(lambda _: new_pyramid_tip, html, count=1)
    if coincidencias != 1:
        raise ValueError("No se pudo integrar el tooltip de pir?mide poblacional")

    # Annual event series, including the partial-period warning already used by the dashboard.
    series_anchor = '...base, color: [color.teal, color.plum], grid: { left: 54, right: 15, top: 19, bottom: 12 },'
    series_tip = '''...base, color: [color.teal, color.plum],
    tooltip: {trigger:"axis",confine:true,triggerOn:"mousemove|click",axisPointer:{type:"line"},formatter:items=>{
      if(!items?.length) return "";
      const raw=String(items[0].axisValueLabel ?? items[0].axisValue ?? ""), a=Number.parseInt(raw,10);
      const actual=observaciones.find(([year])=>year===a)?.[1]; if(!actual) return "";
      const anterior=observaciones.find(([year])=>year===a-1)?.[1];
      const valor="Nacimientos: "+mostrar(actual.nac)+"; defunciones no fetales: "+mostrar(actual.def);
      return tooltipGrafico("serie",{titulo:"Nacimientos y defunciones",periodo:(municipio.value?datos.municipios[municipio.value]:"Bol?var")+" ? "+anioVital(a)+" ? "+(sexo.value===""?"ambos sexos":etiquetaSexo(sexo.value)),
        valor,unidad:"registros",descripcion:"Nacidos vivos por residencia de la madre y defunciones no fetales por residencia de la persona fallecida.",
        interpretacion:interpretarSerieVital(a,actual,anterior),fuente:"DANE · Estadísticas Vitales"});
    }}, grid: { left: 54, right: 15, top: 19, bottom: 12 },'''
    html = once(html, series_anchor, series_tip, "tooltip de serie vital")

    # Maps now expose item tooltips; municipality search and click selection remain unchanged.
    html = once(html, 'tooltip: { show: false },\n    visualMap:', 'tooltip: tooltipFormato ? {trigger:"item",confine:true,triggerOn:"mousemove|click",formatter:tooltipFormato} : {show:false},\n    visualMap:', "tooltips de mapas")
    html = once(html, '  minObservado = false, logaritmica = false, centro, tamano\n} = {}) {', '  minObservado = false, logaritmica = false, centro, tamano, tooltipFormato\n} = {}) {', "opción formatter de mapas")

    pop_call = '''  mapaMunicipal("grafico-poblacion", valores, elegido, (n) => valorIndicador(n, indicador), {
    minObservado: true, logaritmica: indicador === poblacion, centro: elegido ? "74%" : "50%", tamano: elegido ? "82%" : "90%"
  });'''
    pop_call_new = '''  mapaMunicipal("grafico-poblacion", valores, elegido, (n) => valorIndicador(n, indicador), {
    minObservado: true, logaritmica: indicador === poblacion, centro: elegido ? "74%" : "50%", tamano: elegido ? "82%" : "90%",
    tooltipFormato: p => {
      const fila=resultados.find(d=>d.codigo===p.name); if(!fila) return "";
      const valor=fila.valor, bolivar=indicador.calcular(resumir(codigos,y,s));
      let interpretacion="Sin datos disponibles para calcular este indicador.";
      if(valor!==null && indicador===poblacion){const prop=cociente(valor,bolivar,100);interpretacion=prop===null?"Población proyectada para la selección.":"Equivale al "+mostrar(prop,decimal)+" % de la población proyectada de Bolívar para la misma selección.";}
      else if(valor!==null){interpretacion=mostrar(valor,decimal)+" "+indicador.lectura+".";if(bolivar!==null)interpretacion+=" En Bolívar, el índice es de "+valorIndicador(bolivar,indicador)+".";}
      return tooltipFormal(indicador.definicion);
    }
  });'''
    html = once(html, pop_call, pop_call_new, "tooltip del mapa de población")

    vital_call = '''  mapaMunicipal("grafico-vital", valores, elegido, (n) => formatoMapaVital(indicador, n), {
    centro: elegido ? "74%" : "50%", tamano: elegido ? "82%" : "93%"
  });'''
    vital_call_new = '''  mapaMunicipal("grafico-vital", valores, elegido, (n) => formatoMapaVital(indicador, n), {
    centro: elegido ? "74%" : "50%", tamano: elegido ? "82%" : "93%",
    tooltipFormato: p => {
      const fila=filas.find(([codigo])=>codigo===p.name)?.[1]; if(!fila) return "";
      const valor=valorMapaVital(indicador,fila), bolivar=valorMapaVital(indicador,datosMapaVital(codigos,y,s));
      let interpretacion="No hay registros disponibles para este indicador en "+y+".";
      if(valor!==null){
        if(indicador.unidad){interpretacion=mostrar(valor,decimal)+" "+indicador.lectura+".";if(bolivar!==null)interpretacion+=" La tasa departamental fue de "+mostrar(bolivar,decimal)+" â€°.";}
        else {const prop=cociente(valor,bolivar,100);interpretacion=s===""?"Registros asignados por municipio de residencia.":"Registros de "+etiquetaSexo(s).toLowerCase()+" por residencia.";if(prop!==null)interpretacion+=" Representan el "+mostrar(prop,decimal)+" % del total de Bolívar para la selección.";}
      }
      return tooltipFormal(indicador.definicion);
    }
  });'''
    html = once(html, vital_call, vital_call_new, "tooltip del mapa de estadísticas vitales")

    # Mortality pyramid counts, with the same caveats as the nearby total note.
    html = re.sub(
        r'formatter: \(items\) => texto\(contexto\) \+ "[^"\n]*" \+ texto\(items\[0\]\.name\) \+\s*items\.map\(\(item\) => "<br>" \+ item\.marker \+ item\.seriesName \+ "[^"\n]*" \+ mostrar\(Math\.abs\(item\.value\)\)\)\.join\(""\)',
        '''formatter: items => {
        if(!items?.length) return "";
        const grupo=items[0].name, i=items[0].dataIndex, totalGrupo=sumar(filas[i] ?? []);
        const valores=items.map(p=>p.seriesName+": "+mostrar(Math.abs(p.value))+" defunciones").join("; ");
        const interpretacion="Este recuento corresponde al grupo de edad indicado y al sexo de cada serie. El grupo suma "+mostrar(totalGrupo)+" defunciones; el total general puede incluir registros con edad desconocida o sexo indeterminado.";
        return tooltipGrafico("piramide-mortalidad",{titulo:"Dato clave · Defunciones no fetales · "+grupo,periodo:contexto,
          valor:valores,unidad:"registros",descripcion:"Defunciones no fetales por grupo de edad y sexo, según residencia de la persona fallecida.",
          interpretacion,fuente:"DANE · Estadísticas Vitales · Anexo de defunciones no fetales"});
      }''', html, count=1)

    # Causa table values stay byte-equivalent in their calculations; each cell gains a compact accessible reading.
    old_cause_cell = re.compile(r"const ayuda = mostrar\(cantidad\).*?return '<td title=\"' \+ texto\(ayuda\) \+ '\" style=\"background:' \+ paletaCausas\[nivel\] \+ ';color:' \+ tinta \+ '\">' \+", re.S)
    new_cause_cell = r'''const ayuda = mostrar(cantidad) + " de " + mostrar(totalCausa) + " ? " + formatoPorcentaje(proporcion);
      const valorTip = porcentaje ? formatoPorcentaje(proporcion) : mostrar(cantidad);
      const lecturaTip = porcentaje ? valorTip + " del total de esta causa en los grupos de edad disponibles." : ayuda + " de las defunciones registradas en esta causa y grupo.";
      return '<td tabindex="0" data-bec-tip data-bec-periodo="' + texto(lugar + " ? " + anioVital(y) + " ? " + sexoTexto + " ? " + grupos[i]) + '" data-bec-valor="' + texto(valorTip) + '" data-bec-unidad="' + (porcentaje ? "porcentaje" : "defunciones") + '" data-bec-definicion="La causa b?sica identifica la enfermedad, lesi?n o circunstancia que inici? la cadena que condujo a la muerte." data-bec-descripcion="Defunciones no fetales clasificadas por causa b?sica y grupo de edad." data-bec-interpretacion="' + texto(lecturaTip) + '" data-bec-fuente="DANE ? Estad?sticas Vitales ? Anexos de defunciones no fetales" title="' + texto(ayuda) + '" style="background:' + paletaCausas[nivel] + ';color:' + tinta + '">' +'''
    html, coincidencias = old_cause_cell.subn(lambda _: new_cause_cell, html, count=1)
    if coincidencias != 1:
        raise ValueError("No se pudo integrar el tooltip de matriz de causas")

    csv_code = r'''function filasCSVCompleta() {
  const salida = [["vista","tipo_registro","codigo_divipola","territorio","anio","sexo","grupo_edad","indicador","valor","unidad","periodo","filtro_municipio","filtro_sexo","filtro_anio","nota","codigo_causa"]];
  const anioActivo=Number(anio.value), sexoActivo=sexo.value, codigosFiltro=municipio.value?[municipio.value]:codigos;
  const territorioFiltro=municipio.value?datos.municipios[municipio.value]:"Bolívar";
  const labelSexo=i=>["Hombres","Mujeres","Indeterminado"][i];
  const add=(vista,tipo,codigo,territorio,year,sex,grupo,indicador,valor,unidad,periodo,nota="",codigoCausa="")=>
    salida.push([vista,tipo,codigo||"13",territorio,year,sex,grupo,indicador,valor===null?"":valor,unidad,periodo,
      municipio.value?datos.municipios[municipio.value]:"Bolívar completo",sexoActivo===""?"Ambos sexos":etiquetaSexo(sexoActivo),anioActivo,nota,codigoCausa]);
  const sexPoblacion=sexoActivo===""?[0,1]:[Number(sexoActivo)];
  if(seccion==="poblacion"){
    // The pyramid uses the active year and its optional explicit comparison.
    const yearPyramid=reproductorPoblacion.anio??anioActivo;
    const yearsPyramid=[...new Set([yearPyramid,Number(comparacionPiramide.value)].filter(Boolean))];
    for(const year of yearsPyramid){
      const r=resumir(codigosFiltro,year,sexoActivo);
      for(let i=0;i<datos.grupos.length;i++) for(const sx of sexPoblacion)
        add("Población","poblacion_por_edad",municipio.value||"13",territorioFiltro,year,labelSexo(sx),datos.grupos[i],"Población proyectada",r.grupos[i][sx],"personas",String(year),year===yearPyramid?"Año mostrado en la pirámide.":"Año de comparación de la pirámide.");
    }
    // The municipal maps show all 46 places even when one is highlighted; export every map value.
    for(const code of codigos){
      const r=resumir([code],anioActivo,sexoActivo);
      const measures=[poblacion,...Object.values(indices)];
      for(const measure of measures){const value=measure.calcular(r);add("Población","mapa_indicador",code,datos.municipios[code],anioActivo,etiquetaSexo(sexoActivo),"",measure.nombre,value,measure.unidad||(measure===poblacion?"personas":"personas por cada 100"),String(anioActivo));}
    }
    const actual=resumir(codigosFiltro,anioActivo,sexoActivo);
    for(const measure of [poblacion,...Object.values(indices)]){const value=measure.calcular(actual);add("Población","indicador_resumen",municipio.value||"13",territorioFiltro,anioActivo,etiquetaSexo(sexoActivo),"",measure.nombre,value,measure.unidad||(measure===poblacion?"personas":"personas por cada 100"),String(anioActivo));}
  } else {
    // The time-series chart presents all years; export its complete annual series under the active filters.
    for(const year of datos.anios){
      const r=resumir(codigosFiltro,year,sexoActivo), periodo=anioVital(year);
      for(const [key,name,unit] of [["nac","Nacimientos","registros"],["def","Defunciones no fetales","registros"]])
        add("Nacimientos y defunciones","serie_anual",municipio.value||"13",territorioFiltro,year,etiquetaSexo(sexoActivo),"",name,r[key],unit,periodo,
          corteVital(year)?"Corte parcial; no comparar con el año completo anterior.":"");
    }
    // Maps present all municipalities; rates keep the original all-sex denominator logic.
    for(const code of codigos){
      const fila=datosMapaVital([code],anioActivo,sexoActivo);
      for(const measure of indicadoresMapaVital){const value=valorMapaVital(measure,fila);add("Nacimientos y defunciones","mapa_indicador",code,datos.municipios[code],anioActivo,etiquetaSexo(sexoActivo),"",measure.boton??measure.nombre,value,measure.unidad||(measure.clave==="nac"?"nacimientos":"defunciones no fetales"),anioVital(anioActivo));}
    }
    const actual=resumir(codigosFiltro,anioActivo,sexoActivo), totalVital=sexoActivo!==""?resumir(codigosFiltro,anioActivo):actual;
    for(const measure of hechosVitales){add("Nacimientos y defunciones","indicador_resumen",municipio.value||"13",territorioFiltro,anioActivo,etiquetaSexo(sexoActivo),"",measure.nombre,actual[measure.clave],"registros",anioVital(anioActivo),corteVital(anioActivo)?"Corte parcial.":"");}
    for(const measure of tasasVitales){add("Nacimientos y defunciones","indicador_resumen",municipio.value||"13",territorioFiltro,anioActivo,etiquetaSexo(sexoActivo),"",measure.nombre,measure.calcular(totalVital),measure.unidad,anioVital(anioActivo));}
    const yearMortalidad=reproductorMortalidad.anio??anioActivo, animar=reproductorMortalidad.anio!==null;
    if(datos.mortalidad.anios[yearMortalidad]){
      const nombresGrupo=animar?gruposMortalidadReproduccion:datos.mortalidad.gruposPorAnio[yearMortalidad]??datos.mortalidad.grupos;
      const filasMortalidad=resumirMortalidad(yearMortalidad,codigosFiltro,animar), sexMort=sexoActivo===""?[0,1,2]:[Number(sexoActivo)];
      for(let i=0;i<nombresGrupo.length;i++)for(const sx of sexMort)
        add("Nacimientos y defunciones","mortalidad_por_edad",municipio.value||"13",territorioFiltro,yearMortalidad,labelSexo(sx),nombresGrupo[i],"Defunciones no fetales",filasMortalidad[i][sx],"defunciones",anioVital(yearMortalidad));
    }
    const detalle=datos.causasMortalidad.anios[anioActivo];
    if(detalle){
      const causas=new Map();
      for(const code of codigosFiltro){
        const municipios=detalle.municipios[code]||{};
        for(const [cause,ages] of Object.entries(municipios)){
          if(!causas.has(cause))causas.set(cause,Array(datos.causasMortalidad.grupos.length).fill(0));
          for(const [age,sexCounts] of Object.entries(ages)){
            const i=Number(age)-1;if(i<0||i>=datos.causasMortalidad.grupos.length)continue;
            causas.get(cause)[i]+=sexoActivo===""?sumar(sexCounts):sexCounts[Number(sexoActivo)];
          }
        }
      }
      for(const [cause,values] of causas){const totalCause=sumar(values);if(!totalCause)continue;
        for(let i=0;i<values.length;i++){
          const pct=100*values[i]/totalCause, group=datos.causasMortalidad.grupos[i], name=detalle.nombres[cause];
          add("Nacimientos y defunciones","causa_edad_conteo",municipio.value||"13",territorioFiltro,anioActivo,etiquetaSexo(sexoActivo),group,name,values[i],"defunciones",anioVital(anioActivo),"",cause);
          add("Nacimientos y defunciones","causa_edad_porcentaje",municipio.value||"13",territorioFiltro,anioActivo,etiquetaSexo(sexoActivo),group,name,pct,"% de la causa",anioVital(anioActivo),"Porcentaje dentro del total de esta causa.",cause);
        }
      }
    }
  }
  return salida;
}
function descargarCSV(){
  const filas=filasCSVCompleta(), csv="\uFEFF"+filas.map(f=>f.map(v=>'"'+String(v??"").replaceAll('"','""')+'"').join(",")).join("\r\n");
  const blob=new Blob([csv],{type:"text/csv;charset=utf-8"}), url=URL.createObjectURL(blob), a=document.createElement("a");
  const vista=seccion==="poblacion"?"poblacion":"nacimientos-defunciones", place=municipio.value?"_"+municipio.value:"", sx=sexo.value===""?"":"_"+etiquetaSexo(sexo.value).toLowerCase();
  a.href=url;a.download="demografia_"+vista+"_"+anio.value+place+sx+".csv";document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
'''
    html = once(html, "function cambioAnual(actual, anterior, y, formato = numero, unidad = \"\") {", csv_code + "\nfunction cambioAnual(actual, anterior, y, formato = numero, unidad = \"\") {", "descarga CSV completa")

    # Keep a small accessible summary above the filter controls and include download as a keyboard action.
    html = once(html, 'BEC.init();\ncambiarSeccion();', 'BEC.init();\nprepararTooltipCelda();\nconectarAyudasKpi();\n$("descargar-csv").addEventListener("click", descargarCSV);\ncambiarSeccion();', "activación de descargas/tooltips")
    return html


def component(text, tag, ident):
    m = re.search(rf'<{tag} id="{re.escape(ident)}">.*?</{tag}>', text, re.S)
    if not m:
        raise ValueError(f"No se encontró {tag}#{ident}")
    return m.group(0)


def refine_review(html):
    """Complete the existing kit integration without changing statistical logic."""
    css = """
.filtros {display:grid;grid-template-columns:36px minmax(0,1fr) 36px;gap:12px;padding:14px;border-radius:20px;background:#fff}
.filtros-demografia {grid-column:2;grid-row:1;align-items:center}
.filtros #descargar-csv {grid-column:1;grid-row:1;align-self:center}
.filtros #reiniciar {grid-column:3;grid-row:1;align-self:center}
.filtros input,.filtros select {border:1.5px solid #FC8900;border-radius:100px}
.kpis,.kpis.poblacion {grid-template-columns:repeat(6,minmax(0,1fr));gap:12px}
.kpi {transition:transform 250ms ease,box-shadow 250ms ease}
.kpi .valor {font-size:1.55rem}
.grafico {overflow:hidden}
.grilla {gap:18px;grid-auto-rows:auto;align-items:stretch}
#panel-vitales {grid-auto-rows:auto}
section.panel {padding:18px 18px 14px;margin-bottom:18px}
.indice-bec {top:240px}
.indice-bec a {overflow-wrap:anywhere;font-family:'IBM Plex Sans',system-ui,sans-serif}
.ficha-serie {border:1px solid #FC8900;border-top:3px solid #FC8900;background:#FFF4E6}
.ficha-serie h3 {color:#0B3777}
.resumen-filtros.nuevo {animation:flash 900ms ease-out}
@media(max-width:1199px){.indice-bec{position:static;display:flex;flex-wrap:wrap;gap:8px;width:auto;margin:0 0 14px}.indice-bec a{flex:1 1 auto;text-align:center}}
@media(max-width:1000px){.kpis,.kpis.poblacion{grid-template-columns:repeat(3,minmax(0,1fr))}.grilla,#panel-vitales{grid-template-columns:1fr;grid-auto-rows:auto}}
@media(max-width:620px){.kpis,.kpis.poblacion{grid-template-columns:repeat(2,minmax(0,1fr))}.filtros-demografia{grid-column:1/-1;grid-row:1;gap:12px}.filtros #descargar-csv{grid-row:2}.filtros #reiniciar{grid-row:2}.filtros .campo{flex-wrap:wrap;flex:1 1 100%;gap:5px}.filtros .campo label{flex:0 0 100%}.filtros .selector-municipio{width:100%}.filtros select{width:100%}.bec-portada .paisaje{opacity:.65}.indice-bec a{font-size:.78rem;padding:8px}.ficha-serie{position:relative;top:auto;left:auto;transform:none;width:100%;margin-top:12px}}
@media(prefers-reduced-motion:reduce){.kpi,.resumen-filtros.nuevo{animation:none;transition:none;transform:none}}
"""
    html = html.replace('</head>', '<style>@scope (.tablero-bec) {' + css + '}</style>\n</head>', 1)
    html = html.replace('href="#panel-poblacion"', 'href="#poblacion"').replace('href="#panel-vitales"', 'href="#nacimientos-defunciones"')
    html = html.replace('BEC.init();', '''document.querySelectorAll('.indice-bec a').forEach(link=>link.addEventListener('click',event=>{
  if(['#tarjetas','#fuentes-bec'].includes(link.hash)){
    event.preventDefault();document.querySelector(link.hash)?.scrollIntoView({block:'start'});
  }
}));
BEC.init();''', 1)
    # Explicit durations override the old dashboard's 220 ms update defaults.
    html = html.replace('animationDurationUpdate: 220,', '...BEC.animacion(),')
    html = html.replace('  elemento.addEventListener("focus", mostrarPunto);', '''  elemento.addEventListener("focus", mostrarPunto);
  elemento.addEventListener("blur",()=>grafico.dispatchAction({type:"hideTip"}));''')
    html = html.replace('animation: animar && base.animation, animationDuration: 0,',
                        'animation: BEC.animacion().animation, animationDuration: 1000, animationDurationUpdate: 1150, animationEasingUpdate: "cubicInOut",')
    # Pressing Reproducir is an explicit request for this chart animation, even when system motion is reduced.
    html = html.replace('animation: BEC.animacion().animation, animationDuration: 1000, animationDurationUpdate: 1150, animationEasingUpdate: "cubicInOut",',
                        'animation: animar ? true : BEC.animacion().animation, animationDuration: 1000, animationDurationUpdate: 1150, animationEasingUpdate: "cubicInOut",', 1)
    # A visible Dato clave in Demografia contains only its formal definition.
    html = html.replace('  }, animar ? { replaceMerge: ["series"] } : { notMerge: true });',
                        '  }, animar ? {} : { notMerge: true });', 1)
    html = html.replace('    }, 950);', '    }, 1450);', 1)
    html = html.replace('    boton.title = "Reproducir";\n  }',
                        '    boton.title = "Reproducir";\n    boton.textContent = "Reproducir";\n  }', 1)
    html = re.sub(r'(boton\.title = "Pausar[^"]*";)', r'\1\n    boton.textContent = "Pausar";', html, count=1)
    # Escape works from the annual card and its chart keyboard reading.
    html = html.replace('evento.target.closest(".zona-serie")', 'evento.target.closest(".zona-serie, #serie")')
    html = html.replace('function renderizar() {', '''function renderizar() {
  const previas=[...$("tarjetas").querySelectorAll(".valor")].map(el=>el.dataset.actual===undefined?null:Number(el.dataset.actual));
''', 1)
    html = html.replace('$("tarjetas").innerHTML = tarjetas.join("");', '''$("tarjetas").innerHTML = tarjetas.join("");
  $("tarjetas").querySelectorAll(".valor").forEach((el,i)=>{
    const final=el.textContent, match=final.match(/^([\\d.,]+)(.*)$/);if(!match)return;
    const parse=v=>Number(String(v).replace(/\\./g,"").replace(",","."));
    const value=parse(match[1]), decimals=(match[1].split(",")[1]||"").length;
    if(!Number.isFinite(value))return;
    el.dataset.actual=Number.isFinite(previas[i])?previas[i]:0;
    BEC.cuenta(el,value,v=>v.toLocaleString("es-CO",{minimumFractionDigits:decimals,maximumFractionDigits:decimals})+match[2]);
  });''', 1)
    html = html.replace('    renderizarVitales(seleccion, y, s, c, lugar, sexoTexto);\n  }\n}', '''    renderizarVitales(seleccion, y, s, c, lugar, sexoTexto);
  }
  BEC.actualizarClave($("resumen"),$("resumen").textContent);
}''', 1)
    html = html.replace('BEC.init();', '''matchMedia("(prefers-reduced-motion: reduce)").addEventListener("change",()=>{
  base.animation=BEC.animacion().animation;
  Object.values(graficos).forEach(g=>g.setOption(BEC.animacion()));
});
BEC.init();''', 1)
    html = html.replace('    else return;\n    e.preventDefault(); mostrarPunto();', '''    else if(e.key === "Escape"){grafico.dispatchAction({type:"hideTip"});live.textContent="";return;}
    else return;
    e.preventDefault(); mostrarPunto();''')
    # Keep action help visible on hover AND focus; the full scope is also read by AT.
    scope = ('Población: año mostrado y comparación elegida. Registros vitales: serie histórica completa; '
             'mapas, mortalidad y causas del año activo. Los mapas incluyen todos los municipios, '
             'aunque uno esté destacado. Se respetan municipio y sexo en los demás componentes.')
    html = re.sub(r'(<span class="sr-only" id="ayuda-descarga-csv">).*?(</span>)',
                  lambda m: m[1] + scope + m[2], html, count=1, flags=re.S)
    html = html.replace('title="Descargar CSV completo de la vista activa"', 'title="' + scope + '"', 1)
    html = html.replace('+ " ? " +', '+ " · " +').replace('"Bol?var"', '"Bolívar"')
    for old, new in {'b?sica':'básica','lesi?n':'lesión','inici?':'inició','Estad?sticas':'Estadísticas','DANE ?':'DANE ·','Vitales ?':'Vitales ·'}.items():
        html = html.replace(old, new)
    return html


def build():
    DEST.parent.mkdir(parents=True, exist_ok=True)
    RES.mkdir(parents=True, exist_ok=True)
    (HERE).mkdir(parents=True, exist_ok=True)
    original = SOURCE.read_text(encoding="utf-8")
    source_data = re.search(r'<script type="application/json" id="datos">(.*?)</script>', original, re.S)[1]
    parsed = json.loads(source_data)
    data_hash = hashlib.sha256(source_data.encode()).hexdigest()
    (HERE / "datos.json").write_text(source_data, encoding="utf-8")
    (HERE / "procedencia.json").write_text(json.dumps({
        "html_origen": str(SOURCE.relative_to(SITE)),
        "sha256_html_origen": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "sha256_datos": data_hash,
        "estado": "tablero aprobado; fuente original conservada en archivo_versiones",
        "kit": "sitio/kit_diseno_bolivar_en_cifras",
        "version_kit": "1.8"
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    for name in ("bec.css", "bec.js", "estilos_bec.css", "marca_cabecera.css", "paisaje-cartagena.svg"):
        shutil.copy2(KIT / name, RES / name)
    (RES / "vendor").mkdir(exist_ok=True)
    for name in ("fuentes.css", "ibm-plex-0.ttf", "ibm-plex-1.ttf", "ibm-plex-2.ttf", "ibm-plex-3.ttf", "OFL-IBM-Plex.txt"):
        shutil.copy2(KIT / "vendor" / name, RES / "vendor" / name)

    sys.path.insert(0, str(SITE / "codigo/demografia"))
    from marco_tableros import enlace_desde_tablero
    portada = (PROJECT / "Bolivar-en-Cifras.html.html").read_text(encoding="utf-8")
    header = component(portada, "header", "cabecera-sitio")
    header = re.sub(r'href="([^"]+)"', lambda m: 'href="' + escape(enlace_desde_tablero(unescape(m[1]), DEST.parent), quote=True) + '"', header)
    header_js = component(portada, "script", "controles-cabecera")
    header_css = re.search(r'<style id="estilos-cabecera">(.*?)</style>', portada, re.S)[1]

    # Keep the dashboard's existing page and behavior; scope its old styles under its root.
    result = original
    result = re.sub(r'<header id="cabecera-sitio">.*?</header>', header, result, count=1, flags=re.S)
    result = re.sub(r'<script id="controles-cabecera">.*?</script>', header_js, result, count=1, flags=re.S)
    styles = list(re.finditer(r'<style>(.*?)</style>', result, re.S))
    template_styles = list(re.finditer(r'<style>(.*?)</style>', (SITE / "plantillas/demografia/plantilla_poblacion.html").read_text(encoding="utf-8"), re.S))
    # The base dashboard stylesheet is an external project resource injected by its builder.
    # Scope it so it cannot restyle the shared header.
    source_style = (SITE / "recursos/tableros/estilo_tableros.css").read_text(encoding="utf-8")
    scoped_source = source_style.replace(":root", ":scope")
    scoped_source = re.sub(r"(?<![-\w])body(?![-\w])", ":scope", scoped_source)
    scoped_extra = template_styles[1][1].replace(":root", ":scope")
    scoped_extra = re.sub(r"(?<![-\w])body(?![-\w])", ":scope", scoped_extra)
    themed = """
:scope { box-sizing:border-box;width:calc(100% - 16px);max-width:1180px;margin:0 auto;padding:18px 16px 48px;color-scheme:light; --bg:#F5F7FB;--surface:#fff;--ink:#2D2727;--secondary:#66728A;--muted:#66728A;--line:#DDE3EC;--soft:#E3ECF8;--brand:#0B3777;--navy:#0B3777;--shadow:0 18px 40px rgba(112,144,176,.12);--display:'IBM Plex Sans',system-ui,sans-serif;--body:'IBM Plex Sans',system-ui,sans-serif;--teal:#1493A3;--plum:#FC8900;--comparacion-hombres:#0B3777;--comparacion-mujeres:#FC8900;background:#F5F7FB;color:#2D2727;font-family:'IBM Plex Sans',system-ui,sans-serif;font-variant-numeric:tabular-nums; }
.bec-portada { position:relative; overflow:hidden; margin:0 0 16px; min-height:180px; padding:26px 28px 38px; border-radius:0 0 28px 28px; color:#fff; background:linear-gradient(120deg,#072A5E 0%,#0B3777 45%,#1B4E95 100%); box-shadow:0 18px 40px rgba(11,55,119,.2); }
.bec-portada h1,.bec-portada .territorio {position:relative;z-index:1}
.bec-portada .paisaje {position:absolute;left:0;right:0;bottom:14px;width:100%;height:100px;pointer-events:none}
.bec-portada::after { content:'';position:absolute;left:0;right:0;bottom:-1px;height:24px;background:var(--bg);border-radius:50% 50% 0 0 / 100% 100% 0 0; }
.bec-portada h1 { margin:0;color:#fff;font-size:1.9rem;font-weight:700; }
.bec-portada h1::after { content:'';display:block;width:64px;height:4px;margin-top:9px;background:#FC8900;border-radius:4px; }
.bec-portada .territorio { margin:8px 0 0;color:#FFB600;font-size:2rem;font-weight:700; }
section.panel,.kpi,.resumen-filtros { border-radius:20px;box-shadow:0 18px 40px rgba(112,144,176,.12); }
.kpi:hover { transform:translateY(-4px);transition:transform 250ms ease,box-shadow 250ms ease; }
.filtros select,.filtros input { border-color:#FC8900; }
.filtros #descargar-csv,.filtros #reiniciar {width:36px;min-width:36px;height:36px;min-height:36px;padding:0;display:grid;place-items:center;border:1px solid #DDE3EC;border-radius:10px;background:#fff;color:#0B3777;cursor:pointer;transition:background 180ms ease,border-color 180ms ease}
.filtros #descargar-csv:hover,.filtros #reiniciar:hover {background:#E3ECF8;border-color:#FC8900}
.filtros #descargar-csv:focus-visible,.filtros #reiniciar:focus-visible {outline:3px solid rgba(252,137,0,.55);outline-offset:2px}
.filtros #descargar-csv {grid-column:1;align-self:start;justify-self:start}
.ayuda {width:min(300px,calc(100vw - 32px));padding:10px 12px;border:1px solid #FC8900;border-top:3px solid #FC8900;border-radius:12px;background:#FFF4E6;color:#2D2727;font:400 .78rem/1.45 'IBM Plex Sans',system-ui,sans-serif;box-shadow:0 10px 26px rgba(11,55,119,.18)}
.ayuda .ayuda-titulo {display:block;margin:0 0 4px;color:#0B3777;font-weight:700}
.ayuda .ayuda-etiqueta {color:#66728A;font-size:.72rem;font-weight:600}
.tooltip-celda-bec {position:fixed;z-index:9999;max-width:min(310px,calc(100vw - 24px));pointer-events:none}
.sr-only {position:absolute!important;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
.tablero-bec :focus-visible { outline:3px solid rgba(252,137,0,.55);outline-offset:2px; }
.indice-bec { position:fixed;z-index:15;left:14px;top:34%;display:grid;gap:7px;width:174px; }
.indice-bec a { display:block;padding:9px 11px;border-radius:10px;background:#fff;color:#0B3777;text-decoration:none;font-size:.82rem;font-weight:600;box-shadow:0 8px 24px rgba(11,55,119,.1); }
.indice-bec a:hover,.indice-bec a[aria-current] { background:#0B3777;color:#fff; }
@media(min-width:1200px){:scope{width:calc(100% - 230px);max-width:1180px;margin-left:210px;margin-right:20px}}
@media(max-width:1199px){.indice-bec{display:none}}
@media(max-width:760px){.bec-portada .paisaje{height:80px;bottom:12px}}
@media(max-width:520px){.bec-portada{min-height:145px;padding:22px 18px 30px}.bec-portada h1{font-size:1.5rem}.bec-portada .territorio{font-size:1.7rem}}
@media(prefers-reduced-motion:reduce){.kpi:hover{transform:none;transition:none}}
"""
    kit_css = (RES / "estilos_bec.css").read_text(encoding="utf-8").removeprefix("@scope (.tablero-bec) {").rsplit("}", 1)[0]
    first = ('<style>\n@scope (.tablero-bec) {\n' + scoped_source + '\n' + scoped_extra + '\n' + kit_css + '\n' + themed + '\n}\n</style>\n<style id="shared-header-style">' + header_css + '</style>')
    # Replace the compiled dashboard styles with scoped rules and retain header styles separately.
    result = re.sub(r'<style>.*?</style>\s*<style>.*?</style>', first, result, count=1, flags=re.S)

    # Bring the hero into the kit hierarchy without moving or changing any data.
    result = result.replace('<main class="wrap" id="principal" tabindex="-1">', '<main class="wrap tablero-bec" id="principal" tabindex="-1">', 1)
    result = re.sub(r'\s*<div class="cabecera">.*?</div>', '\n  <section class="bec-portada" aria-labelledby="titulo-demografia"><h1 id="titulo-demografia">DEMOGRAF&#xCD;A</h1><p class="territorio">Bol&#xED;var</p></section>', result, count=1, flags=re.S)
    result = result.replace('<section class="bec-portada"', '<nav class="indice indice-bec" aria-label="Navegación del tablero"><a href="#tarjetas">Indicadores</a><a href="#panel-poblacion">Población</a><a href="#panel-vitales">Registros vitales</a><a href="#fuentes-bec">Fuentes</a></nav>\n  <section class="bec-portada"', 1)
    result = result.replace('<footer class="fuentes-tablero" aria-label="Fuentes del tablero">', '<footer class="fuentes-tablero" id="fuentes-bec" aria-label="Fuentes del tablero">', 1)

    # Local-only assets; no CDN dependency for fonts or charts.
    result = re.sub(r'<link rel="preconnect"[^>]*>\s*', '', result)
    result = re.sub(r'<link href="https://fonts\.googleapis\.com/[^>]*>\s*', '', result)
    result = result.replace('<script src="../../../../recursos/tableros/echarts-5.5.0.min.js">', '<script src="../../../recursos/tableros/echarts-5.5.0.min.js">')
    insert = '<link rel="stylesheet" href="../../../recursos/tableros/demografia_kit/vendor/fuentes.css">\n<link rel="stylesheet" href="../../../recursos/tableros/demografia_kit/marca_cabecera.css">\n<script src="../../../recursos/tableros/demografia_kit/bec.js"></script>\n'
    result = result.replace('</head>', insert + '</head>', 1)
    palette = 'const color = { tinta: "#475079", linea: "#e2e6f2", teal: "#067d86", plum: "#6a54a3", gold: "#a96313", muted: "#8791b7" };'
    if palette not in result:
        raise ValueError("No se encontró la paleta original de gráficos")
    result = result.replace(palette, 'const color = { tinta: "#2D2727", linea: "#DDE3EC", teal: "#1493A3", plum: "#FC8900", gold: "#FFB600", muted: "#66728A" };')
    result = result.replace('const color = { tinta: "#2D2727", linea: "#DDE3EC", teal: "#1493A3", plum: "#FC8900", gold: "#FFB600", muted: "#66728A" };', 'const color = { tinta: "#2D2727", linea: "#DDE3EC", teal: "#1493A3", plum: "#FC8900", gold: "#FFB600", muted: "#66728A" };\necharts.registerTheme("becDemografia", {color:["#0B3777","#FC8900","#2F5E9E","#1493A3","#D96A00","#6F95CF","#A9C3E8"],textStyle:{fontFamily:BEC.FONT,color:"#2D2727"},animation:BEC.animacion().animation,animationDuration:1000,animationEasing:"cubicOut",animationDurationUpdate:700,animationEasingUpdate:"cubicInOut"});')
    result = result.replace('echarts.init($(id))', 'echarts.init($(id), "becDemografia")')
    result = result.replace("Figtree", "IBM Plex Sans").replace("Bricolage Grotesque", "IBM Plex Sans")
    result = result.replace('cambiarSeccion();\n</script>', 'BEC.init();\ncambiarSeccion();\n</script>')
    result = result.replace('</head>', '<style>.salto-sitio{position:fixed;top:8px;left:12px;z-index:100;padding:10px 18px;background:white;color:#0B3777;transform:translateY(-150%)}.salto-sitio:focus{transform:none}</style>\n</head>', 1)
    # Add local title-independent CSS and the animated Cartagena background as a decorative visual.
    landscape = re.search(r'<svg[^>]*class="paisaje".*?</svg>', (KIT / "plantilla.html").read_text(encoding="utf-8"), re.S)
    if not landscape:
        raise ValueError("No se encontró el paisaje animado del kit")
    hero_end = re.compile(r'(<section class="bec-portada".*?<p class="territorio">.*?</p>)(</section>)', re.S)
    result, landscape_count = hero_end.subn(lambda m: m.group(1) + landscape.group(0) + m.group(2), result, count=1)
    if landscape_count != 1: raise ValueError("No se pudo integrar el paisaje en la portada")
    result = add_dashboard_interactions(result)
    result = refine_review(result)
    # Lecturas de cada panel y ajustes de legibilidad; sin tocar el JSON fuente.
    css_presentacion = (HERE / 'presentacion.css').read_text(encoding='utf-8')
    js_presentacion = (HERE / 'presentacion.js').read_text(encoding='utf-8')
    result = result.replace('</head>', '<style>@scope (.tablero-bec) {\n' + css_presentacion + '\n}</style>\n</head>', 1)
    cierre = 'cambiarSeccion();\n</script>'
    if result.count(cierre) != 1:
        raise ValueError('No se encontró un único inicio para las lecturas visibles de paneles')
    result = result.replace(cierre, js_presentacion + '\n' + cierre, 1)
    # Marco de Demograf??a sin navegaci??n lateral; esta excepci??n solo aplica aqu??.
    nav = re.search(r'<nav class="indice indice-bec".*?</nav>', result, re.S).group(0)
    result = result.replace(nav, '', 1)
    result = result.replace('<main class="wrap tablero-bec" id="principal" tabindex="-1">', '<div class="tablero-bec">', 1)
    hero = re.search(r'<section class="bec-portada".*?</section>', result, re.S).group(0)
    hero_nuevo = re.sub(r'<p class="territorio">.*?</p>', '', hero, count=1, flags=re.S)
    result = result.replace(hero, hero_nuevo + '<div class="marco-demografia"><main id="principal" tabindex="-1">', 1)
    acciones = re.search(r'<button id="descargar-csv".*?</button>\s*<button id="reiniciar".*?</button>', result, re.S)
    if not acciones:
        raise ValueError('No se encontraron las acciones de filtros para agrupar')
    result = result[:acciones.start()] + '<div class="filtros-acciones-verticales" role="group" aria-label="Acciones de filtros">' + acciones.group(0) + '</div>' + result[acciones.end():]
    composicion = (HERE / 'composicion.css').read_text(encoding='utf-8')
    result = result.replace('</head>', '<style>@scope (.tablero-bec) {\n' + composicion + '\n}</style>\n</head>', 1)
    result = result.replace('</head>', '<style>html{font-size:16px}body{margin:0}</style>\n</head>', 1)
    tarjetas = (HERE / 'tarjetas.js').read_text(encoding='utf-8')
    result = result.replace(cierre, tarjetas + '\n' + cierre, 1)
    result = result.replace('teal: "#1493A3", plum:', 'teal: "#0B3777", plum:')
    result = result.replace('inRange: { color: escalaMunicipal }', 'inRange: { color: ["#E3ECF8", "#A9C3E8", "#6F95CF", "#2F5E9E", "#0B3777"] }')
    result = result.replace('const paletaCausas = ["#eef7f8", "#c5e7eb", "#8fcbd3", "#49a8b5", "#246f89", "#163b54"];', 'const paletaCausas = ["#F5F7FB", "#E3ECF8", "#A9C3E8", "#6F95CF", "#2F5E9E", "#0B3777"];')
    if hashlib.sha256(re.search(r'<script type="application/json" id="datos">(.*?)</script>', result, re.S)[1].encode()).hexdigest() != data_hash:
        raise ValueError("La huella de datos cambió durante la adaptación")
    # Rebase recursos y enlaces internos para que el HTML funcione en su destino aprobado.
    import os
    recursos_rel = Path(os.path.relpath(SITE / "recursos", DEST.parent)).as_posix() + "/"
    result = result.replace("../../../recursos/", recursos_rel).replace("../../../../recursos/", recursos_rel)
    def enlace_aprobado(match):
        destino = SITE / "tableros/aprobados" / match.group(1)
        return 'href="' + Path(os.path.relpath(destino, DEST.parent)).as_posix() + (match.group(2) or "") + '"'
    result = re.sub(r'href="../../aprobados/([^"#]+)(#[^"]*)?"', enlace_aprobado, result)
    DEST.write_text(result, encoding="utf-8", newline="\n")
    manifest_path = HERE / "procedencia.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["sha256_html_generado"] = hashlib.sha256(DEST.read_bytes()).hexdigest()
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Tablero aprobado generado: {DEST}")
    print(f"Huella de datos conservada: {data_hash}")


if __name__ == "__main__":
    build()
