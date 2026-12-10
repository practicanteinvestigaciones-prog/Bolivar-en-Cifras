"""Extrae la referencia local sin modificarla y construye un ejemplo de diseño."""
from pathlib import Path
import re,json,hashlib,urllib.request

O=Path(__file__).resolve().parent
source=O.parent/'Auditoria_tablero_mercado_laboral_2026-12-04/02_reproduccion/code/tablero_mercado_laboral/plantilla_mercado_laboral_v3c.html'
s=source.read_text('utf-8');css=re.search(r'<style>(.*?)</style>',s,re.S).group(1).strip()
(O/'bec.css').write_text('/* Extraído literalmente de la plantilla v3c. Conservar el orden de la cascada. */\n'+css+'\n','utf-8')
header=re.search(r'<header>(.*?)</header>',s,re.S).group(1)
scene=re.search(r'<svg class="paisaje".*?</svg>',header,re.S).group(0)
(O/'paisaje-cartagena.svg').write_text(scene.replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" ',1),'utf-8')
header=header.replace('<h1>Mercado laboral</h1>','<h1>Nombre del tablero</h1>').replace('>2025</span>','>Año</span>').replace('23 departamentos · 2022-2025 · Gran Encuesta Integrada de Hogares (GEIH) del DANE','Sistema visual reutilizable · ejemplo con datos ficticios')
header=re.sub(r'<div class="hero-geo".*?</div>', '',header,flags=re.S)
colors=dict(re.findall(r'--([\w-]+):\s*(#[0-9A-Fa-f]{6})',css))
tokens={'version':'1.0','fuente':'plantilla_mercado_laboral_v3c.html','sha256_referencia':hashlib.sha256(source.read_bytes()).hexdigest(),
 'colores':colors,'tipografia':{'familia':'IBM Plex Sans','pesos':[400,500,600,700],'numeros':'tabular-nums'},
 'layout':{'ancho_maximo':1440,'main_maximo_sin_lateral':1180,'sidebar':210,'tarjetas_columnas':[6,3,2],'breakpoints':{'sidebar':1100,'una_columna':1000,'hero_movil':760,'tarjetas_movil':620}},
 'componentes':{'radio_panel_tarjeta':20,'radio_pill':100,'sombra':'0 18px 40px rgba(112,144,176,.12)','gap_tarjetas':12,'gap_paneles':18},
 'movimiento':{'contador_ms':900,'revelado_ms':700,'revelado_y_px':26,'hover_ms':250,'hover_y_px':-4,'destello_ms':900,'chart_entrada_ms':1000,'chart_update_ms':700,'chart_escalonado_ms':35,'chart_max_indice_escalonado':30,'olas_s':[26,38],'canoa_s':4,'aves_s':14,'gruas_ms':2400,'silueta_ms':1800,'puntos_escalonado_ms':90,'resize_debounce_ms':150,'parallax_scroll_max_px':400}}
(O/'tokens.json').write_text(json.dumps(tokens,ensure_ascii=False,indent=2),'utf-8')
vendor=O/'vendor';vendor.mkdir(exist_ok=True)
assets={}
for name,url in [('echarts.min.js','https://cdnjs.cloudflare.com/ajax/libs/echarts/5.5.0/echarts.min.js')]:
 try:
  data=urllib.request.urlopen(url,timeout=25).read();(vendor/name).write_bytes(data);assets[name]={'url':url,'sha256':hashlib.sha256(data).hexdigest()}
 except Exception as e:assets[name]={'error':str(e)}
fonturl='https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap'
fontlink=fonturl
try:
 fcss=urllib.request.urlopen(fonturl,timeout=25).read().decode('utf-8')
 for i,url in enumerate(dict.fromkeys(re.findall(r'url\((https://[^)]+)\)',fcss))):
  data=urllib.request.urlopen(url,timeout=25).read();name=f'ibm-plex-{i}'+('.woff2' if '.woff2' in url else '.ttf')
  (vendor/name).write_bytes(data);fcss=fcss.replace(url,name);assets[name]={'url':url,'sha256':hashlib.sha256(data).hexdigest()}
 (vendor/'fuentes.css').write_text(fcss,'utf-8');fontlink='vendor/fuentes.css'
except Exception as e:assets['fuentes']={'error':str(e)}
try:(vendor/'OFL-IBM-Plex.txt').write_bytes(urllib.request.urlopen('https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexsans/OFL.txt',timeout=15).read())
except Exception:pass
(O/'dependencias.json').write_text(json.dumps(assets,ensure_ascii=False,indent=2),'utf-8')
swatches=''.join(f'<div class="muestra"><span style="background:{v}"></span><b>{k}</b><code>{v}</code></div>' for k,v in colors.items())
cards=''.join(f'<article class="tarjeta"><div class="et">Indicador {i:02d}</div><div class="v" data-meta="{v}">{v}</div><div class="p">Unidad de medida · ejemplo ficticio</div><span class="chip">Variación ilustrativa</span></article>' for i,v in enumerate([1250,72,360,48,920,15],1))
chartsrc='vendor/echarts.min.js' if (vendor/'echarts.min.js').exists() else 'https://cdnjs.cloudflare.com/ajax/libs/echarts/5.5.0/echarts.min.js'
html='''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Plantilla y sistema visual · Bolívar en Cifras</title><link rel="stylesheet" href="__FONT__"><link rel="stylesheet" href="bec.css">
<style>
.muestras{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px}.muestra{border:1px solid var(--linea);padding:10px;border-radius:12px;display:grid;gap:4px}.muestra span{height:45px;border-radius:8px}.muestra code{font-size:.75rem}.muestra b{color:var(--brand);font-size:.85rem}.guia{line-height:1.65;font-size:.9rem}.guia code{background:var(--fondo);padding:2px 5px;border-radius:4px}.fuente-demo{font-size:.75rem;color:var(--gris)}.demo-movimiento{display:flex;flex-wrap:wrap;gap:12px;align-items:center}.indice a:focus-visible,.btn:focus-visible,.pestanas button:focus-visible{outline:3px solid var(--acento);outline-offset:3px}a{color:var(--brand)}@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important}.tarjeta:hover{transform:none}.tarjeta{transition:none}}
</style><script defer src="__CHART__"></script><script defer src="bec.js"></script><script defer src="ejemplo.js"></script></head>
<body><header>__HEADER__</header><div class="marco"><nav class="indice" aria-label="Secciones"><div class="tit">En este tablero</div>
<a href="#identidad"><span class="n">1</span>Identidad gráfica</a><a href="#graficos"><span class="n">2</span>Gráficos</a><a href="#movimiento"><span class="n">3</span>Animaciones</a><a href="#componentes"><span class="n">4</span>Componentes</a><a href="#replicar"><span class="n">5</span>Cómo replicarlo</a></nav>
<main><div class="filtros"><label>Territorio<select id="territorio"><option>Bolívar</option><option>Tu territorio</option></select></label><label>Periodo<select id="periodo"><option>Ejemplo A</option><option>Ejemplo B</option></select></label><button class="btn" id="repetir">Repetir animaciones</button></div>
<div class="lead"><b>Una identidad para todos los tableros.</b> Esta plantilla conserva la línea visual del tablero de mercado laboral. Las cifras y los gráficos de esta página son ficticios y muestran únicamente el diseño.</div><div class="tarjetas">__CARDS__</div>
<section class="panel" id="identidad"><h2>Identidad gráfica</h2><p class="sub">IBM Plex Sans · azul institucional · naranja y dorado · fondo frío · superficies blancas.</p><div class="muestras">__SWATCHES__</div><div class="clave">La jerarquía visual se mantiene; el tema, los datos y el paisaje pueden cambiar.</div></section>
<section class="panel" id="graficos"><h2>Gráficos con la misma firma visual</h2><p class="sub">Misma tipografía, paleta, líneas de referencia y movimiento. Valores ilustrativos.</p><div class="dos"><div><div class="graf" id="g-barras" role="img" aria-label="Ejemplo de barras con datos ficticios"></div></div><div><div class="graf" id="g-linea" role="img" aria-label="Ejemplo de evolución con datos ficticios"></div></div></div><p class="nota">Conectar cada gráfico a la fuente del nuevo tablero y mostrar unidades, periodo y procedencia.</p></section>
<section class="panel" id="movimiento"><h2>Animaciones y microinteracciones</h2><p class="sub">Revelado al entrar en pantalla, contador progresivo, destello del dato clave y puntos escalonados.</p><div class="demo-movimiento"><button class="btn" id="animar">Actualizar ejemplo</button><div class="resultado"><div class="p">Contador ilustrativo</div><div class="v" id="contador">920</div></div><div class="gente" id="puntos" aria-hidden="true"></div></div><div class="clave" id="clave-demo" aria-live="polite">Presiona el botón para ver el cambio.</div><p class="nota">La preferencia del sistema «reducir movimiento» desactiva el movimiento decorativo. Las tarjetas mantienen su contenido aunque JavaScript no esté disponible.</p></section>
<section class="panel" id="componentes"><h2>Componentes estándar</h2><p class="sub">Filtros tipo píldora, tarjetas KPI, paneles, pestañas, notas y tablas.</p><div class="pestanas" aria-label="Vista de ejemplo"><button aria-pressed="true">Resumen</button><button aria-pressed="false">Detalle</button></div><div class="aviso">Las advertencias metodológicas deben acompañar los datos a los que se refieren.</div><div class="tabla-scroll"><table><caption class="fuente-demo">Especificaciones visuales de la referencia</caption><thead><tr><th>Componente</th><th>Medida</th><th>Uso</th></tr></thead><tbody><tr><td>Panel / tarjeta</td><td>20 px</td><td>Radio</td></tr><tr><td>Separación de paneles</td><td>18 px</td><td>Ritmo vertical</td></tr><tr><td>Menú lateral</td><td>210 px</td><td>Pantallas desde 1100 px</td></tr><tr><td>Tarjetas</td><td>6 / 3 / 2</td><td>Columnas según pantalla</td></tr></tbody></table></div></section>
<section class="panel guia" id="replicar"><h2>Cómo llevarlo a los demás tableros</h2><ol><li>Duplica <code>plantilla.html</code> y conserva <code>bec.css</code>, <code>bec.js</code> y <code>vendor/</code> juntos.</li><li>Cambia título, territorio, periodos, textos y fuente. Sustituye los ejemplos de <code>ejemplo.js</code> por tus datos.</li><li>Conserva las clases <code>tarjetas</code>, <code>tarjeta</code>, <code>panel</code>, <code>clave</code>, <code>indice</code> y <code>filtros</code>.</li><li>Usa <code>BEC.grafico()</code> para compartir paleta y animaciones; <code>BEC.cuenta()</code> para cifras y <code>BEC.actualizarClave()</code> para el destello.</li><li>Para otro territorio, reemplaza el paisaje SVG y la silueta; mantén el tratamiento cromático y la composición.</li><li>Comprueba escritorio, móvil, teclado y movimiento reducido. Lee <code>GUIA_DE_USO.txt</code> para tiempos y reglas exactas.</li></ol><div class="aviso">El ícono de barras se conserva como propuesta gráfica de la referencia. No se presenta como un logotipo oficial aprobado.</div></section>
</main></div><footer><div class="linea"></div>Kit visual extraído del tablero de mercado laboral v3c · Datos de esta plantilla: ficticios. Reemplazar este pie con fuente, responsable y versión del nuevo tablero.</footer></body></html>'''
for k,v in {'__FONT__':fontlink,'__CHART__':chartsrc,'__HEADER__':header,'__CARDS__':cards,'__SWATCHES__':swatches}.items():html=html.replace(k,v)
(O/'plantilla.html').write_text(html,'utf-8')
(O/'procedencia.json').write_text(json.dumps({'referencia':str(source.relative_to(O.parent)),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'css_extraido_literalmente':True,'datos_reales_incluidos':False},ensure_ascii=False,indent=2),'utf-8')
print('Kit generado:',O)
