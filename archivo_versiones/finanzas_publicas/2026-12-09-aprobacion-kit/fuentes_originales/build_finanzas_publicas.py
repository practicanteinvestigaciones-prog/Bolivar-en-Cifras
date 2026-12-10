"""Página web de FINANZAS PÚBLICAS (Departamento de Bolívar): lee el CSV final y genera un HTML autónomo.

Entrada : 2_Datos/procesado/Finanzas Públicas/FinanzasPublicas1.csv  (separador coma, decimal punto)
Salida  : finanzas_publicas.html, junto a este script (datos incrustados, sin servidor).

Qué se hace con los datos (sin cambiar ninguna cifra del CSV):
  - Los montos son ACUMULADOS en el año hasta el cierre de cada trimestre. La página los muestra así
    («acumulado a»). Solo el mapa de calor usa el valor DEL trimestre = acumulado(Q) − acumulado(Q−1),
    y lo dice en la página.
  - Ingresos = recaudo; gastos = pagos de la vigencia actual (definición del CSV, decisión del 7-oct-2026).
  - «Entidad territorial» del CSV es la sección presupuestal del gasto; aquí se llama así.
  - Nunca se suman niveles distintos del árbol de cuentas: cada visual usa un solo nivel o arma el árbol
    con hijos que suman al padre (si los hijos no alcanzan al padre, la diferencia se muestra como
    «Sin desagregar»).

La carpeta de datos se busca sola (estructura nueva o la de Marcela); también puede pasarse con la
variable de entorno BEC_PROCESADO.
"""
import json
import os
import pathlib

import pandas as pd

AQUI = pathlib.Path(__file__).resolve().parent


def carpeta_procesado():
    if os.environ.get('BEC_PROCESADO'):
        return pathlib.Path(os.environ['BEC_PROCESADO'])
    for base in [AQUI, *AQUI.parents]:
        for sub in ('2_Datos/procesado', 'CSV_Indicadores', 'procesado'):
            if (base / sub / 'Finanzas Públicas' / 'FinanzasPublicas1.csv').exists():
                return base / sub
    raise SystemExit('No encuentro FinanzasPublicas1.csv; define BEC_PROCESADO')


SECCIONES = {'ADMINISTRACION CENTRAL': 'Administración central', 'EDUCACION': 'Educación', 'SALUD': 'Salud',
             'CONTRALORIA': 'Contraloría', 'ASAMBLEA': 'Asamblea'}
MINUS = {'de', 'del', 'la', 'las', 'los', 'y', 'e', 'el', 'por', 'a', 'en', 'o'}
TILDES = {'Inversion': 'Inversión', 'Publica': 'Pública', 'Adquisicion': 'Adquisición', 'Disminucion': 'Disminución',
          'Participacion': 'Participación', 'Disposicion': 'Disposición', 'Credito': 'Crédito', 'Fonpet': 'Fonpet'}


def bonito(nombre):
    pal = str(nombre).strip().lower().split()
    out = [w if (i and w in MINUS) else w.capitalize() for i, w in enumerate(pal)]
    return ' '.join(TILDES.get(w, w) for w in out)


