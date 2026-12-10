"""Prototipo web de la página MERCADO LABORAL: lee los CSV del pipeline (CSV_Indicadores/Desempleo)
y genera un HTML autónomo. Todo lo que muestra sale de los CSV; si el pipeline agrega un año o un
departamento, basta volver a correr este script.

Además calcula las verificaciones de conexión entre tablas (suma por actividad/educación contra
ocupados, tasas recalculadas, hombres+mujeres, llaves contra dim_territorio) y las incrusta para
mostrarlas en la pestaña «Verificación» de la página.
"""
import json, pathlib
import pandas as pd

BASE = pathlib.Path(r'G:\Mi unidad\Sistema Marcela\Proyectos\Bolivar en cifras')
HERE = pathlib.Path(__file__).parent
GEO = HERE / 'geo' / 'colombia_dptos.geojson'
CSV = BASE / 'CSV_Indicadores'


def rd(f):
    return pd.read_csv(CSV / f, sep=';', decimal=',', dtype={'cod_divipola': str}, encoding='utf-8-sig')


to, td, tg = rd('Desempleo/fact_to.csv'), rd('Desempleo/fact_td.csv'), rd('Desempleo/fact_tgp.csv')
act, edu, ing = rd('Desempleo/fact_ocu_act.csv'), rd('Desempleo/fact_ocu_edu.csv'), rd('Desempleo/fact_ocu_ing.csv')
actn, sect, edun = rd('Desempleo/act_mercado.csv'), rd('Desempleo/sect_mercado.csv'), rd('Desempleo/edu_mercado.csv')
terr = rd('_dimensiones/dim_territorio.csv')

K = ['cod_divipola', 'id_año']
m = to.merge(td, on=K, suffixes=('', '_td')).merge(tg, on=K, suffixes=('', '_tg'))

# ---- verificaciones de conexión (por departamento-año) ----
oa = act.groupby(K).OCU_Expandida.sum().rename('suma_act')
oe = edu.groupby(K).OCU_Expandida.sum().rename('suma_edu')
v = m.set_index(K).join(oa).join(oe)
chk = pd.DataFrame(index=v.index)
chk['act'] = (v.suma_act / v.Total_OCU - 1) * 100            # % de diferencia
chk['edu'] = (v.suma_edu / v.Total_OCU - 1) * 100
chk['hm'] = v.Hombres_OCU + v.Mujeres_OCU - v.Total_OCU        # personas
chk['pet'] = v.Total_PET - v.Total_PET_tg                      # PET en TO vs TGP
chk['ft'] = v.Total_FT - v.Total_FT_tg                         # FT en TD vs TGP
chk['to'] = v.Total_OCU / v.Total_PET * 100 - v.TO_Total       # tasa recalculada - publicada (pp)
chk['td'] = v.Total_Desocupados / v.Total_FT * 100 - v.Tasa_Desocupacion_total
chk['tgp'] = v.Total_FT / v.Total_PET * 100 - v.TGP_total
chk['ffm'] = v.Total_PET - v.Total_FT - v.Total_FFT            # PET = FT + FFT
rows_chk = [[c, int(a)] + [None if pd.isna(x) else round(float(x), 6) for x in r]
            for (c, a), r in zip(chk.index, chk.itertuples(index=False))]

# ---- ingreso ligado a la ocupación (1:1 por departamento-año-actividad) ----
ai = act.merge(ing, on=K + ['ACT_id', 'sect_id'], how='outer', indicator=True)
unidos = int((ai._merge == 'both').sum())
huerfanos = int((ai._merge != 'both').sum())
ai = ai[ai._merge == 'both']
act_rows = [[r.cod_divipola, int(r.id_año), int(r.ACT_id), int(r.sect_id), round(float(r.OCU_Expandida), 2), round(float(r.INGRESO_PROMEDIO), 0)]
            for r in ai.itertuples()]
edu_rows = [[r.cod_divipola, int(r.id_año), int(r.edu_id), round(float(r.OCU_Expandida), 2)] for r in edu.itertuples()]

cols = ['Total_PET', 'Hombres_PET', 'Mujeres_PET', 'Total_FT', 'Hombres_FT', 'Mujeres_FT', 'Total_FFT', 'Hombres_FFT', 'Mujeres_FFT',
        'Total_OCU', 'Hombres_OCU', 'Mujeres_OCU', 'Total_Desocupados', 'Hombres.D', 'Mujeres.D',
        'TO_Total', 'TO_H', 'TO_M', 'Tasa_Desocupacion_total', 'Tasa_Desocupacion_H', 'Tasa_Desocupacion_M', 'TGP_total', 'TGP_H', 'TGP_M']
key = ['PET', 'PET_H', 'PET_M', 'FT', 'FT_H', 'FT_M', 'FFT', 'FFT_H', 'FFT_M', 'OCU', 'OCU_H', 'OCU_M', 'D', 'D_H', 'D_M',
       'TO', 'TO_H', 'TO_M', 'TD', 'TD_H', 'TD_M', 'TGP', 'TGP_H', 'TGP_M']
tasas = [dict(c=r['cod_divipola'], a=int(r['id_año']), **{k: round(float(r[c]), 4) for k, c in zip(key, cols)}) for _, r in m.iterrows()]

