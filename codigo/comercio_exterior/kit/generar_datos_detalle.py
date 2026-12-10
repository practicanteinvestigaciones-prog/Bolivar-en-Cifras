from pathlib import Path
import csv, json, unicodedata, gzip
import pandas as pd

HERE = Path(__file__).resolve().parent
SITE = HERE.parents[2]
BASE = HERE / 'datos.json'
OUT = HERE / 'datos_detalle.json.gz'
DATA = SITE / 'datos'
START_YEAR = 2018

def norm(value):
    text = unicodedata.normalize('NFKD', str(value)).casefold()
    text = ''.join(ch for ch in text if not unicodedata.combining(ch))
    return ''.join(ch for ch in text if ch.isalnum())

def read_dim(filename, id_column, name_column):
    path = DATA / 'datos_procesados/comercio_exterior' / filename
    with path.open(encoding='utf-8-sig', newline='') as fh:
        return {int(row[id_column]): row[name_column] for row in csv.DictReader(fh)}

def main():
    base = json.loads(BASE.read_text(encoding='utf-8'))
    products = list(base['productos'])
    countries = list(base['paises'])
    product_index = {norm(long): i for i, (_, long) in enumerate(products)}
    for file, suf in [('producto_exp.csv', 'exp'), ('producto_imp.csv', 'imp')]:
        dim = read_dim(file, f'id_producto_{suf}', f'producto_name_{suf}')
        for name in dim.values():
            key = norm(name)
            if key not in product_index:
                product_index[key] = len(products)
                products.append([name, name])
    country_index = {norm(name): i for i, name in enumerate(countries)}
    country_dims = {}
    for file, suf in [('pais_exp.csv', 'exp'), ('pais_imp.csv', 'imp')]:
        dim = read_dim(file, f'id_pais_{suf}', f'pais_name_{suf}')
        country_dims[suf] = dim
        for name in dim.values():
            key = norm(name)
            if key not in country_index:
                country_index[key] = len(countries)
                countries.append(name)

    company_dims = {
        'exp': read_dim('empresa_exp.csv', 'id_empresa_exp', 'empresa_name_exp'),
        'imp': read_dim('empresa_imp.csv', 'id_empresa_imp', 'empresa_name_imp'),
    }
    # Las dimensiones empresariales mantienen el orden de índices que ya consume D.b.
    for flow in ('exp', 'imp'):
        if len(company_dims[flow]) != len(base[flow]['empresas']):
            raise ValueError(f'No coincide la dimensión de empresas de {flow} con D.{flow}.empresas')

    specs = {
        'exp': ('datos_procesados/comercio_exterior/Fact_exp.csv', 'valor_exp', 'id_empresa_exp', 'id_producto_exp', 'id_pais_exp', 'ADUANA_SALIDA'),
        'imp': ('datos_crudos/comercio_exterior/Fact_imp.csv', 'valor_imp', 'id_empresa_imp', 'id_producto_imp', 'id_pais_imp', 'ADUANA_PRESENTADA'),
    }
    output = {'productos_extra': products[len(base['productos']):], 'paises_extra': countries[len(base['paises']):], 'aduanas': {}, 'exp': {}, 'imp': {}, 'descripciones': {'historico': {}, 'vigente': {}}}
    for flow, (rel, value, company_col, product_col, country_col, customs_col) in specs.items():
        frame = pd.read_csv(DATA / rel, sep=';', decimal=',', encoding='utf-8-sig', low_memory=False, dtype={'SUBPARTIDA': str})
        year_col = next(c for c in frame.columns if c.startswith('id_a'))
        month_col = 'id_mes'
        product_dim = read_dim(f'producto_{flow}.csv', f'id_producto_{flow}', f'producto_name_{flow}')
        country_dim = country_dims[flow]
        frame['__y'] = frame[year_col].astype(int) - START_YEAR
        frame['__m'] = frame[month_col].astype(int)
        frame['__e'] = frame[company_col].astype(int) - 1
        frame['__p'] = frame[product_col].map(lambda i: product_index[norm(product_dim[int(i)])])
        frame['__c'] = frame[country_col].map(lambda i: country_index[norm(country_dim[int(i)])])
        frame['__aduana_nombre'] = frame[customs_col].fillna('Sin dato').astype(str)
        customs = sorted(frame['__aduana_nombre'].unique(), key=lambda s: norm(s))
        customs_index = {name: i for i, name in enumerate(customs)}
        frame['__d'] = frame['__aduana_nombre'].map(customs_index).astype(int)
        frame[value] = pd.to_numeric(frame[value], errors='raise')
        groups = frame.groupby(['__y','__m','__e','__p','__c','__d','SUBPARTIDA'], sort=True, dropna=False)[value].sum().reset_index()
        # Redondeo decimal acotado al nivel de los hechos procesados.
        groups[value] = groups[value].round(2)
        if groups['__e'].min() < 0 or groups['__e'].max() >= len(base[flow]['empresas']):
            raise ValueError(f'ID empresarial fuera de rango en {flow}')
        output['aduanas'][flow] = customs
        output[flow] = {
            'y': groups['__y'].astype(int).tolist(),
            'm': groups['__m'].astype(int).tolist(),
            'e': groups['__e'].astype(int).tolist(),
            'p': groups['__p'].astype(int).tolist(),
            'c': groups['__c'].astype(int).tolist(),
            'd': groups['__d'].astype(int).tolist(),
            's': groups['SUBPARTIDA'].astype(str).str.zfill(10).tolist(),
            'v': groups[value].astype(float).tolist(),
        }
        yearly = frame.groupby('__y')[value].sum()
        old = pd.Series(base[flow]['a']['v']).groupby(base[flow]['a']['y']).sum()
        diffs = {int(y): float(yearly.get(y, 0) - old.get(y, 0)) for y in sorted(set(yearly.index) | set(old.index))}
        if any(abs(delta) > 100 for delta in diffs.values()):
            raise ValueError(f'La agregación fuente de {flow} no coincide con el JSON; diferencias USD: {diffs}')
        print(f'{flow}: {len(frame):,} filas fuente -> {len(groups):,} filas mensuales agregadas; diferencias anuales USD {diffs}')
    # Descripciones arancelarias disponibles en la correlativa; valores siempre proceden del cubo.
    corr_path = DATA / 'datos_crudos/comercio_exterior/Correlativa.xlsx'
    corr = pd.read_excel(corr_path, sheet_name=0)
    code_col = next(c for c in corr.columns if c.startswith('Subpartida'))
    year_desc_col = next(c for c in corr.columns if c.startswith('A') and len(c) < 6)
    desc_col = next(c for c in corr.columns if c.startswith('Descrip'))
    valid_col = 'Vigencia'
    corr = corr[[code_col, year_desc_col, desc_col, valid_col]].dropna(subset=[code_col, desc_col]).copy()
    corr[code_col] = corr[code_col].astype(str).str.replace(r'\.0$', '', regex=True).str.zfill(10)
    corr[year_desc_col] = pd.to_numeric(corr[year_desc_col], errors='coerce')
    corr = corr.dropna(subset=[year_desc_col])
    used_codes = set(output['exp']['s']) | set(output['imp']['s'])
    corr = corr[corr[code_col].isin(used_codes)].sort_values([code_col, year_desc_col])
    for year, rows in corr[corr[year_desc_col].between(2018, 2023)].groupby(year_desc_col):
        output['descripciones']['historico'][str(int(year))] = dict(zip(rows[code_col], rows[desc_col].astype(str)))
    for code, rows in corr.groupby(code_col):
        current = rows[rows[valid_col].astype(str).str.casefold().isin(['si', 's?'])]
        row = current.iloc[-1] if not current.empty else rows.iloc[-1]
        output['descripciones']['vigente'][code] = str(row[desc_col])
    output['productos_extra'] = products[len(base['productos']):]
    output['paises_extra'] = countries[len(base['paises']):]
    raw = json.dumps(output, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    OUT.write_bytes(gzip.compress(raw, compresslevel=9, mtime=0))
    print(f'Escrito {OUT} ({OUT.stat().st_size:,} bytes comprimidos, {len(raw):,} sin comprimir)')

if __name__ == '__main__':
    main()
