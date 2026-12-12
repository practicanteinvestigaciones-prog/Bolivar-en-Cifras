# build_v11.py — parte del HTML de la v10 y rehace los temas que corren en su propio marco con la plantilla común v11:
# armazon.js del repositorio (dos ganchos) + capa11.js/capa11.css (navegación de Mercado laboral) + filtro.js (v8).
# Temas: Construcción y Seguridad de codigo/tablero_global/temas/ y los demás de codigo/tablero_global/v11/temas/<clave>/.
# Base: v11/base/tablero_global_v10.html (portada «la puerta que se abre», buscador, migas y Mercado laboral, versiones v7 a v10).
# Salida: tableros/para_revision/tablero_global/tablero_global_v11.html. Uso, desde la raíz: python codigo/tablero_global/v11/build_v11.py
# No calcula cifras: los datos y el código de cada tablero aprobado entran sin cambios.
import importlib.util, json, pathlib, re, sys
sys.stdout.reconfigure(encoding='utf-8')
C = pathlib.Path(__file__).resolve().parent; TG = C.parent; REPO = C.parents[2]
SALIDA = REPO / 'tableros/para_revision/tablero_global/tablero_global_v11.html'
leer = lambda p: p.read_text(encoding='utf-8')
spec = importlib.util.spec_from_file_location('construir', TG / 'construir.py'); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)

def cambia(t, a, b):
    assert t.count(a) == 1, (t.count(a), a[:80]); return t.replace(a, b)

# 1. plantilla común v11
AJS = leer(TG / 'armazon.js')
AJS = cambia(AJS, 'arma();armaMapa();para();', 'window.AZI={S,T,HOJA,IN,sel,cmp,NOM,nomS,et,val,V,orden,ult,pon,para,ajusta,mapa};\narma();armaMapa();para();')
AJS = cambia(AJS, 'const nomS=()=>NOM[sel()]||T.todo.n', 'const nomS=()=>NOM[sel()]||(T.nombre&&T.nombre(sel()))||T.todo.n')
AJS = cambia(AJS, ' manda({est:', ' if(window.AZI&&AZI.CAPA)AZI.CAPA();manda({est:')
AJS = cambia(AJS, '\nreturn{S,T,HOJA', '\nif(window.CAPA11)CAPA11();\nreturn{S,T,HOJA')
ACSS = leer(TG / 'armazon.css'); CAPA_CSS = leer(C / 'capa11.css'); CAPA_JS = leer(C / 'filtro.js') + '\n' + leer(C / 'capa11.js')

def pagina_tema(titulo, carpeta, original, guiones, css=''):
    seguro = lambda s: s.replace('</script', '<\\/script')
    html = leer(TG / 'tema.html').replace('/*__TITULO__*/', titulo)
    for a, b in (('/*__ARMAZON_CSS__*/', ACSS), ('/*__CSS_TEMA__*/', css + '\n' + leer(carpeta / 'ficha.css') + '\n' + CAPA_CSS), ('<!--__ORIGINAL__-->', original)):
        html = cambia(html, a, b)
    js = ['/*__ECHARTS__*/', *guiones, AJS + '\nwindow.INICIAL=/*__INICIAL__*/null;', leer(carpeta / 'ficha.js'), CAPA_JS]
    html = html.replace('</body></html>', '\n'.join(f"<script>{x if x.startswith('/*__E') else seguro(x)}</script>" for x in js) + '\n</body></html>')
    assert not re.findall(r'<(?:script|link|img)[^>]+(?:src|href)="(?!data:)[^"]*', html), titulo
    return html

def carga(ruta):
    s = importlib.util.spec_from_file_location('tema_' + ruta.parent.name, ruta); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

temas = {r.parent.name: (carga(r), r.parent) for r in sorted(TG.glob('temas/*/preparar.py')) if not r.parent.name.startswith('_')}
temas |= {r.parent.name: (carga(r), r.parent) for r in sorted((C / 'temas').glob('*/preparar.py')) if not r.parent.name.startswith('_')}

# 2. el tablero de la v10 con los temas rehechos
t = leer(C / 'base/tablero_global_v10.html'); v10 = t
bloques = []
for k, (m, carpeta) in temas.items():
    assert f"['{m.TITULO}'," in t or f"[ACT," in t, k
    p = m.preparar(REPO)
    bloques.append(f'<script type="text/plain" id="tema-{k}">{K.empaca(pagina_tema(m.TITULO, carpeta, p["html"], p["guiones"], p.get("css", "")))}</script>')
viejos = re.findall(r'<script type="text/plain" id="tema-(?!echarts)[a-z_]+">.*?</script>\n?', t, re.S)
assert len(viejos) == 2, len(viejos)
t = t.replace(viejos[1], '').replace(viejos[0], '\n'.join(bloques) + '\n')
ext = re.search(r"const EXT=(\{[^}]*\})", t)
t = t.replace(ext[0], 'const EXT=' + json.dumps({m.TITULO: k for k, (m, _) in temas.items()}, ensure_ascii=False), 1)
t = cambia(t, "let s=pone(h,'/*__FUENTES__*/'", "i.g11=GRP[grupoDe(t)];let s=pone(h,'/*__FUENTES__*/'")
t = cambia(t, '<title>Bolívar en Cifras (prototipo v10)</title>', '<title>Bolívar en Cifras (prototipo v11)</title>')
t = cambia(t, 'armaMapa();para();dibuja();if(document.fonts)', '/* ===== v11 ===== */\n' + leer(C / 'afuera11.js') + '\narmaMapa();para();dibuja();if(document.fonts)')
for pat in (r'\nconst D=.*?\n', r'\nconst INICIO=.*?\n', r'<script type="text/plain" id="tema-echarts">.*?</script>'):
    a, b = re.search(pat, v10, re.S)[0], re.search(pat, t, re.S)[0]; assert a == b and len(a) > 500, pat
f = SALIDA; f.write_text(t, encoding='utf-8', newline='\n')
print(f, round(f.stat().st_size / 1048576, 1), 'MB · temas en marco:', ', '.join(m.TITULO for m, _ in temas.values()), '· datos de Mercado laboral e inicio idénticos a la v10')
