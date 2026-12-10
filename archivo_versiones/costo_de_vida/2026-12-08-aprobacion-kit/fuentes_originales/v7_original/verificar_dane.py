"""Cotejo de los CSV de Inflación contra las publicaciones del DANE (sin credenciales).

1. IPC (fact_IPC_anual.csv y fact_ipcgrupo.csv): variación anual total y por las 12 divisiones de las 22 ciudades y
   «Otras áreas urbanas», contra la hoja 6 del anexo del boletín mensual del DANE
   (https://www.dane.gov.co/files/operaciones/IPC/<mes><año>/anex-IPC-<mes><año>.xlsx).
2. Abastecimiento (fact_cent_abast.csv): toneladas de Bazurto contra el boletín mensual SIPSA de abastecimiento
   (https://www.dane.gov.co/files/operaciones/SIPSA/bol-SIPSAabastecimiento-<mes><año>.pdf), fila «Cartagena  Bazurto».
3. Precios mayoristas (fact_pprom.csv): variación anual del precio promedio en Cartagena contra los cuadros de
   «variación porcentual anual» del boletín mensual SIPSA de precios (bol-SIPSAMensual-<mes><año>.pdf).
   El boletín y la serie del proyecto no usan exactamente el mismo promedio, así que aquí se reporta la diferencia,
   no solo igual/distinto.
Escribe verificacion_dane.json; build_inflacion.py lo lee (si existe) para la ficha «Fuente confirmada». No toca los CSV.
Requiere: curl, pdftotext (poppler), openpyxl.
"""
import datetime
import json
import pathlib
import re
import subprocess
import tempfile
import unicodedata

import openpyxl
import pandas as pd

from build_inflacion import carpeta_procesado, leer

AQUI = pathlib.Path(__file__).resolve().parent
MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
IPC_MESES = [(2026, 8), (2026, 6), (2025, 12), (2025, 8), (2024, 12)]
ABAST_MESES = [(2026, 9), (2026, 8), (2026, 6)]
PRECIO_MES = (2026, 8)
TMP = pathlib.Path(tempfile.mkdtemp())


def bajar(url):
    out = TMP / url.rsplit('/', 1)[1]
    r = subprocess.run(['curl', '-s', '-m', '120', '-o', str(out), '-w', '%{http_code}', url], capture_output=True, text=True)
    return out if r.stdout == '200' else None


