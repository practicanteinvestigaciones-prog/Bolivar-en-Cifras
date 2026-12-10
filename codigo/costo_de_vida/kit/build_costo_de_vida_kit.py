"""Adapta precios_7 al kit BEC; conserva los datos y cálculos de la entrega."""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from html import escape, unescape
from pathlib import Path

from bolivar_en_cifras.rutas import PORTADA

HERE = Path(__file__).resolve().parent
SITE = HERE.parents[2]
SOURCE = SITE / 'archivo_versiones/costo_de_vida/2026-12-08-aprobacion-kit/fuentes_originales/v7_original/precios_7.html'
KIT = SITE / 'kit_diseno_bolivar_en_cifras'
RES = SITE / 'recursos/tableros/costo_de_vida_kit'
OUT = SITE / 'tableros/aprobados/economicos/costo_de_vida/costo_de_vida.html'


def scoped(css):
    frames = []
    while match := re.search(r'@(?:-webkit-)?keyframes\s+[\w-]+\s*\{', css):
        end, depth = match.end(), 1
        while depth:
            depth += (css[end] == '{') - (css[end] == '}')
            end += 1
        frames.append(css[match.start():end])
        css = css[:match.start()] + css[end:]
    css = re.sub(r'(?<![-\w])(?::root|html|body)(?![-\w])', ':scope', css)
    return '\n'.join(frames) + '\n@scope (.tablero-bec) {\n' + css + '\n}\n'


