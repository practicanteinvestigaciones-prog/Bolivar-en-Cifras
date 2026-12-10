"""Construye una copia de revisión de Pobreza y condiciones de vida con el kit BEC."""
from __future__ import annotations

import json
import os
import re
import shutil
import sys
from html import escape, unescape
from pathlib import Path

from bolivar_en_cifras.rutas import PORTADA

SITIO = Path(__file__).resolve().parents[3]
KIT = SITIO / "kit_diseno_bolivar_en_cifras"
FUENTE = SITIO / "archivo_versiones/pobreza_servicios/2026-12-09-aprobacion-kit/fuentes_originales/pobreza_servicios.html"
SALIDA = SITIO / "tableros/aprobados/sociales/pobreza_servicios/pobreza_servicios.html"
RECURSOS = SITIO / "recursos/tableros/pobreza_servicios_kit"


def extraer_bloque(css: str, patron: str) -> tuple[str, str]:
    """Retira una regla CSS con llaves balanceadas y devuelve (regla, resto)."""
    m = re.search(patron, css)
    if not m:
        return "", css
    inicio = m.start()
    llave = css.find("{", m.start())
    profundidad = 1
    fin = llave + 1
    while profundidad and fin < len(css):
        profundidad += (css[fin] == "{") - (css[fin] == "}")
        fin += 1
    return css[inicio:fin], css[:inicio] + css[fin:]


def preparar_recursos(destino: Path) -> tuple[str, str, str]:
    RECURSOS.mkdir(parents=True, exist_ok=True)
    for nombre in ("bec.js", "tokens.json"):
        shutil.copyfile(KIT / nombre, RECURSOS / nombre)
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
    fuente_dm = next(x for x in re.findall(r"@font-face\s*\{[^}]*\}", portada) if "font-family:DM;" in x)
    (RECURSOS / "cabecera.css").write_text(
        fuente_dm + "body{margin:0}#cabecera-sitio,#cabecera-sitio *{box-sizing:border-box}" + css_cabecera,
        encoding="utf-8",
    )
    (RECURSOS / "cabecera.js").write_text(
        extraer_componente(portada, "script", "controles-cabecera")[1], encoding="utf-8"
    )
    (RECURSOS / "licencias_cabecera.txt").write_text(
        "\n".join(x for x in re.findall(r"<!--(.*?)-->", portada, re.S) if "Copyright" in x),
        encoding="utf-8",
    )
    prefijo = Path(os.path.relpath(RECURSOS, destino.parent)).as_posix() + "/"
    echarts = Path(os.path.relpath(SITIO / "recursos/tableros/echarts-5.5.0.min.js", destino.parent)).as_posix()
    return cabecera, prefijo, echarts


