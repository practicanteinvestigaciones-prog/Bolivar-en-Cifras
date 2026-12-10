"""Integra entregas de Drive con la cabecera y la identidad visual vigentes."""
from __future__ import annotations

import re
import sys
from html import escape, unescape
from pathlib import Path

SITE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SITE / "codigo" / "demografia"))
from marco_tableros import PORTADA, extraer_componente, enlace_desde_tablero  # noqa: E402

PALETA = {
    "#2d2d83": "#0B3777", "#151a3b": "#2D2727", "#475079": "#66728A",
    "#596387": "#66728A", "#5e6690": "#66728A", "#e1e5f2": "#DDE3EC",
    "#cdd2e6": "#DDE3EC", "#f2b33d": "#FFB600", "#d9730d": "#FC8900",
    "#a4520a": "#D96A00", "#0a6a75": "#1493A3", "#0b8e9b": "#2F5E9E",
    "#064f57": "#0B3777", "#6fc3cb": "#6F95CF", "#c5e8eb": "#A9C3E8",
    "#6f4bc4": "#D96A00", "#9c9aff": "#0B3777", "#eef0ff": "#2D2727",
    "#f59e3b": "#FC8900", "#ffc23d": "#FFB600", "#eaf3f5": "#EAF1F8",
}


def integrar(html_path: Path) -> None:
    html = html_path.read_text(encoding="utf-8")
    portada = PORTADA.read_text(encoding="utf-8")
    head = extraer_componente(portada, "header", "cabecera-sitio")[0]
    header_css = extraer_componente(portada, "style", "estilos-cabecera")[1]
    font_dm = next(f for f in re.findall(r"@font-face\s*\{[^}]*\}", portada) if "font-family:DM;" in f)
    header_css = font_dm + "#cabecera-sitio,#cabecera-sitio *{box-sizing:border-box}" + header_css
    header_js = extraer_componente(portada, "script", "controles-cabecera")[1]
    head = re.sub(
        r'href="([^"]+)"',
        lambda m: f'href="{escape(enlace_desde_tablero(unescape(m[1]), html_path.parent), quote=True)}"',
        head,
    )
    for old, new in PALETA.items():
        html = re.sub(re.escape(old), new, html, flags=re.I)
    html = html.replace(
        "https://cdnjs.cloudflare.com/ajax/libs/echarts/5.5.0/echarts.min.js",
        "../../../recursos/tableros/mercado_laboral_kit/vendor/echarts.min.js",
    )
    html = re.sub(r"<link rel=\"preconnect\" href=\"https://fonts\.googleapis\.com\">\s*", "", html)
    html = re.sub(r"<link rel=\"preconnect\" href=\"https://fonts\.gstatic\.com\"[^>]*>\s*", "", html)
    html = re.sub(r"<link href=\"https://fonts\.googleapis\.com/[^\"]+\" rel=\"stylesheet\">\s*", "", html)
    html = html.replace('"Bricolage Grotesque", "Segoe UI", system-ui, sans-serif', '"IBM Plex Sans", system-ui, sans-serif')
    html = html.replace('"Figtree", "Segoe UI", system-ui, sans-serif', '"IBM Plex Sans", system-ui, sans-serif')
    html = html.replace('"Figtree", "Segoe UI", system-ui, sans-serif', '"IBM Plex Sans", system-ui, sans-serif')
    acciones_comp = """.top .wrap,.barra .wrap{max-width:1180px}
.barra .filtros{display:flex;flex-wrap:nowrap;align-items:center;gap:12px;padding:12px;border:1.5px solid #FC8900;border-radius:20px;background:#fff}
.filtros-campos{display:flex;flex:1;min-width:0;flex-wrap:wrap;align-items:center;justify-content:center;gap:12px}
.filtros .campo{min-width:0}.filtros select{border:1.5px solid #FC8900;border-radius:100px}
.filtros .csv,.filtros .reset{width:40px;height:40px;flex:none;display:inline-grid;place-items:center;padding:8px;border:1.5px solid #FC8900;border-radius:50%;background:#fff;color:#0B3777;cursor:pointer}
.filtros .csv svg,.filtros .reset svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.filtros .csv:hover,.filtros .reset:hover{background:#FFF4E6}
.filtros .csv:focus-visible,.filtros .reset:focus-visible{outline:3px solid #FFB600;outline-offset:2px}
@media(max-width:620px){.barra .filtros{display:grid;grid-template-columns:1fr 1fr;grid-template-areas:\"csv reset\" \"fields fields\";align-items:center}.filtros .csv{grid-area:csv;justify-self:start}.filtros .reset{grid-area:reset;justify-self:end}.filtros-campos{grid-area:fields;display:grid;grid-template-columns:minmax(0,1fr);width:100%;gap:8px}.filtros .campo{display:flex;flex-direction:column;width:100%;align-items:stretch;gap:4px}.filtros label{min-width:0}.filtros select{width:100%;min-width:0}}
@media(max-width:370px){.barra .filtros{grid-template-columns:1fr 1fr}}""" if html_path.stem == "competitividad" else ""
    styles = f"""
<style id="estilos-cabecera-compartida">{header_css}</style>
<style id="bec-kit-revision">
@font-face{{font-family:'IBM Plex Sans';src:url('../../../recursos/tableros/mercado_laboral_kit/vendor/ibm-plex-0.ttf') format('truetype');font-weight:100 900;font-style:normal;font-display:swap}}
:root{{--brand:#0B3777;--brand-2:#2D2727;--acento:#FC8900;--oro:#FFB600;--ink:#2D2727;--ink2:#475569;--muted:#66728A;--line:#DDE3EC;--line2:#C6D1E0;--bg:#F5F7FB;--surface:#fff;--band:#F1F5FA;--soft:#EAF1F8;--t0:#0B3777;--t1:#1493A3;--t2:#2F5E9E;--t3:#6F95CF;--t4:#A9C3E8;--neg:#D96A00;--gas:#FC8900;--gas-t:#D96A00;--foco:#FC8900;--foco-t:#D96A00;--heat0:#EAF1F8;--heat1:#1493A3;--dn-bg:#EAF1F8;--dn-ink:#0B3777;--f-display:'IBM Plex Sans',system-ui,sans-serif;--f-body:'IBM Plex Sans',system-ui,sans-serif}}
body{{font-family:'IBM Plex Sans',system-ui,sans-serif;color:#2D2727;background:#F5F7FB}}
#cabecera-sitio{{font-family:'IBM Plex Sans',system-ui,sans-serif}}
.top{{background:linear-gradient(120deg,#072A5E 0%,#0B3777 48%,#1B4E95 100%);color:#fff;border-bottom:4px solid #FC8900;box-shadow:0 14px 32px rgba(11,55,119,.14)}}
.top .wrap{{max-width:1280px;padding-top:24px;padding-bottom:14px}}
.top .eyebrow,.top .eyebrow b{{color:#FFB600}} .top h1{{color:#fff}}
.top .eyebrow a{{color:#FFB600}}
.temas{{background:rgba(255,255,255,.14)}}
.temas button{{color:#fff}} .temas button:hover{{background:rgba(255,255,255,.12);color:#fff}}
.temas button[aria-selected="true"]{{background:#fff;color:#0B3777}}
.barra{{background:#F5F7FB;border-color:#DDE3EC}}
.filtros{{max-width:1280px;gap:10px 14px}}
.campo select{{max-width:100%;border-color:#C6D1E0;border-radius:10px;font-family:'IBM Plex Sans',system-ui,sans-serif}}
.campo select:focus-visible,.filtros button:focus-visible,.temas button:focus-visible{{outline:3px solid #FFB600;outline-offset:2px}}
button,.reset,.limpiar,.csv{{font-family:'IBM Plex Sans',system-ui,sans-serif}}
.reset,.limpiar{{color:#0B3777}}
.csv{{color:#0B3777;border-radius:8px}}
@media(max-width:620px){{.top .wrap{{padding-top:20px;padding-bottom:12px}}.filtros{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));align-items:end;gap:10px}}.campo{{display:flex;flex-direction:column;align-items:stretch;gap:4px;min-width:0}}.campo select{{width:100%;min-width:0}}.campo label{{font-size:11px}}.corte{{grid-column:1/-1}}}}
@media(max-width:370px){{.filtros{{grid-template-columns:minmax(0,1fr)}}}}
{acciones_comp}
</style>
"""
    html = html.replace("</head>", styles + "</head>", 1)
    html = html.replace("<body>", "<body>" + head, 1)
    html = html.replace("</body>", f"<script id=\"controles-cabecera-compartida\">{header_js}</script></body>", 1)
    html_path.write_text(html, encoding="utf-8")


