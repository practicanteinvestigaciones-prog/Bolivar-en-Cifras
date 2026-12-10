"""
Comercio exterior — paso 2: consolidar Bolívar 2018 → último mes publicado.

  - 2018-2023: se toman del consolidado que ya existía (`Data_original/Comercio Exterior/ExpBol2018-2025.csv` e
    `ImpBol2018-2025.csv`; no se rehacen). Corrección: 2021 venía CARGADO DOS VECES (el script en R que armó el
    consolidado hacía `rbind(..., Export_2021, Export_2021, ...)`); aquí se deja una sola vez, comprobando que
    las dos mitades eran idénticas.
  - 2024 en adelante: de la caché mensual que deja `descargar_comercio_exterior.py` (web de la DIAN; desde el
    16-oct-2026 es la fuente principal también en exportaciones). Los .dta de la unidad compartida solo rellenan
    un mes que la web no tenga. Un mes de la caché reemplaza al mes que hubiera en el consolidado viejo.
  - Limpieza de texto: nombres dañados («BogotÃ¡» -> «Bogotá») y una sola escritura por aduana.
  - Refinería de Cartagena (NIT 900112515): su región de origen en la DIAN es «DEPARTAMENTOS VARIOS»; se marca BOLIVAR.

Salida: `Data_original/Comercio Exterior/ExpBol2018-2026.csv` e `ImpBol2018-2026.csv` (mismas columnas que los viejos).
"""
import re
from pathlib import Path
import pandas as pd

from comercio_exterior_extraer import CACHE, NIT_REFICAR

from bolivar_en_cifras.procesamiento.config import archivo_entrada, intermedio

CARPETA = intermedio("comercio_exterior")
HIST_HASTA = 2023          # último año que se toma del consolidado viejo

COLS_EXP = ['FECHA_PROCESO', 'NIT_EXPORTADOR', 'RAZON_SOCIAL_EXPORTADOR', 'PAIS_DESTINO_FINAL', 'REGION_DE_ORIGEN',
            'VALOR_FOB_USD', 'ADUANA_SALIDA', 'SUBPARTIDA']
COLS_IMP = ['NOMBRE_IMPORTADOR', 'NIT_IMPORTADOR', 'DIGITO_VERIFI_NIT_DECLARA', 'PAIS_ORIGEN', 'DEPARTAMENTO_DESTINO',
            'VALOR_FOB_USD', 'VALOR_CIF_USD', 'ADUANA_PRESENTADA', 'FECHA_PRESENTACION', 'SUBPARTIDA']
TIPOS = {'exp': dict(archivo='ExpBol', cols=COLS_EXP, fecha='FECHA_PROCESO', valor='VALOR_FOB_USD', aduana='ADUANA_SALIDA', nit='NIT_EXPORTADOR'),
         'imp': dict(archivo='ImpBol', cols=COLS_IMP, fecha='FECHA_PRESENTACION', valor='VALOR_CIF_USD', aduana='ADUANA_PRESENTADA', nit='NIT_IMPORTADOR')}


def arreglar_texto(s):
    """Corrige el UTF-8 leído como latin-1 («BogotÃ¡» -> «Bogotá»); lo que ya está bien no se toca."""
    def f(x):
        if isinstance(x, str) and re.search('[ÃÂ]', x):
            try:
                return x.encode('cp1252').decode('utf-8')
            except (UnicodeEncodeError, UnicodeDecodeError):
                try:
                    return x.encode('latin-1').decode('utf-8')
                except (UnicodeEncodeError, UnicodeDecodeError):
                    return x
        return x
    return s.map(f)


def aduana_limpia(s):
    """Una sola escritura por aduana: sin espacios dobles, sin guion pegado, sin tildes mal puestas."""
    t = arreglar_texto(s).astype('string').str.strip().str.replace(r'\s+', ' ', regex=True)
    t = t.str.replace(r'\s*-\s*', ' - ', regex=True)
    t = t.str.replace(r'^Aduanas de Bogot[aá]$', 'Aduanas de Bogotá', regex=True)
    t = t.str.replace(r'^Aduanas de Bogot[aá] - (Aeropuerto )?El Dorado$', 'Aduanas de Bogotá - Aeropuerto El Dorado', regex=True)
    return t


