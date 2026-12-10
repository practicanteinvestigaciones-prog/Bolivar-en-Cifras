"""
Comercio exterior — paso 1: extraer lo de Bolívar de los .dta de la DIAN.

Las bases completas del país (una por año o acumulada del año en curso) viven en la unidad compartida
`Comercio Exterior` (`Exportaciones en formato.dta`, `Importaciones en formato.dta`); pesan entre 0,3 y 9 GB.
Este script lee UN archivo por corrida, en bloques, se queda solo con las columnas útiles y con lo de Bolívar,
y deja una caché pequeña en `Data_original/_descargas_crudas/comercio_exterior/`.

Qué se considera «de Bolívar» (regla de Marcela):
  - Exportaciones: `REGION_DE_ORIGEN == 'BOLIVAR'` (departamento de origen de la mercancía)
                   MÁS la Refinería de Cartagena (NIT 900112515), que la DIAN no ubica en Bolívar pero lo es.
  - Importaciones: `DEPARTAMENTO_DESTINO == 'BOLIVAR'` (+ Reficar si apareciera con otro destino; se reporta).

Uso (un archivo por corrida, en primer plano — los procesos largos sobre Drive se han colgado en segundo plano):
    python comercio_exterior_extraer.py exp "Export_2024.dta"
    python comercio_exterior_extraer.py imp "Import_2024.dta"
"""
import sys, time
from pathlib import Path
import pandas as pd


from bolivar_en_cifras.procesamiento.config import entrada, intermedio

ORIGEN = entrada("comercio_exterior", "dta")
CACHE = intermedio("comercio_exterior", "extracciones")
NIT_REFICAR = '900112515'

# columnas que se conservan (si un año no trae alguna, se ignora)
COLS = {
    'exp': ['FECHA_PROCESO', 'NIT_EXPORTADOR', 'RAZON_SOCIAL_EXPORTADOR', 'PAIS_DESTINO_FINAL', 'SUBPARTIDA',
            'COD_REGION_ORIGEN', 'REGION_DE_ORIGEN', 'COD_DPTO_EXPORTADOR', 'REGION_PROCEDENCIA', 'VALOR_FOB_USD',
            'ADUANA_SALIDA', 'COD_ADUANA_SALIDA'],
    'imp': ['NOMBRE_IMPORTADOR', 'NIT_IMPORTADOR', 'DIGITO_VERIFI_NIT_DECLARA', 'PAIS_ORIGEN', 'DEPARTAMENTO_DESTINO',
            'COD_DEPARTAMENTO_DESTINO', 'DEPARTAMENTO_IMPORTADOR', 'SUBPARTIDA_ARANCELARIA', 'VALOR_FOB_USD',
            'VALOR_CIF_USD', 'ADUANA_PRESENTADA', 'COD_ADUANA_PRESENTADA', 'FECHA_PRESENTACION'],
}
NIT = {'exp': 'NIT_EXPORTADOR', 'imp': 'NIT_IMPORTADOR'}
SUBP = {'exp': 'SUBPARTIDA', 'imp': 'SUBPARTIDA_ARANCELARIA'}
REGION = {'exp': 'REGION_DE_ORIGEN', 'imp': 'DEPARTAMENTO_DESTINO'}


def a_texto_numerico(s, ancho=None):
    """Código numérico (float, int o texto) -> texto sin decimales, con ceros a la izquierda si se pide ancho."""
    x = pd.to_numeric(s, errors='coerce')
    t = x.round().astype('Int64').astype('string')
    if ancho:
        t = t.str.zfill(ancho)
    return t.where(x.notna(), pd.NA)


def seleccionar(df, tipo):
    """Deja lo de Bolívar (+ Reficar) de un bloque de la base. Devuelve (filas, filas de Reficar con su región original)."""
    nit = a_texto_numerico(df[NIT[tipo]])
    reg = df[REGION[tipo]].astype('string').str.strip().str.upper()
    es_bol = reg.eq('BOLIVAR')
    es_ref = nit.eq(NIT_REFICAR)
    ref = df.loc[es_ref, [REGION[tipo], 'VALOR_FOB_USD']].assign(_reg=reg[es_ref])
    sel = df[es_bol | es_ref].copy()
    for v in ('VALOR_FOB_USD', 'VALOR_CIF_USD'):
        if v in sel:
            sel[v] = pd.to_numeric(sel[v], errors='coerce')
    ref['VALOR_FOB_USD'] = pd.to_numeric(ref['VALOR_FOB_USD'], errors='coerce')
    sel['NIT'] = nit[es_bol | es_ref]
    sel['SUBPARTIDA'] = a_texto_numerico(sel[SUBP[tipo]], 10)
    sel['_es_reficar'] = es_ref[es_bol | es_ref]
    sel['_region_norm'] = reg[es_bol | es_ref]
    return sel, ref


def extraer(tipo, archivo, chunk=50_000):
    sub = 'Exportaciones en formato.dta' if tipo == 'exp' else 'Importaciones en formato.dta'
    ruta = ORIGEN / sub / archivo
    leer = [c for c in COLS[tipo]]
    with pd.read_stata(ruta, iterator=True, convert_categoricals=False) as rd:
        presentes = set(rd.variable_labels())
    disponibles = [c for c in leer if c in presentes]
    faltan = [c for c in leer if c not in presentes]
    if faltan:
        print('  (este archivo no trae:', ', '.join(faltan) + ')')
    t0 = time.time(); partes = []; total = 0; todos_reficar = []
    for i, df in enumerate(pd.read_stata(ruta, columns=disponibles, chunksize=chunk, convert_categoricals=False)):
        total += len(df)
        sel, ref = seleccionar(df, tipo)
        if len(ref):
            todos_reficar.append(ref)
        partes.append(sel)
        print(f'  bloque {i + 1}: {total:,} filas leídas, {sum(len(p) for p in partes):,} de Bolívar/Reficar ({time.time() - t0:.0f}s)', flush=True)
    out = pd.concat(partes, ignore_index=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    destino = CACHE / f'{tipo}_{Path(archivo).stem}.csv'
    out.to_csv(destino, index=False, encoding='utf-8')
    print(f'Listo: {destino.name} — {len(out):,} filas de {total:,} del país ({time.time() - t0:.0f}s)')
    if todos_reficar:
        r = pd.concat(todos_reficar)
        print('Reficar (NIT 900112515) por región de origen/destino en la base:')
        print(r.groupby('_reg', dropna=False).VALOR_FOB_USD.agg(['size', 'sum']).round(0).to_string())
    return out


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('exp', 'imp'):
        sys.exit(__doc__)
    extraer(sys.argv[1], sys.argv[2])


