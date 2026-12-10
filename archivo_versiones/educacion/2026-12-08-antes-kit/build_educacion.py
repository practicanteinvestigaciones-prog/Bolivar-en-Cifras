"""Tablero web de EDUCACIÓN: lee los CSV depurados del pipeline (CSV_Indicadores/Educación) y genera un HTML autónomo,
con el mismo estilo que Pobreza y calidad de vida, Comercio Exterior y Mercado Laboral v3.

Entidades: Colombia + 8 departamentos (Caribe continental y San Andrés) + 46 municipios de Bolívar (en ese orden).
Una sola matriz por serie: D.S['indicador|sector|desglose'][entidad][año - 2015].
  - Tasas: en porcentaje (valor x 100). Conteos (matrícula, sedes, bachilleres): numerador.
  - Para matrícula y sedes el sector «Total» sale del denominador que trae el SINEB.
  - Saber 11 ('sb|prueba|sector|semestre') y planteles por categoría ('pl|categoría|sector') solo existen por departamento.
D.G: matrícula por grado (prejardín a once) x sector oficial/contratada/privada, SIMAT. D.Z: sedes por sector y zona.
"""
import json, pathlib, re
import pandas as pd

BASE = pathlib.Path(r'G:\Mi unidad\Sistema Marcela\Proyectos\Bolivar en cifras')
HERE = pathlib.Path(__file__).parent
CSV = BASE / 'CSV_Indicadores'
EDU = CSV / 'Educación'
Y0, Y1 = 2015, 2025
NY = Y1 - Y0 + 1

rd = lambda f: pd.read_csv(EDU / f, sep=';', decimal=',', encoding='utf-8-sig')
gd, gm = rd('fact_educacion_sineb_departamento.csv'), rd('fact_educacion_sineb_municipio.csv')
sb, pl = rd('fact_saber11_departamento.csv'), rd('fact_saber11_planteles_departamento.csv')
mat_d, mat_m = rd('matricula_Edu.csv'), rd('matricula_municipal_Edu.csv')
sed_d, sed_m = rd('sedes_Edu.csv'), rd('sedes_municipal_Edu.csv')
terr = pd.read_csv(CSV / '_dimensiones/dim_territorio.csv', sep=';', encoding='utf-8-sig').set_index('cod_divipola')
terr.index = terr.index.astype(str)

# ---------- entidades ----------
dept = sorted(set(gd.cod_divipola) - {0}, key=lambda c: terr.loc[str(c), 'nombre'])
muni = sorted(set(gm.cod_divipola), key=lambda c: terr.loc[str(c), 'nombre'])
assert len(dept) == 8 and len(muni) == 46, (len(dept), len(muni))
CORTO = {88: 'San Andrés'}
ents = [dict(c=0, n='Colombia', t='d')] + [dict(c=int(c), n=CORTO.get(int(c), terr.loc[str(c), 'nombre']), t='d') for c in dept] + \
       [dict(c=int(c), n=terr.loc[str(c), 'nombre'], t='m') for c in muni]
ROW = {e['c']: i for i, e in enumerate(ents)}
NE = len(ents)
ND = 1 + len(dept)
BOL = ROW[13]


def put(S, key, cod, year, val):
    if pd.isna(val):
        return
    if key not in S:
        S[key] = [[None] * NY for _ in range(NE)]
    S[key][ROW[int(cod)]][int(year) - Y0] = val


S = {}
# ---------- SINEB ----------
CUENTA = {'matricula_todos_los_grados', 'sedes', 'bachilleres'}
for df in (gd, gm):
    for r in df.itertuples(index=False):
        if not (Y0 <= r.id_año <= Y1) or int(r.cod_divipola) not in ROW:
            continue
        key = f'{r.indicador}|{r.sector}|{r.desglose}'
        if r.indicador in CUENTA:
            put(S, key, r.cod_divipola, r.id_año, r.numerador)
            if r.indicador != 'bachilleres' and r.sector in ('Oficial', 'No oficial'):
                put(S, f'{r.indicador}|Total|{r.desglose}', r.cod_divipola, r.id_año, r.denominador)   # el denominador es el total de todos los sectores
        else:
            put(S, key, r.cod_divipola, r.id_año, None if pd.isna(r.valor) else round(float(r.valor) * 100, 3))
