"""Página web de INFLACIÓN Y PRECIOS: lee los CSV finales del dominio Inflación y genera un HTML autónomo.

Bloque A (precios):
  fact_IPC_anual.csv           variación anual del IPC (%) por ciudad y mes (22 ciudades + «Otras áreas urbanas»)
  fact_ipcgrupo.csv            variación anual (%) y contribución (puntos porcentuales) por división de gasto
  tabla_division_ipcgrupo.csv  nombre de cada división (llave Id_division)
  fact_cent_abast.csv          toneladas que llegan a Cartagena, Bazurto, por mes
  fact_pprom.csv               precio mayorista por kilo en Bazurto: promedio, mínimo, máximo
  tabla_articulo_pprom.csv     nombre de cada producto (llave Id_Articulo)
Bloque B (agropecuario):
  fact_asem.csv + tabla_culti_asem.csv   área sembrada / cosechada y producción por municipio y cultivo (EVA)
  fact_pecuario.csv + tabla_especie.csv  inventario pecuario por municipio y especie (ICA)

Todos: separador «;», decimal «,». Nombres de ciudad y municipio: _dimensiones/dim_territorio.csv.
No se cambia ninguna cifra. Lo único que se calcula:
  - ranking de ciudades por variación anual (sin «Otras áreas urbanas», que no es una ciudad);
  - en fact_asem, el total anual por municipio y cultivo SUMA área y producción (la fuente trae a veces un
    registro por semestre) y el rendimiento se recalcula = producción ÷ área cosechada. Nunca se suma ni
    promedia la columna «Rendimiento».
La carpeta de datos se busca sola o se pasa con la variable de entorno BEC_PROCESADO.
"""
import json
import os
import pathlib

import pandas as pd

AQUI = pathlib.Path(__file__).resolve().parent


def carpeta_procesado():
    if os.environ.get('BEC_PROCESADO'):
        return pathlib.Path(os.environ['BEC_PROCESADO'])
    local = AQUI.parents[2] / 'datos' / 'datos_procesados'
    if (local / 'costo_de_vida' / 'fact_IPC_anual.csv').is_file():
        return local
    for base in [AQUI, *AQUI.parents]:
        for sub in ('2_Datos/procesado', 'CSV_Indicadores', 'procesado'):
            if (base / sub / 'Inflación' / 'fact_IPC_anual.csv').exists():
                return base / sub
    raise SystemExit('No encuentro la carpeta Inflación; define BEC_PROCESADO')


def leer(p, dtype=None):
    return pd.read_csv(p, sep=';', decimal=',', dtype=dtype or {'cod_divipola': str}, encoding='utf-8-sig')


def nombre_division(n):
    """Nombre para mostrar: mayúscula inicial y el resto en minúscula, como los publica el DANE.
    La tabla de la fuente corta el de la división 10 («…conservación ordinaria del»); se completa con «hogar»."""
    n = ' '.join(str(n).split())
    if n.endswith(' del'):
        n += ' hogar'
    return n[:1].upper() + n[1:].lower()


def r1(x, n=2):
    return None if pd.isna(x) else round(float(x), n)


