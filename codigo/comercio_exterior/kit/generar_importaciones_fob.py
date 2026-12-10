"""Añade FOB desde el extracto original, alineado con el detalle CIF preservado."""
import csv
import gzip
import hashlib
import json
import unicodedata
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parents[2]
RAW = SITE / 'datos/datos_crudos/comercio_exterior/ImpBol2018-2026.csv'
DETAIL = HERE / 'datos_detalle.json.gz'
OUT = HERE / 'importaciones_fob.json.gz'


def norm(value):
    return ''.join(c for c in unicodedata.normalize('NFKD', value).casefold() if c.isalnum() and not unicodedata.combining(c))


def generar():
    base = json.loads((HERE / 'datos.json').read_text('utf-8'))
    detail = json.loads(gzip.decompress(DETAIL.read_bytes()))
    d = detail['imp']
    countries = base['paises'] + detail['paises_extra']
    # Nombres exactos de la dimensión, como en el constructor del cubo CIF.
    with (SITE / 'datos/datos_procesados/comercio_exterior/empresa_imp.csv').open(encoding='utf-8-sig', newline='') as fh:
        companies = {int(r['id_empresa_imp']) - 1: r['empresa_name_imp'] for r in csv.DictReader(fh)}
    def key(i):
        return (str(base['anio0'] + d['y'][i]) + str(d['m'][i]).zfill(2),
                companies[d['e'][i]], norm(countries[d['c'][i]]),
                detail['aduanas']['imp'][d['d'][i]], d['s'][i])
    keys = [key(i) for i in range(len(d['v']))]
    if len(set(keys)) != len(keys):
        raise ValueError('Claves duplicadas en el detalle CIF')
    amounts = defaultdict(lambda: [Decimal(0), Decimal(0)])
    monthly = defaultdict(lambda: [Decimal(0), Decimal(0)])
    count = 0
    other_destinations = defaultdict(int)
    with RAW.open(encoding='utf-8-sig', newline='') as fh:
        for r in csv.DictReader(fh):
            if r['DEPARTAMENTO_DESTINO'] != 'BOLIVAR':
                if r['NIT_IMPORTADOR'] != '900112515':
                    raise ValueError('Destino fuera de Bolívar sin la excepción preexistente de Reficar')
                other_destinations[r['DEPARTAMENTO_DESTINO']] += 1
            k = (r['FECHA_PRESENTACION'][:6], r['NOMBRE_IMPORTADOR'], norm(r['PAIS_ORIGEN']),
                 r['ADUANA_PRESENTADA'] or 'Sin dato', r['SUBPARTIDA'].zfill(10))
            fob, cif = Decimal(r['VALOR_FOB_USD']), Decimal(r['VALOR_CIF_USD'])
            if not fob.is_finite() or not cif.is_finite() or fob < 0 or cif < 0:
                raise ValueError(f'Valor inválido: {k}')
            amounts[k][0] += fob
            amounts[k][1] += cif
            monthly[k[0]][0] += fob
            monthly[k[0]][1] += cif
            count += 1
    if set(keys) != set(amounts):
        raise ValueError(f'Claves sin conciliar: {len(set(keys) ^ set(amounts))}; detalle: {next(iter(set(keys)-set(amounts)), None)}; fuente: {next(iter(set(amounts)-set(keys)), None)}')
    values = []
    for i, k in enumerate(keys):
        if abs(amounts[k][1] - Decimal(str(d['v'][i]))) > Decimal('0.005'):
            raise ValueError(f'CIF no conciliado: {k}')
        values.append(float(amounts[k][0].quantize(Decimal('.01'))))
    payload = {'sha256_detalle': hashlib.sha256(DETAIL.read_bytes()).hexdigest(), 'fob': values}
    OUT.write_bytes(gzip.compress(json.dumps(payload, separators=(',', ':')).encode(), mtime=0))
    report = {'fuente': str(RAW.relative_to(SITE)), 'sha256_fuente': hashlib.sha256(RAW.read_bytes()).hexdigest(),
              'sha256_detalle': payload['sha256_detalle'], 'registros_fuente': count,
              'grupos_conciliados_cif': len(values), 'formula_balanza': 'Exportaciones FOB - Importaciones FOB',
              'destinos_distintos_bolivar_en_extracto_preservado': dict(other_destinations),
              'formula_cobertura': '100 * Exportaciones FOB / Importaciones FOB',
              'meses': {k: {'fob_usd': str(v[0]), 'cif_usd': str(v[1])} for k, v in sorted(monthly.items())}}
    (HERE / 'procedencia_fob.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), 'utf-8')
    print(f'{count} registros originales; {len(values)} grupos CIF conciliados; FOB incorporado sin estimación.')


if __name__ == '__main__':
    generar()