# ---------- Saber 11 y planteles ----------
for r in sb.itertuples(index=False):
    put(S, f'sb|{r.prueba}|{r.sector}|{int(r.semestre)}', r.cod_divipola, r.id_año, float(r.puntaje))
for r in pl.itertuples(index=False):
    put(S, f'pl|{r.categoria}|{r.sector}', r.cod_divipola, r.id_año, None if pd.isna(r.valor) else round(float(r.valor) * 100, 2))
# ---------- matrícula por grado y sedes por zona ----------
GR = ['Prejardín', 'Jardín', 'Transición', 'Primero', 'Segundo', 'Tercero', 'Cuarto', 'Quinto', 'Sexto', 'Septimo', 'Octavo', 'Noveno', 'Decimo', 'Once']
GRN = ['Prejardín', 'Jardín', 'Transición', '1.º', '2.º', '3.º', '4.º', '5.º', '6.º', '7.º', '8.º', '9.º', '10.º', '11.º']
G = [[None] * NY for _ in range(NE)]
for df in (mat_d, mat_m):
    for (c, y), t in df.groupby(['cod_divipola', 'id_año']):
        if int(c) not in ROW or not (Y0 <= y <= Y1):
            continue
        t = t.set_index('GRADO').reindex(GR)
        G[ROW[int(c)]][y - Y0] = [None if pd.isna(v) else int(v) for v in t[['Oficial', 'Contratada', 'Privada']].values.ravel()]
ZN = ['Oficial Urbana', 'Oficial Rural', 'No oficial Urbana', 'No oficial Rural']
Z = [[None] * NY for _ in range(NE)]
for df in (sed_d, sed_m):
    for (c, y), t in df.groupby(['cod_divipola', 'id_año']):
        if int(c) not in ROW or not (Y0 <= y <= Y1):
            continue
        t = t.set_index('Sector Zona')['SEDES']
        Z[ROW[int(c)]][y - Y0] = [int(t.get(k, 0)) for k in ZN]

# ---------- comprobaciones de coherencia ----------
mun_rows = [ROW[c] for c in map(int, muni)]
for ind in ('matricula_todos_los_grados', 'sedes'):
    for y in range(Y0, Y1 + 1):
        a = S[f'{ind}|Total|Total']
        suma = sum(a[r][y - Y0] or 0 for r in mun_rows)
        assert suma == a[BOL][y - Y0], (ind, y, suma, a[BOL][y - Y0])        # los 46 municipios suman Bolívar
for k in ('cobertura_neta|Total|Total', 'cobertura_bruta|Total|Total', 'desercion|Total|Total'):
    vals = [v for fila in S[k] for v in fila if v is not None]
    assert 0 <= min(vals) and max(vals) < 200, k
print('coherencia ok | series', len(S), '| entidades', NE)

payload = dict(y0=Y0, y1=Y1, ents=ents, nd=ND, bol=BOL, S=S, GR=GRN, G=G, Z=Z)
geo = json.loads((HERE / 'geo/bolivar_municipios.geojson').read_text(encoding='utf-8'))
assert len(geo['features']) == 46
tpl = (HERE / 'plantilla_educacion.html').read_text(encoding='utf-8')
css = re.search(r'<style>\n(.*?)</style>', (HERE / 'plantilla_pobreza_servicios.html').read_text(encoding='utf-8'), re.S).group(1)
html = tpl.replace('/*__CSS__*/', css).replace('/*__DATA__*/null', json.dumps(payload, ensure_ascii=False, separators=(',', ':')))
html = html.replace('/*__GEO__*/null', json.dumps(geo, ensure_ascii=False, separators=(',', ':')))
(HERE / 'educacion.html').write_text(html, encoding='utf-8')
print('ok', len(html) // 1024, 'KB')
b = lambda k: S[k][BOL]
print('Bolívar cobertura neta', b('cobertura_neta|Total|Total'))
print('Bolívar matrícula total', b('matricula_todos_los_grados|Total|Total'))