def norm(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().lower().replace('*', '')
    return ' '.join(s.replace(',', '').replace('.', '').split())


def num(s):
    return float(s.replace('.', '').replace(',', '.'))


def main():
    proc = carpeta_procesado()
    inf = proc / 'Inflación'
    terr = leer(proc / '_dimensiones' / 'dim_territorio.csv', dtype={'cod_divipola': str, 'cod_dpto': str})
    nom = dict(zip(terr.cod_divipola, terr.nombre))
    ipc = leer(inf / 'fact_IPC_anual.csv')
    grp = leer(inf / 'fact_ipcgrupo.csv')
    div = leer(inf / 'tabla_division_ipcgrupo.csv')
    divn = {norm(r['División_name']): int(r.Id_division) for _, r in div.iterrows()}
    ciud = {norm(nom[c]): c for c in ipc.cod_divipola.unique() if c in nom}
    out = dict(fecha=datetime.date.today().isoformat())

    # 1. IPC
    tot = ok = sin = 0
    malos, meses_ok = [], []
    for y, m in IPC_MESES:
        tag = MESES[m - 1] + str(y)
        f = bajar(f'https://www.dane.gov.co/files/operaciones/IPC/{tag}/anex-IPC-{tag}.xlsx')
        if not f:
            continue
        meses_ok.append(tag)
        rows = list(openpyxl.load_workbook(f, read_only=True, data_only=True)['6'].iter_rows(values_only=True))
        hi = next(i for i, r in enumerate(rows) if r and 'Ciudades' in r)
        hdr, cc = rows[hi], rows[hi].index('Ciudades')
        for r in rows[hi + 1:]:
            if not r or not r[cc]:
                continue
            n_ = norm(r[cc])   # el DANE escribe «Cúcuta», «Cali»; la dimensión, «San José de Cúcuta», «Santiago de Cali»
            c = '99999' if n_.startswith('otras') else ciud.get(n_) or next((v for k, v in ciud.items() if k.endswith(' ' + n_) or n_.endswith(' ' + k)), None)
            if not c:
                continue
            for j, h in enumerate(hdr):
                if h in (None, 'Ciudades') or not isinstance(r[j], (int, float)):
                    continue
                if norm(h) == 'total':
                    s = ipc[(ipc.id_año == y) & (ipc.id_mes == m) & (ipc.cod_divipola == c)]['Variación Anual']
                else:
                    d = divn.get(norm(h)) or next((i for k, i in divn.items() if norm(h).startswith(k)), None)
                    s = grp[(grp.id_año == y) & (grp.id_mes == m) & (grp.cod_divipola == c) & (grp.Id_division == d)]['Variación Anual']
                tot += 1
                if s.empty or pd.isna(s.iloc[0]):
                    sin += 1
                elif abs(s.iloc[0] - r[j]) <= 0.005:
                    ok += 1
                else:
                    malos.append([tag, nom.get(c, c), h, float(s.iloc[0]), float(r[j])])
    out['ipc'] = dict(meses=meses_ok, cotejadas=tot, iguales=ok, distintas=len(malos), sin_dato_csv=sin, ejemplos=malos[:5])

    # 2. Abastecimiento
    ab = leer(inf / 'fact_cent_abast.csv')
    res = []
    for y, m in ABAST_MESES:
        tag = MESES[m - 1] + str(y)
        f = bajar(f'https://www.dane.gov.co/files/operaciones/SIPSA/bol-SIPSAabastecimiento-{tag}.pdf')
        if not f:
            continue
        txt = subprocess.run(['pdftotext', '-layout', str(f), '-'], capture_output=True, text=True).stdout
        fila = next((ln for ln in txt.splitlines() if re.search(r'Cartagena\s+Bazurto', ln)), None)
        if not fila:
            continue
        nums = re.findall(r'\d{1,3}(?:\.\d{3})+', fila)
        boletin = num(nums[1]) if len(nums) >= 2 else None
        s = ab[(ab.id_año == y) & (ab.id_mes == m)].iloc[:, 2]
        csv = float(s.iloc[0]) if len(s) else None
        res.append([tag, csv, boletin, csv is not None and boletin is not None and round(csv) == boletin])
    out['abastecimiento'] = dict(meses=[r[0] for r in res], iguales=sum(1 for r in res if r[3]), cotejadas=len(res), detalle=res)

    # 3. Precios mayoristas (variación anual en Cartagena)
    pp = leer(inf / 'fact_pprom.csv')
    art = leer(inf / 'tabla_articulo_pprom.csv')
    an = {norm(a.strip()): int(i) for a, i in zip(art.ARTICULO, art.Id_Articulo)}
    y, m = PRECIO_MES
    tag = MESES[m - 1] + str(y)
    f = bajar(f'https://www.dane.gov.co/files/operaciones/SIPSA/bol-SIPSAMensual-{tag}.pdf')
    difs = []
    if f:
        txt = subprocess.run(['pdftotext', '-layout', str(f), '-'], capture_output=True, text=True).stdout
        anual = False
        for ln in txt.splitlines():
            if ln.strip().startswith('Cuadro'):
                anual = 'anual' in ln.lower() and 'corrido' not in ln.lower()
            mm = anual and re.match(r'^\s*(\S.*?)\s{2,}((?:(?:-?\d+,\d+|n\.d\.)\s+){7}(?:-?\d+,\d+|n\.d\.))\s*$', ln)
            if not mm:
                continue
            v = mm.group(2).split()[3]                       # 4.ª columna = Cartagena
            ids = [i for k, i in an.items() if k == norm(mm.group(1)) or k.startswith(norm(mm.group(1)))]
            if v == 'n.d.' or not ids:
                continue
            a = pp[(pp.Id_Articulo == ids[0]) & (pp.id_año == y) & (pp.id_mes == m)].PROMEDIO
            b = pp[(pp.Id_Articulo == ids[0]) & (pp.id_año == y - 1) & (pp.id_mes == m)].PROMEDIO
            if a.empty or b.empty:
                continue
            mia = (float(a.iloc[0]) / float(b.iloc[0]) - 1) * 100
            difs.append([mm.group(1).strip(), round(mia, 2), num(v)])
    d = [abs(x[1] - x[2]) for x in difs]
    out['precios'] = dict(mes=tag, cotejados=len(difs), misma_direccion=sum(1 for x in difs if (x[1] >= 0) == (x[2] >= 0)),
                          dif_max_pp=round(max(d), 2) if d else None, dif_mediana_pp=round(float(pd.Series(d).median()), 2) if d else None,
                          a_menos_de_1pp=sum(1 for x in d if x < 1), detalle=difs)
    (AQUI / 'verificacion_dane.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: (v if k != 'precios' else {kk: vv for kk, vv in v.items() if kk != 'detalle'}) for k, v in out.items()}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