def _css_scope(css: str) -> str:
    css = re.sub(r"(?<![-\w])(?::root|html|body)(?![-\w])", ":scope", css)
    keyframes = []
    while match := re.search(r"@keyframes\s+[\w-]+\s*\{", css):
        end, depth = match.end(), 1
        while depth:
            depth += (css[end] == "{") - (css[end] == "}")
            end += 1
        keyframes.append(css[match.start():end])
        css = css[:match.start()] + css[end:]
    return "@scope (.tablero-bec) {\n" + css + "\n}\n" + "\n".join(keyframes)


def integrar_salud(html_path: Path) -> None:
    """Aplica la composiciÃ³n y el aislamiento del kit solo al tablero de Salud."""
    integrar(html_path)
    html = html_path.read_text(encoding="utf-8")
    html = html.replace(
        '<header class="top">',
        '<div class="tablero-bec"><header class="top">',
        1,
    )
    landscape = (SITE / "kit_diseno_bolivar_en_cifras" / "paisaje-cartagena.svg").read_text(encoding="utf-8").strip()
    html = html.replace('<header class="top">', '<header class="top">' + landscape, 1)
    html = html.replace(
        '<script id="controles-cabecera-compartida">',
        '</div><script id="controles-cabecera-compartida">',
        1,
    )

    styles = re.search(r'<style id="bec-kit-revision">(.*?)</style>', html, re.S)
    if not styles:
        raise ValueError("Falta el bloque de estilos de la revisiÃ³n")
    css = styles.group(1)
    faces = re.findall(r"@font-face\s*\{[^}]*\}", css)
    css = re.sub(r"@font-face\s*\{[^}]*\}", "", css)
    css += r"""
:scope { display:flow-root; min-height:100vh; color:#2D2727; background:#F5F7FB; font-family:'IBM Plex Sans',system-ui,sans-serif; font-variant-numeric:tabular-nums; }
:root { --brand:#0B3777; --brand-2:#2D2727; --acento:#FC8900; --oro:#FFB600; --ink:#2D2727; --ink2:#475569; --muted:#66728A; --line:#DDE3EC; --line2:#C6D1E0; --bg:#F5F7FB; --surface:#fff; --band:#F1F5FA; --soft:#EAF1F8; --ing:#0B3777; --gas:#FC8900; --gas-t:#D96A00; --neg:#1493A3; --otros:#A9C3E8; --proy:#66728A; --s0:#D96A00; --s1:#FC8900; --s2:#FFB600; --s3:#FFE0B8; --s4:#FFF4E6; --heat0:#EAF1F8; --heat1:#1493A3; --t0:#0B3777; --t1:#2F5E9E; --t2:#6F95CF; --t3:#A9C3E8; --t4:#DDE3EC; --up-bg:#E3ECF8; --up-ink:#0B3777; --dn-bg:#DDF2F4; --dn-ink:#1493A3; --f-display:'IBM Plex Sans',system-ui,sans-serif; --f-body:'IBM Plex Sans',system-ui,sans-serif; --f-mono:'IBM Plex Sans',system-ui,sans-serif; }
* { box-sizing:border-box; }
.top { position:relative; isolation:isolate; overflow:hidden; min-height:174px; padding:26px 0 27px; border:0; border-radius:0; border-bottom:4px solid #FC8900; background:linear-gradient(120deg,#072A5E 0%,#0B3777 45%,#1B4E95 100%); color:#fff; }
.top .paisaje { position:absolute; inset:0; z-index:-1; width:100%; height:100%; opacity:.9; pointer-events:none; }
.top .wrap { display:block; width:min(1180px,100%); padding:10px 24px; }
.top h1 { margin:0; color:#fff; font:700 clamp(1.5rem,3vw,1.9rem)/1.2 'IBM Plex Sans',system-ui,sans-serif; letter-spacing:.015em; text-transform:uppercase; }
.top h1::after { content:''; display:block; width:64px; height:4px; margin-top:14px; border-radius:4px; background:#FC8900; }
.contenido-bec { display:grid; grid-template-columns:210px minmax(0,1fr); gap:18px; max-width:1440px; margin:18px auto 0; padding:0 16px 28px; }
.indice { position:sticky; top:16px; align-self:start; padding:14px 10px; border-radius:18px; background:#fff; box-shadow:0 18px 40px rgba(112,144,176,.12); }
.indice .tit { margin:0 0 8px 10px; color:#66728A; font-size:12px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; }
.temas { display:flex; flex-direction:column; gap:5px; width:100%; max-width:none; margin:0; padding:0; overflow:visible; background:transparent; }
.temas button { width:100%; min-height:42px; padding:9px 12px; border:0; border-radius:10px; background:transparent; color:#0B3777; text-align:left; white-space:normal; font:500 14px/1.3 'IBM Plex Sans',system-ui,sans-serif; }
.temas button:hover { background:#F5F7FB; color:#0B3777; }
.temas button[aria-selected="true"] { background:#FFF4E6; color:#D96A00; box-shadow:none; font-weight:700; }
.contenido-principal { min-width:0; }
.contenido-principal > .wrap { max-width:none; padding-left:0; padding-right:0; }
.barra { position:static; z-index:auto; margin:0 0 18px; border:0; background:transparent; }
.filtros { display:flex; flex-wrap:nowrap; align-items:center; gap:10px 14px; padding:12px; border:1.5px solid #FC8900; border-radius:20px; background:#fff; box-shadow:0 10px 28px rgba(112,144,176,.1); }
.filtros-campos { display:flex; flex:1 1 auto; flex-wrap:wrap; align-items:center; justify-content:flex-start; gap:8px 12px; min-width:0; }
.campo { display:flex; flex:0 1 auto; align-items:center; gap:7px; min-width:0; }
.campo label { color:#66728A; font-size:12px; font-weight:600; letter-spacing:.03em; text-transform:none; }
.campo select { min-width:0; max-width:100%; border:1.5px solid #FC8900; border-radius:100px; font-family:'IBM Plex Sans',system-ui,sans-serif; }
.corte { display:flex; flex:0 0 auto; flex-direction:column; align-items:flex-end; gap:6px; margin:0; padding:0; }
.filtros-acciones-verticales { display:flex; flex:none; flex-direction:column; align-items:center; gap:6px; }
.accion-icono { display:grid; flex:none; width:40px; height:40px; place-items:center; border:1.5px solid #FC8900; border-radius:50%; background:#fff; color:#0B3777; cursor:pointer; }
.accion-icono:hover { background:#FFF4E6; color:#D96A00; }
.accion-icono svg { width:21px; height:21px; fill:none; stroke:currentColor; stroke-width:1.8; stroke-linecap:round; stroke-linejoin:round; }
.panel,.kpi,.card { border:0; border-radius:20px; background:#fff; box-shadow:0 18px 40px rgba(112,144,176,.12); }
.panel h2,.card h2 { color:#0B3777; font-family:'IBM Plex Sans',system-ui,sans-serif; }
:focus-visible { outline:3px solid #FFB600; outline-offset:3px; }
@media(max-width:1099px) { .contenido-bec { display:block; } .indice { position:static; margin-bottom:14px; } .temas { flex-direction:row; overflow-x:auto; padding:3px; } .temas button { flex:0 0 auto; width:auto; text-align:center; white-space:nowrap; } }
@media(max-width:1000px) { .fila2,.sv-grid,.mo-mapa { grid-template-columns:minmax(0,1fr); } }
@media(max-width:620px) { .contenido-bec { margin-top:12px; padding:0 12px 22px; } .indice { padding:8px; border-radius:14px; } .indice .tit { margin:4px 8px 6px; } .temas { gap:4px; } .temas button { min-height:42px; padding:8px 11px; } .contenido-principal > .wrap { padding-left:0; padding-right:0; } .filtros { display:grid; grid-template-columns:minmax(0,1fr); gap:8px; padding:10px; } .filtros-campos { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); align-items:end; gap:8px; } .campo { display:flex; flex-direction:column; align-items:stretch; gap:4px; min-width:0; } .campo label { font-size:11px; } .campo select { width:100%; min-width:0; min-height:42px; } .corte { flex-direction:column; align-items:flex-end; gap:6px; width:100%; } .filtros-acciones-verticales { flex-direction:column; } .top { min-height:150px; padding:19px 0 18px; } .top .wrap { padding:10px 20px; } }
@media(max-width:370px) { .filtros-campos { grid-template-columns:minmax(0,1fr); } }
"""
    html = re.sub(r"<style>(.*?)</style>", lambda m: "<style>" + _css_scope(m.group(1)) + "</style>", html, count=1, flags=re.S)
    scoped = "\n".join(faces) + "\n" + _css_scope(css)
    html = re.sub(r'<style id="bec-kit-revision">.*?</style>', '<style id="bec-kit-revision">' + scoped + '</style>', html, count=1, flags=re.S)
    # Add the reusable skip link and inline landscape only to this board.
    html = html.replace("<body><header id=\"cabecera-sitio\">", '<body><a class="salto-sitio" href="#principal">Saltar al contenido</a><header id="cabecera-sitio">', 1)
    html = html.replace("</head>", "<style>.salto-sitio{position:fixed;top:8px;left:12px;z-index:100;background:#fff;padding:12px;transform:translateY(-180%)}.salto-sitio:focus{transform:none}</style></head>", 1)
    html_path.write_text(html, encoding="utf-8")