cods = sorted(m.cod_divipola.unique())
t = terr.set_index('cod_divipola')
terr_js = {c: dict(n=t.loc[c, 'nombre'], car=int(t.loc[c, 'es_caribe']), bol=int(t.loc[c, 'es_bolivar'])) for c in cods}

sect_names = {int(r.sect_id): (r.Sector if isinstance(r.Sector, str) else None) for r in sect.itertuples()}  # None -> «(En blanco)», como en Power BI
act_names = {int(i): (n if isinstance(n, str) else 'Sin clasificar') for i, n in zip(actn.ACT_id, actn['Nombre división'])}
edu_names = {int(r.edu_id): r.Nivel_Educativo_Agrupado for r in edun.itertuples()}

g = json.load(open(GEO, encoding='utf-8'))
nombres = {c: terr_js[c]['n'] for c in cods}
g['features'] = [dict(type='Feature', properties={'cod': f['properties']['DPTO'], 'name': nombres[f['properties']['DPTO']]}, geometry=f['geometry'])
                 for f in g['features'] if f['properties']['DPTO'] in cods]
sin_poligono = sorted(set(cods) - {f['properties']['cod'] for f in g['features']})


def simplify(coords, step=3):
    if isinstance(coords[0], (int, float)):
        return [round(coords[0], 3), round(coords[1], 3)]
    if isinstance(coords[0][0], (int, float)):
        pts = coords[::step]
        if pts[-1] != coords[-1]:
            pts.append(coords[-1])
        return [simplify(p) for p in pts]
    return [simplify(c, step) for c in coords]


for f in g['features']:
    f['geometry']['coordinates'] = simplify(f['geometry']['coordinates'])

cob = {k: sorted(d.cod_divipola.unique()) for k, d in [('act', act), ('edu', edu), ('ing', ing)]}
meta = dict(
    archivos={f: int(len(d)) for f, d in [('fact_to', to), ('fact_td', td), ('fact_tgp', tg), ('fact_ocu_act', act), ('fact_ocu_edu', edu), ('fact_ocu_ing', ing)]},
    anos=sorted(int(a) for a in m['id_año'].unique()),
    sin_desglose=sorted(set(cods) - set(cob['act'])),
    sin_poligono=sin_poligono,
    sin_dim=sorted(set(cods) - set(terr.cod_divipola)),
    union_act_ing=unidos, huerfanos_act_ing=huerfanos,
    act_ids_sin_nombre=sorted(int(i) for i in set(act.ACT_id) - set(act_names)),
    edu_ids_sin_nombre=sorted(int(i) for i in set(edu.edu_id) - set(edu_names)),
    ult_mod=pd.Timestamp(max((CSV / 'Desempleo' / f).stat().st_mtime for f in ['fact_to.csv', 'fact_ocu_act.csv']), unit='s').strftime('%Y-%m-%d'),
)
payload = dict(tasas=tasas, act=act_rows, edu=edu_rows, terr=terr_js, sect=sect_names, actn=act_names, edun=edu_names,
               chk=rows_chk, meta=meta)
import base64, io
from PIL import Image

# Imágenes extraídas del .pbix (Report/StaticResources/RegisteredResources) a Prototipo_web/assets.
# Se reducen e incrustan para que el HTML siga siendo un solo archivo.
IMG = {  # token: (archivo, ancho máx., formato)
    'bg': ('BG_0425896766698263984.png', 1920, 'JPEG'), 'side': ('Recurso_24099917810711091.png', 700, 'JPEG'),
    'logo': ('Logo_BeC20272959890748976.png', 700, 'PNG'), 'demo': ('Demograf_a28037483480493.png', 128, 'PNG'),
    'costo': ('Costo37506904077631076.png', 128, 'PNG'), 'fin': ('Finanzas06810874801077982.png', 128, 'PNG'),
    'eco': ('Econom_a8652679661367704.png', 128, 'PNG'), 'pob': ('Pobreza832847180208956.png', 128, 'PNG'),
    'merc': ('Mercado48779542766498707.png', 128, 'PNG'), 'mercl': ('Mercado_L720857071284469.png', 128, 'PNG'),
    'constr': ('Construcci_n5741629993782308.png', 128, 'PNG'), 'hombre': ('empresario6015241041662795.png', 256, 'PNG'),
    'mujer': ('mujer47030748433460867.png', 256, 'PNG')}


def data_uri(archivo, ancho, fmt):
    im = Image.open(HERE / 'assets' / archivo)
    im.thumbnail((ancho, ancho * 4))
    buf = io.BytesIO()
    if fmt == 'JPEG':
        im.convert('RGB').save(buf, 'JPEG', quality=82)
    else:
        im.save(buf, 'PNG', optimize=True)
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(buf.getvalue()).decode()


html = (HERE / 'plantilla_mercado_laboral.html').read_text(encoding='utf-8')
for tok, spec in IMG.items():
    html = html.replace('{{img:%s}}' % tok, data_uri(*spec))
html = html.replace('/*__DATA__*/null', json.dumps(payload, ensure_ascii=False, separators=(',', ':')))
(HERE / 'mercado_laboral.html').write_text(html, encoding='utf-8')
print('ok', len(html) // 1024, 'KB', len(tasas), 'tasas', len(act_rows), 'act', len(edu_rows), 'edu', cods)
print('sin desglose:', meta['sin_desglose'], '| sin poligono:', sin_poligono, '| huérfanos act-ing:', huerfanos)

