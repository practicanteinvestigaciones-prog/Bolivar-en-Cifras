"""Genera la copia de revision del tablero de Comercio Exterior con el kit BEC."""
import hashlib
import json
import base64
import gzip
import math
import re
import sys
from html import escape, unescape
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SITIO = RAIZ.parents[2]
PROYECTO = next((p for p in SITIO.parents if (p / "Bolivar-en-Cifras.html.html").is_file()), None)
PLANTILLA = SITIO / "plantillas/comercio_exterior/kit/plantilla_comercio_exterior.html"
DATOS = RAIZ / "datos.json"
DETALLE = RAIZ / "datos_detalle.json.gz"
RECURSOS = SITIO / "recursos/tableros/comercio_exterior_kit"
MAPA = RECURSOS / "ne_50m_admin_0_countries.geojson"
SALIDA = SITIO / "tableros/para_revision/comercio_exterior_kit/comercio_exterior.html"
KIT = SITIO / "kit_diseno_bolivar_en_cifras"


def una_vez(texto, anterior, nuevo, contexto):
    if texto.count(anterior) != 1:
        raise ValueError(f"No se encontro una unica coincidencia para {contexto}")
    return texto.replace(anterior, nuevo, 1)


def primera(texto, anterior, nuevo, contexto):
    if anterior not in texto:
        raise ValueError(f"No se encontro la coincidencia para {contexto}")
    return texto.replace(anterior, nuevo, 1)


def extraer_keyframes(css):
    """Saca keyframes de los scopes: los navegadores los resuelven globalmente."""
    encontrados = []
    patron = re.compile(r"@(?:-webkit-)?keyframes\s+[\w-]+\s*\{")
    while True:
        match = patron.search(css)
        if not match:
            break
        inicio, llave = match.start(), css.find("{", match.start())
        profundidad, i = 1, llave + 1
        while i < len(css) and profundidad:
            if css[i] == "{":
                profundidad += 1
            elif css[i] == "}":
                profundidad -= 1
            i += 1
        if profundidad:
            raise ValueError("Bloque keyframes sin cerrar")
        encontrados.append(css[inicio:i])
        css = css[:inicio] + css[i:]
    return css, encontrados


def alcance(css):
    return re.sub(r"(?<![-\w])(?::root|html|body)(?![-\w])", ":scope", css)


