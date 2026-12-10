"""
Comercio exterior — descarga automática desde la DIAN (sin login).

Fuente: https://www.dian.gov.co/dian/cifras/Paginas/Bases-Estadisticas-de-Comercio-Exterior-Importaciones-y-Exportaciones.aspx
Cada mes es un ZIP con un .xlsx del país completo (exportaciones ~35 MB, importaciones ~250 MB):
    https://www.dian.gov.co/dian/cifras/Basesestadisticas{exportaciones|importaciones}/MM_{Exportaciones|Importaciones}_AAAA_{Mes}.zip
La lista de archivos (con fecha de última modificación) sale de la API REST de SharePoint del mismo sitio:
    .../dian/cifras/_api/web/GetFolderByServerRelativeUrl('/dian/cifras/Basesestadisticas{...}')/Files

Por cada mes se baja el ZIP a una carpeta temporal LOCAL, se lee el .xlsx fila por fila (calamine, ~40 s; leerlo entero
con pandas pide más de 6 GB de memoria con las importaciones), se deja solo lo de
Bolívar + Refinería de Cartagena (ver `comercio_exterior_extraer.seleccionar`) y se guarda una caché pequeña:
    Data_original/_descargas_crudas/comercio_exterior/{exp|imp}_AAAAMM.csv
más un `manifiesto.json` con la fecha de modificación del archivo de la DIAN con el que se hizo cada caché.

La DIAN revisa meses ya publicados (las cifras desde 2009 son provisionales; en 2026 se republicaron varios meses de
2024 y 2025). Por eso un mes se vuelve a bajar si la DIAN lo modificó después de la caché: el mes se REEMPLAZA entero,
nunca se acumula encima.

Uso:
    python descargar_comercio_exterior.py                       # año anterior y el actual, exportaciones e importaciones
    python descargar_comercio_exterior.py --anios 2024          # solo 2024 (para validar contra el consolidado)
    python descargar_comercio_exterior.py --anios 2024 --tipo exp
Requiere: pandas, python-calamine, requests.
"""
import argparse, json, re, shutil, tempfile, time, zipfile
from datetime import date
from pathlib import Path
import pandas as pd
import requests

from comercio_exterior_extraer import CACHE, COLS, NIT, NIT_REFICAR, REGION, seleccionar

BASE = 'https://www.dian.gov.co/dian/cifras'
BIBLIOTECA = {'exp': 'Basesestadisticasexportaciones', 'imp': 'Basesestadisticasimportaciones'}
MANIFIESTO = CACHE / 'manifiesto.json'
PATRON = re.compile(r'^(\d{2})_(Exportaciones|Importaciones)_(\d{4})_(\w+)\.zip$')


def listar(tipo):
    url = f"{BASE}/_api/web/GetFolderByServerRelativeUrl('/dian/cifras/{BIBLIOTECA[tipo]}')/Files"
    r = requests.get(url, params={'$top': 1000, '$select': 'Name,Length,TimeLastModified'},
                     headers={'Accept': 'application/json;odata=nometadata'}, timeout=90)
    r.raise_for_status()
    out = []
    for f in r.json()['value']:
        m = PATRON.match(f['Name'])
        if m:
            out.append(dict(nombre=f['Name'], mes=int(m[1]), anio=int(m[3]), modificado=f['TimeLastModified'], bytes=int(f['Length'])))
    return sorted(out, key=lambda x: (x['anio'], x['mes']))


ZIPS_PREVIOS = None   # carpeta con ZIP ya bajados de la DIAN (opción --zips); si el mes está ahí, no se descarga


