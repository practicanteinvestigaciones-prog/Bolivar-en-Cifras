"""Construye la copia de revisión de Finanzas públicas según el patrón aprobado de Mercado laboral."""
from __future__ import annotations

import os
import re
import shutil
import sys
from html import escape, unescape
from pathlib import Path

from bolivar_en_cifras.rutas import PORTADA

SITIO = Path(__file__).resolve().parents[3]
KIT = SITIO / "kit_diseno_bolivar_en_cifras"
FUENTE = SITIO / "archivo_versiones/finanzas_publicas/2026-12-09-aprobacion-kit/fuentes_originales/finanzas_publicas_5.html"
SALIDA = SITIO / "tableros/aprobados/economicos/finanzas_publicas/finanzas_publicas.html"
RECURSOS = SITIO / "recursos/tableros/finanzas_publicas_kit"
SOPORTE = Path(__file__).resolve().parent


def extraer_svg_portada() -> str:
    plantilla = (KIT / "plantilla.html").read_text(encoding="utf-8")
    match = re.search(r'<svg class="paisaje".*?</svg>', plantilla, re.S)
    if not match:
        raise ValueError("La plantilla del kit no contiene el paisaje inline animado")
    return match.group(0)


def preparar_recursos(destino: Path) -> tuple[str, str]:
    RECURSOS.mkdir(parents=True, exist_ok=True)
    for name in ("bec.js", "tokens.json"):
        shutil.copyfile(KIT / name, RECURSOS / name)
    shutil.copytree(KIT / "vendor", RECURSOS / "vendor", dirs_exist_ok=True)

    sys.path.insert(0, str(SITIO / "codigo/demografia"))
    from marco_tableros import extraer_componente, enlace_desde_tablero

    portada = PORTADA.read_text(encoding="utf-8")
    cabecera = extraer_componente(portada, "header", "cabecera-sitio")[0]
    cabecera = re.sub(
        r'href="([^"]+)"',
        lambda m: 'href="' + escape(enlace_desde_tablero(unescape(m[1]), destino.parent), quote=True) + '"',
        cabecera,
    )
    css_cabecera = extraer_componente(portada, "style", "estilos-cabecera")[1]
    dm = next(x for x in re.findall(r"@font-face\s*\{[^}]*\}", portada) if "font-family:DM;" in x)
    (RECURSOS / "cabecera.css").write_text(dm + "body{margin:0}#cabecera-sitio,#cabecera-sitio *{box-sizing:border-box}" + css_cabecera, encoding="utf-8")
    (RECURSOS / "cabecera.js").write_text(extraer_componente(portada, "script", "controles-cabecera")[1], encoding="utf-8")
    (RECURSOS / "licencias_cabecera.txt").write_text(
        "\n".join(x for x in re.findall(r"<!--(.*?)-->", portada, re.S) if "Copyright" in x), encoding="utf-8"
    )

    rel = Path(os.path.relpath(RECURSOS, destino.parent)).as_posix() + "/"
    common_echarts = Path(os.path.relpath(SITIO / "recursos/tableros/echarts-5.5.0.min.js", destino.parent)).as_posix()
    return cabecera, common_echarts