def css_kit():
    bec = (KIT / "bec.css").read_text(encoding="utf-8")
    original = (PLANTILLA.read_text(encoding="utf-8"))
    regla = re.search(r"<style>(.*?)</style>", original, re.S | re.I)
    if not regla:
        raise ValueError("La plantilla no contiene sus estilos originales")
    original = regla.group(1)
    colores = {
        "#F2F4FA": "#F5F7FB", "#151A3B": "#2D2727", "#475079": "#66728A",
        "#737BA0": "#66728A", "#E1E5F2": "#DDE3EC", "#EBEEF8": "#E3ECF8",
        "#0B8E9B": "#0B3777", "#D9730D": "#FC8900", "#2D2D83": "#0B3777",
        "#A9AECB": "#6F95CF",
    }
    for antes, despues in colores.items():
        original = original.replace(antes, despues)
    original = original.replace("Bricolage Grotesque", "IBM Plex Sans").replace("Figtree", "IBM Plex Sans")
    bec = bec.replace("Figtree", "IBM Plex Sans")
    overrides = """
:scope { --bg:#F5F7FB; --surface:#FFFFFF; --ink:#2D2727; --ink2:#66728A;
  --muted:#66728A; --line:#DDE3EC; --soft:#E3ECF8; --exp:#0B3777;
  --imp:#FC8900; --brand:#0B3777; --otros:#6F95CF;
  --chip-bg:#0B3777; --chip-fg:#FFFFFF; --f-display:'IBM Plex Sans',system-ui,sans-serif;
  --f-body:'IBM Plex Sans',system-ui,sans-serif; color-scheme:light;
  color:var(--ink); background:var(--bg); }
.portada { display:block; max-width:1440px; margin:22px auto 24px; min-height:190px;
  padding:42px 34px 112px !important; border-radius:20px !important;
  background:linear-gradient(120deg,#072A5E 0%,#0B3777 45%,#1B4E95 100%);
  box-shadow:0 18px 40px rgba(11,55,119,.2); }
.portada::after { height:25px; }
.portada .paisaje { height:185px !important; bottom:12px !important; opacity:.9; }
.portada .hero { width:100%; min-height:130px; align-items:flex-start; justify-content:flex-start; z-index:1; }
.portada .hero-txt { position:relative; z-index:2; width:100%; text-align:left; }
.portada .ante { color:#FFB600; font-weight:600; font-size:.82rem; letter-spacing:.08em; text-transform:uppercase; }
.portada h1 { color:#fff; font:700 clamp(1.8rem,4vw,2.6rem)/1.08 'IBM Plex Sans',sans-serif; text-transform:uppercase; }
.portada h1::after { width:64px; height:4px; background:#FC8900; }
.portada .hero-dpto { color:#FFB600; font-size:clamp(1.5rem,3vw,2rem); margin-top:10px; }
.portada .hero-dpto .hero-anio { font-size:.95rem; }
.marco { display:grid; grid-template-columns:210px minmax(0,1fr); gap:14px;
  max-width:1440px; margin:0 auto; padding:0 14px 24px; align-items:start; }
.marco .lateral { position:sticky; top:18px; align-self:start; min-width:0; }
.marco .indice { display:flex; flex-direction:column; gap:5px; margin:18px 0 0;
  padding:12px; background:#fff; border:1px solid #DDE3EC; border-radius:18px;
  box-shadow:0 18px 40px rgba(112,144,176,.12); }
.marco .indice .tit { display:block; padding:2px 8px 8px; color:#66728A;
  font-size:.72rem; font-weight:700; letter-spacing:.06em; text-transform:uppercase; }
.marco .indice a { display:block; padding:9px 10px; border-radius:10px;
  color:#0B3777; line-height:1.3; text-decoration:none; }
.marco .indice a:hover,.marco .indice a:focus-visible { background:#E3ECF8; }
.marco .indice a.activo { color:#0B3777; background:#FFF4E6; font-weight:600; }
.marco main { max-width:none; min-width:0; padding:0; }
.marco .wrap { max-width:1180px; min-width:0; margin:0 auto; }
.filtros { justify-content:center; gap:12px 18px; padding:12px 16px;
  background:#fff; border:1.5px solid #FC8900; border-radius:20px;
  box-shadow:0 8px 24px rgba(112,144,176,.10); }
.campo { min-width:0; }
.campo label { color:#2D2727; }
.campo select,.campo input { min-width:0; border:1.5px solid #FC8900;
  border-radius:100px; background-color:#fff; color:#2D2727; }
.limpiar { padding:8px 14px; border-radius:100px; background:#fff;
  border:1.5px solid #FC8900; color:#0B3777; text-decoration:none; }
.limpiar:hover { background:#0B3777; color:#fff; }
.kpis { grid-template-columns:repeat(4,minmax(0,1fr)); gap:12px; }
.card,section.panel { border-radius:20px; box-shadow:0 18px 40px rgba(112,144,176,.12); }
.card { transition:transform .25s ease,box-shadow .25s ease; }
.card:hover { transform:translateY(-4px); box-shadow:0 22px 46px rgba(11,55,119,.18); }
.kpi .v { color:#0B3777; font-variant-numeric:tabular-nums; }
.dato-clave { display:block; background:#FFF4E6; border-radius:12px; padding:10px 14px;
  margin:8px 0 12px; font-size:.9rem; line-height:1.45; color:#2D2727; }
.dato-clave::before { content:'Dato clave'; display:inline-block; margin-right:8px;
  font-size:.66rem; font-weight:700; letter-spacing:.05em; text-transform:uppercase;
  color:#fff; background:#FC8900; border-radius:6px; padding:3px 7px; }
.corte { border-left:4px solid #FC8900; background:#FFF4E6; border-radius:12px; }
.corte::before { content:'Dato clave'; display:inline-block; margin-right:8px;
  color:#fff; background:#FC8900; border-radius:6px; padding:3px 7px;
  font-size:.66rem; font-weight:700; letter-spacing:.05em; text-transform:uppercase; }
.tooltip-bec { max-width:260px; padding:10px 12px; border-radius:12px; background:#FFF4E6;
  color:#2D2727; font:400 12px/1.4 'IBM Plex Sans',sans-serif; }
.filtros input:focus-visible,.filtros select:focus-visible,.limpiar:focus-visible,
.tab:focus-visible,.indice a:focus-visible { outline:3px solid #FC8900; outline-offset:3px; }
@media(max-width:1099px) {
  .marco { display:block; padding:0 16px 22px; }
  .marco .lateral { position:static; }
  .marco .indice { flex-direction:row; overflow-x:auto; margin:0 0 14px; white-space:nowrap; }
  .marco .indice .tit { display:none; }
  .marco .indice a { flex:none; }
}
@media(max-width:1000px) { .kpis { grid-template-columns:repeat(2,minmax(0,1fr)); } }
@media(max-width:520px) {
  .portada { min-height:165px; margin:14px 10px 18px; padding:28px 20px 86px !important; }
  .portada .paisaje { height:112px !important; bottom:10px !important; }
  .marco { padding:0 10px 18px; }
  .marco .indice { gap:4px; padding:8px; }
  .marco .indice a { padding:8px 10px; }
  .kpis { grid-template-columns:repeat(2,minmax(0,1fr)); gap:9px; }
  .kpi { padding:14px 12px; }
  .kpi .v { font-size:clamp(1.1rem,5vw,1.45rem); overflow-wrap:anywhere; }
  .filtros { gap:9px; padding:12px; }
  .campo { display:grid; grid-template-columns:78px minmax(0,1fr); width:100%; }
  .campo input,.campo select { flex:none; width:100%; }
  .panel { padding:16px 14px; }
  .fila2 { grid-template-columns:minmax(0,1fr); }
}
@media(prefers-reduced-motion:reduce) {
  .card,.card:hover { transform:none; transition:none; }
  .paisaje * { animation:none !important; stroke-dashoffset:0 !important; }
}
"""
    combinado = alcance(bec) + "\n" + alcance(original) + "\n" + overrides
    combinado, keyframes = extraer_keyframes(combinado)
    return "\n".join(keyframes) + "\n@scope (.tablero-bec) {\n" + combinado + "\n}\n"


