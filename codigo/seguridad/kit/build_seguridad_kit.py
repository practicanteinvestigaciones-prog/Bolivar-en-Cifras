"""Genera una copia de revisión de Seguridad con el kit visual BEC.

Ejecutar desde sitio: .venv/Scripts/python.exe codigo/seguridad/kit/build_seguridad_kit.py
"""
import hashlib
import json
import os
import re
import shutil
import sys
from html import escape, unescape
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parents[2]
ROOT = SITE.parent
sys.path.insert(0, str(SITE / "codigo" / "demografia"))
from marco_tableros import PORTADA, extraer_componente, enlace_desde_tablero  # noqa: E402

KIT = SITE / "kit_diseno_bolivar_en_cifras"
TEMPLATE = SITE / "plantillas/seguridad/kit/plantilla_seguridad.html"
APPROVED = SITE / "tableros/aprobados/sociales/seguridad/seguridad.html"
DEST = SITE / "tableros/para_revision/seguridad_kit/seguridad.html"
RES = SITE / "recursos/tableros/seguridad_kit"
DATA_OUT = HERE / "datos.json"
MANIFEST = HERE / "procedencia.json"


def header_bundle(carpeta_salida=DEST.parent):
    portada = PORTADA.read_text(encoding="utf-8")
    head = extraer_componente(portada, "header", "cabecera-sitio")[0]
    css = extraer_componente(portada, "style", "estilos-cabecera")[1]
    # Preserve the header's own typeface and box model, outside dashboard styles.
    font = next(f for f in re.findall(r"@font-face\s*\{[^}]*\}", portada) if "font-family:DM;" in f)
    css = font + "#cabecera-sitio,#cabecera-sitio *{box-sizing:border-box}" + css
    js = extraer_componente(portada, "script", "controles-cabecera")[0]
    head = re.sub(r'href="([^"]+)"', lambda m: f'href="{escape(enlace_desde_tablero(unescape(m[1]), carpeta_salida), quote=True)}"', head)
    return head, css, js


def paisaje_inline():
    source = (KIT / "plantilla_fuente.html").read_text(encoding="utf-8")
    start = source.index('<svg class="paisaje"')
    depth = 0
    for token in re.finditer(r"<svg\b|</svg>", source[start:], re.I):
        depth += 1 if token.group().lower() == "<svg" else -1
        if depth == 0:
            return source[start:start + token.end()]
    raise ValueError("No se encontró el paisaje SVG del kit")


