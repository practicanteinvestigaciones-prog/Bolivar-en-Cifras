"""Cotejo de FinanzasPublicas1.csv contra la fuente pública: CUIPO (Contaduría General de la Nación) en datos.gov.co.

Qué hace: descarga, para el Departamento de Bolívar (código CGN 111313000), el recaudo total por cuenta y el pago de la
vigencia actual por cuenta y sección presupuestal de cada trimestre 2023 en adelante, y lo compara celda a celda con el CSV.
Escribe verificacion_cuipo.json junto a este script; build_finanzas_publicas.py lo lee (si existe) y lo muestra en la ficha
«Fuente confirmada» de la página. No modifica el CSV.

Conjuntos (API Socrata, sin credenciales):
  Ejecución de ingresos  https://www.datos.gov.co/resource/9axr-9gnb.json   (campo total_recaudo)
  Ejecución de gastos    https://www.datos.gov.co/resource/4f7r-epif.json   (campo pagos, nom_vigencia_del_gasto = VIGENCIA ACTUAL)
2021-2022 vienen de CHIP (consulta histórica de la CGN), que no tiene API abierta: no se cotejan aquí.
"""
import datetime
import json
import pathlib
import subprocess
import urllib.parse

import pandas as pd

from build_finanzas_publicas import carpeta_procesado

AQUI = pathlib.Path(__file__).resolve().parent
ENTIDAD = '111313000'
API = 'https://www.datos.gov.co/resource/{}.json?'


def consulta(conjunto, **params):
    url = API.format(conjunto) + urllib.parse.urlencode({'$' + k: v for k, v in params.items()} | {'$limit': 50000})
    r = subprocess.run(['curl', '-s', '-m', '300', url], capture_output=True, text=True, check=True)
    return pd.DataFrame(json.loads(r.stdout))


def main():
    d = pd.read_csv(carpeta_procesado() / 'Finanzas Públicas' / 'FinanzasPublicas1.csv', dtype={'Código': str})
    d['q'] = d['TRIMESTRE'].str[1].astype(int)
    d['sec'] = d['Entidad territorial'].fillna('').str.strip()
    d['periodo'] = d['id_año'].astype(str) + (d['q'] * 3).map(lambda m: '%02d01' % m)
    m = 'Monto - corrientes'
    cods = ','.join("'%s'" % c for c in sorted(d['Código'].unique()))
    y1 = int(d['id_año'].max()) + 1
    pers = ','.join("'%d%02d01'" % (y, q * 3) for y in range(2023, y1 + 1) for q in (1, 2, 3, 4))
    ing = consulta('9axr-9gnb', select='periodo,cuenta,sum(total_recaudo) as v', group='periodo,cuenta',
                   where=f"codigo_entidad='{ENTIDAD}' AND cuenta in({cods}) AND periodo in({pers})")
    gas = consulta('4f7r-epif', select='periodo,cuenta,nom_seccion_presupuestal,sum(pagos) as v', group='periodo,cuenta,nom_seccion_presupuestal',
                   where=f"codigo_entidad='{ENTIDAD}' AND nom_vigencia_del_gasto='VIGENCIA ACTUAL' AND cuenta in({cods}) AND periodo in({pers})")
    ing['v'] = ing['v'].astype(float)
    gas['v'] = gas['v'].astype(float)
    gas['sec'] = gas['nom_seccion_presupuestal'].str.replace('ENTIDADES TERRITORIALES - ', '').str.strip()
    c = d[d['id_año'] >= 2023]
    res = {}
    for nombre, x in [('ingresos', c[c['Código'].str[0] == '1'].merge(ing, left_on=['periodo', 'Código'], right_on=['periodo', 'cuenta'], how='outer', indicator=True)),
                      ('gastos', c[c['Código'].str[0] == '2'].merge(gas, left_on=['periodo', 'Código', 'sec'], right_on=['periodo', 'cuenta', 'sec'], how='outer', indicator=True))]:
        ambos = x[x['_merge'] == 'both']
        dif = ambos[(ambos[m] - ambos['v']).abs() > 1]
        solo_fuente = x[x['_merge'] == 'right_only']
        res[nombre] = dict(cotejadas=int(len(ambos)), iguales=int(len(ambos) - len(dif)), distintas=int(len(dif)),
                           solo_csv=int((x['_merge'] == 'left_only').sum()), solo_fuente=int(len(solo_fuente)),
                           periodos_nuevos_en_fuente=sorted(set(solo_fuente['periodo']) - set(c['periodo'])))
    nuevos = sorted(set(res['ingresos']['periodos_nuevos_en_fuente']) | set(res['gastos']['periodos_nuevos_en_fuente']))
    extra = {}
    for p in nuevos:
        fila = ing[(ing['periodo'] == p) & (ing['cuenta'] == '1')]
        if len(fila):
            extra[p] = {'recaudo_total': float(fila['v'].iloc[0])}
    out = dict(fecha=datetime.date.today().isoformat(), entidad=ENTIDAD, desde='2023-T1',
               hasta='%d-T%d' % (int(c['id_año'].max()), int(c[c['id_año'] == c['id_año'].max()]['q'].max())),
               ingresos=res['ingresos'], gastos=res['gastos'], nuevos_en_fuente=extra,
               conjuntos={'ingresos': '9axr-9gnb', 'gastos': '4f7r-epif'})
    (AQUI / 'verificacion_cuipo.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