def encabezado_compartido(destino):
    if PROYECTO is None:
        raise FileNotFoundError("No se encontro Bolivar-en-Cifras.html.html")
    sys.path.insert(0, str(SITIO / "codigo/demografia"))
    from marco_tableros import extraer_componente, enlace_desde_tablero

    portada = (PROYECTO / "Bolivar-en-Cifras.html.html").read_text(encoding="utf-8")
    cabecera = extraer_componente(portada, "header", "cabecera-sitio")[0]

    def ajustar(match):
        ruta = enlace_desde_tablero(unescape(match[1]), destino.parent)
        if ruta in (".", "./"):
            ruta = destino.name
        return 'href="' + escape(ruta, quote=True) + '"'

    cabecera = re.sub(r'href="([^"]+)"', ajustar, cabecera)
    (RECURSOS / "cabecera.html").write_text(cabecera, encoding="utf-8")
    estilo = extraer_componente(portada, "style", "estilos-cabecera")[1]
    fuente_dm = next(x for x in re.findall(r"@font-face\s*\{[^}]*\}", portada) if "font-family:DM;" in x)
    base = "html{font-size:16px}body{margin:0}#cabecera-sitio,#cabecera-sitio *{box-sizing:border-box}.salto-sitio{position:fixed;top:8px;left:12px;z-index:100;padding:10px 18px;background:white;color:#112b3c;transform:translateY(-150%)}.salto-sitio:focus{transform:none}"
    (RECURSOS / "cabecera.css").write_text(fuente_dm + base + estilo, encoding="utf-8")
    licencias = [x for x in re.findall(r"<!--(.*?)-->", portada, re.S) if "Copyright" in x]
    (RECURSOS / "licencias_cabecera.txt").write_text("\n".join(licencias), encoding="utf-8")
    controles = extraer_componente(portada, "script", "controles-cabecera")[1]
    (RECURSOS / "cabecera.js").write_text(controles, encoding="utf-8")


