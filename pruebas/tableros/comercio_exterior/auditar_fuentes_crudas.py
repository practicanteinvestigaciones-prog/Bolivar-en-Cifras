"""Cotejo mensual de extractos originales locales y cubos, sin reescribir fuentes."""
import csv
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

SITE = Path(__file__).resolve().parents[3]
RAW = SITE / 'datos/datos_crudos/comercio_exterior'
OUT = Path(__file__).resolve().parent / 'revision_20261208'


def main():
    report = {}
    corrections = list(csv.DictReader((RAW/'correcciones.csv').open(encoding='utf-8-sig',newline='')))
    for f, file, value, date, nit, rel in [
        ('exp','ExpBol2018-2026.csv','VALOR_FOB_USD','FECHA_PROCESO','NIT_EXPORTADOR','datos_procesados/comercio_exterior/Fact_exp.csv'),
        ('imp','ImpBol2018-2026.csv','VALOR_CIF_USD','FECHA_PRESENTACION','NIT_IMPORTADOR','datos_crudos/comercio_exterior/Fact_imp.csv')]:
        totals = defaultdict(Decimal)
        corrected = defaultdict(Decimal)
        found = [0] * len(corrections)
        count = 0
        with (RAW/file).open(encoding='utf-8-sig',newline='') as fh:
            for row in csv.DictReader(fh):
                period = row[date][:6]
                amount = Decimal(row[value])
                changed = amount
                for j,c in enumerate(corrections):
                    if c['tipo']==f and c['mes']==period and c['nit']==row[nit] and c['subpartida']==row['SUBPARTIDA'] and Decimal(c['valor_en_dta'])==amount:
                        changed = Decimal(c['valor_corregido']);found[j]+=1
                totals[period]+=amount
                corrected[period]+=changed
                count+=1
        fact = defaultdict(Decimal)
        with (SITE/'datos'/rel).open(encoding='utf-8-sig',newline='') as fh:
            for row in csv.DictReader(fh,delimiter=';'):
                year = next(v for k,v in row.items() if k.startswith('id_a'))
                period = year + row['id_mes'].zfill(2)
                fact[period] += Decimal(row[f'valor_{f}'].replace(',','.'))
        differences = {p:float(fact[p]-corrected[p]) for p in sorted(set(fact)|set(corrected)) if abs(fact[p]-corrected[p])>Decimal('.02')}
        report[f] = {'archivo':file,'filas':count,'diferencias_mensuales_usd_tras_correcciones_documentadas':differences,
                     'coincidencias_correcciones':found,'meses':len(totals),'conciliacion_mensual':not differences,
                     'diferencias_sin_correccion_usd':{p:float(fact[p]-totals[p]) for p in sorted(totals) if abs(fact[p]-totals[p])>Decimal('.02')}}
    OUT.mkdir(exist_ok=True)
    (OUT/'fuentes_crudas.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=True,indent=2))


if __name__ == '__main__':
    main()
