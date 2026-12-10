"""Tablero web de POBREZA Y CALIDAD DE VIDA (pobreza monetaria + servicios públicos): lee los CSV depurados del pipeline
(CSV_Indicadores/Pobreza) y genera un HTML autónomo, con el mismo estilo de Comercio Exterior y Mercado Laboral v3.

Fact_ind_pobreza.csv (sep ';', decimal ','): cod_divipola, id_año, valor_pobreza, id_variable. Los id_variable son fijos (1-20):
  1 incidencia pobreza (%), 2 pobreza extrema (%), 3 personas pobres (miles), 4 personas en pobreza extrema (miles), 5 Gini,
  6 ingreso per cápita de la unidad de gasto ($ corrientes), 7 línea de pobreza ($/persona/mes), 8 línea de pobreza extrema,
  9-12 incidencia por sexo (pobreza H, M; pobreza extrema H, M), 13 total de hogares (miles),
  14-18 hogares (miles) con energía, gas natural, acueducto, alcantarillado, recolección de basura, 19 teléfono fijo, 20 ningún servicio.
Territorios: 00 Colombia + 8 departamentos (Caribe continental y San Andrés). No hay municipios.
Pobreza: 2021-2025 (sexo 2023-2025). Servicios públicos: 2020-2025 (teléfono fijo y «ningún servicio» sin dato en 2024, el DANE no los publicó ese año).
"""
import json, pathlib
import pandas as pd

BASE = pathlib.Path(r'G:\Mi unidad\Sistema Marcela\Proyectos\Bolivar en cifras')
HERE = pathlib.Path(__file__).parent
CSV = BASE / 'CSV_Indicadores'

f = pd.read_csv(CSV / 'Pobreza/Fact_ind_pobreza.csv', sep=';', decimal=',', dtype={'cod_divipola': str}, encoding='utf-8-sig')
v = pd.read_csv(CSV / 'Pobreza/Variable_ind_pobreza.csv', encoding='utf-8-sig').set_index('id_variable')['variable_name']
terr = pd.read_csv(CSV / '_dimensiones/dim_territorio.csv', sep=';', dtype={'cod_divipola': str}, encoding='utf-8-sig').set_index('cod_divipola')

CORTO = {'88': 'San Andrés'}
cods = [c for c in sorted(f.cod_divipola.unique(), key=lambda c: terr.loc[c, 'nombre']) if c != '00']
ents = cods + ['00']                       # los 8 departamentos y, al final, Colombia
nombres = [CORTO.get(c, terr.loc[c, 'nombre']) if c != '00' else 'Colombia' for c in ents]
anos = list(range(2020, 2026))             # eje común; cada indicador trae null donde no hay dato
assert set(f.id_año.unique()) <= set(anos)

# ---------- comprobaciones de coherencia de la fuente ----------
piv = f.pivot_table(index=['cod_divipola', 'id_año'], columns='id_variable', values='valor_pobreza')
inc = piv[[1, 2]].dropna()
assert ((inc >= 0) & (inc <= 100)).all().all(), 'incidencia fuera de 0-100'
assert (piv[1].dropna() >= piv[2].reindex(piv[1].dropna().index)).all(), 'pobreza extrema > pobreza total'
srv = piv[[13, 14, 15, 16, 17, 18]].dropna()
exceso = (srv[[14, 15, 16, 17, 18]].sub(srv[13], axis=0) > 1).any(axis=1)   # tolerancia de 1 mil por redondeo
assert not exceso.any(), 'hogares con servicio > total de hogares'
print('coherencia ok | filas', len(f))

# ---------- matriz entidad x año por variable ----------
P = {}
for vid in range(1, 21):
    sub = f[f.id_variable == vid]
    m = sub.pivot(index='cod_divipola', columns='id_año', values='valor_pobreza').reindex(index=ents, columns=anos)
    P[vid] = [[None if pd.isna(x) else round(float(x), 4) for x in row] for row in m.values.tolist()]

def rango(vids):
    ys = sorted(int(y) for y in f[f.id_variable.isin(vids)].id_año.unique())
    return [ys[0], ys[-1]]


anosP, anosS = rango(range(1, 9)), rango(range(13, 19))
sin_tel = [y for y in range(anosS[0], anosS[1] + 1) if f[(f.id_variable.isin([19, 20])) & (f.id_año == y)].empty]
nota_per = (f' Con un año de pobreza posterior a {anosS[1]}, la sección de servicios muestra {anosS[1]}, el último dato disponible.' if anosP[1] > anosS[1] else '')
nota_tel = ('Teléfono fijo y «ningún servicio» no están en la base para ' + ', '.join(map(str, sin_tel)) + '; se muestran como «sin dato».') if sin_tel else ''
# servicios por área: A['entidad|año|área|variable'] = [hogares (miles), total hogares, cve]
ar = pd.read_csv(CSV / 'Pobreza/Fact_servicios_area.csv', sep=';', decimal=',', dtype={'cod_divipola': str}, encoding='utf-8-sig')
num = lambda x: None if pd.isna(x) else round(float(x), 2)
A = {f'{ents.index(r.cod_divipola)}|{r.id_año}|{r.area}|{r.id_variable}': [num(r.hogares), num(r.total_hogares), num(r.cve)]
     for r in ar.itertuples(index=False) if r.area != 'Total' and r.cod_divipola in ents}
# déficit habitacional: H['entidad|año|área|tipo|componente'] = [hogares (miles), %, cve]
dh = pd.read_csv(CSV / 'Pobreza/Fact_deficit_habitacional.csv', sep=';', decimal=',', dtype={'cod_divipola': str}, encoding='utf-8-sig')
H = {f'{ents.index(r.cod_divipola)}|{r.id_año}|{r.area}|{r.tipo}|{"" if pd.isna(r.componente) else r.componente}': [num(r.hogares), num(r.porcentaje), num(r.cve)]
     for r in dh.itertuples(index=False) if r.cod_divipola in ents}
payload = dict(anos=anos, anosP=anosP, anosS=anosS, ents=[dict(c=c, n=n) for c, n in zip(ents, nombres)], col=len(ents) - 1,
               bol=ents.index('13'), A=A, H=H, nombres_var={int(k): s for k, s in v.items()}, P=P)
html = (HERE / 'plantilla_pobreza_servicios.html').read_text(encoding='utf-8')
html = html.replace('/*__DATA__*/null', json.dumps(payload, ensure_ascii=False, separators=(',', ':')))
for k, val in {'__SY0__': anosS[0], '__SY1__': anosS[1], '__NOTA_PERIODOS__': nota_per, '__NOTA_TEL__': nota_tel}.items():
    html = html.replace(k, str(val))
print('periodos: pobreza', anosP, '| servicios', anosS, '| sin teléfono/ninguno:', sin_tel)
(HERE / 'pobreza_servicios.html').write_text(html, encoding='utf-8')
print('ok', len(html) // 1024, 'KB | territorios', nombres)
for vid in (1, 5, 6, 7, 10, 16, 17):
    print(vid, v[vid][:45], '| Bolívar', P[vid][ents.index('13')])