def main():
    proc = carpeta_procesado()
    d = pd.read_csv(proc / 'Finanzas Públicas' / 'FinanzasPublicas1.csv', dtype={'Código': str, 'cod_divipola': str})
    d['sec'] = d['Entidad territorial'].fillna('').str.strip().map(lambda s: SECCIONES.get(s, s))
    d['q'] = d['TRIMESTRE'].str[1].astype(int)
    assert set(d['Código'].str[0]) == {'1', '2'}
    assert (d.loc[d['Código'].str[0] == '1', 'sec'] == '').all(), 'Hay ingresos con sección'
    assert (d.loc[d['Código'].str[0] == '2', 'sec'] != '').all(), 'Hay gastos sin sección'
    assert not d.duplicated(['Código', 'sec', 'id_año', 'q']).any()

    cuentas = d[['Código', 'Nombre']].drop_duplicates().sort_values('Código')
    nombres = {r['Código']: bonito(r['Nombre']) for _, r in cuentas.iterrows()}
    secciones = [s for s in SECCIONES.values() if s in set(d.sec)]
    sec_id = {s: i for i, s in enumerate(secciones)}
    codigos = list(cuentas['Código'])
    cod_id = {c: i for i, c in enumerate(codigos)}

    # filas compactas: [cuenta, sección (-1 = ingresos), año, trimestre, monto]
    filas = [[cod_id[r['Código']], sec_id.get(r.sec, -1), int(r['id_año']), int(r.q), int(r['Monto - corrientes'])]
             for _, r in d.iterrows()]
    disponibles = sorted({(int(a), int(q)) for a, q in d[['id_año', 'q']].itertuples(index=False)})

    # ---- chequeos internos para la ficha de trazabilidad (no cambian ninguna cifra) ----
    val = {(r['Código'], r.sec, int(r['id_año']), int(r.q)): int(r['Monto - corrientes']) for _, r in d.iterrows()}
    hijos = {c: [h for h in codigos if h.startswith(c + '.') and h.count('.') == c.count('.') + 1] for c in codigos}
    arbol = {'iguales': 0, 'sin_desagregar': 0, 'hijos_mayores': 0}
    for (c, sec, y, q), v in val.items():
        hs = [val[(h, sec, y, q)] for h in hijos[c] if (h, sec, y, q) in val]
        if not hs:
            continue
        dif = v - sum(hs)
        arbol['iguales' if abs(dif) <= 1 else 'sin_desagregar' if dif > 0 else 'hijos_mayores'] += 1
    # «series que bajan»: cuenta × sección × año donde algún acumulado es menor que el del trimestre anterior
    bajan = sorted({(c, sec, y) for (c, sec, y, q), v in val.items() if q > 1 and (c, sec, y, q - 1) in val and v < val[(c, sec, y, q - 1)]})
    # nombres repetidos entre cuentas HERMANAS (mismo padre): ahí sí confunden. Entre ramas distintas
    # (p. ej. 2.1.1 y 2.3.1 «Gastos de personal» en funcionamiento e inversión) es la estructura normal del catálogo.
    dup = d[['Código', 'Nombre']].drop_duplicates().assign(n=lambda x: x['Nombre'].str.strip().str.upper(), padre=lambda x: x['Código'].str.rsplit('.', n=1).str[0])
    rep = [sorted(g['Código']) for _, g in dup.groupby(['padre', 'n']) if len(g) > 1]
    meta = dict(arbol=arbol, series_que_bajan=len(bajan), nombres_repetidos=rep,
                filas=len(d), cuentas=len(codigos))
    ver = AQUI / 'verificacion_cuipo.json'
    if ver.exists():
        meta['cuipo'] = json.loads(ver.read_text(encoding='utf-8'))

    payload = dict(codigos=codigos, nombres=[nombres[c] for c in codigos], secciones=secciones,
                   filas=filas, disponibles=disponibles, meta=meta)
    html = (AQUI / 'plantilla_finanzas_publicas.html').read_text(encoding='utf-8')
    assert '/*__DATA__*/null' in html
    html = html.replace('/*__DATA__*/null', json.dumps(payload, ensure_ascii=False, separators=(',', ':')))
    (AQUI / 'finanzas_publicas.html').write_text(html, encoding='utf-8')

    # control para la bitácora: totales que la página debe mostrar
    ult = disponibles[-1]
    tot = d[(d.id_año == ult[0]) & (d.q == ult[1])]
    print('filas', len(d), 'cuentas', len(codigos), 'secciones', secciones, 'periodos', disponibles[0], '→', ult)
    print('control', ult, 'ingresos (1) =', int(tot.loc[tot['Código'] == '1', 'Monto - corrientes'].sum()),
          '| gastos (2, suma secciones) =', int(tot.loc[tot['Código'] == '2', 'Monto - corrientes'].sum()))
    print('chequeos', meta['arbol'], '| series que bajan', meta['series_que_bajan'], '| nombres repetidos', meta['nombres_repetidos'],
          '| CUIPO', 'sí' if 'cuipo' in meta else 'no')
    print('ok', len(html) // 1024, 'KB')


if __name__ == '__main__':
    main()