def adaptar_script(script, datos, detalle_b64, mapa):
    script = una_vez(script, "const D = /*__DATA__*/null;", "const D = " + datos + ";", "datos del tablero")
    script = una_vez(script, 'let X = null; const XZ = /*__DETAIL_ZLIB__*/"";', 'let X = null; const XZ = "' + detalle_b64 + '";', "datos mensuales comprimidos")
    script = una_vez(script, "const GEO = /*__GEO__*/null;", "const GEO = " + mapa + ";", "geometria mundial")
    script = una_vez(
        script,
        "const cssv = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();",
        "const cssv = n => getComputedStyle(document.querySelector('.tablero-bec')).getPropertyValue(n).trim();",
        "variables visuales",
    )
    script = script.replace("Figtree", "IBM Plex Sans").replace("Bricolage Grotesque", "IBM Plex Sans")
    tooltip = "backgroundColor: cssv('--surface'), borderColor: cssv('--line'), textStyle:"
    script = script.replace(tooltip, "backgroundColor: '#FFF4E6', borderColor: '#FC8900', borderWidth: 1, borderRadius: 12, padding: 10, extraCssText: 'box-shadow:0 10px 26px rgba(11,55,119,.18);', textStyle:")
    script = una_vez(script, "  const c = $('corte');", """  const valoresKpi = $('kpis').querySelectorAll('.kpi .v');
  BEC.cuenta(valoresKpi[0], ex, v => 'US$ ' + fM(v) + ' M', 900);
  BEC.cuenta(valoresKpi[1], im, v => 'US$ ' + fM(v) + ' M', 900);
  const signoBalanza = bal < 0 ? '−' : '+';
  BEC.cuenta(valoresKpi[2], Math.abs(bal), v => signoBalanza + 'US$ ' + fM(v) + ' M', 900);
  if (cob !== null) BEC.cuenta(valoresKpi[3], cob, v => pct(v, 0), 900);
  const c = $('corte');""", "contadores")
    script = una_vez(script, "async function cargarDetalle()", "BEC.init();\nasync function cargarDetalle()", "inicio BEC")
    script = una_vez(
        script,
        "matchMedia('(prefers-color-scheme: dark)').addEventListener('change', render);",
        "matchMedia('(prefers-color-scheme: dark)').addEventListener('change', render);\nmatchMedia('(prefers-reduced-motion: reduce)').addEventListener('change', render);",
        "movimiento reducido dinamico",
    )
    return script