def css_bundle(template_css, header_css, recursos_relativos="../../../recursos/"):
    general = (SITE / "recursos/tableros/estilo_tableros.css").read_text(encoding="utf-8")
    general = general.replace(":root {", ":scope {")
    general = re.sub(r"body\s*\{[^}]*\}", "", general)
    own = re.sub(r":root\s*\{", ":scope {", template_css, count=1)
    palette = {"#2d2d83":"#0B3777", "#151a3b":"#2D2727", "#475079":"#66728A",
               "#596387":"#66728A", "#e1e5f2":"#DDE3EC", "#067d86":"#0B3777",
               "#6a54a3":"#FC8900", "#a96313":"#D96A00", "#154459":"#0B3777",
               "#8791b7":"#A9C3E8"}
    for a, b in palette.items():
        general = general.replace(a, b)
        own = own.replace(a, b)
    general = general.replace('"Bricolage Grotesque", "Segoe UI", system-ui, sans-serif', '"IBM Plex Sans", system-ui, sans-serif')
    general = general.replace('"Figtree", "Segoe UI", system-ui, sans-serif', '"IBM Plex Sans", system-ui, sans-serif')
    own = own.replace('"Bricolage Grotesque", "Segoe UI", system-ui, sans-serif', '"IBM Plex Sans", system-ui, sans-serif')
    own = own.replace('"Figtree", "Segoe UI", system-ui, sans-serif', '"IBM Plex Sans", system-ui, sans-serif')
    custom = """
.tablero-bec { font-family:'IBM Plex Sans',system-ui,sans-serif; color:#2D2727; background:#F5F7FB; font-variant-numeric:tabular-nums; }
.tablero-bec main#principal { width:100%; max-width:none; margin:0; padding:0 0 28px; }
.tablero-bec .cabecera { display:block; width:100%; max-width:none; margin:0; padding:32px max(24px,calc((100vw - 1180px)/2)) 34px; color:#fff; background:linear-gradient(120deg,#072A5E 0%,#0B3777 45%,#1B4E95 100%); border-radius:0 0 24px 24px; border-bottom:4px solid #FC8900; box-shadow:0 18px 40px rgba(112,144,176,.16); }
.tablero-bec .cabecera h1 { margin:0; color:#fff; font:700 clamp(1.5rem,3vw,1.9rem)/1.2 'IBM Plex Sans',sans-serif; letter-spacing:.015em; }
.tablero-bec .hero-territorio { margin:3px 0 0; color:#FFB600; font-size:clamp(1.7rem,3vw,2.4rem); line-height:1.1; font-weight:700; }
.tablero-bec .contenido-bec { display:grid; grid-template-columns:210px minmax(0,1fr); gap:18px; max-width:1440px; margin:18px auto 0; padding:0 16px; }
.tablero-bec .pestanas { position:sticky; top:16px; align-self:start; display:flex; flex-direction:column; gap:5px; padding:14px 10px; margin:0; border-radius:18px; background:#fff; box-shadow:0 18px 40px rgba(112,144,176,.12); }
.tablero-bec .pestanas a { color:#0B3777; border:0; border-radius:10px; padding:9px 12px; text-decoration:none; transition:background .25s,color .25s; }
.tablero-bec .pestanas a:hover { background:#F5F7FB; }
.tablero-bec .pestanas a[aria-current] { color:#D96A00; background:#FFF4E6; font-weight:700; }
.tablero-bec .contenido-principal { min-width:0; }
.tablero-bec .filtros { border:1.5px solid #FC8900; border-radius:20px; box-shadow:0 10px 28px rgba(112,144,176,.1); }
.tablero-bec .filtros select,.tablero-bec .filtros input { border-color:#FC8900; border-radius:999px; font-family:'IBM Plex Sans',sans-serif; }
.tablero-bec .filtros :focus-visible,.tablero-bec button:focus-visible,.tablero-bec a:focus-visible { outline:3px solid #FFB600; outline-offset:3px; }
.tablero-bec .panel,.tablero-bec .kpi { border-radius:20px; box-shadow:0 12px 30px rgba(112,144,176,.12); transition:transform .25s ease,box-shadow .25s ease; }
.tablero-bec .kpi:hover { transform:translateY(-4px); box-shadow:0 18px 40px rgba(11,55,119,.16); }
.tablero-bec .panel h2,.tablero-bec .titulo-ayuda { color:#0B3777; font-family:'IBM Plex Sans',sans-serif; }
.tablero-bec .resumen-filtros { border-radius:16px; background:#FFF4E6; color:#2D2727; }
.tablero-bec .kpi .valor { color:#0B3777; font-variant-numeric:tabular-nums; }
.tablero-bec .ayuda { background:#FFF4E6; color:#2D2727; border:1px solid #FC8900; border-radius:14px; font-size:.8rem; box-shadow:0 12px 28px rgba(11,55,119,.16); }
.tablero-bec .ayuda::before { content:'Definición'; display:inline-block; margin:0 0 6px; padding:3px 7px; border-radius:6px; color:#fff; background:#FC8900; font-size:.65rem; font-weight:700; letter-spacing:.04em; text-transform:uppercase; }
.tablero-bec .con-ayuda:has(.titulo-ayuda[aria-expanded='true']) .ayuda { visibility:visible; }
.tablero-bec .titulo-ayuda[aria-expanded='true'] { text-decoration:underline dotted; text-underline-offset:3px; }
.tablero-bec .tooltip-bec { width:min(252px,calc(100vw - 34px)); padding:9px 11px; border:1px solid #FC8900; border-radius:13px; background:#FFF4E6; color:#2D2727; box-shadow:0 10px 26px rgba(11,55,119,.18); white-space:normal; font:400 .78rem/1.38 'IBM Plex Sans',sans-serif; }
.tablero-bec .tooltip-bec__etiqueta { display:inline-block; margin:0 0 5px; padding:3px 7px; border-radius:6px; background:#FC8900; color:#fff; font-size:.62rem; font-weight:700; letter-spacing:.04em; text-transform:uppercase; }
.tablero-bec .tooltip-bec__titulo { display:block; color:#0B3777; font-size:.84rem; }
.tablero-bec .tooltip-bec__valor { margin:3px 0!important; color:#0B3777; font-size:.96rem; font-weight:700; font-variant-numeric:tabular-nums; }
.tablero-bec .tooltip-bec__periodo { margin:0 0 5px!important; color:#66728A; font-size:.71rem; }
.tablero-bec .tooltip-bec__descripcion,.tablero-bec .tooltip-bec__lectura { margin:4px 0 0!important; }
.tablero-bec .tooltip-bec__lectura { padding-top:5px; border-top:1px solid #F0C88A; }
.tablero-bec .tooltip-bec__lectura strong { color:#0B3777; }
.tablero-bec .ficha-anio { border-color:#FC8900; border-radius:13px; background:#FFF4E6; padding:9px 11px; font-size:.78rem; }
.tablero-bec .ficha-anio::before { content:'Dato clave'; display:inline-block; margin:0 0 5px; padding:3px 7px; border-radius:6px; background:#FC8900; color:#fff; font-size:.62rem; font-weight:700; letter-spacing:.04em; text-transform:uppercase; }
.tablero-bec .ficha-anio h3 { color:#0B3777; font-size:.86rem; }
.tablero-bec .ficha-anio .lectura-ficha { color:#2D2727; font-size:.75rem; }
.tablero-bec .ficha-mapa { background:#FFF4E6; border-color:#FC8900; }
.tablero-bec .dato-clave-chip { display:inline-block; margin-bottom:5px; padding:3px 7px; border-radius:6px; background:#FC8900; color:#fff; font-size:.62rem; font-weight:700; letter-spacing:.04em; text-transform:uppercase; }
.tablero-bec .grafico:focus-visible { outline:3px solid #FFB600; outline-offset:3px; border-radius:12px; }
.tablero-bec .revela { opacity:0; transform:translateY(26px); transition:opacity .7s ease,transform .7s cubic-bezier(.2,.7,.2,1); }
.tablero-bec .revela.visto { opacity:1; transform:none; }
.tablero-bec .fuentes-tablero { max-width:1180px; margin:22px auto 0; padding:14px 16px 0; }
@media(max-width:1099px) { .tablero-bec .contenido-bec { display:block; } .tablero-bec .pestanas { position:static; flex-direction:row; flex-wrap:wrap; margin-bottom:14px; } }
@media(max-width:800px) { .tablero-bec .grilla { grid-auto-rows:auto; } .tablero-bec .panel-flex { min-height:0; } }
@media(max-width:690px) { .tablero-bec .cabecera { padding:25px 18px 28px; } .tablero-bec .contenido-bec { padding:0 12px; } .tablero-bec .pestanas { flex-direction:row; overflow-x:auto; flex-wrap:nowrap; } .tablero-bec .pestanas a { white-space:nowrap; } .tablero-bec .filtros { position:static; } .tablero-bec .kpis .kpi:last-child { grid-column:auto; } }
@media(prefers-reduced-motion:reduce) { .tablero-bec .panel,.tablero-bec .kpi,.tablero-bec .revela { transition:none!important; transform:none!important; } .tablero-bec .revela { opacity:1!important; } }
/* Corrections specific to Security; the shared kit rules remain the reference. */
.tablero-bec .cabecera { text-align:left; }
.tablero-bec .hero { justify-content:flex-start; }
.tablero-bec .filtros { gap:10px; align-items:center; }
.tablero-bec .filtros-demografia { flex-wrap:nowrap; gap:12px; }
.tablero-bec .filtros .campo { flex-direction:column; align-items:stretch; gap:5px; }
.tablero-bec .filtros label { flex:none; color:#0B3777; }
.tablero-bec .campo-municipio { flex:1.2 1 180px; }
.tablero-bec .campo-anio { flex:0 0 82px; }
.tablero-bec .campo-genero { flex:.8 1 110px; }
.tablero-bec .campo-arma { flex:1.2 1 190px; }
.tablero-bec #buscar-municipio,.tablero-bec #arma,.tablero-bec .filtros select { width:100%; }
.tablero-bec #descargar,.tablero-bec #reiniciar { position:relative; align-self:center; min-width:38px; min-height:38px; width:38px; height:38px; border:1.5px solid #FC8900; border-radius:100px; background:#fff; color:#0B3777; }
.tablero-bec #descargar:hover,.tablero-bec #reiniciar:hover { background:#FFF4E6; }
.tablero-bec .ayuda-accion { position:absolute; z-index:10; top:calc(100% + 9px); width:max-content; max-width:min(290px,calc(100vw - 62px)); padding:9px 11px; border:1px solid #FC8900; border-radius:13px; background:#FFF4E6; color:#2D2727; box-shadow:0 10px 26px rgba(11,55,119,.18); font:400 .78rem/1.4 'IBM Plex Sans',sans-serif; text-align:left; white-space:normal; visibility:hidden; pointer-events:none; }
.tablero-bec #descargar .ayuda-accion { left:0; }
.tablero-bec #reiniciar .ayuda-accion { right:0; }
.tablero-bec button:is(:hover,:focus-visible) > .ayuda-accion { visibility:visible; }
.tablero-bec .ayuda::before,.tablero-bec .tooltip-bec__etiqueta,.tablero-bec .ficha-anio::before,.tablero-bec .dato-clave-chip,.tablero-bec .clave::before { color:#0B3777; }
.tablero-bec .panel,.tablero-bec .kpi { box-shadow:0 18px 40px rgba(112,144,176,.12); }
.tablero-bec .panel { padding:18px 18px 14px; }
.tablero-bec .panel h2 { font-size:1.15rem; }
.tablero-bec .kpi { padding:14px 16px; }
.tablero-bec .kpi .valor { font-size:1.55rem; }
.tablero-bec .kpi h2 { font-size:.8rem; }
.tablero-bec .kpis { gap:12px; }
.tablero-bec .grilla { gap:18px; }
.tablero-bec .ficha-anio::before { content:none; }
.tablero-bec button[data-ayuda-cerrada] > .ayuda-accion { visibility:hidden; }
@media(min-width:621px) { .tablero-bec .kpis { grid-template-columns:repeat(3,minmax(0,1fr)); } }
@media(max-width:620px) { .tablero-bec .kpi .valor { font-size:1.25rem; } }
@media(max-width:1000px) { .tablero-bec .grilla { grid-template-columns:1fr; grid-auto-rows:auto; } .tablero-bec .panel-flex > .grafico { flex:none; height:340px; min-height:0; } }
@media(max-width:690px) { .tablero-bec .filtros-demografia { flex-wrap:wrap; gap:8px; } .tablero-bec .filtros .campo { flex-direction:column; } .tablero-bec .kpis { grid-auto-rows:auto; } .tablero-bec .kpis .kpi:last-child { grid-column:1 / -1; } .tablero-bec .kpi:last-child h2 { min-height:0; } .tablero-bec .kpi:last-child .ayuda { inset-inline:0 auto; } }
"""
    custom = custom.replace(".tablero-bec ", "").replace(".tablero-bec {", ":scope {")
    return f"""@font-face{{font-family:'IBM Plex Sans';src:url('{recursos_relativos}tableros/seguridad_kit/vendor/ibm-plex-0.ttf') format('truetype');font-weight:400;font-style:normal;font-display:swap}}
@font-face{{font-family:'IBM Plex Sans';src:url('{recursos_relativos}tableros/seguridad_kit/vendor/ibm-plex-1.ttf') format('truetype');font-weight:500;font-style:normal;font-display:swap}}
@font-face{{font-family:'IBM Plex Sans';src:url('{recursos_relativos}tableros/seguridad_kit/vendor/ibm-plex-2.ttf') format('truetype');font-weight:600;font-style:normal;font-display:swap}}
@font-face{{font-family:'IBM Plex Sans';src:url('{recursos_relativos}tableros/seguridad_kit/vendor/ibm-plex-3.ttf') format('truetype');font-weight:700;font-style:normal;font-display:swap}}
body{{margin:0;background:#F5F7FB;color:#2D2727;font-family:'IBM Plex Sans',system-ui,sans-serif}}
.salto-sitio{{position:fixed;top:8px;left:12px;z-index:100;padding:10px 18px;background:white;color:#0B3777;transform:translateY(-150%)}}.salto-sitio:focus{{transform:none}}
@scope (.tablero-bec){{{general}\n{own}\n{custom}}}
{header_css}
"""