def construir(salida: Path = SALIDA) -> Path:
    salida = Path(salida).resolve()
    source = FUENTE.read_text(encoding="utf-8")
    datos = re.search(r"const D = (.*?);\s*const E =", source, re.S)
    if not datos:
        raise ValueError("No encontré el conjunto de datos embebido en la copia fuente")
    payload = json.loads(datos.group(1))
    if not {"P", "A", "H", "ents"}.issubset(payload):
        raise ValueError("La estructura de datos no coincide con la entrega revisada")

    cabecera, prefijo, echarts = preparar_recursos(salida)
    css = re.search(r"<style>(.*?)</style>", source, re.S).group(1)
    for antiguo, nuevo in {
        "#F2F4FA": "#F5F7FB", "#151A3B": "#2D2727", "#475079": "#475569",
        "#737BA0": "#66728A", "#E1E5F2": "#DDE3EC", "#EBEEF8": "#E3ECF8",
        "#0B8E9B": "#1493A3", "#D9730D": "#FC8900", "#B5BAD3": "#A9C3E8",
        "#2D2D83": "#0B3777", "#6F4BC4": "#2F5E9E", "#F2BE8A": "#FFB600",
        "#2F3560": "#6F95CF", "#FBEBDB": "#E3ECF8", "#C25A05": "#0B3777",
        "#D5EEF0": "#E3ECF8", "#0A6A75": "#0B3777",
        '"Bricolage Grotesque"': '"IBM Plex Sans"', "'Bricolage Grotesque'": "'IBM Plex Sans'",
        '"Figtree"': '"IBM Plex Sans"', "'Figtree'": "'IBM Plex Sans'",
    }.items():
        css = css.replace(antiguo, nuevo)
    # Retira los esquemas oscuros heredados: el kit BEC mantiene una sola paleta
    # de marca para todas las vistas y todos los gráficos.
    _, css = extraer_bloque(css, r"@media\s*\(prefers-color-scheme:\s*dark\)")
    _, css = extraer_bloque(css, r":root\[data-theme=\"dark\"\]")
    css = re.sub(r"(?<![-\w])(?::root|html|body)(?![-\w])", ":scope", css)
    keyframes: list[str] = []
    while block := re.search(r"@keyframes\s+[\w-]+\s*\{", css):
        regla, css = extraer_bloque(css, r"@keyframes\s+[\w-]+\s*\{")
        keyframes.append(regla)

    # La cascada original queda aislada. Las variables remapean los colores de
    # series explícitas de la fuente a los tonos oficiales del kit.
    css_final = "\n".join(
        [
            (KIT / "estilos_bec.css").read_text(encoding="utf-8"),
            "@scope (.tablero-bec) {\n" + css + r'''
.tablero-bec { --bg:#F5F7FB; --surface:#fff; --ink:#2D2727; --ink2:#475569; --muted:#66728A;
  --line:#DDE3EC; --soft:#E3ECF8; --c1:#1493A3; --c2:#FC8900; --c3:#A9C3E8;
  --brand:#0B3777; --mj:#2F5E9E; --mjt:#fff; --p1:#D96A00; --p2:#FFB600;
  --hom:#6F95CF; --hp-lo:#E3ECF8; --hp-hi:#0B3777; --ramp-lo:#E3ECF8; --ramp-hi:#0B3777;
  --f-display:'IBM Plex Sans',system-ui,sans-serif; --f-body:'IBM Plex Sans',system-ui,sans-serif;
  display:flow-root; max-width:none; margin:0; padding:0; background:#F5F7FB; color:#2D2727;
  font-family:'IBM Plex Sans',system-ui,sans-serif; font-variant-numeric:tabular-nums; }
.tablero-bec, .tablero-bec * { box-sizing:border-box; }
.tablero-bec .portada { position:relative; isolation:isolate; overflow:hidden; min-height:210px; margin:0; padding:42px max(24px,calc((100vw - 1180px)/2)) 36px!important;
  display:flex; align-items:center; border-radius:0 0 28px 28px; background:linear-gradient(120deg,#072A5E,#0B3777 45%,#1B4E95); color:#fff; }
.tablero-bec .portada .paisaje { position:absolute; inset:auto 0 0; z-index:-1; width:100%; height:100%; opacity:.62; pointer-events:none; }
.tablero-bec .portada .hero-txt { position:relative; z-index:1; width:min(1180px,100%); margin:auto; }
.tablero-bec .portada h1 { margin:0; color:#fff; font:700 clamp(1.5rem,3.2vw,2.1rem)/1.15 'IBM Plex Sans',system-ui,sans-serif; letter-spacing:.01em; text-transform:uppercase; }
.tablero-bec .portada h1:after { content:''; display:block; width:64px; height:4px; margin-top:14px; border-radius:4px; background:#FC8900; }
.tablero-bec .portada .territorio { margin:10px 0 0; color:#FFB600; font-weight:600; }
.tablero-bec .marco { display:grid; grid-template-columns:210px minmax(0,1fr); gap:18px; max-width:1440px; margin:auto; padding:0 18px; align-items:start; }
.tablero-bec .indice { position:sticky; top:16px; display:flex; flex-direction:column; gap:4px; margin:18px 0 0; padding:14px 10px; background:#fff; border:0; border-radius:20px; box-shadow:0 18px 40px rgba(112,144,176,.12); }
.tablero-bec .indice .tit { display:block; padding:2px 8px 8px; color:#66728A; font-size:.7rem; font-weight:700; letter-spacing:.06em; text-transform:uppercase; }
.tablero-bec .indice a { display:flex; align-items:center; gap:9px; padding:9px; border:0; border-radius:10px; background:transparent; color:#2D2727; text-decoration:none; line-height:1.25; }
.tablero-bec .indice a:hover,.tablero-bec .indice a.activo { background:#FFF4E6; color:#9A4A00; }
.tablero-bec .indice .n { display:grid; flex:none; width:22px; height:22px; place-items:center; border-radius:50%; background:#E3ECF8; color:#0B3777; font-size:.72rem; font-weight:700; }
.tablero-bec .marco main { width:auto; max-width:none; min-width:0; margin:0; padding:18px 0 36px; }
.tablero-bec .filtros { position:sticky; top:80px; z-index:5; display:flex; align-items:center; gap:12px; flex-wrap:wrap; margin:0 0 18px; padding:12px; border:1.5px solid #FC8900; border-radius:20px; background:#fff; }
.tablero-bec .filtros .campo { min-width:0; }
.tablero-bec .filtros-campos { display:flex; flex:1; min-width:0; flex-wrap:wrap; justify-content:center; gap:10px 16px; }
.tablero-bec .filtros label { min-width:0; color:#66728A; }
.tablero-bec .filtros select { max-width:100%; border:1.5px solid #FC8900; border-radius:100px; }
.tablero-bec .filtros-acciones { display:flex; flex:none; gap:8px; margin-left:auto; }
.tablero-bec .accion-icono { display:grid; flex:none; width:40px; height:40px; place-items:center; border:1.5px solid #FC8900; border-radius:50%; background:#fff; color:#0B3777; cursor:pointer; }
.tablero-bec .accion-icono svg { width:21px; height:21px; fill:none; stroke:currentColor; stroke-width:1.8; }
.tablero-bec .filtros-ayuda { flex-basis:100%; margin:0; color:#66728A; font-size:.72rem; text-align:center; }
.tablero-bec .pest { position:sticky; top:74px; z-index:8; padding:6px; border:0; border-radius:100px; background:#fff; box-shadow:0 8px 24px rgba(112,144,176,.10); }
.tablero-bec .pest button { border:0; border-radius:100px; color:#475569; }
.tablero-bec .pest button[aria-selected="true"] { border:0; background:#0B3777; color:#fff; }
.tablero-bec .card,.tablero-bec section.panel { border:0; border-radius:20px; background:#fff; box-shadow:0 18px 40px rgba(112,144,176,.12); }
.tablero-bec .card { transition:transform .25s ease,box-shadow .25s ease; }
.tablero-bec .card:hover { transform:translateY(-4px); box-shadow:0 22px 44px rgba(112,144,176,.18); }
.tablero-bec section.panel { padding:18px; }
.tablero-bec .panel h2,.tablero-bec .sec h2 { color:#0B3777; }
.tablero-bec .clave { display:block; margin:10px 0 14px; padding:10px 14px; border-radius:12px; background:#FFF4E6; color:#2D2727; font-size:.9rem; line-height:1.5; }
.tablero-bec .clave:before { content:'Dato clave'; display:inline-block; margin-right:8px; padding:3px 7px; border-radius:6px; background:#FC8900; color:#2D2727; font-size:.68rem; font-weight:700; letter-spacing:.04em; text-transform:uppercase; }
.tablero-bec .clave.nuevo { animation:bec-destello .9s ease-out; }
.tablero-bec .kpis .card { border:0; border-radius:20px; box-shadow:0 18px 40px rgba(112,144,176,.12); }
.tablero-bec .kpi .v { color:#0B3777; font-family:'IBM Plex Sans',system-ui,sans-serif; }
.tablero-bec .chip { border-radius:100px; }
.tablero-bec .pie { border-top:1px solid #DDE3EC; color:#475569; }
.tablero-bec :focus-visible { outline:3px solid #FC8900; outline-offset:3px; }
@media(max-width:1100px){.tablero-bec .marco{grid-template-columns:minmax(0,1fr)}.tablero-bec .indice{position:static;flex-direction:row;flex-wrap:wrap;align-items:center}.tablero-bec .indice .tit{flex-basis:100%}.tablero-bec .marco main{padding-top:10px}}
.nav-movil { display:none; }
.tab-movil { display:none; }
@media(max-width:760px){.tablero-bec .portada{min-height:170px;padding:30px 20px 26px!important}.tablero-bec .marco{padding:0 12px}.tablero-bec .pest{top:0;overflow:visible;flex-wrap:wrap;justify-content:space-around;border-radius:16px}.tablero-bec .pest button{flex:1;padding:10px 7px;font-size:.78rem;white-space:nowrap}.tab-movil{display:inline}.tab-escritorio{display:none}.tablero-bec .filtros{position:static}.tablero-bec .filtros-campos{justify-content:flex-start}.tablero-bec .indice{overflow:visible;flex-wrap:wrap;justify-content:space-between;padding:8px;gap:4px}.tablero-bec .indice .tit{display:none}.tablero-bec .indice a{flex:1;justify-content:center;padding:8px 4px;white-space:nowrap;font-size:.75rem}.nav-movil{display:inline}.nav-escritorio{display:none}.tablero-bec .fila2{grid-template-columns:minmax(0,1fr)}}
@media(max-width:620px){.tablero-bec .kpis{grid-template-columns:repeat(2,minmax(0,1fr))}.tablero-bec .filtros{align-items:stretch}.tablero-bec .filtros-campos{flex-basis:calc(100% - 52px);gap:8px}.tablero-bec .filtros .campo{flex-wrap:wrap;align-items:flex-start}.tablero-bec .filtros label{display:grid;gap:4px}.tablero-bec .filtros select{width:100%;min-width:0}.tablero-bec .filtros-acciones{margin-left:auto;align-self:center}.tablero-bec .filtros-ayuda{text-align:left}}
@media(prefers-reduced-motion:reduce){.tablero-bec *, .tablero-bec *:before, .tablero-bec *:after{scroll-behavior:auto!important;animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important}}
@keyframes bec-destello{from{background:#FFE0B8;transform:scale(.99)}to{background:#FFF4E6;transform:scale(1)}}
''',
            "}\n" + "\n".join(keyframes),
        ]
    )
    css_final = css_final.replace(".tablero-bec { --bg", ":scope { --bg", 1)
    css_final = css_final.replace(
        ".tablero-bec, .tablero-bec * { box-sizing:border-box; }",
        ":scope, :scope * { box-sizing:border-box; }",
        1,
    )
    # Dentro de @scope, el ancestro delimitador no se selecciona como un
    # descendiente; ancla esas reglas con :scope para que alcancen el contenido.
    css_final = css_final.replace(".tablero-bec ", ":scope ")
    css_final += (
        "\n.salto-sitio{position:fixed;top:8px;left:12px;z-index:100;background:#fff;"
        "padding:12px 16px;border-radius:8px;color:#0B3777;transform:translateY(-180%)}"
        ".salto-sitio:focus{transform:none;outline:3px solid #FC8900;outline-offset:3px}\n"
    )
    (RECURSOS / "estilos.css").write_text(css_final, encoding="utf-8")

    html = re.sub(r"<style>.*?</style>", "", source, flags=re.S)
    html = re.sub(r'<link[^>]+(?:fonts.googleapis|fonts.gstatic)[^>]*>\s*', "", html)
    html = re.sub(r'<script src="[^"]*echarts[^\"]*"></script>', f'<script src="{echarts}"></script>', html, count=1)
    html = html.replace('<div class="wrap">', '<div class="tablero-bec">', 1)
    html = html.replace(
        '<body>\n<div class="tablero-bec">',
        '<body>\n<a class="salto-sitio" href="#principal">Saltar al contenido</a>\n' + cabecera +
        '\n<div class="tablero-bec">', 1,
    )
    svg = re.search(r'<svg class="paisaje".*?</svg>', (KIT / "plantilla.html").read_text(encoding="utf-8"), re.S)
    if not svg:
        raise ValueError("No encontré la ilustración territorial del kit")
    hero = ('<header class="portada">' + svg.group(0) + '<div class="hero-txt"><h1>POBREZA Y CONDICIONES DE VIDA</h1>'
            '<p class="territorio" id="portada-corte">Bolívar · 2025</p></div></header>')
    html = re.sub(r'  <header>.*?</header>', '', html, count=1, flags=re.S)
    html = html.replace('<div class="tablero-bec">', '<div class="tablero-bec">\n' + hero +
        '\n<div class="marco"><nav class="indice" id="indice" aria-label="Secciones del tablero">'
        '<div class="tit">En este tablero</div><a href="#p-pobreza" data-seccion="pobreza" aria-label="Pobreza monetaria y desigualdad"><span class="n">1</span><span class="nav-escritorio">Pobreza</span><span class="nav-movil">Pobreza</span></a>'
        '<a href="#p-servicios" data-seccion="servicios" aria-label="Servicios públicos"><span class="n">2</span><span class="nav-escritorio">Servicios públicos</span><span class="nav-movil">Servicios</span></a>'
        '<a href="#p-deficit" data-seccion="deficit" aria-label="Déficit habitacional"><span class="n">3</span><span class="nav-escritorio">Déficit habitacional</span><span class="nav-movil">Déficit</span></a></nav>'
        '<main id="principal" tabindex="-1">', 1)
    icon_csv = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5"/></svg>'
    icon_reset = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 10a8 8 0 1 1 1 8M4 4v6h6"/></svg>'
    html = html.replace(
        '<div class="filtros" role="group" aria-label="Filtros">',
        '<div class="filtros" role="group" aria-label="Filtros"><div class="filtros-campos">', 1,
    )
    html = html.replace(
        '    <div class="campo"><label for="fDep">Territorio</label><select id="fDep"></select></div>\n  </div>',
        '    <div class="campo"><label for="fDep">Territorio</label><select id="fDep"></select></div></div>'
        '<div class="filtros-acciones" role="group" aria-label="Acciones de filtros">'
        '<button id="bec-csv" class="accion-icono" type="button" aria-label="Descargar datos de la vista en CSV" '
        'title="Descarga todos los registros de esta pestaña hasta el año seleccionado; incluye los territorios de comparación y conserva la serie histórica.">' + icon_csv + '</button>'
        '<button id="bec-reset" class="accion-icono" type="button" aria-label="Restablecer filtros y vista" '
        'title="Volver a Pobreza, Bolívar y el último año disponible">' + icon_reset + '</button></div>'
        '<p class="filtros-ayuda">El año elegido es el corte máximo; los gráficos de evolución conservan los años anteriores disponibles.</p></div>', 1,
    )
    html = html.replace(
        '  <nav class="pest" id="pest"',
        '  <nav class="pest" id="pest"', 1,
    )
    html = re.sub(r'\s*<nav class="pest" id="pest"[^>]*>.*?</nav>\s*', '\n', html, count=1, flags=re.S)
    html = html.replace(
        '  <div id="p-pobreza"',
        '  <p class="clave" id="clave-panel" role="status" aria-live="polite"></p>\n  <div id="p-pobreza"', 1,
    )
    html = html.replace('id="p-pobreza" role="tabpanel"', 'id="p-pobreza" role="region" aria-label="Pobreza monetaria y desigualdad"', 1)
    html = html.replace('id="p-servicios" role="tabpanel"', 'id="p-servicios" role="region" aria-label="Servicios públicos"', 1)
    html = html.replace('id="p-deficit" role="tabpanel"', 'id="p-deficit" role="region" aria-label="Déficit habitacional"', 1)
    html = html.replace(
        '</footer>\n</div>\n<script>',
        '</footer>\n</main></div></div>\n<script>', 1,
    )
    prefijo = Path(os.path.relpath(RECURSOS, salida.parent)).as_posix() + "/"
    html = html.replace('</head>', ''.join(f'<link rel="stylesheet" href="{prefijo}{n}">\n' for n in
        ('vendor/fuentes.css', 'cabecera.css', 'estilos.css')) + '</head>')
    html = html.replace('<script>\nconst D =', f'<script src="{prefijo}cabecera.js"></script>\n<script src="{prefijo}bec.js"></script>\n<script>\nconst D =', 1)
    html = html.replace("getComputedStyle(document.documentElement).getPropertyValue(n).trim()", 'getComputedStyle(document.querySelector(".tablero-bec")).getPropertyValue(n).trim()', 1)
    html = html.replace(
        'const cssv = n => getComputedStyle(document.querySelector(".tablero-bec")).getPropertyValue(n).trim();',
        'const cssv = n => getComputedStyle(document.querySelector(".tablero-bec")).getPropertyValue(n).trim();\n'
        "const animKit = () => matchMedia('(prefers-reduced-motion: reduce)').matches ? {animation:false,animationDuration:0,animationDurationUpdate:0} : {animation:true,animationDuration:1000,animationDurationUpdate:700,animationEasing:'cubicOut',animationEasingUpdate:'cubicInOut'};",
        1,
    )
    html = html.replace("'Figtree, sans-serif'", "'IBM Plex Sans, sans-serif'")
    html = html.replace("#151A3B", "#2D2727")
    html = html.replace(
        "formatter: p => (p.value === null ? '' : I.f(p.value))",
        "formatter: p => (p.value === null || (innerWidth < 700 && p.dataIndex < ys.length - 1) ? '' : I.f(p.value))",
        1,
    )
    html = html.replace(
        "formatter: p => (p.value === null ? '' : fIM(p.value))",
        "formatter: p => (p.value === null || (innerWidth < 700 && p.dataIndex < ys.length - 1) ? '' : fIM(p.value))",
        1,
    )
    html = html.replace(
        "xAxis: { type: 'value', scale: true, axisLabel: { color: ink, fontSize: 12, formatter: v => miles(v, 0) + ' %' }",
        "xAxis: { type: 'value', scale: true, splitNumber: innerWidth < 700 ? 4 : 7, axisLabel: { color: ink, fontSize: 12, formatter: v => miles(v, 0) + ' %' }",
        1,
    )
    html = html.replace("animationDuration: 400,", "...animKit(),", 7)
    html = html.replace("animationDuration: 300,", "...animKit(),", 1)
    html = html.replace(
        '<button role="tab" data-p="servicios">Servicios públicos</button>',
        '<button role="tab" data-p="servicios" aria-label="Servicios públicos"><span class="tab-escritorio">Servicios públicos</span><span class="tab-movil">Servicios</span></button>',
        1,
    )
    html = html.replace(
        '<button role="tab" data-p="deficit">Déficit habitacional</button>',
        '<button role="tab" data-p="deficit" aria-label="Déficit habitacional"><span class="tab-escritorio">Déficit habitacional</span><span class="tab-movil">Déficit</span></button>',
        1,
    )

    # La selección de año refleja la cobertura particular de cada pestaña,
    # incluido 2020 en servicios y 2023 como primer corte de déficit.
    html = html.replace(
        "$('fAnio').innerHTML = [...Array(PY1 - PY0 + 1).keys()].map(i => PY1 - i).map(y => '<option value=\"' + y + '\">' + y + '</option>').join('');",
        "$('fAnio').innerHTML = D.anos.slice().reverse().map(y => '<option value=\"' + y + '\">' + y + '</option>').join('');",
        1,
    )
    html = html.replace(
        "  if (sinPobreza(S.ent)) S.ent = BOL;\n  $('fDep').innerHTML =",
        "  if (sinPobreza(S.ent)) S.ent = BOL;\n"
        "  const rango = pestana === 'pobreza' ? D.anosP : pestana === 'servicios' ? D.anosS : [2023, D.anos[D.anos.length - 1]];\n"
        "  if (S.y < rango[0] || S.y > rango[1]) S.y = rango[1];\n"
        "  $('fAnio').innerHTML = D.anos.filter(y => y >= rango[0] && y <= rango[1]).reverse().map(y => '<option value=\"' + y + '\">' + y + '</option>').join('');\n"
        "  $('fDep').innerHTML =", 1,
    )
    html = html.replace(
        "  document.querySelectorAll('#pest button').forEach(b => b.setAttribute('aria-selected', b.dataset.p === pestana));\n",
        "  document.querySelectorAll('#indice a').forEach(a => { const activa = a.dataset.seccion === pestana; a.classList.toggle('activo', activa); if (activa) a.setAttribute('aria-current','page'); else a.removeAttribute('aria-current'); });\n",
        1,
    )

    additions = r'''
function actualizarResumenKit() {
  const el = $('clave-panel'); if (!el) return;
  const nom = eName(S.ent), y = S.y;
  let texto = '';
  if (pestana === 'pobreza') {
    const p = g(1, S.ent, y), pe = g(2, S.ent, y), gin = g(5, S.ent, y);
    texto = p === null ? `${nom}, ${y}: sin dato de pobreza publicado.` :
      `${nom}, ${y}: ${pct(p)} de pobreza monetaria y ${pct(pe)} de pobreza extrema${gin === null ? '' : `; Gini ${fG(gin)} (0 = igualdad perfecta, 1 = máxima desigualdad).`}`;
  } else if (pestana === 'servicios') {
    const vals = SRV.map(s => ({n:s.n,v:cov(s.vid,S.ent,y)})).filter(x=>x.v!==null).sort((a,b)=>a.v-b.v);
    texto = vals.length ? `${nom}, ${y}: mayor cobertura de ${vals[vals.length-1].n} (${pct(vals[vals.length-1].v)}); menor cobertura de ${vals[0].n} (${pct(vals[0].v)}). Los años anteriores siguen visibles en las series.` : `${nom}, ${y}: sin datos disponibles de cobertura.`;
  } else {
    const x = D.H[S.ent+'|'+y+'|Total|Total|'];
    texto = x ? `${nom}, ${y}: déficit habitacional total de ${pct(x[1])}; incluye los componentes cuantitativo y cualitativo.` : `${nom}, ${y}: sin dato disponible de déficit habitacional.`;
  }
  if (BEC && BEC.actualizarClave) BEC.actualizarClave(el, texto); else el.textContent = texto;
  const corte = $('portada-corte'); if (corte) corte.textContent = `${nom} · ${y}`;
  document.querySelectorAll('#indice a').forEach(a => { const activa = a.dataset.seccion === pestana; a.classList.toggle('activo', activa); if (activa) a.setAttribute('aria-current','page'); else a.removeAttribute('aria-current'); });
}
function exportarVistaCSV() {
  const filas = [['Vista','Código DIVIPOLA','Territorio','Año','Indicador','ID variable','Valor','Unidad','Dimensión','Área','Componente','Coeficiente de variación','Alcance']];
  const corte = S.y, foco = S.ent;
  const territorio = i => E[i].n, alcance = i => i === foco ? 'Territorio seleccionado' : i === COL ? 'Referencia nacional' : 'Territorio de comparación';
  const agregar = r => filas.push(r.map(v => v === null || v === undefined ? '' : String(v)));
  const rangoP = D.anos.filter(y => y <= corte);
  const unidadP = id => id <= 2 || (id >= 9 && id <= 12) ? '%' : id === 5 ? 'coeficiente Gini' : (id >= 6 && id <= 8) ? 'pesos corrientes por persona/mes' : id <= 4 ? 'miles de personas' : 'miles de hogares';
  if (pestana === 'pobreza') {
    for (const id of Object.keys(D.P).map(Number).filter(x=>x<=12)) for (let i=0;i<NE;i++) for (const y of rangoP) {
      const v=g(id,i,y); if(v!==null) agregar(['Pobreza monetaria',E[i].c,territorio(i),y,D.nombres_var[id],id,v,unidadP(id),'Total','Total','', '', alcance(i)]);
    }
  } else if (pestana === 'servicios') {
    const ids = Object.keys(D.P).map(Number).filter(x=>x>=13&&x<=20);
    for (const id of ids) for (let i=0;i<NE;i++) for (const y of rangoP) {
      const v=g(id,i,y); if(v!==null) agregar(['Servicios públicos',E[i].c,territorio(i),y,D.nombres_var[id],id,v,unidadP(id),'Total','Total','', '', alcance(i)]);
    }
    for (const [key,x] of Object.entries(D.A)) {
      const [ei,ys,area,id] = key.split('|').map((v,k)=>k===0||k===3?Number(v):v), i=ei, y=Number(ys);
      if (y>corte || ![14,15,16,17,18].includes(id)) continue;
      const nom=D.nombres_var[id];
      agregar(['Servicios públicos',E[i].c,territorio(i),y,nom+' · hogares con servicio',id,x[0],'miles de hogares',area,'Hogares con servicio',x[2],alcance(i)]);
      agregar(['Servicios públicos',E[i].c,territorio(i),y,nom+' · total de hogares',id,x[1],'miles de hogares',area,'Base de hogares',x[2],alcance(i)]);
      if(x[1]) agregar(['Servicios públicos',E[i].c,territorio(i),y,nom+' · cobertura calculada',id,100*x[0]/x[1],'%',area,'Cálculo: hogares con servicio / total',x[2],alcance(i)]);
    }
  } else {
    for (const [key,x] of Object.entries(D.H)) {
      const [ei,ys,area,tipo,componente] = key.split('|'), i=Number(ei), y=Number(ys);
      if(y>corte) continue;
      const nombre = tipo==='Total' ? 'Déficit habitacional total' : `Déficit ${tipo.toLowerCase()}`;
      agregar(['Déficit habitacional',E[i].c,territorio(i),y,nombre+' · hogares', '',x[0],'miles de hogares',area,tipo,componente,x[2],alcance(i)]);
      if(x[1]!==null) agregar(['Déficit habitacional',E[i].c,territorio(i),y,nombre+' · incidencia', '',x[1],'%',area,tipo,componente,x[2],alcance(i)]);
    }
  }
  const quote = v => '"'+String(v).replace(/"/g,'""')+'"';
  const csv='\ufeff'+filas.map(r=>r.map(quote).join(';')).join('\r\n');
  const blob=new Blob([csv],{type:'text/csv;charset=utf-8'}), url=URL.createObjectURL(blob), a=document.createElement('a');
  const nombreTab=pestana==='pobreza'?'monetaria':pestana==='servicios'?'servicios':'deficit_habitacional';
  a.href=url; a.download=`pobreza_${nombreTab}_${corte}.csv`; document.body.appendChild(a); a.click(); a.remove(); URL.revokeObjectURL(url);
}
$('bec-csv').addEventListener('click', exportarVistaCSV);
$('bec-reset').addEventListener('click', () => { pestana='pobreza'; S.y=PY1; S.ent=BOL; history.replaceState(null,'',location.pathname); render(); });
document.querySelectorAll('#indice a').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();pestana=a.dataset.seccion;history.replaceState(null,'','#'+pestana);render();$('principal').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});}));
'''
    marker = "document.querySelectorAll('#pest button').forEach(b => b.onclick"
    at = html.find(marker)
    if at < 0:
        raise ValueError("No encontré el controlador original de las pestañas para sustituirlo")
    inicio_linea = html.rfind("\n", 0, at) + 1
    fin_linea = html.find("\n", at)
    html = html[:inicio_linea] + additions + "\n" + html[fin_linea + 1:]
    html = html.replace("  else { renderKpisS(); renderInfS(); renderSevo(); renderBrecha(); }\n}",
        "  else { renderKpisS(); renderInfS(); renderSevo(); renderBrecha(); }\n  actualizarResumenKit();\n}",1)
    html = html.replace("initFiltros(); render();\n", "initFiltros(); render();\nBEC.init();\n",1)
    html = html.replace("matchMedia('(prefers-color-scheme: dark)').addEventListener('change', render);", "")

    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(html, encoding="utf-8", newline="\n")
    return salida


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=SALIDA)
    print(construir(parser.parse_args().salida))
