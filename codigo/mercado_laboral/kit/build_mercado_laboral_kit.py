"""Reconstruye el kit aprobado de Mercado laboral desde sus fuentes archivadas."""
import argparse
import os
import hashlib
import json
import re
import shutil
import sys
from html import escape, unescape
from pathlib import Path

from bolivar_en_cifras.rutas import PORTADA

SITIO = Path(__file__).resolve().parents[3]
ORIGEN = SITIO / 'archivo_versiones/mercado_laboral/2026-12-08-aprobacion-kit/fuentes_originales'
KIT = SITIO / 'kit_diseno_bolivar_en_cifras'
RECURSOS = SITIO / 'recursos/tableros/mercado_laboral_kit'
SALIDA = SITIO / 'tableros/aprobados/sociales/mercado_laboral/mercado_laboral_v3.html'
SOPORTE = Path(__file__).resolve().parent


def main(salida=SALIDA):
    SALIDA = Path(salida).resolve()
    registro = SOPORTE / 'procedencia_fuente.json'
    if not registro.exists():
        registro = SALIDA.parent / 'procedencia.json'
    if registro.exists():
        for nombre, huella in json.loads(registro.read_text(encoding='utf-8'))['protegidos'].items():
            if hashlib.sha256((SITIO / nombre).read_bytes()).hexdigest() != huella:
                raise ValueError(f'La fuente protegida cambió: {nombre}; revisar su procedencia antes de reconstruir')
    fuente = (ORIGEN / 'mercado_laboral_v3c.html').read_text(encoding='utf-8')
    datos = re.search(r'const D = (.*?);\s*const C =', fuente, re.S).group(1)
    json.loads(datos)
    html = (ORIGEN / 'plantilla_mercado_laboral_v3c.html').read_text(encoding='utf-8')
    assert html.count('/*__DATA__*/null') == 1
    html = html.replace('/*__DATA__*/null', datos)
    RECURSOS.mkdir(parents=True, exist_ok=True)
    for nombre in ['bec.js', 'tokens.json']:
        shutil.copyfile(KIT / nombre, RECURSOS / nombre)
    shutil.copytree(KIT / 'vendor', RECURSOS / 'vendor', dirs_exist_ok=True)

    # La cabecera proviene de la portada vigente, con rutas para esta copia.
    sys.path.insert(0, str(SITIO / 'codigo/demografia'))
    from marco_tableros import extraer_componente, enlace_desde_tablero
    portada = PORTADA.read_text(encoding='utf-8')
    cabecera = extraer_componente(portada, 'header', 'cabecera-sitio')[0]
    cabecera = re.sub(r'href="([^"]+)"', lambda m: 'href="' + escape(enlace_desde_tablero(unescape(m[1]), SALIDA.parent), quote=True) + '"', cabecera)
    css_cabecera = extraer_componente(portada, 'style', 'estilos-cabecera')[1]
    dm = next(x for x in re.findall(r'@font-face\s*\{[^}]*\}', portada) if 'font-family:DM;' in x)
    (RECURSOS / 'cabecera.css').write_text(dm + 'body{margin:0}#cabecera-sitio,#cabecera-sitio *{box-sizing:border-box}' + css_cabecera, encoding='utf-8')
    (RECURSOS / 'cabecera.js').write_text(extraer_componente(portada, 'script', 'controles-cabecera')[1], encoding='utf-8')
    (RECURSOS / 'licencias_cabecera.txt').write_text('\n'.join(x for x in re.findall(r'<!--(.*?)-->', portada, re.S) if 'Copyright' in x), encoding='utf-8')

    # Encapsular la cascada original sin modificar el kit compartido.
    css = re.search(r'<style>(.*?)</style>', html, re.S).group(1)
    css = re.sub(r'(?<![-\w])(?::root|html|body)(?![-\w])', ':scope', css)
    # Los keyframes viven fuera de @scope.
    keyframes = []
    while m := re.search(r'@keyframes\s+[\w-]+\s*\{', css):
        end, depth = m.end(), 1
        while depth:
            depth += (css[end] == '{') - (css[end] == '}')
            end += 1
        keyframes.append(css[m.start():end])
        css = css[:m.start()] + css[end:]
    css = '@scope (.tablero-bec) {\n' + css + '\n' + (SOPORTE / 'ajustes.css').read_text(encoding='utf-8') + '\n}\n' + '\n'.join(keyframes)
    css += '\n.salto-sitio{position:fixed;top:8px;left:12px;z-index:100;background:white;padding:12px;transform:translateY(-180%)}.salto-sitio:focus{transform:none}'
    (RECURSOS / 'estilos.css').write_text(css, encoding='utf-8')
    html = re.sub(r'<style>.*?</style>', '', html, flags=re.S)
    html = re.sub(r'<link[^>]+(?:fonts.googleapis|fonts.gstatic)[^>]*>\s*', '', html)
    html = html.replace('https://cdnjs.cloudflare.com/ajax/libs/echarts/5.5.0/echarts.min.js', Path(os.path.relpath(SITIO / 'recursos/tableros/echarts-5.5.0.min.js', SALIDA.parent)).as_posix())
    prefijo = Path(os.path.relpath(RECURSOS, SALIDA.parent)).as_posix() + '/'
    html = html.replace('</head>', ''.join(f'<link rel="stylesheet" href="{prefijo}{x}">\n' for x in ['vendor/fuentes.css', 'cabecera.css', 'estilos.css']) + '</head>')
    html = html.replace('<body>', '<body>\n<a class="salto-sitio" href="#principal">Saltar al contenido</a>\n' + cabecera + '\n<div class="tablero-bec">', 1)
    html = html.replace('<main>', '<main id="principal" tabindex="-1">', 1)
    html = html.replace('</body>', '</div>\n</body>')
    # Quitar la marca duplicada y trasladar la fuente al pie existente.
    html = re.sub(r'<div class="marca"[^>]*>.*?(?=<h1>)', '', html, count=1, flags=re.S)
    fuente_portada = '<p>23 departamentos · 2022-2025 · Gran Encuesta Integrada de Hogares (GEIH) del DANE</p>'
    html = html.replace(fuente_portada, '')
    html = html.replace('<footer>', '<footer>' + fuente_portada, 1)
    html = html.replace('<h1>Mercado laboral</h1>', '<h1>MERCADO LABORAL</h1>')
    html = re.sub(r'<div class="hero-dpto">.*?</div>', '', html, count=1, flags=re.S)
    html = html.replace("const { d, a } = st(); $('h-anio').textContent = a;", "const { d, a } = st();")
    html = html.replace("  $('h-dpto').style.opacity = 0; setTimeout(() => { $('h-dpto').textContent = nomD(d); $('h-dpto').style.opacity = 1; }, 180);", '')
    html = re.sub(r'<p class="clave"', '<p role="status" aria-live="polite" class="clave"', html)
    # La tabla sigue siendo usada por el código original, pero no duplica el CSV.
    html = html.replace('<details><summary>Ver los indicadores en tabla</summary>', '<details hidden><summary>Ver los indicadores en tabla</summary>')
    icono_csv = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5"/></svg>'
    icono_reset = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 10a8 8 0 1 1 1 8M4 4v6h6"/></svg>'
    html = html.replace('<label>Departamento', '<div class="filtros-campos"><label>Departamento', 1)
    acciones = '<div class="filtros-acciones-verticales" role="group" aria-label="Acciones de filtros"><button id="bec-csv" class="accion-icono" type="button" aria-label="Descargar datos de la selección" title="CSV: selección, series históricas y perfiles de ingreso; alcance indicado en cada fila">' + icono_csv + '</button><button id="bec-reset" class="accion-icono" type="button" aria-label="Restablecer todos los filtros y vistas" title="Restablecer todos los filtros y vistas">' + icono_reset + '</button></div>'
    html = html.replace('</select></label>\n  </div>', '</select></label></div>\n    ' + acciones + '\n  </div>', 1)
    html = html.replace('<p class="lead"', '<p class="nota">El CSV de los filtros incluye la selección, las series de referencia y la comparación entre departamentos. La columna «vista» distingue estos alcances: no deben sumarse entre sí. Ramas, retrato e ingreso por grupo usan ambos sexos; la calculadora reúne 2024–2025.</p>\n  <p class="lead"', 1)
    # Los contadores se gestionan con el kit y responden al movimiento reducido.
    html = html.replace('const QUIETO =', 'let QUIETO =').replace('const ANIM =', 'let ANIM =')
    inicio = html.index('function cuenta(')
    fin = html.index('// destello', inicio)
    html = html[:inicio] + 'function cuenta(el, fin, fmtf, dur = 900) { BEC.cuenta(el, fin, fmtf, dur); }\n' + html[fin:]
    html = html.replace("grid: { left: movil() ? 128 : 190, right: movil() ? 92 : 120", "grid: { left: movil() ? 108 : 190, right: movil() ? 84 : 120")
    html = html.replace("`  {g|${dlt >= 0 ? '+' : '−'}", "`${movil() ? '\\n' : '  '}{g|${dlt >= 0 ? '+' : '−'}")
    html = html.replace("axisLabel: { color: '#1F2937', fontSize: 11 }", "axisLabel: { color: '#1F2937', fontSize: 11, width: movil() ? 100 : 180, overflow: 'break' }")
    # El script complementario comparte el ámbito léxico del código original.
    extra = (SOPORTE / 'interacciones.js').read_text(encoding='utf-8')
    html = html.replace('todo();\n</script>', 'todo();\n' + extra + '\n</script>')
    html = html.replace('<script>\nconst D =', f'<script src="{prefijo}cabecera.js"></script>\n<script src="{prefijo}bec.js"></script>\n<script>\nconst D =', 1)
    assert '/*__DATA__*/' not in html
    assert html.count('const D = ' + datos + ';') == 1
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(html, encoding='utf-8', newline='\n')
    protegidos = [ORIGEN / 'mercado_laboral_v3c.html', ORIGEN / 'plantilla_mercado_laboral_v3c.html']
    manifiesto = json.loads(registro.read_text(encoding='utf-8')) if registro.exists() else {'protegidos': {p.relative_to(SITIO).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in protegidos}}
    manifiesto['datos_sha256'] = hashlib.sha256(datos.encode()).hexdigest()
    (SALIDA.parent / 'procedencia.json').write_text(json.dumps(manifiesto, ensure_ascii=False, indent=2), encoding='utf-8')
    print(SALIDA)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--salida', type=Path, default=SALIDA)
    main(parser.parse_args().salida)