def subpartida_10(s):
    """Subpartida a 10 dígitos con ceros a la izquierda. El consolidado viejo guardó los códigos terminados en ceros en
    notación científica («1.52e+09» = 1520000000) y se perdía el capítulo; aquí se recuperan."""
    num = pd.to_numeric(s, errors='coerce')
    return num.round().astype('Int64').astype('string').str.zfill(10).where(num.notna(), s)


def historico(tipo):
    t = TIPOS[tipo]
    x = pd.read_csv(archivo_entrada("comercio_exterior", f"{t['archivo']}2018-2025.csv"), dtype=str)
    x['_anio'] = x[t['fecha']].str[:4].astype(int)
    # 2021 cargado dos veces: dejar una sola mitad, comprobando que son idénticas
    y = x[x._anio == 2021]
    h = len(y) // 2
    assert len(y) % 2 == 0 and y.iloc[:h].drop(columns='_anio').reset_index(drop=True).equals(y.iloc[h:].drop(columns='_anio').reset_index(drop=True)), \
        f'{tipo}: 2021 no es dos bloques idénticos'
    x = pd.concat([x[x._anio != 2021], y.iloc[:h]]).sort_index()
    x = x[x._anio <= HIST_HASTA].drop(columns='_anio')
    x['SUBPARTIDA'] = subpartida_10(x['SUBPARTIDA'])
    return x


def recientes(tipo):
    """Cachés de los .dta (una por archivo). Si un mismo mes está en dos cachés, gana la del archivo más nuevo."""
    t = TIPOS[tipo]
    # Prioridad (gana el último que trae el mes). Desde el 16-oct-2026 la fuente principal es la web de la DIAN,
    # en exportaciones e importaciones: primero los .dta de la unidad compartida (solo rellenan un mes que la web
    # no tenga), después las cachés mensuales de la web (`_dian_mensual/` y luego las de la carpeta principal, que
    # deja descargar_comercio_exterior.py; si un mes está en las dos, gana la más reciente).
    # Antes ganaban los .dta; en exportaciones daban lo mismo salvo revisiones pequeñas de 2025 y el error de J&G
    # de mayo-2026 (alerta 59), que la web ya trae corregido.
    mensual = re.compile(rf'^{tipo}_\d{{6}}\b')                  # exp_202401.csv, imp_202411 (1).csv…
    por_fecha = lambda fs: sorted(fs, key=lambda f: f.stat().st_mtime)
    principal = list(CACHE.glob(f'{tipo}_*.csv'))
    dta = por_fecha(f for f in principal if not mensual.match(f.name))
    web = sorted((CACHE / '_dian_mensual').glob(f'{tipo}_*.csv')) + por_fecha(f for f in principal if mensual.match(f.name))
    cachés = dta + web
    cols_cache = set(t['cols']) | {'NIT', 'SUBPARTIDA', t['nit']}
    mes_de = {}
    partes = []
    for f in cachés:
        x = pd.read_csv(f, dtype=str, usecols=lambda c: c in cols_cache)
        x = x[pd.to_numeric(x[t['fecha']], errors='coerce').fillna(0) > 0]   # descarta filas vacías de relleno
        x['_mes'] = x[t['fecha']].str[:6]
        for m in x['_mes'].unique():
            mes_de[m] = f.parent.name + '/' + f.name          # el último archivo que trae el mes
        x['_archivo'] = f.parent.name + '/' + f.name
        partes.append(x)
    x = pd.concat(partes, ignore_index=True)
    x = x[x['_archivo'] == x['_mes'].map(mes_de)]
    # la caché trae el NIT crudo y el NIT limpio (`NIT`); se queda el limpio con el nombre de siempre
    x = x.drop(columns=[t['nit']]).rename(columns={'NIT': t['nit']})
    if tipo == 'exp':   # Reficar: la DIAN la deja a veces en «DEPARTAMENTOS VARIOS»
        x.loc[x[t['nit']].eq(NIT_REFICAR), 'REGION_DE_ORIGEN'] = 'BOLIVAR'
    else:
        x['FECHA_PRESENTACION'] = x['FECHA_PRESENTACION'].str.replace(r'\.0$', '', regex=True)
    print(f"  {tipo}: meses por archivo -> " + '; '.join(f"{n}: {sorted(m for m, a in mes_de.items() if a == n)[0]}…{sorted(m for m, a in mes_de.items() if a == n)[-1]}" for n in dict.fromkeys(mes_de.values())))
    return x[t['cols']]