def main(dest=DEST):
    (RES / "vendor").mkdir(parents=True, exist_ok=True)
    for name in ("estilos_bec.css", "bec.js", "tokens.json", "marca_cabecera.html", "marca_cabecera.css"):
        shutil.copy2(KIT / name, RES / name)
    for font in (KIT / "vendor").glob("ibm-plex-*.ttf"):
        shutil.copy2(font, RES / "vendor" / font.name)
    source = APPROVED.read_text(encoding="utf-8")
    data = re.search(r'<script id="datos-seguridad" type="application/json">(.*?)</script>', source, re.S)[1]
    data = data.strip()
    json.loads(data)
    DATA_OUT.write_text(data, encoding="utf-8")
    manifest = {"origen": "tableros/aprobados/sociales/seguridad/seguridad.html",
                "sha256_html_origen": hashlib.sha256(APPROVED.read_bytes()).hexdigest(),
                "sha256_datos": hashlib.sha256(data.encode()).hexdigest(),
                "estado": "copia de revisión con kit BEC; aprobado preservado"}
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    controles = (SITE / "recursos/tableros/controles_tableros.js").read_text(encoding="utf-8")
    for original, bec in (("#edf5fa", "#F5F7FB"), ("#b7d4e5", "#A9C3E8"), ("#6fa8c2", "#6F95CF"),
                         ("#317492", "#2F5E9E"), ("#154459", "#0B3777"), ("#d3d8df", "#DDE3EC"),
                         ("#151a3b", "#2D2727")):
        controles = controles.replace(original, bec)
    (RES / "controles_tableros.js").write_text(controles, encoding="utf-8")

    template = TEMPLATE.read_text(encoding="utf-8")
    style_match = re.search(r"<style>\s*__ESTILO_TABLEROS__\s*</style>\s*<style>(.*?)</style>", template, re.S)
    if not style_match:
        raise ValueError("No encuentro estilos editables de la plantilla de Seguridad")
    recursos_relativos = Path(os.path.relpath(SITE, dest.parent)).as_posix().rstrip("/") + "/recursos/"
    scoped_css = css_bundle(style_match[1], "", recursos_relativos)
    template = template[:style_match.start()] + '<style id="estilos-seguridad-bec">\n' + scoped_css + '\n</style>' + template[style_match.end():]
    template = re.sub(r'<link rel="preconnect"[^>]*>\s*', "", template)
    template = re.sub(r'<link href="https://fonts\.googleapis\.com/[^\"]*"[^>]*>\s*', "", template)
    template = template.replace("../../../../recursos/tableros/echarts-5.5.0.min.js", f"{recursos_relativos}tableros/echarts-5.5.0.min.js")
    template = template.replace("<title>Seguridad | Bolívar en Cifras</title>", "<title>Seguridad · Bolívar en Cifras</title>")
    template = template.replace("/*__DATA__*/null", data)

    head, header_css, header_js = header_bundle(dest.parent)
    # Insert the common header stylesheet outside the dashboard scope.
    template = template.replace("<style id=\"estilos-seguridad-bec\">", "<style id=\"estilos-seguridad-bec\">", 1)
    template = template.replace('<style id="estilos-seguridad-bec">', f'<link rel="stylesheet" href="{recursos_relativos}tableros/seguridad_kit/estilos_bec.css">\n<style id="estilos-seguridad-bec">', 1)
    template = template.replace("</head>", f'<script src="{recursos_relativos}tableros/seguridad_kit/controles_tableros.js"></script>\n<script src="{recursos_relativos}tableros/seguridad_kit/bec.js"></script>\n<style id="estilos-cabecera-compartida">' + header_css + '</style>\n</head>', 1)
    skip = '<a class="salto-sitio" href="#principal">Saltar al contenido</a>'
    template = template.replace("__CABECERA_SITIO__", skip + "\n" + head + "\n" + header_js)
    template = template.replace("__CONTROLES_TABLEROS__", "")

    template = template.replace('<main class="wrap" id="principal" tabindex="-1">', '<div class="tablero-bec"><main class="wrap" id="principal" tabindex="-1">')
    hero = '<header class="cabecera"><div class="hero"><div><h1>SEGURIDAD</h1><p class="hero-territorio">Bolívar</p></div></div>' + paisaje_inline() + '</header>'
    template = template.replace('<div class="cabecera">\n    <h1>SEGURIDAD</h1>\n  </div>', hero)
    template = template.replace('  <nav class="pestanas" aria-label="Delitos">', '  <div class="marco contenido-bec">\n  <nav class="pestanas" aria-label="Delitos">', 1)
    template = template.replace('  </nav>\n  <div class="filtros"', '  </nav>\n  <div class="contenido-principal">\n  <div class="filtros"', 1)
    template = template.replace('</main>\n\n<script id="datos-seguridad"', '</div></div>\n</main></div>\n\n<script id="datos-seguridad"', 1)
    template = template.replace('<p class="panel resumen-filtros" id="resumen"', '<p class="panel resumen-filtros clave" id="resumen"')

    template = template.replace("animationDurationUpdate: 220,\n  animation: !matchMedia", "...BEC.animacion(),\n  animationDuration: 1000, animationDurationUpdate: 700,\n  animation: !matchMedia")
    template = template.replace("Figtree, Segoe UI, sans-serif", "IBM Plex Sans, sans-serif")
    template = template.replace("#475079", "#66728A").replace("#596387", "#66728A").replace("#e1e5f2", "#DDE3EC")
    template = template.replace("#151a3b", "#2D2727").replace("#2d2d83", "#0B3777").replace("#067d86", "#0B3777")
    template = template.replace("#6a54a3", "#FC8900").replace("#a96313", "#D96A00").replace("#154459", "#0B3777")
    template = template.replace("--teal: #067d86", "--teal: #0B3777").replace("--plum: #6a54a3", "--plum: #FC8900")
    template = template.replace("  $('resumen').textContent = lecturaCasos + alcanceFiltros + (parcial ? ' Periodo parcial.' : '');", "  $('resumen').textContent = lecturaCasos + alcanceFiltros + (parcial ? ' Periodo parcial.' : '');\n  BEC.actualizarClave($('resumen'), $('resumen').textContent);")
    template = template.replace("const charts = {};", "const charts = {};\nlet valoresKpiAnteriores = [0, 0, 0];", 1)
    template = template.replace("  const filas = municipios.map((codigo,nombre,i) => {", "  const filas = municipios.map((codigo,nombre,i) => {")
    template = template.replace("\n  const filas = municipios.map(([codigo,nombre],i) => {", "\n  const valoresKpi = [casos, tasaActual, usoMedio];\n  const formatosKpi = [texto, decimal, porcentaje];\n  document.querySelectorAll('#kpis .valor').forEach((elemento, i) => {\n    const fin = valoresKpi[i];\n    if (fin == null) { elemento.textContent = 'Sin dato'; valoresKpiAnteriores[i] = null; return; }\n    elemento.dataset.actual = valoresKpiAnteriores[i] == null ? fin : valoresKpiAnteriores[i];\n    BEC.cuenta(elemento, fin, formatosKpi[i], 900);\n    valoresKpiAnteriores[i] = fin;\n  });\n  const filas = municipios.map(([codigo,nombre],i) => {", 1)
    template = template.replace("iniciarFiltros();\nfor (const id", "BEC.init();\niniciarFiltros();\nfor (const id", 1)

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(template, encoding="utf-8")
    if hashlib.sha256(DATA_OUT.read_bytes()).hexdigest() != manifest["sha256_datos"]:
        raise ValueError("La huella de los datos no coincide")
    print(f"Tablero de Seguridad generado: {dest}")
    print(f"Datos intactos: {manifest['sha256_datos']}")


if __name__ == "__main__":
    main()
