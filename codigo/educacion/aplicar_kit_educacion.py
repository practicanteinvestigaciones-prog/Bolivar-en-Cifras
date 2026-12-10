from __future__ import annotations

import hashlib
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "tableros/aprobados/sociales/educacion/educacion.html"
OUT = SOURCE
KIT = ROOT / "kit_diseno_bolivar_en_cifras"
ARCHIVE = ROOT / "archivo_versiones/educacion/2026-12-08-antes-kit"
RES = ROOT / "recursos/tableros/educacion_kit"
MARKET = ROOT / "recursos/tableros/mercado_laboral_kit"
MARKET_HTML = ROOT / "tableros/aprobados/sociales/mercado_laboral/mercado_laboral_v3.html"


def main() -> None:
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    source_archive = ARCHIVE / "educacion.html"
    original = source_archive.read_bytes() if source_archive.exists() else SOURCE.read_bytes()
    if not source_archive.exists():
        shutil.copy2(SOURCE, source_archive)
    for name in ("plantilla_educacion.html", "build_educacion.py"):
        target = ARCHIVE / name
        if not target.exists():
            raise FileNotFoundError(f"No se encontrÃ³ el original preservado: {target}")
    (ARCHIVE / "SHA256.txt").write_text(
        f"educacion.html  {hashlib.sha256(original).hexdigest()}\n"
        f"plantilla_educacion.html  {hashlib.sha256((ARCHIVE / 'plantilla_educacion.html').read_bytes()).hexdigest()}\n"
        f"build_educacion.py  {hashlib.sha256((ARCHIVE / 'build_educacion.py').read_bytes()).hexdigest()}\n",
        encoding="utf-8",
    )
    RES.mkdir(parents=True, exist_ok=True)
    shutil.copy2(MARKET / "cabecera.css", RES / "cabecera.css")
    shutil.copy2(MARKET / "cabecera.js", RES / "cabecera.js")
    shutil.copy2(MARKET / "estilos.css", RES / "estilos.css")
    shutil.copy2(KIT / "bec.js", RES / "bec.js")
    shutil.copytree(MARKET / "vendor", RES / "vendor", dirs_exist_ok=True)

    html = original.decode("utf-8")
    html = html.replace("'#7CC8CF'", "cssv('--hom')")
    definitions = '''const DEF = {
  neta: '<b>Cobertura neta.</b> Porcentaje de la población en la edad teórica de un nivel que está matriculada en ese mismo nivel. En algunos municipios puede superar 100 % si la matrícula reportada excede la población proyectada usada en el denominador.',
  bruta: '<b>Cobertura bruta.</b> Relación porcentual entre el total de estudiantes matriculados en un nivel, sin importar su edad, y la población en edad teórica para ese nivel. Puede superar 100 % cuando incluye estudiantes por fuera de esa edad.',
  mat: '<b>Matrícula.</b> Total de estudiantes reportados en todos los grados, ciclos y cursos del sector elegido, incluidos ciclos de adultos, aceleración, normalista y formación complementaria. Es un conteo, no una tasa.',
  des: '<b>Deserción intraanual.</b> Porcentaje de estudiantes matriculados que abandonan el sistema escolar antes de que termine el año lectivo.',
  sab: '<b>Saber 11, puntaje global.</b> Resultado agregado de las cinco pruebas del examen: Lectura Crítica, Matemáticas, Sociales y Ciudadanas, Ciencias Naturales e Inglés. Se expresa en una escala de 0 a 500 y este tablero lo presenta por departamento.'
};'''
    html, replacements = re.subn(r'const DEF = \{.*?\n\};', definitions, html, count=1, flags=re.S)
    if replacements != 1:
        raise RuntimeError("No se encontró el bloque de definiciones de Educación")
    html = re.sub(
        r'(<footer class="pie">\s*<div><b>Fuentes\.</b>.*?</div>).*?</footer>',
        r'\1</footer>', html, count=1, flags=re.S,
    )
    html = html.replace('<title>Educación</title>', '<title>Educación · Bolívar en Cifras</title>')
    html = re.sub(r'\s*<link rel="preconnect" href="https://fonts\.googleapis\.com">.*?<script src="https://cdnjs\.cloudflare\.com/ajax/libs/echarts/5\.5\.0/echarts\.min\.js"></script>',
                  '\n<script src="../../../../recursos/tableros/educacion_kit/vendor/echarts.min.js"></script>', html, count=1, flags=re.S)
    # Use the shared site header and the approved Market Labor masthead.
    header = re.search(r'<header[^>]*>.*?</header>', html, flags=re.S)
    if not header:
        raise RuntimeError("No se encontr\u00f3 la portada original de Educaci\u00f3n")
    common = (KIT / "cabecera.html").read_text(encoding="utf-8")
    common = common.replace('../../Bolivar-en-Cifras.html.html', '../../../../../Bolivar-en-Cifras.html.html')
    common = common.replace('../tableros/aprobados/', '../../../tableros/aprobados/')
    for old, new in {
        '../../../tableros/aprobados/sociales/demografia/poblacion.html': '../demografia/poblacion.html',
        '../../../tableros/aprobados/sociales/mercado_laboral/mercado_laboral_v3.html': '../mercado_laboral/mercado_laboral_v3.html',
        '../../../tableros/aprobados/sociales/seguridad/seguridad.html': '../seguridad/seguridad.html',
        '../../../tableros/aprobados/economicos/pib/pib.html': '../../economicos/pib/pib.html',
        '../../../tableros/aprobados/economicos/costo_de_vida/costo_de_vida.html': '../../economicos/costo_de_vida/costo_de_vida.html',
        '../../../tableros/aprobados/comercio_exterior/comercio_exterior/comercio_exterior.html': '../../comercio_exterior/comercio_exterior/comercio_exterior.html',
    }.items():
        common = common.replace(old, new)
    common = common.replace('<a href="../mercado_laboral/mercado_laboral_v3.html">Mercado laboral</a>', '<a href="../mercado_laboral/mercado_laboral_v3.html">Mercado laboral</a><a href="educacion.html">EducaciÃ³n</a>')
    market_html = MARKET_HTML.read_text(encoding="utf-8")
    hero_match = re.search(r'<div class="tablero-bec">\s*(<header>.*?</header>)', market_html, flags=re.S)
    if not hero_match:
        raise RuntimeError("No se encontr\u00f3 la portada aprobada de Mercado laboral")
    hero = hero_match.group(1).replace("MERCADO LABORAL", "EDUCACI\u00d3N")
    opening = ('<div class="tablero-bec tablero-educacion">' + hero +
        '<div class="marco"><nav class="indice" id="indice-educacion" aria-label="Secciones del tablero">'
        '<div class="tit">En este tablero</div>'
        '<a href="#p-acceso" data-vista="acceso"><span class="n">1</span>Acceso y cobertura</a>'
        '<a href="#p-trayectoria" data-vista="trayectoria"><span class="n">2</span>Trayectoria</a>'
        '<a href="#p-calidad" data-vista="calidad"><span class="n">3</span>Calidad</a>'
        '<a href="#p-municipios" data-vista="municipios"><span class="n">4</span>Municipios</a></nav>'
        '<main id="principal" tabindex="-1"><div class="educacion-contenido">')
    replacement = common + opening
    SOURCE.parent.mkdir(parents=True, exist_ok=True)
    html = html[:header.start()] + replacement + html[header.end():]
    html = html.replace('<body>', '<body>\n<a class="salto-sitio" href="#principal">Saltar al contenido</a>', 1)
    html = html.replace('<div class="wrap">', '', 1)
    html = html.replace('class="card panel hero"', 'class="card panel panel-visualizacion"')
    html = html.replace('.hero .pg-w', '.panel-visualizacion .pg-w')
    html = html.replace('</footer>\n</div>\n<script>', '</footer>\n</div></main></div></div>\n<script>', 1)
    html = html.replace('<nav class="nav" id="nav"', '<nav class="nav-vistas" id="nav-vistas"')
    html = html.replace('#nav button', '#nav-vistas button')
    html = html.replace('#nav,.chipb', '#nav-vistas,.chipb')
    html = html.replace('fontSize: 12.5, rotate: rot || 0, interval: 0', 'fontSize: 12.5, rotate: rot || (innerWidth < 520 ? 25 : 0), interval: innerWidth < 520 ? 1 : 0')
    # Put filters in the approved layout: fields on the left, stacked actions on the right.
    filter_match = re.search(r'<div class="filtros"[^>]*>.*?</div>\s*<section class="kpis', html, flags=re.S)
    if not filter_match:
        raise RuntimeError("No se encontr\u00f3 el grupo completo de filtros")
    full = filter_match.group(0)
    cutoff = full.rfind('<section class="kpis')
    filter_block = full[:cutoff]
    open_end = filter_block.find('>') + 1
    content = filter_block[open_end:]
    content = content[:content.rfind('</div>')]
    csv_button = ('<button class="accion-icono" id="becCsv" type="button" aria-label="Descargar CSV" '
      'title="CSV: todos los indicadores y desagregaciones disponibles para el territorio, a?o y sector seleccionados.">'
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12m0 0 4-4m-4 4-4-4M5 17v4h14v-4"/></svg></button>')
    reset_button = ('<button class="accion-icono" id="becReset" type="button" aria-label="Restablecer filtros" '
      'title="Restablecer a?o, territorio, sector y selectores tem?ticos.">'
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 12a9 9 0 1 0 2.6-6.4L3 8m0-5v5h5"/></svg></button>')
    filter_block = (filter_block[:open_end] + '<div class="filtros-campos">' + content + '</div>' +
      '<div class="filtros-acciones-verticales" role="group" aria-label="Acciones de filtros">' +
      csv_button + reset_button + '</div></div>\n')
    html = html[:filter_match.start()] + filter_block + html[filter_match.start()+cutoff:]

    # Load Market Labor's exact approved styles after the prototype CSS; keep only topic-specific fixes.
    extra_css = r'''
<style>.tablero-educacion .lectura{background:#FFF4E6;color:#66728A;border-radius:10px;padding:9px 12px;overflow-wrap:anywhere}</style>
<link rel="stylesheet" href="../../../../recursos/tableros/educacion_kit/vendor/fuentes.css">
<link rel="stylesheet" href="../../../../recursos/tableros/educacion_kit/cabecera.css">
<link rel="stylesheet" href="../../../../recursos/tableros/educacion_kit/estilos.css">
<style>
body{margin:0!important;padding:0!important;background:#F5F7FB!important;color:#2D2727;font-family:"IBM Plex Sans",system-ui,sans-serif}#cabecera-sitio{padding:0!important;display:block!important;gap:0!important}#cabecera-sitio .chev{display:inline-block!important;width:6px!important;height:6px!important;padding:0!important;margin:-4px 0 0!important;border:solid currentColor!important;border-width:0 1.5px 1.5px 0!important;flex:0 1 auto!important;clip-path:none!important;text-align:start!important;transform:rotate(45deg)!important}.tablero-bec.tablero-educacion>header{display:block!important;width:100%;margin:0 auto}.tablero-bec.tablero-educacion>header .hero{width:auto!important;max-width:none!important;margin:0!important}.tablero-educacion .filtros label{text-transform:none;letter-spacing:0}
:root{--bg:#F5F7FB;--surface:#fff;--ink:#2D2727;--ink2:#66728A;--muted:#66728A;--line:#DDE3EC;--soft:#E3ECF8;--c1:#0B3777;--c2:#FC8900;--c3:#A9C3E8;--brand:#0B3777;--mj:#2F5E9E;--mjt:#fff;--p1:#D96A00;--p2:#FFB600;--hom:#1493A3;--hp-lo:#DDF2F4;--hp-hi:#D96A00;--ramp-lo:#A9C3E8;--ramp-hi:#0B3777;--shadow:0 18px 40px rgba(112,144,176,.12);--f-display:"IBM Plex Sans",system-ui,sans-serif;--f-body:"IBM Plex Sans",system-ui,sans-serif;color-scheme:light}
:root:not([data-theme="light"]),:root[data-theme="dark"]{--bg:#F5F7FB;--surface:#fff;--ink:#2D2727;--ink2:#66728A;--muted:#66728A;--line:#DDE3EC;--soft:#E3ECF8;--c1:#0B3777;--c2:#FC8900;--c3:#A9C3E8;--brand:#0B3777;--mj:#2F5E9E;--mjt:#fff;--p1:#D96A00;--p2:#FFB600;--hom:#1493A3;--hp-lo:#DDF2F4;--hp-hi:#D96A00;--ramp-lo:#A9C3E8;--ramp-hi:#0B3777;--shadow:0 18px 40px rgba(112,144,176,.12);color-scheme:light}
.tablero-educacion .educacion-contenido{min-width:0}.tablero-educacion .filtros{align-items:center}.tablero-educacion .filtros-campos{display:flex;flex:1;min-width:0;flex-wrap:wrap;align-items:center;justify-content:center;gap:12px}.tablero-educacion .filtros label{display:flex;align-items:center;gap:7px;min-width:0}.tablero-educacion .filtros select{min-width:0;max-width:100%}.tablero-educacion .nav-vistas{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 14px}.tablero-educacion .nav-vistas button{font:inherit;font-size:.85rem;font-weight:600;padding:7px 14px;border-radius:100px;border:1.5px solid #0B3777;background:#fff;color:#0B3777;cursor:pointer}.tablero-educacion .nav-vistas button[aria-selected=true]{background:#FC8900;border-color:#FC8900;color:#2D2727}.tablero-educacion .kpis{grid-template-columns:repeat(5,minmax(0,1fr));gap:12px}.tablero-educacion .kpi{background:#fff;border-radius:20px;box-shadow:0 18px 40px rgba(112,144,176,.12);border:0}.tablero-educacion .kpi h2{text-transform:none;letter-spacing:0}.tablero-educacion .kpi .v{font-family:"IBM Plex Sans",sans-serif;color:#0B3777}.tablero-educacion .panel{background:#fff;border:0;border-radius:20px;box-shadow:0 18px 40px rgba(112,144,176,.12)}.tablero-educacion .panel h2,.tablero-educacion .sec h2{color:#0B3777}.tablero-educacion .panel-visualizacion{display:block;position:relative;max-width:none}.tablero-educacion .panel-visualizacion .pg-w{display:grid;grid-template-columns:minmax(0,300px) minmax(0,1fr);gap:8px 34px;align-items:center}.tablero-educacion .clave{display:block;background:#FFF4E6;border-radius:12px;padding:10px 14px;margin:8px 0 12px;font-size:.95rem;line-height:1.5;color:#1F2937}.tablero-educacion .clave::before{content:"Dato clave";display:inline-block;margin-right:8px;vertical-align:1px;font-size:.68rem;font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:#fff;background:#FC8900;border-radius:6px;padding:3px 7px;margin-top:2px}.tablero-educacion .pg{max-width:100%;height:auto}.tablero-educacion #extra>div{max-width:100%;min-width:0;overflow-wrap:anywhere}.tablero-educacion #extra svg{max-width:100%}.tablero-educacion .chipb{background:#fff;border:1.5px solid #FC8900;color:#0B3777}.tablero-educacion .chipb[aria-selected=true]{background:#FC8900;border-color:#FC8900;color:#0B3777}.tablero-educacion .pg-t .extra{background:#FFF4E6;color:#66728A}.tablero-educacion .pg-t .extra b{color:#0B3777}.tablero-educacion .eps div{background:#fff;border-radius:16px;box-shadow:0 18px 40px rgba(112,144,176,.12)}.tablero-educacion .sec .chip{background:transparent;color:#66728A;border-radius:0;padding:0}.tablero-educacion .kpi .tip{display:none;position:static;inset:auto;width:auto;max-width:100%;margin:10px 0 0;padding:9px 10px;border:0;border-top:1px solid #DDE3EC;border-radius:10px;background:#FFF4E6;color:#2D2727;font:400 .8rem/1.45 "IBM Plex Sans",system-ui,sans-serif;letter-spacing:0;text-transform:none;box-shadow:none;opacity:1;visibility:visible;transform:none;pointer-events:auto;overflow-wrap:anywhere;word-break:normal}.tablero-educacion .kpi:has(.tp:hover) .tip,.tablero-educacion .kpi:has(.tp:focus) .tip,.tablero-educacion .kpi.abierto .tip{display:block}.tablero-educacion .ayuda .tip{display:none;position:static;inset:auto;width:100%;max-width:100%;margin:8px 0 0;padding:9px 10px;border:1px solid #DDE3EC;border-radius:10px;background:#FFF4E6;color:#2D2727;font:400 .8rem/1.45 "IBM Plex Sans",system-ui,sans-serif;box-shadow:none;opacity:1;visibility:visible;transform:none;pointer-events:auto;overflow-wrap:anywhere}.tablero-educacion .ayuda:has(.tp:hover) .tip,.tablero-educacion .ayuda:has(.tp:focus) .tip{display:block}
@media(max-width:1000px){.tablero-educacion .kpis{grid-template-columns:repeat(3,minmax(0,1fr))}.tablero-educacion .info2,.tablero-educacion .fila2,.tablero-educacion .act{grid-template-columns:minmax(0,1fr)}}
@media(max-width:620px){.tablero-educacion .kpis{grid-template-columns:repeat(2,minmax(0,1fr))}.tablero-educacion .filtros-campos{display:grid;grid-template-columns:1fr;justify-content:stretch}.tablero-educacion .filtros .campo{display:grid;grid-template-columns:82px minmax(0,1fr);width:100%}.tablero-educacion .filtros label{display:block;flex:none}.tablero-educacion .filtros select{width:100%;flex:none}.tablero-educacion .panel-visualizacion .pg-w{grid-template-columns:minmax(0,1fr);gap:12px}.tablero-educacion .panel-visualizacion #pgAcc{max-width:100%;overflow:hidden}}
</style>
'''
    html = html.replace('</head>', extra_css + '</head>', 1)
    common_js = '<script src="../../../../recursos/tableros/educacion_kit/bec.js"></script><script src="../../../../recursos/tableros/educacion_kit/cabecera.js"></script>'
    html = html.replace('</body>', common_js + '</body>', 1)

    # Add visible, filter-aware summaries and full granular CSV from embedded source matrices.
    add_js = r'''<script>
(()=>{const byId=id=>document.getElementById(id);const names={};
document.querySelectorAll('.panel:not(.hero):not(.panel-visualizacion)').forEach((p,i)=>{if(!p.querySelector('.clave')){const c=document.createElement('div');c.className='clave bec-clave';c.setAttribute('role','status');c.setAttribute('aria-live','polite');const h=p.querySelector('h2');if(h)h.after(c);else p.prepend(c);c.dataset.panel=String(i);}});
function updateClave(){document.querySelectorAll('.bec-clave').forEach(c=>{const p=c.closest('.panel'),title=p?.querySelector('h2')?.textContent?.trim()||'Indicador';const y=byId('fAnio')?.value||'',territory=byId('fEnt')?.selectedOptions?.[0]?.textContent||'',sector=byId('fSec')?.selectedOptions?.[0]?.textContent||'Todos los sectores';c.textContent=title+' · '+territory+' · '+y+' · '+sector+'. Los valores y desagregaciones completos disponibles se descargan en CSV.';});}
document.querySelectorAll('#indice-educacion a[data-vista]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();setTab(a.dataset.vista);document.querySelectorAll('#indice-educacion a').forEach(x=>x.classList.toggle('activo',x===a));}));document.addEventListener('change',updateClave);document.addEventListener('click',e=>{if(e.target.closest('#nav-vistas,.chipb,.tt,.ts'))setTimeout(updateClave,80)});updateClave();
byId('becReset')?.addEventListener('click',()=>{S.y=Y1;S.ent=BOL;S.sec='Total';S.ti='aprobacion';S.pq='Global';S.sem=2;S.mi=0;S.niv='Total';S.tn='Total';S.fx=0;S.fy=3;render();updateClave();});
function csvCell(v){const s=String(v??'');return '"'+s.replaceAll('"','""')+'"'}
byId('becCsv')?.addEventListener('click',()=>{const rows=[['territorio','codigo_territorio','tipo_territorio','anio','indicador','sector','desagregacion','valor','unidad','fuente']];const ent=+S.ent,year=S.y,sector=S.sec;
for(const [key,matrix] of Object.entries(D.S)){const [indicator,sc,detail]=key.split('|');if(sc!=='Total'&&sc!==sector)continue;const vals=matrix[ent];if(!vals)continue;const v=vals[year-Y0];if(v===null||v===undefined)continue;let unit=/(cobertura|matriculacion|fuera_sistema|transicion|aprobacion|reprobacion|desercion|repitencia|extraedad)/i.test(indicator)?'%':indicator==='sb'?'puntos':'conteo';rows.push([E[ent].n,E[ent].c,E[ent].t==='d'?'departamento':'municipio',year,indicator,sc,detail,v,unit,'SINEB / SIMAT / ICFES']);}
const gs=sector==='Oficial'?1:sector==='No oficial'?2:0, gz=sector==='Oficial'?[0,1]:sector==='No oficial'?[2,3]:[0,1,2,3];const gr=D.G[ent]?.[year-Y0];if(gr)for(let gi=0;gi<D.GR.length;gi++)for(const si of [gs]){const v=gr[gi*3+si];if(v!==null&&v!==undefined)rows.push([E[ent].n,E[ent].c,E[ent].t==='d'?'departamento':'municipio',year,'matrícula por grado',sector,D.GR[gi],v,'estudiantes','SIMAT']);}const zr=D.Z[ent]?.[year-Y0];if(zr)for(const zi of gz){const v=zr[zi];if(v!==null&&v!==undefined)rows.push([E[ent].n,E[ent].c,E[ent].t==='d'?'departamento':'municipio',year,'sedes por zona y sector',zi<2?'Oficial':'No oficial',zi%2===0?'Urbana':'Rural',v,'sedes','SINEB']);}
const csv='\ufeff'+rows.map(r=>r.map(csvCell).join(';')).join('\r\n');const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));a.download='educacion_'+String(E[ent].n).toLowerCase().replaceAll(' ','_')+'_'+year+'.csv';a.click();URL.revokeObjectURL(a.href);});
})();
</script>'''
    html = html.replace('</body>', add_js + '</body>', 1)
    OUT.write_text(html, encoding="utf-8", newline="")


if __name__ == "__main__":
    main()