def main(salida=OUT):
    salida = Path(salida).resolve()
    original = SOURCE.read_text('utf-8')
    data = re.search(r'const D = (\{[^\n]+\});', original).group(1)
    json.loads(data)
    manifest = HERE / 'procedencia.json'
    digest = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    if manifest.exists():
        if json.loads(manifest.read_text('utf-8'))['sha256_origen'] != digest:
            raise ValueError('Cambió el HTML fuente; revisar la procedencia antes de reconstruir')
    else:
        manifest.write_text(json.dumps({'origen':SOURCE.relative_to(SITE).as_posix(), 'sha256_origen':digest,
            'sha256_json':hashlib.sha256(data.encode()).hexdigest(), 'fecha':'2026-12-08'}, indent=2), 'utf-8')
    RES.mkdir(parents=True, exist_ok=True)
    for name in ['bec.css','bec.js','tokens.json']:
        shutil.copy2(KIT/name, RES/name)
    shutil.copytree(KIT/'vendor', RES/'vendor', dirs_exist_ok=True)
    sys.path.insert(0, str(SITE/'codigo/demografia'))
    from marco_tableros import extraer_componente, enlace_desde_tablero
    root = PORTADA.read_text('utf-8')
    header = extraer_componente(root, 'header', 'cabecera-sitio')[0]
    header = re.sub(r'href="([^"]+)"', lambda m:'href="'+escape(enlace_desde_tablero(unescape(m[1]),salida.parent),quote=True)+'"',header)
    font = next(x for x in re.findall(r'@font-face\s*\{[^}]*\}',root) if 'font-family:DM;' in x)
    (RES/'cabecera.css').write_text(font+'html{font-size:16px}body{margin:0}#cabecera-sitio,#cabecera-sitio *{box-sizing:border-box}'+extraer_componente(root,'style','estilos-cabecera')[1], 'utf-8')
    (RES/'cabecera.js').write_text(extraer_componente(root,'script','controles-cabecera')[1], 'utf-8')
    (RES/'licencias_cabecera.txt').write_text('\n'.join(x for x in re.findall(r'<!--(.*?)-->',root,re.S) if 'Copyright' in x), 'utf-8')
    css = re.search(r'<style>(.*?)</style>',original,re.S).group(1)
    css = css.replace('Figtree','IBM Plex Sans').replace('Bricolage Grotesque','IBM Plex Sans')
    css += '\n'+(KIT/'bec.css').read_text('utf-8')+'\n'+(HERE/'ajustes.css').read_text('utf-8')
    (RES/'estilos_bec.css').write_text(scoped(css),'utf-8')
    html = re.sub(r'<style>.*?</style>','',original,flags=re.S)
    html = re.sub(r'<link[^>]*(?:fonts\.googleapis|fonts\.gstatic)[^>]*>','',html)
    html = re.sub(r'<header class="site-head".*?</header>',header,html,count=1,flags=re.S)
    old_top = re.search(r'<header class="top">.*?</header>',html,re.S)
    tabs = re.search(r'<div class="temas".*?</div>',old_top[0],re.S)[0]
    scene = re.search(r'<svg class="paisaje".*?</svg>',(KIT/'plantilla_fuente.html').read_text('utf-8'),re.S)[0]
    agro_scene = '''<svg class="paisaje paisaje-agro" viewBox="0 0 1440 240" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><defs><radialGradient id="solAgro"><stop offset="0" stop-color="#FFB600" stop-opacity=".48"/><stop offset="1" stop-color="#FC8900" stop-opacity="0"/></radialGradient></defs><g class="capa" data-par=".05"><circle cx="1120" cy="104" r="145" fill="url(#solAgro)"/><circle cx="1120" cy="104" r="28" fill="#FFB600" opacity=".52"/></g><g class="capa" data-par=".12"><path d="M0 174 Q220 118 430 164 T860 154 T1440 142 V240 H0Z" fill="#6F95CF" opacity=".38"/><path d="M0 196 Q260 145 520 188 T1030 177 T1440 166 V240 H0Z" fill="#04183A" opacity=".3"/></g><g class="capa" data-par=".2" fill="none" stroke-linecap="round"><path d="M0 230 Q280 174 580 228 M120 240 Q420 180 750 240 M660 240 Q930 176 1250 232 M900 240 Q1140 190 1440 216" stroke="#FFB600" stroke-width="5" opacity=".58"/><g stroke="#A9C3E8" stroke-width="3" opacity=".65"><path d="M210 190 v-42 m0 22 q-20 -17 -34 -8 m34 14 q20 -19 36 -11 M360 190 v-52 m0 27 q-22 -20 -38 -9 m38 17 q20 -22 39 -12 M1320 186 v-46 m0 22 q-20 -17 -35 -7 m35 14 q19 -19 36 -10"/></g><g fill="#FFB600" stroke="none"><path d="M735 222 q-8 -34 5 -56 q13 22 5 56 M755 222 q-5 -43 12 -67 q12 26 2 67 M780 222 q-3 -33 15 -52 q9 25 -1 52 M810 222 q-2 -40 16 -61 q9 26 -2 61" opacity=".86"/></g><g fill="#1493A3" stroke="none"><path d="M730 222 q-23 -12 -34 0 q20 9 34 0 M749 222 q21 -13 34 -1 q-20 10 -34 1 M777 222 q-19 -11 -32 1 q19 9 32 -1 M805 222 q20 -13 34 0 q-18 9 -34 0" opacity=".8"/></g></g><g class="capa" data-par=".28" fill="none" stroke="#FFB600" stroke-width="2" opacity=".65"><path d="M100 130 q24 -20 48 0 M1260 122 q24 -20 48 0 M1320 145 q20 -17 40 0"/></g></svg>'''
    top = '<div class="tablero-bec" data-theme="light"><header class="portada">'+scene+agro_scene+'<div class="hero"><div class="hero-txt"><h1>COSTO DE VIDA</h1><div class="hero-dpto" id="territorioKit">Cartagena</div></div></div></header>'
    top += '<div class="marco"><aside class="lateral"><nav class="indice" aria-label="Vistas del tablero"><div class="tit">En este tablero</div>'+tabs+'</nav></aside><div class="contenido">'
    html = html[:old_top.start()]+top+html[old_top.end():]
    html = html.replace('</body>','</div></div></div></body>')
    html = html.replace('<html lang="es">','<html lang="es-CO" data-theme="light">')
    html = html.replace('class="kpis','class="tarjetas kpis').replace('class="card kpi"','class="tarjeta card kpi"')
    html = html.replace('class="tabs"','class="pestanas tabs"')
    icon = '<button class="accion-filtro" id="descargarKit" type="button" aria-label="Descargar datos de la vista en CSV" title="Descargar el detalle y las series históricas de esta vista bajo los filtros. No sumar vistas ni indicadores distintos."><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M12 3v12m0 0 4-4m-4 4-4-4M5 17v3h14v-3"/></svg></button>'
    html = html.replace('<div class="campos">',icon+'<div class="campos">',1)
    html = html.replace('class="reset reset-icon"','class="reset reset-icon accion-filtro"')
    html = html.replace('</footer>','<p class="nota">Descarga: las series históricas conservan todos sus periodos; Año y Mes identifican la selección destacada o el detalle del periodo. La comparación de ciudades corresponde al mes elegido y el detalle agrícola al año elegido. No sumar vistas ni indicadores con unidades distintas. Las tendencias son cálculos, no datos observados.</p></footer>',1)
    for title in ['tEvo','tRank','tDiv','tPrecio','tAbast','tAgro','tAgroEvo','tPec']:
        html = html.replace('aria-labelledby="'+title+'"','id="panel-'+title+'" aria-labelledby="'+title+'"',1)
    # Hooks execute before the original initialization and preserve its statistics.
    hook = (HERE/'interacciones.js').read_text('utf-8')
    html = html.replace('initFiltros(); leerHash(); render();',hook+'\nBEC.init();\ninitFiltros(); leerHash(); render();')
    html = html.replace('const FUENTE = \'"Figtree", "Segoe UI", system-ui, -apple-system, sans-serif\';','const FUENTE = BEC.FONT;')
    html = html.replace('getComputedStyle(document.documentElement).getPropertyValue(n)','getComputedStyle(document.querySelector(".tablero-bec")).getPropertyValue(n)')
    html = html.replace("const DUR = MOVIMIENTO ? 220 : 0;","const DUR = MOVIMIENTO ? 1000 : 0;")
    # One wrapper applies the kit to each chart without replacing its data controller.
    html = html.replace('echarts.init(', 'crearGraficoKit(')
    rel = Path(os.path.relpath(RES,salida.parent)).as_posix()
    html = html.replace('</title>','</title>\n'+''.join(f'<link rel="stylesheet" href="{rel}/{n}">\n' for n in ['vendor/fuentes.css','cabecera.css','estilos_bec.css']))
    html = html.replace('<script>','<script src="'+rel+'/cabecera.js"></script><script src="'+rel+'/bec.js"></script>\n<script>',1)
    for asset in ['echarts-5.5.0.min.js','definiciones_tableros.js']:
        html = html.replace('../../../recursos/tableros/'+asset,Path(os.path.relpath(SITE/'recursos/tableros'/asset,salida.parent)).as_posix())
    assert re.search(r'const D = (\{[^\n]+\});',html).group(1) == data
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(html,'utf-8')
    print(f'Costo de vida con kit BEC: {salida}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--salida',type=Path,default=OUT)
    main(parser.parse_args().salida)