def bajar(tipo, f, tmp):
    zpath = tmp / f['nombre']
    previo = ZIPS_PREVIOS / f['nombre'] if ZIPS_PREVIOS else None
    if previo and previo.exists() and previo.stat().st_size == f['bytes']:
        shutil.copy(previo, zpath)
    else:
        with requests.get(f"{BASE}/{BIBLIOTECA[tipo]}/{f['nombre']}", stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(zpath, 'wb') as fh:
                for bloque in r.iter_content(1 << 20):
                    fh.write(bloque)
    with zipfile.ZipFile(zpath) as z:
        xl = [n for n in z.namelist() if n.lower().endswith('.xlsx')][0]
        z.extract(xl, tmp)
    zpath.unlink()
    return tmp / xl


def _texto(v):
    """Valor de celda -> texto, igual que pandas.read_excel(dtype=str): 20240716.0 -> '20240716'."""
    if v is None or v == '':
        return None
    if isinstance(v, float):
        return str(int(v)) if v.is_integer() else repr(v)
    return str(v)


def leer_filtrado(xlsx, tipo):
    """Lee el .xlsx del país FILA POR FILA y se queda solo con Bolívar + Reficar.
    (Cargarlo entero con pandas pide más de 6 GB de memoria con las importaciones; así usa ~3,5 GB.)"""
    from python_calamine import CalamineWorkbook
    filas = CalamineWorkbook.from_path(str(xlsx)).get_sheet_by_index(0).iter_rows()
    cab = [str(c).strip() for c in next(filas)]
    i_reg, i_nit = cab.index(REGION[tipo]), cab.index(NIT[tipo])
    guardadas, pais = [], 0
    for fila in filas:
        pais += 1
        reg = str(fila[i_reg]).strip().upper()
        nit = fila[i_nit]
        nit = str(int(nit)) if isinstance(nit, float) else str(nit).strip().split('.')[0]
        if reg == 'BOLIVAR' or nit == NIT_REFICAR:
            guardadas.append([_texto(v) for v in fila])
    return pd.DataFrame(guardadas, columns=cab, dtype='string'), pais


def procesar_mes(tipo, f, tmp):
    t0 = time.time()
    xlsx = bajar(tipo, f, tmp)
    t1 = time.time()
    df, pais = leer_filtrado(xlsx, tipo)
    sel, ref = seleccionar(df, tipo)
    xlsx.unlink()
    periodo = f"{f['anio']}{f['mes']:02d}"
    destino = CACHE / f'{tipo}_{periodo}.csv'
    sel.to_csv(destino, index=False, encoding='utf-8')
    usd = sel['VALOR_FOB_USD' if tipo == 'exp' else 'VALOR_CIF_USD'].sum()
    print(f"  {destino.name}: {len(sel):,} filas de {pais:,} del país, US$ {usd / 1e6:,.1f} M "
          f"(descarga {t1 - t0:.0f}s, lectura {time.time() - t1:.0f}s)", flush=True)
    return dict(modificado=f['modificado'], filas=len(sel), pais=pais, usd=round(float(usd), 2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--anios', type=int, nargs='*', default=[date.today().year - 1, date.today().year])
    ap.add_argument('--tipo', choices=['exp', 'imp'], nargs='*', default=['exp', 'imp'])
    ap.add_argument('--forzar', action='store_true', help='volver a bajar aunque la caché esté al día')
    ap.add_argument('--zips', type=Path, help='carpeta con los ZIP de la DIAN ya descargados (se usan en vez de bajarlos)')
    a = ap.parse_args()
    global ZIPS_PREVIOS
    ZIPS_PREVIOS = a.zips
    CACHE.mkdir(parents=True, exist_ok=True)
    man = json.loads(MANIFIESTO.read_text(encoding='utf-8')) if MANIFIESTO.exists() else {}
    # Meses ya bajados de la web en `_dian_mensual/` (exportaciones 2024-2026, 15-oct-2026): cuentan como caché,
    # así no se vuelven a bajar si la DIAN no los modificó después.
    previo = CACHE / '_dian_mensual' / 'manifiesto.json'
    if previo.exists():
        for k, v in json.loads(previo.read_text(encoding='utf-8')).items():
            if k not in man and (CACHE / '_dian_mensual' / f'{k}.csv').exists():
                man[k] = dict(v, carpeta='_dian_mensual')
    tmp = Path(tempfile.mkdtemp(prefix='dian_'))
    try:
        for tipo in a.tipo:
            lista = [f for f in listar(tipo) if f['anio'] in a.anios]
            print(f"== {'Exportaciones' if tipo == 'exp' else 'Importaciones'}: {len(lista)} meses publicados en la DIAN para {a.anios}", flush=True)
            for f in lista:
                clave = f"{tipo}_{f['anio']}{f['mes']:02d}"
                cache = CACHE / man.get(clave, {}).get('carpeta', '') / f'{clave}.csv'
                if not a.forzar and clave in man and man[clave]['modificado'] >= f['modificado'] and cache.exists():
                    print(f'  {clave}: al día (DIAN modificó {f["modificado"][:10]}), se omite')
                    continue
                man[clave] = procesar_mes(tipo, f, tmp)
                MANIFIESTO.write_text(json.dumps(man, indent=1, sort_keys=True), encoding='utf-8')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