def main():
    datos = DATOS.read_text(encoding="utf-8")
    payload = json.loads(datos)
    manifiesto = json.loads((RAIZ / "procedencia.json").read_text(encoding="utf-8"))
    if hashlib.sha256(datos.encode("utf-8")).hexdigest() != manifiesto["sha256_datos"]:
        raise ValueError("Los datos no coinciden con la huella guardada")
    if payload["anio0"] != 2018:
        raise ValueError("La base del periodo esperado no coincide")
    detalle_bytes = gzip.decompress(DETALLE.read_bytes())
    detalle_obj = json.loads(detalle_bytes.decode("utf-8"))
    fob = json.loads(gzip.decompress((RAIZ / 'importaciones_fob.json.gz').read_bytes()))
    if fob['sha256_detalle'] != hashlib.sha256(DETALLE.read_bytes()).hexdigest():
        raise ValueError('El complemento FOB no corresponde al detalle CIF; regenerar importaciones FOB')
    if len(fob['fob']) != len(detalle_obj['imp']['v']) or any(not isinstance(v, (float, int)) or not math.isfinite(v) or v < 0 for v in fob['fob']):
        raise ValueError('Valores FOB inválidos o desalineados')
    detalle_obj['imp']['fob'] = fob['fob']
    detalle_b64 = base64.b64encode(gzip.compress(json.dumps(detalle_obj, ensure_ascii=False, separators=(',', ':')).encode('utf-8'), mtime=0)).decode('ascii')
    payload["productos"].extend(detalle_obj["productos_extra"])
    payload["paises"].extend(detalle_obj["paises_extra"])
    datos_html = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    
    mapa_raw = json.loads(MAPA.read_text(encoding="utf-8"))
    mapa_obj = {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {"name": f["properties"].get("NAME_ES", "") or f["properties"].get("ADMIN", ""), "ADMIN": f["properties"].get("ADMIN", ""), "NAME_ES": f["properties"].get("NAME_ES", ""), "NAME": f["properties"].get("NAME", ""), "ISO_A3": f["properties"].get("ISO_A3", "")}, "geometry": f["geometry"]}
        for f in mapa_raw["features"] if f.get("geometry")
    ]}
    mapa_html = json.dumps(mapa_obj, ensure_ascii=False, separators=(",", ":"))
    RECURSOS.mkdir(parents=True, exist_ok=True)
    for recurso in ("bec.css", "bec.js", "tokens.json"):
        (RECURSOS / recurso).write_bytes((KIT / recurso).read_bytes())
    encabezado_compartido(SALIDA)

    html = PLANTILLA.read_text(encoding="utf-8")
    estilo_match = re.search(r"<style>(.*?)</style>", html, re.S | re.I)
    if not estilo_match:
        raise ValueError("No se encontro el bloque de estilos de origen")
    html = html[:estilo_match.start()] + html[estilo_match.end():]
    html = re.sub(r'<link rel="preconnect"[^>]*>\s*', "", html)
    html = re.sub(r'<link href="https://fonts\.googleapis\.com/[^"]*"[^>]*>\s*', "", html)
    html = re.sub(r'<html lang="es">', '<html lang="es-CO" data-theme="light">', html, count=1)

    fuente_match = re.search(
        r'<header>\s*<div>\s*<p class="eyebrow">.*?<h1>.*?</h1>\s*</div>\s*<p class="fuente">(.*?)</p>\s*</header>',
        html, re.S,
    )
    if not fuente_match:
        raise ValueError("No se encontro la cabecera original del indicador")
    fuente = fuente_match.group(1)
    html = html[:fuente_match.start()] + html[fuente_match.end():]

    paisaje = re.search(r'<svg class="paisaje".*?</svg>', (KIT / "plantilla_fuente.html").read_text(encoding="utf-8"), re.S)
    if not paisaje:
        raise ValueError("No se encontro el paisaje portuario animado del kit")
    portada = f'''<header class="portada">
{paisaje.group(0)}
  <div class="hero"><div class="hero-txt">
    <p class="ante">Exportaciones e importaciones</p>
    <h1>Comercio exterior</h1>
    <div class="hero-dpto"><span>Bolívar</span></div>
  </div></div>
</header>'''

    prefijo = '''<body>
<a class="salto-sitio" href="#principal">Saltar al contenido</a>
__CABECERA__
<div class="tablero-bec" data-theme="light">
__PORTADA__
<div class="marco">
  <aside class="lateral"><nav class="indice" aria-label="Secciones del tablero">
    <div class="tit">En este tablero</div>
    <a href="#ruta-productos">Ruta de los productos</a>
    <a href="#mapas-paises">Comercio con el mundo</a>
    <a href="#evolucion-mensual">Mes a mes</a>
    <a href="#empresas">Empresas</a>
    <a href="#productos-top">Productos</a>
  </nav></aside>
  <main id="principal" tabindex="-1">
<div class="wrap">'''
    html = una_vez(html, '<body>\n<div class="wrap">', prefijo, "estructura principal")
    html = html.replace("__CABECERA__", (RECURSOS / "cabecera.html").read_text(encoding="utf-8"))
    html = html.replace("__PORTADA__", portada)
    html = html.replace('id="limpiar" hidden', 'id="limpiar" type="button" aria-label="Quitar filtros de producto y país" title="Quitar filtros" hidden')
    html = html.replace('id="sankey" role="img"', 'id="sankey" tabindex="0" role="img"')
    html = html.replace('id="serie" role="img"', 'id="serie" tabindex="0" role="img"')
    html = html.replace('<p class="corte" id="corte" hidden>', '<p class="corte clave" id="corte" role="status" hidden>')
    html = html.replace('<p class="corte" id="corte" hidden>', '<p class="corte clave" id="corte" role="status" hidden>')
    html = html.replace("</footer>\n</div>\n\n<script>", f"<div><b>Fuente.</b> {fuente}</div>\n  </footer>\n</div>\n</main>\n</div>\n</div>\n\n<script src=\"../../../recursos/tableros/comercio_exterior_kit/bec.js\"></script>\n<script>")

    script_match = re.search(r"<script>\s*(.*?)\s*</script>", html, re.S | re.I)
    if not script_match:
        raise ValueError("No se encontro el codigo del tablero")
    script = adaptar_script(script_match.group(1), datos_html, detalle_b64, mapa_html)
    html = html[:script_match.start(1)] + script + html[script_match.end(1):]

    recursos = Path(__import__("os").path.relpath(RECURSOS, SALIDA.parent)).as_posix()
    echarts = Path(__import__("os").path.relpath(SITIO / "recursos/tableros/echarts-5.5.0.min.js", SALIDA.parent)).as_posix()
    enlaces = (
        f'<link rel="stylesheet" href="{recursos}/vendor/fuentes.css">\n'
        f'<link rel="stylesheet" href="{recursos}/cabecera.css">\n'
        f'<link rel="stylesheet" href="{recursos}/estilos_bec.css">'
    )
    html = html.replace("</title>", "</title>\n" + enlaces, 1)
    html = html.replace('src="../../../recursos/tableros/echarts-5.5.0.min.js"', f'src="{echarts}"', 1)
    html = html.replace(
        '<script src="../../../recursos/tableros/comercio_exterior_kit/bec.js"></script>',
        f'<script src="{recursos}/cabecera.js"></script>\n<script src="{recursos}/bec.js"></script>',
        1,
    )

    (RECURSOS / "estilos_bec.css").write_text(css_kit(), encoding="utf-8")
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(html, encoding="utf-8", newline="\n")
    if "const D = " + datos_html + ";" not in html:
        raise ValueError("El HTML no conserva los datos originales del tablero y sus dimensiones alineadas")
    if "const XZ = \"" + detalle_b64 + "\";" not in html:
        raise ValueError("El HTML no conserva los datos detallados comprimidos desde los cubos")
    if "const GEO = " + mapa_html + ";" not in html:
        raise ValueError("El HTML no incluye la geometria mundial local")
    print(f"Tablero de revision generado: {SALIDA}")
    print(f"Huella de datos conservada: {manifiesto['sha256_datos']}")


if __name__ == "__main__":
    main()