def construir(salida: Path = SALIDA) -> Path:
    salida = Path(salida).resolve()
    source = FUENTE.read_text(encoding="utf-8")
    source = re.sub(r'<header id="cabecera-sitio">.*?</header>', "", source, count=1, flags=re.S)
    source = re.sub(r'<header class="top">.*?</header>', "", source, count=1, flags=re.S)
    datos = re.search(r"const D = (.*?);\s*if \(typeof echarts", source, re.S)
    if not datos:
        raise ValueError("No encontré los datos embebidos de la versión fuente")
    # Valida el JSON y conserva literalmente el bloque de datos de la ficha v5.
    import json
    json.loads(datos.group(1))

    cabecera, echarts = preparar_recursos(salida)
    css = re.search(r"<style>(.*?)</style>", source, re.S).group(1)
    css = re.sub(r"(?<![-\w])(?::root|html|body)(?![-\w])", ":scope", css)
    keyframes: list[str] = []
    while match := re.search(r"@keyframes\s+[\w-]+\s*\{", css):
        end, depth = match.end(), 1
        while depth:
            depth += (css[end] == "{") - (css[end] == "}")
            end += 1
        keyframes.append(css[match.start():end])
        css = css[:match.start()] + css[end:]

    base_kit = (KIT / "estilos_bec.css").read_text(encoding="utf-8")
    ajustes = (SOPORTE / "ajustes.css").read_text(encoding="utf-8")
    estilos = "\n".join((base_kit, "@scope (.tablero-bec) {\n" + css + "\n" + ajustes + "\n}", *keyframes))
    estilos += "\n.salto-sitio{position:fixed;top:8px;left:12px;z-index:100;background:white;padding:12px;transform:translateY(-180%)}.salto-sitio:focus{transform:none}"
    (RECURSOS / "estilos.css").write_text(estilos, encoding="utf-8")
    shutil.copyfile(SOPORTE / "ajustes.css", RECURSOS / "ajustes.css")
    shutil.copyfile(SOPORTE / "interacciones.js", RECURSOS / "interacciones.js")

    html = re.sub(r"<style>.*?</style>", "", source, flags=re.S)
    html = re.sub(r'<link[^>]+(?:fonts.googleapis|fonts.gstatic)[^>]*>\s*', "", html)
    html = html.replace("../../../recursos/tableros/echarts-5.5.0.min.js", echarts)
    html = re.sub(r'<script src="[^"]*echarts-5\.5\.0\.min\.js"></script>', f'<script src="{echarts}"></script>', html)
    html = html.replace('const FUENTE = \'"Figtree", "Segoe UI", system-ui, -apple-system, sans-serif\';', 'const FUENTE = \'"IBM Plex Sans", system-ui, sans-serif\';')
    html = html.replace('const cssv = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();', 'const cssv = n => getComputedStyle(document.querySelector(".tablero-bec")).getPropertyValue(n).trim();')
    html = html.replace(
        'const cssv = n => getComputedStyle(document.querySelector(".tablero-bec")).getPropertyValue(n).trim();',
        'const cssv = n => getComputedStyle(document.querySelector(".tablero-bec")).getPropertyValue(n).trim();\n'
        "const COLORES_KIT = ['--brand', '--acento', '--t1', '--neg', '--serie2', '--t2', '--t3'].map(cssv);",
        1,
    )
    html = html.replace(
        "return (.2126 * l[0] + .7152 * l[1] + .0722 * l[2]) > .36 ? '#14233F' : '#fff';",
        "return (.2126 * l[0] + .7152 * l[1] + .0722 * l[2]) > .18 ? '#14233F' : '#fff';",
        1,
    )
    # Fija la paleta oficial del kit en cada instancia de ECharts; los colores
    # específicos de cada serie continúan tomando sus valores de los tokens CSS.
    for chart in ("chS", "chM", "chR", "chH"):
        html = html.replace(f"{chart}.setOption({{\n    animationDuration:", f"{chart}.setOption({{\n    color: COLORES_KIT,\n    animationDuration:", 1)
    # Las gráficas aprobadas usan colores asignados a las categorías y al
    # periodo, no solo la paleta global de ECharts. Evita que la jerarquía
    # financiera herede un único azul y distingue los años comparados.
    html, pintar = re.subn(
        r"function pintar\(nodos\) \{.*?\n\}\n(?=/\* nombre legible de un nodo)",
        lambda _match: r"""function pintar(nodos) {
  const PALETA_CUADROS = ['--brand', '--t1', '--t2', '--serie2', '--acento', '--oro'].map(cssv);
  const coloresAsignados = { ing: new Map(), gas: new Map() };
  const asignar = n => {
    const clave = n.id || n.cod || n.name, mapa = coloresAsignados[S.tree];
    if (!mapa.has(clave)) mapa.set(clave, PALETA_CUADROS[mapa.size % PALETA_CUADROS.length]);
    const color = mapa.get(clave);
    n.itemStyle = { color };
    n.label = { color: tinta(color) };
    (n.children || []).sort((a, b) => b.value - a.value).forEach(asignar);
  };
  nodos.sort((a, b) => b.value - a.value).forEach(asignar);
  return nodos;
}
""",
        html,
        count=1,
        flags=re.S,
    )
    if pintar != 1:
        raise ValueError("No encontré la función de color de Composición para aplicar la paleta del kit")
    html = html.replace(
        "const series = ANIOS.map(y => {\n    const sel = y === S.y, data = [1, 2, 3, 4].map(q => V(cod, y, q, secR));",
        "const coloresAnio = COLORES_KIT.filter(c => c !== color);\n  const series = ANIOS.map(y => {\n    const sel = y === S.y, colorAnio = coloresAnio[(y - ANIOS[0]) % coloresAnio.length], data = [1, 2, 3, 4].map(q => V(cod, y, q, secR));",
        1,
    )
    html = html.replace(
        "lineStyle: { width: sel ? 2.5 : 1.2, color: sel ? color : gris }, itemStyle: { color: sel ? color : gris },",
        "lineStyle: { width: sel ? 2.5 : 1.5, color: sel ? color : colorAnio }, itemStyle: { color: sel ? color : colorAnio },",
        1,
    )
    html = html.replace(
        "color: sel ? color : muted, fontFamily: FUENTE_NUM",
        "color: sel ? color : colorAnio, fontFamily: FUENTE_NUM",
        1,
    )
    html = html.replace(
        "sw('height:0;border:0;border-top:2px solid ' + gris + ';vertical-align:4px', 'años cerrados')",
        "sw('width:28px;height:4px;border:0;background:linear-gradient(90deg,' + COLORES_KIT.filter(c => c !== color).join(',') + ')', 'años previos (color por año)')",
        1,
    )
    html = html.replace("<title>Finanzas públicas de Bolívar</title>", "<title>Finanzas públicas · Bolívar en Cifras</title>")
    prefijo = Path(os.path.relpath(RECURSOS, salida.parent)).as_posix() + "/"
    html = html.replace("</head>", "".join(f'<link rel="stylesheet" href="{prefijo}{x}">\n' for x in ("vendor/fuentes.css", "cabecera.css", "estilos.css")) + "</head>")

    svg = extraer_svg_portada()
    hero = '<header class="portada">' + svg + '<div class="hero"><div class="hero-txt"><h1>FINANZAS PÚBLICAS</h1></div></div></header>'
    indice = ('<div class="marco"><nav class="indice" id="indice" aria-label="Secciones del tablero">'
              '<div class="tit">En este tablero</div>'
              '<a href="#panorama"><span class="n">1</span>Panorama</a>'
              '<a href="#composicion"><span class="n">2</span>Composición</a>'
              '<a href="#ritmo-anual"><span class="n">3</span>Ritmo anual</a>'
              '<a href="#flujo-trimestral"><span class="n">4</span>Flujo trimestral</a></nav>')
    html = html.replace("<body>", '<body>\n<a class="salto-sitio" href="#principal">Saltar al contenido</a>\n' + cabecera + '\n<div class="tablero-bec">\n' + hero + indice, 1)

    html = html.replace('<div class="barra">', '<main id="principal" tabindex="-1"><p id="fuente" hidden></p><div class="barra">', 1)
    html = html.replace('<main class="wrap" id="principal">', "", 1)

    # Los filtros siguen la variante aprobada de Mercado laboral: campos a la izquierda,
    # acciones apiladas a la derecha, con iconos y ayuda explícita.
    html = html.replace('<div class="campo"><label for="fAnio">', '<div class="filtros-campos"><div class="campo"><label for="fAnio">', 1)
    html = html.replace('<p class="corte" id="corte"', '</div><p class="corte" id="corte"', 1)
    icons = ('<div class="filtros-acciones-verticales" role="group" aria-label="Acciones de filtros">'
             '<button id="bec-csv" class="accion-icono" type="button" aria-label="Descargar datos financieros" '
             'title="CSV: detalle del corte seleccionado y series históricas completas; cada vista está identificada por separado">'
             '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5"/></svg></button>'
             '<button id="bec-reset" class="accion-icono" type="button" aria-label="Restablecer todos los filtros" title="Restablecer filtros al último corte disponible">'
             '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 10a8 8 0 1 1 1 8M4 4v6h6"/></svg></button></div>')
    html = html.replace('<p class="corte" id="corte" aria-live="polite"></p>\n  </div>\n</div>', '<p class="corte" id="corte" aria-live="polite"></p>\n    ' + icons + '\n    <p class="filtros-ayuda">El corte aplica a indicadores y composición; los gráficos de ritmo y flujo conservan la serie histórica completa.</p>\n  </div>\n</div>', 1)
    html = html.replace('<p class="nota">Cargando cifras…</p>', '<p class="nota">Cargando cifras…</p>', 1)
    html = html.replace('<section class="kpis"', '<p class="lead"><b>Cobertura:</b> datos de 2021-T2 a 2026-T2. El cotejo reporta registros CUIPO 2026-T3 posteriores, que aún no están incorporados en esta serie. Los ingresos son recaudo departamental; los gastos, pagos por sección presupuestal.</p>\n  <section class="kpis"', 1)

    # Navegación, claves vivas y retirada de tablas que ahora duplica el CSV.
    html = html.replace('<section class="panel" aria-labelledby="tSankey">', '<section class="panel" id="panorama" aria-labelledby="tSankey">', 1)
    html = html.replace('<section class="panel" aria-labelledby="tTree">', '<section class="panel" id="composicion" aria-labelledby="tTree">', 1)
    html = html.replace('<section class="panel" aria-labelledby="tRitmo">', '<section class="panel" id="ritmo-anual" aria-labelledby="tRitmo">', 1)
    html = html.replace('<section class="panel" aria-labelledby="tHeat">', '<section class="panel" id="flujo-trimestral" aria-labelledby="tHeat">', 1)
    inserts = [
        ('    <p class="sub">Grosor = monto acumulado al corte. Clic en una sección para filtrar la página.</p>', '<p id="clave-sankey" class="clave" role="status" aria-live="polite"></p>'),
        ('      <p class="miga" id="miga"></p>', '<p id="clave-tree" class="clave" role="status" aria-live="polite"></p>'),
        ('      <p class="leyenda" id="leyRitmo"></p>', '<p id="clave-ritmo" class="clave" role="status" aria-live="polite"></p>'),
        ('    <p class="sub">Lo que entró y se pagó dentro de cada trimestre. Clic en una celda para ir a ese periodo.</p>', '<p id="clave-heat" class="clave" role="status" aria-live="polite"></p>'),
    ]
    for needle, addition in inserts:
        html = html.replace(needle, needle + '\n    ' + addition, 1)
    for chart, ayuda in (("treemap", "Desliza para explorar toda la composición →"),
                         ("ritmo", "Desliza para ver toda la serie →")):
        html, wrapped = re.subn(
            rf'<div id="{chart}"([^>]*)></div>',
            lambda match: '<p class="desliza">' + ayuda + '</p><div class="scroll"><div id="' + chart + '"' + match.group(1) + '></div></div>',
            html,
            count=1,
        )
        if wrapped != 1:
            raise ValueError(f"No pude envolver el gráfico {chart} para el desplazamiento móvil")
    html = re.sub(r'<details class="datos"([^>]*)>', r'<details class="datos" hidden\1>', html)
    html = html.replace("Las cifras están en la tabla de abajo.", "Usa las flechas del teclado para explorar; descarga el CSV para consultar el detalle completo.")
    html = html.replace("  <footer>\n    <p><b>Cómo leer las cifras.</b>", "</main></div>\n<footer>\n    <p><b>Cómo leer las cifras.</b>", 1)
    html = re.sub(r'\s*<p><b>Cómo leer las cifras\.</b>.*?Pesos corrientes\.</p>', '', html, count=1, flags=re.S)
    html = html.replace('</main>\n\n<script>', '\n\n<script>', 1)

    # La fuente oficial de la cabecera y los controladores del kit cargan antes del tablero.
    html = html.replace('<script>\nconst D =', f'<script src="{prefijo}cabecera.js"></script>\n<script src="{prefijo}bec.js"></script>\n<script>\nconst D =', 1)
    extra = (SOPORTE / "interacciones.js").read_text(encoding="utf-8")
    html = html.rsplit('</script>', 1)[0] + extra + '\n</script>' + html.rsplit('</script>', 1)[1]
    html = html.replace('</body>', '</div>\n</body>', 1)

    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(html, encoding="utf-8", newline="\n")
    return salida


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=SALIDA)
    print(construir(parser.parse_args().salida))
