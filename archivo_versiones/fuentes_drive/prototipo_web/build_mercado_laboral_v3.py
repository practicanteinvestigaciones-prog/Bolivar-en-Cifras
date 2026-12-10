"""Prototipo web de MERCADO LABORAL (v3, diseño nuevo, no réplica del .pbix): lee los cubos del pipeline
(CSV_Indicadores/Desempleo) y genera un HTML autónomo.

Cubo A: depto × año × sexo × nivel educativo -> PET, FT, OCU, DES, FFT, ING_SUMA, OCU_ING_VALIDO
Cubo B: depto × año × sexo × nivel educativo × sector × rama -> OCU, ING_SUMA, OCU_ING_VALIDO (solo ocupados)
El sector sale de ACT_id (88 divisiones) agrupado con el mapa de fact_ocu_act, igual que el tablero.
La rama (segmentador) son las 13 ramas CIIU 4 A.C. del DANE; una rama puede repartirse en dos sectores.
Ingreso = ING_SUMA / OCU_ING_VALIDO (ponderado, solo quienes reportan; decisión de Marcela, 20 oct 2026).
"""
import json, pathlib
import pandas as pd

BASE = pathlib.Path(r'G:\Mi unidad\Sistema Marcela\Proyectos\Bolivar en cifras')
HERE = pathlib.Path(__file__).parent
CSV = BASE / 'CSV_Indicadores'


def rd(f):
    return pd.read_csv(CSV / f, sep=';', decimal=',', dtype={'cod_divipola': str}, encoding='utf-8-sig')


CA, CB = rd('Desempleo/fact_mercado_edu.csv'), rd('Desempleo/fact_mercado_act.csv')
oact, sect, edun = rd('Desempleo/fact_ocu_act.csv'), rd('Desempleo/sect_mercado.csv'), rd('Desempleo/edu_mercado.csv')
terr = rd('_dimensiones/dim_territorio.csv').set_index('cod_divipola')

# ACT_id -> sect_id (único por actividad; las que no estén en las tablas antiguas quedan «sin clasificar» = 1)
assert (oact.groupby('ACT_id').sect_id.nunique() == 1).all()
act_sect = oact.drop_duplicates('ACT_id').set_index('ACT_id').sect_id.astype(int).to_dict()
CB['sect'] = CB.ACT_id.map(act_sect).fillna(1).astype(int)

# ACT_id (88 divisiones) -> 13 ramas de actividad CIIU 4 A.C. que publica el DANE (anexo departamental GEIH).
# La agrupación reproduce el anexo del DANE (validar_mercado_laboral_dane.py). ACT_id 1 = «No informa» (rama 0).
RAMAS = [
    ('Agricultura, ganadería, caza, silvicultura y pesca', [2, 3, 4]),
    ('Explotación de minas y canteras', [5, 6, 7, 8, 9]),
    ('Industrias manufactureras', list(range(10, 33))),
    ('Suministro de electricidad, gas, agua y gestión de desechos', [33, 34, 35, 36, 87]),
    ('Construcción', [37, 38, 39]),
    ('Comercio y reparación de vehículos', [40, 41, 42]),
    ('Alojamiento y servicios de comida', [48, 49]),
    ('Transporte y almacenamiento', [43, 44, 45, 46, 47]),
    ('Información y comunicaciones', [50, 51, 52, 53, 54, 55]),
    ('Actividades financieras y de seguros', [56, 57, 58]),
    ('Actividades inmobiliarias', [59]),
    ('Actividades profesionales, científicas, técnicas y de servicios administrativos', list(range(60, 73))),
    ('Administración pública y defensa, educación y atención de la salud humana', [73, 74, 75, 76, 77]),
    ('Actividades artísticas, entretenimiento, recreación y otras actividades de servicios', [78, 79, 80, 81, 82, 83, 84, 85, 86, 88]),
]
act_rama = {a: i + 1 for i, (_, ids) in enumerate(RAMAS) for a in ids}
assert sorted(act_rama) == [a for a in range(2, 89)], 'las ramas deben cubrir las divisiones 2-88 sin repetir'
CB['rama'] = CB.ACT_id.map(act_rama).fillna(0).astype(int)
CBs = CB.groupby(['cod_divipola', 'id_año', 'sexo', 'edu_id', 'sect', 'rama'], as_index=False)[['OCU', 'ING_SUMA', 'OCU_ING_VALIDO']].sum()

deps = sorted(CA.cod_divipola.unique(), key=lambda c: terr.loc[c, 'nombre'])
di = {c: i for i, c in enumerate(deps)}
anos = sorted(int(a) for a in CA['id_año'].unique())
sx = {'H': 0, 'M': 1}

# comprobaciones: los cubos cuadran entre sí
assert ((CA.PET - CA.FT - CA.FFT).abs() < 1).all(), 'PET != FT + FFT'
assert ((CA.FT - CA.OCU - CA.DES).abs() < 1).all(), 'FT != OCU + DES'
k = ['cod_divipola', 'id_año']
d = (CA.groupby(k).OCU.sum() - CBs.groupby(k).OCU.sum()).abs().max()
print('máx. diferencia OCU cubo A vs B (personas):', round(d, 3))

A = dict(d=[di[c] for c in CA.cod_divipola], y=(CA['id_año'] - anos[0]).tolist(), s=[sx[v] for v in CA.sexo], e=CA.edu_id.tolist(),
         pet=CA.PET.round().astype(int).tolist(), ft=CA.FT.round().astype(int).tolist(), ocu=CA.OCU.round().astype(int).tolist(),
         des=CA.DES.round().astype(int).tolist(), ffr=CA.FFT.round().astype(int).tolist(),
         ing=(CA.ING_SUMA / 1000).round().astype(int).tolist(), ingv=CA.OCU_ING_VALIDO.round().astype(int).tolist())
B = dict(d=[di[c] for c in CBs.cod_divipola], y=(CBs['id_año'] - anos[0]).tolist(), s=[sx[v] for v in CBs.sexo], e=CBs.edu_id.tolist(),
         t=CBs.sect.tolist(), r=CBs.rama.tolist(), ocu=CBs.OCU.round().astype(int).tolist(), ing=(CBs.ING_SUMA / 1000).round().astype(int).tolist(),
         ingv=CBs.OCU_ING_VALIDO.round().astype(int).tolist())

payload = dict(anio0=anos[0], anos=anos,
               deps=[dict(c=c, n=terr.loc[c, 'nombre'], car=int(terr.loc[c, 'es_caribe']), bol=int(c == '13')) for c in deps],
               edu={int(r.edu_id): r.Nivel_Educativo_Agrupado for r in edun.itertuples()},
               sect={int(r.sect_id): (r.Sector if isinstance(r.Sector, str) else 'Sin clasificar') for r in sect.itertuples()},
               rama={i + 1: n for i, (n, _) in enumerate(RAMAS)}, A=A, B=B)
html = (HERE / 'plantilla_mercado_laboral_v3.html').read_text(encoding='utf-8')
html = html.replace('/*__DATA__*/null', json.dumps(payload, ensure_ascii=False, separators=(',', ':')))
(HERE / 'mercado_laboral_v3.html').write_text(html, encoding='utf-8')
print('ok', len(html) // 1024, 'KB | A', len(CA), 'filas | B', len(CBs), 'filas | años', anos)
print('Caribe con datos:', [terr.loc[c, 'nombre'] for c in deps if terr.loc[c, 'es_caribe']], '| sin cubo (Bogotá):', '11' not in deps)
