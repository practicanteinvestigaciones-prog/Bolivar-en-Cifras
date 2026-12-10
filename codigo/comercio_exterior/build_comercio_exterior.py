"""Prototipo web de COMERCIO EXTERIOR: lee los CSV del pipeline y genera un HTML autónomo.

Dos cubos por flujo (exp / imp):
  A) año × mes × producto × país            -> tarjetas, serie mensual, Sankey
  B) año × empresa × producto × país        -> ranking de empresas (sin mes; el último año se corta
                                               en el último mes que tienen ambos flujos)
"""
import json, pathlib, re, unicodedata
import pandas as pd

from bolivar_en_cifras.procesamiento.config import salida, intermedio
from bolivar_en_cifras.rutas import RAIZ_REPOSITORIO

CE = salida("comercio_exterior")
OUT = intermedio("comercio_exterior", "prototipo_historico")
PARTICULAS = {'de', 'del', 'la', 'las', 'los', 'y', 'e', 'el', 'rep'}


def clave(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().lower()
    return ' '.join(s.replace('.', ' ').split())


# --- países: se unifican por nombre sin tildes/mayúsculas + sinónimos entre las dos fuentes ---------------
ALIAS = {
    'estados unidos de america': 'estados unidos', 'trinidad y tabago': 'trinidad y tobago',
    'venezuela (republica bolivariana de)': 'venezuela', 'irak': 'iraq',
    'reino unido de gran bretana e irlanda del norte': 'reino unido',
    'corea (sur) rep de': 'corea del sur', 'republica de corea': 'corea del sur',
    'paises bajos (reino de los)': 'paises bajos', 'taiwan': 'taiwan (china)', 'moldavia': 'republica de moldova',
}
ZONA_FRANCA = 'Zonas francas de Colombia'
ZONA_REFICAR = 'Zona Franca Reficar'


def clave_pais(nombre):
    k = clave(nombre)
    if 'reficar' in k or 'refineria de cartagena' in k:
        return 'zf reficar'
    if k.startswith('zona franca') or k.startswith('zfp') or k.startswith('zfpe'):
        return 'zf otras'
    return ALIAS.get(k, k)


def titulo(s):
    if s != s.upper():
        return s
    out = []
    for i, w in enumerate(s.lower().split()):
        out.append(w if (w in PARTICULAS and i) else w.capitalize())
    return ' '.join(out)


NOMBRES = {'estados unidos': 'Estados Unidos', 'venezuela': 'Venezuela', 'reino unido': 'Reino Unido', 'corea del sur': 'Corea del Sur',
           'trinidad y tobago': 'Trinidad y Tobago', 'paises bajos': 'Países Bajos', 'taiwan (china)': 'Taiwán', 'republica de moldova': 'Moldavia'}


def nombre_pais(variantes, k):
    if k in NOMBRES:
        return NOMBRES[k]
    if k == 'zf reficar':
        return ZONA_REFICAR
    if k == 'zf otras':
        return ZONA_FRANCA
    mixtas = [v for v in variantes if v != v.upper()]
    return max(mixtas, key=len) if mixtas else titulo(max(variantes, key=len))


def corto(nombre, n=40):
    s = nombre.split(';')[0].strip()
    if len(s) > n:
        s = s[:n].rsplit(' ', 1)[0].rstrip(',') + '…'
    return s


def empresa(nombre):
    s = titulo(' '.join(str(nombre).split()))
    s = re.sub(r'\bS\.? ?A\.? ?S\.?$', 'S.A.S.', s, flags=re.I)
    s = re.sub(r'\bS\.? ?A\.?$', 'S.A.', s, flags=re.I)
    s = re.sub(r'\bLtda\.?$', 'Ltda.', s, flags=re.I)
    return s


def leer(carpeta, v):
    f = pd.read_csv(CE / carpeta / f'Fact_{v}.csv', sep=';', decimal=',', encoding='utf-8')
    f = f.rename(columns={'id_año': 'anio'})
    dim = {d: pd.read_csv(CE / carpeta / f'{d}_{v}.csv', encoding='utf-8') for d in ('empresa', 'producto', 'pais')}
    return f, dim


flujos = {'exp': leer('Exportaciones', 'exp'), 'imp': leer('Importaciones', 'imp')}

# --- dimensiones unificadas ------------------------------------------------------------------------------
prod_nombre, pais_var = {}, {}
for v, (f, dim) in flujos.items():
    for r in dim['producto'].itertuples():
        prod_nombre.setdefault(clave(r[2]), r[2])
    for r in dim['pais'].itertuples():
        pais_var.setdefault(clave_pais(r[2]), set()).add(r[2])
prod_keys = sorted(prod_nombre, key=lambda k: prod_nombre[k])
pais_keys = sorted(pais_var, key=lambda k: clave(nombre_pais(pais_var[k], k)))
prod_id = {k: i for i, k in enumerate(prod_keys)}
pais_id = {k: i for i, k in enumerate(pais_keys)}
productos = [[corto(prod_nombre[k]), prod_nombre[k]] for k in prod_keys]
paises = [nombre_pais(pais_var[k], k) for k in pais_keys]

# último mes comparable: el año en curso se corta donde tienen datos ambos flujos
ult = max(f.anio.max() for f, _ in flujos.values())
corte = min(f[f.anio == ult].id_mes.max() for f, _ in flujos.values())

datos = {}
for v, (f, dim) in flujos.items():
    mp = {r[1]: prod_id[clave(r[2])] for r in dim['producto'].itertuples()}
    mc = {r[1]: pais_id[clave_pais(r[2])] for r in dim['pais'].itertuples()}
    f = f.assign(p=f[f'id_producto_{v}'].map(mp), c=f[f'id_pais_{v}'].map(mc), val=f[f'valor_{v}'])
    assert f.p.notna().all() and f.c.notna().all()
    a = f.groupby(['anio', 'id_mes', 'p', 'c'], as_index=False).val.sum()
    a = a[a.val.round() != 0]
    cubo_a = dict(y=(a.anio - 2018).tolist(), m=a.id_mes.tolist(), p=a.p.astype(int).tolist(),
                  c=a.c.astype(int).tolist(), v=a.val.round().astype(int).tolist())
    g = f[~((f.anio == ult) & (f.id_mes > corte))]
    me = {r[1]: (i, empresa(r[2])) for i, r in enumerate(dim['empresa'].itertuples())}
    emp_names = [x[1] for x in me.values()]
    emp_idx = {k: x[0] for k, x in me.items()}
    b = g.assign(e=g[f'id_empresa_{v}'].map(emp_idx)).groupby(['anio', 'e', 'p', 'c'], as_index=False).val.sum()
    b = b[b.val.round() != 0]
    cubo_b = dict(y=(b.anio - 2018).tolist(), e=b.e.astype(int).tolist(), p=b.p.astype(int).tolist(),
                  c=b.c.astype(int).tolist(), v=b.val.round().astype(int).tolist())
    datos[v] = dict(a=cubo_a, b=cubo_b, empresas=emp_names)
    print(v, 'cubo A', len(a), 'cubo B', len(b), 'total', int(f.val.sum()))

payload = dict(anio0=2018, ultimo=int(ult), corte=int(corte), productos=productos, paises=paises, **datos)
html = (RAIZ_REPOSITORIO / 'plantillas/comercio_exterior/plantilla_comercio_exterior.html').read_text(encoding='utf-8')
html = html.replace('/*__DATA__*/null', json.dumps(payload, ensure_ascii=False, separators=(',', ':')))
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'comercio_exterior.html').write_text(html, encoding='utf-8')
print('ok', len(html) // 1024, 'KB', len(productos), 'productos', len(paises), 'países', 'corte', ult, corte)