def aplicar_correcciones(out, tipo):
    """Correcciones puntuales documentadas en `correcciones.csv` (valor del .dta que la DIAN corrigió en su web).
    Solo se aplican si la fila todavía trae el valor_en_dta (si la DIAN ya lo corrigió en el .dta, no se toca)."""
    ruta = archivo_entrada("comercio_exterior", "correcciones.csv")
    if not ruta.exists():
        return out
    t = TIPOS[tipo]
    for c in pd.read_csv(ruta, dtype=str).query('tipo == @tipo').itertuples():
        m = (out[t['fecha']].astype(str).str[:6] == c.mes) & (out[t['nit']].astype(str) == c.nit) &             (out['SUBPARTIDA'].astype(str) == c.subpartida) & (pd.to_numeric(out[t['valor']], errors='coerce').round() == float(c.valor_en_dta))
        print(f'  corrección {tipo} {c.mes} NIT {c.nit} {c.subpartida}: {m.sum()} fila(s) {c.valor_en_dta} -> {c.valor_corregido}')
        out.loc[m, t['valor']] = c.valor_corregido
    return out


def completar_nombres(out, tipo):
    """Algunas filas de la web de la DIAN vienen sin nombre de la empresa (sep-2024: 10 exportaciones, casi todas
    de Reficar). Se completa con el nombre más frecuente de ese mismo NIT en el resto de los datos; si el NIT nunca
    aparece con nombre, queda «SIN NOMBRE (NIT …)». Sin esto, comercio_exterior.py se detiene con «hay llaves sin
    dimensión»."""
    t = TIPOS[tipo]
    nombre = 'RAZON_SOCIAL_EXPORTADOR' if tipo == 'exp' else 'NOMBRE_IMPORTADOR'
    falta = out[nombre].isna() | out[nombre].astype(str).str.strip().eq('')
    if falta.any():
        mapa = out[~falta].groupby(t['nit'])[nombre].agg(lambda s: s.mode().iat[0])
        out.loc[falta, nombre] = out.loc[falta, t['nit']].map(mapa)
        sigue = out[nombre].isna()
        out.loc[sigue, nombre] = 'SIN NOMBRE (NIT ' + out.loc[sigue, t['nit']].astype(str) + ')'
        print(f'  {tipo}: {int(falta.sum())} fila(s) sin nombre de empresa, completadas por NIT ({int(sigue.sum())} sin nombre conocido)')
    return out


def consolidar(tipo):
    t = TIPOS[tipo]
    out = pd.concat([historico(tipo)[t['cols']], recientes(tipo)], ignore_index=True)
    out = aplicar_correcciones(out, tipo)
    out = completar_nombres(out, tipo)
    for c in out.columns:
        if not pd.api.types.is_numeric_dtype(out[c]):
            out[c] = arreglar_texto(out[c])
    out[t['aduana']] = aduana_limpia(out[t['aduana']])
    return out

if __name__ == '__main__':
    for tipo in ('exp', 'imp'):
        if not list(CACHE.glob(f'{tipo}_*.csv')):
            print(f'{tipo}: sin caché mensual, se omite')
            continue
        out = consolidar(tipo)
        destino = CARPETA / f"{TIPOS[tipo]['archivo']}2018-2026.csv"
        destino.parent.mkdir(parents=True, exist_ok=True)
        out.to_csv(destino, index=False, encoding='utf-8')
        v = pd.to_numeric(out[TIPOS[tipo]['valor']], errors='coerce')
        por_anio = v.groupby(out[TIPOS[tipo]['fecha']].astype(str).str[:4]).agg(['size', 'sum'])
        por_anio['sum'] = (por_anio['sum'] / 1e6).round(1)
        print(f'== {destino.name}: {len(out):,} filas'); print(por_anio.rename(columns={'size': 'filas', 'sum': 'USD millones'}).to_string())