def main():
    proc = carpeta_procesado()
    inf = proc / ('costo_de_vida' if (proc / 'costo_de_vida').is_dir() else 'Inflación')
    dimensiones = proc / ('dimensiones' if (proc / 'dimensiones').is_dir() else '_dimensiones')
    terr = leer(dimensiones / 'dim_territorio.csv', dtype={'cod_divipola': str, 'cod_dpto': str})
    nombre = dict(zip(terr.cod_divipola, terr.nombre))
    nombre['99999'] = 'Otras áreas urbanas'

    # ---------- IPC ----------
    ipc = leer(inf / 'fact_IPC_anual.csv')
    grp = leer(inf / 'fact_ipcgrupo.csv', dtype={'cod_divipola': str, 'Código división': str})
    div = leer(inf / 'tabla_division_ipcgrupo.csv')
    a0 = int(ipc.id_año.min())
    ult = ipc[ipc.id_año == ipc.id_año.max()]
    yU, mU = int(ult.id_año.max()), int(ult.id_mes.max())
    nmes = (yU - a0) * 12 + mU
    k = lambda y, m: (int(y) - a0) * 12 + int(m) - 1
    ciudades = sorted(ipc.cod_divipola.unique(), key=lambda c: (c == '99999', nombre[c]))
    assert set(grp.cod_divipola) <= set(ciudades)
    serie = {c: [None] * nmes for c in ciudades}
    for r in ipc.itertuples(index=False):
        serie[r.cod_divipola][k(r.id_año, r.id_mes)] = r1(r[3])
    # código COICOP de cada división (dos dígitos, p. ej. 04 = Alojamiento…); las divisiones van en el orden oficial del DANE
    coicop = grp.dropna(subset=['Código división']).drop_duplicates('Id_division').set_index('Id_division')['Código división'].astype(str).str.zfill(8).str[:2].to_dict()
    assert grp.groupby('Id_division')['Código división'].nunique().max() == 1, 'una división con dos códigos COICOP'
    divs = div.assign(cod=div.Id_division.map(coicop)).sort_values(['cod', 'Id_division'])
    var = {c: {int(d): [None] * nmes for d in divs.Id_division} for c in ciudades}
    con = {c: {int(d): [None] * nmes for d in divs.Id_division} for c in ciudades}
    for r in grp.itertuples(index=False):
        i = k(r.id_año, r.id_mes)
        var[r.cod_divipola][int(r.Id_division)][i] = r1(r[4])
        con[r.cod_divipola][int(r.Id_division)][i] = r1(r[5])
    assert not grp.duplicated(['id_año', 'id_mes', 'cod_divipola', 'Id_division']).any()
    assert not ipc.duplicated(['id_año', 'id_mes', 'cod_divipola']).any()

    # ---------- Bazurto ----------
    ab = leer(inf / 'fact_cent_abast.csv')
    b0 = int(ab.id_año.min())
    abU = ab[ab.id_año == ab.id_año.max()]
    nab = (int(abU.id_año.max()) - b0) * 12 + int(abU.id_mes.max())
    abast = [None] * nab
    for r in ab.itertuples(index=False):
        abast[(int(r.id_año) - b0) * 12 + int(r.id_mes) - 1] = r1(r[2], 1)
    pp = leer(inf / 'fact_pprom.csv')
    art = leer(inf / 'tabla_articulo_pprom.csv')
    p0 = int(pp.id_año.min())
    ppU = pp[pp.id_año == pp.id_año.max()]
    npp = (int(ppU.id_año.max()) - p0) * 12 + int(ppU.id_mes.max())
    assert not pp.duplicated(['id_año', 'id_mes', 'Id_Articulo']).any()
    precios = {}
    for a, g in pp.groupby('Id_Articulo'):
        s = [[None] * npp for _ in range(3)]
        for r in g.itertuples(index=False):
            i = (int(r.id_año) - p0) * 12 + int(r.id_mes) - 1
            s[0][i], s[1][i], s[2][i] = int(r.PROMEDIO), int(r.MINIMO), int(r.MAXIMO)
        precios[int(a)] = s
    articulos = [[int(r.Id_Articulo), r.ARTICULO.strip()] for r in art.sort_values('ARTICULO').itertuples(index=False)
                 if int(r.Id_Articulo) in precios]

    # ---------- Bloque B ----------
    asem = leer(inf / 'fact_asem.csv')
    cult = leer(inf / 'tabla_culti_asem.csv')
    cols = {'sem': 'Área sembrada (ha)', 'cos': 'Área cosechada (ha)', 'prod': 'Producción (t)'}
    t = asem.groupby(['id_año', 'cod_divipola', 'Id_Cultivo'], as_index=False)[list(cols.values())].sum(min_count=1)
    t = t.merge(terr[['cod_divipola', 'cod_dpto']], on='cod_divipola', how='left')
    assert t.cod_dpto.notna().all(), 'municipio de fact_asem sin dim_territorio'
    grupo = asem.drop_duplicates('Id_Cultivo').set_index('Id_Cultivo')['Grupo cultivo'].to_dict()
    t = t.rename(columns={v: k for k, v in cols.items()})
    agro = [[int(r.id_año), r.cod_divipola, int(r.Id_Cultivo), r1(r.sem, 1), r1(r.cos, 1), r1(r.prod, 1)] for r in t.itertuples(index=False)]
    cultivos = {int(r.Id_Cultivo): [r.Cultivo.strip(), grupo.get(int(r.Id_Cultivo), '')] for r in cult.itertuples(index=False)}
    pec = leer(inf / 'fact_pecuario.csv')
    esp = leer(inf / 'tabla_especie.csv')
    assert not pec.duplicated(['id_año', 'cod_divipola', 'Id_especie']).any()
    pecuario = [[int(r.id_año), r.cod_divipola, int(r.Id_especie), int(r.TOTAL)] for r in pec.itertuples(index=False) if pd.notna(r.TOTAL)]
    especies = {int(r.Id_especie): r.Especie.strip() for r in esp.itertuples(index=False)}
    munis = sorted(set(t.cod_divipola) | set(pec.cod_divipola))
    deptos = sorted(set(c[:2] for c in munis))
    dnombre = terr[terr.nivel == 'Departamento'].set_index('cod_divipola')['nombre'].to_dict()

    # ---- chequeos internos para la ficha de trazabilidad (no cambian ninguna cifra) ----
    suma = grp.groupby(['id_año', 'id_mes', 'cod_divipola'])['Contribución Anual'].sum(min_count=1).rename('suma').reset_index()
    cmp_ = suma.merge(ipc, on=['id_año', 'id_mes', 'cod_divipola']).dropna()
    meta = dict(
        contrib_cotejadas=int(len(cmp_)), contrib_dif_max=round(float((cmp_['suma'] - cmp_.iloc[:, -1]).abs().max()), 3),
        div_vacias=int(grp['Variación Anual'].isna().sum()), minimo_cero=int((pp.MINIMO == 0).sum()),
        minimo_cero_productos=int(pp.loc[pp.MINIMO == 0, 'Id_Articulo'].nunique()),
        minimo_cero_anios=sorted(int(x) for x in pp.loc[pp.MINIMO == 0, 'id_año'].unique()),
        asem_repetidas=int(asem.duplicated(['id_año', 'cod_divipola', 'Id_Cultivo']).sum()),
        agro_anios=[int(asem.id_año.min()), int(asem.id_año.max())], pec_anios=[int(pec.id_año.min()), int(pec.id_año.max())],
        precios_meses=[p0, npp])
    ver = AQUI / 'verificacion_dane.json'
    if ver.exists():
        v = json.loads(ver.read_text(encoding='utf-8'))
        v['precios'].pop('detalle', None)
        meta['dane'] = v

    payload = dict(meta=meta, 
        a0=a0, ultimo=[yU, mU], ciudades=[[c, nombre[c]] for c in ciudades], ipc=[serie[c] for c in ciudades],
        divisiones=[[int(r.Id_division), nombre_division(r['División_name']), r.cod] for _, r in divs.iterrows()],
        var=[[var[c][int(d)] for d in divs.Id_division] for c in ciudades],
        con=[[con[c][int(d)] for d in divs.Id_division] for c in ciudades],
        b0=b0, abast=abast, p0=p0, articulos=articulos, precios={str(a): precios[a] for a, _ in articulos},
        agro=agro, cultivos={str(k): v for k, v in cultivos.items()}, pecuario=pecuario,
        especies={str(k): v for k, v in especies.items()},
        munis={c: [nombre.get(c, c), c[:2]] for c in munis}, deptos={d: dnombre.get(d, d) for d in deptos},
    )
    html = (AQUI / 'plantilla_inflacion.html').read_text(encoding='utf-8')
    assert '/*__DATA__*/null' in html
    html = html.replace('/*__DATA__*/null', json.dumps(payload, ensure_ascii=False, separators=(',', ':')))
    (AQUI / 'precios_7.html').write_text(html, encoding='utf-8', newline='\n')
    print('IPC', len(ipc), 'filas', len(ciudades), 'lugares', a0, '→', yU, mU, '| divisiones', len(grp), '| abast', len(ab),
          '| precios', len(pp), len(articulos), 'productos | agro', len(asem), '→', len(t), 'municipio-cultivo-año | pecuario', len(pec))
    print('chequeos', {k: v for k, v in meta.items() if k != 'dane'}, '| DANE', 'sí' if 'dane' in meta else 'no')
    print('ok', len(html) // 1024, 'KB')


if __name__ == '__main__':
    main()
