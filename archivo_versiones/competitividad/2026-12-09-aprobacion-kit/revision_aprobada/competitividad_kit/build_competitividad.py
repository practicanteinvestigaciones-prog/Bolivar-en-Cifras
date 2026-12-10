"""Página web de COMPETITIVIDAD: lee los CSV de CSV_Indicadores/Competitividad y genera un HTML autónomo.

Pestañas: Índice Departamental (IDC, 33 territorios), Índice de Ciudades (ICC, 44 ciudades) y, cuando haya datos,
Competitividad Turística. El script NO modifica ningún CSV: solo lee y escribe `competitividad.html`.

Rutas (se pueden cambiar con variables de entorno):
  BEC_PROCESADO  carpeta CSV_Indicadores (por defecto, la del proyecto)
  BEC_SALIDA     carpeta donde se escribe `competitividad.html` (por defecto, la de este script)
"""
import json, os, pathlib, sys
import pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit_tableros_revision import integrar

AQUI = pathlib.Path(__file__).resolve().parent
PROC = pathlib.Path(os.environ.get('BEC_PROCESADO', AQUI.parent / 'CSV_Indicadores'))
COMP = PROC / 'Competitividad'
SALIDA = pathlib.Path(os.environ.get('BEC_SALIDA', AQUI))
GEO = AQUI / 'geo' / 'mgn2024_departamentos_simplificado.geo.json'
PLANTILLA = AQUI / 'plantilla_competitividad.html'
CARIBE = ['08', '13', '20', '23', '44', '47', '70', '88']


def leer(nombre, dtype=None):
    return pd.read_csv(COMP / nombre, sep=';', decimal=',', dtype=dtype or {'cod_divipola': str}, encoding='utf-8-sig')


def num(v, d=3):
    return None if pd.isna(v) else round(float(v), d)


def cifras(v):
    """Valor original con 4 cifras significativas (basta para mostrarlo y achica el archivo)."""
    if pd.isna(v):
        return None
    v = float(v)
    return round(v, 4) if abs(v) < 100 else round(v, 1) if abs(v) < 10000 else round(v)


dim = pd.read_csv(PROC / '_dimensiones' / 'dim_territorio.csv', sep=';', dtype=str)
NOM = dict(zip(dim.cod_divipola, dim.nombre))
chequeos = {}


def indice(clave):
    cat = leer(f'catalogo_{clave}.csv', dtype=str).fillna('')
    f = leer(f'fact_{clave}.csv')
    anios = sorted(int(a) for a in f['id_año'].unique())
    terr = sorted(f['cod_divipola'].unique())
    ic, it, iy = ({c: i for i, c in enumerate(v)} for v in (cat['codigo'], terr, anios))
    rows = [[it[r.cod_divipola], iy[int(r.id_año)], ic[r.codigo], num(r.puntaje), None if pd.isna(r.ranking) else int(r.ranking), cifras(r.valor_original)]
            for r in f.itertuples(index=False)]
    chequeos[f'{clave}_filas'] = len(rows)
    return dict(anios=anios, terr=terr, n=len(terr),
                cat=[[r.codigo, r.nivel, r.nombre, r.cod_pilar, r.cod_subpilar, r.factor, r.inversa, r.periodo, r.definicion] for r in cat.itertuples()],
                rows=rows)


idc, icc = indice('idc'), indice('icc')
ciu = leer('ciudades_icc.csv')
icc['ciudades'] = {r.cod_divipola: [r.municipio, r.departamento, int(r.es_caribe)] for r in ciu.itertuples()}
bas = leer('datos_basicos_idc.csv')
idc['basicos'] = {r.cod_divipola: dict(region=r.region, pib_pc=num(r.pib_per_capita, 0), pib_pc_a=int(r.pib_per_capita_año),
                                        poblacion=num(r.poblacion, 0), poblacion_a=int(r.poblacion_año)) for r in bas.itertuples()}
geo = json.loads(GEO.read_text(encoding='utf-8'))
cods_geo = {f['properties']['DPTO'] for f in geo['features']}
chequeos['geo_igual_idc'] = cods_geo == set(idc['terr'])
D = dict(idc=idc, icc=icc, caribe=CARIBE, nom={c: NOM.get(c, c) for c in idc['terr']}, geo=geo, chequeos=chequeos)
html = PLANTILLA.read_text(encoding='utf-8').replace('/*__DATA__*/null', json.dumps(D, ensure_ascii=False, separators=(',', ':')))
SALIDA.mkdir(parents=True, exist_ok=True)
(SALIDA / 'competitividad.html').write_text(html, encoding='utf-8')
integrar(SALIDA / 'competitividad.html')
print(json.dumps(chequeos, ensure_ascii=False))
print('ok', round(len(html.encode()) / 1024), 'KB')
