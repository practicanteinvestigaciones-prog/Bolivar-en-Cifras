"""
Comercio exterior — paso 3: arma las tablas del tablero (hechos + dimensiones) con el modelo común.

Entrada:  Data_original/Comercio Exterior/ExpBol2018-2026.csv e ImpBol2018-2026.csv  (los deja
          comercio_exterior_consolidar.py) y Capitulo_arancel.xlsx.
Salida:   CSV_Indicadores/Comercio Exterior/Exportaciones/ y /Importaciones/
            Fact_exp.csv  (sep «;», decimal «,», como el original)
            empresa_exp.csv, pais_exp.csv, producto_exp.csv   (y los equivalentes _imp)

Qué cambia frente al notebook (Procesamiento_Bolivar_En_Cifras final 2026, celdas 423-477):
  - Llaves del modelo común: `id_año` = año real (ya no 1..8), `id_mes` = 1..12 (ya no el mes escrito) y
    `cod_divipola` = "13" (todo es del departamento de Bolívar). Ya no se generan año_exp.csv ni año_imp.csv:
    el año vive en dim_tiempo y el mes en dim_mes.
  - IDs estables: empresa y país conservan el ID que ya tenían en el tablero (se siembran con las tablas
    de CSV_Indicadores_ORIGINAL) y los nuevos reciben el siguiente número; no se reasignan nunca. El producto
    usa como ID el capítulo arancelario (1-97), que no cambia.
  - Las dimensiones pasan de .xlsx a .csv (como el resto del proyecto) y la de empresa trae el NIT.
  - Subpartida siempre de 10 dígitos con ceros a la izquierda (el notebook solo corregía las de 9; las de 8
    dígitos quedaban con el capítulo mal).
  - Los capítulos que no están en Capitulo_arancel.xlsx ya no se pierden en silencio (el groupby del notebook
    descartaba las filas sin descripción): quedan como «Capítulo NN sin descripción».
  - 2021 ya no está duplicado (ver comercio_exterior_consolidar.py).

Uso:     python comercio_exterior.py            (después de comercio_exterior_consolidar.py)
         python comercio_exterior.py --validar  (compara contra lo que hoy publica el tablero)
"""
import sys
import pandas as pd

from bolivar_en_cifras.procesamiento.dimensiones import COD_BOLIVAR, validar_llaves

from bolivar_en_cifras.procesamiento.config import entrada, archivo_entrada, salida

ENTRADA = entrada("comercio_exterior")
SALIDA = salida("comercio_exterior")
ORIGINAL = entrada("comercio_exterior", "csv_indicadores_original")

T = {
    'exp': dict(carpeta='Exportaciones', crudo='ExpBol2018-2026.csv', fecha='FECHA_PROCESO', empresa='RAZON_SOCIAL_EXPORTADOR',
                nit='NIT_EXPORTADOR', pais='PAIS_DESTINO_FINAL', valor='VALOR_FOB_USD', aduana='ADUANA_SALIDA',
                col_empresa='id_empresa_exp', col_pais='id_pais_exp', col_prod='id_producto_exp', col_valor='valor_exp',
                n_empresa='empresa_name_exp', n_pais='pais_name_exp', n_prod='producto_name_exp', nit_col='nit_empresa_exp',
                old_empresa=('empresa_exp.csv', 'empresa_name_exp', 'id_empresa_exp'), old_pais=('pais_exp.xlsx', 'pais_name_exp', 'id_pais_exp')),
    'imp': dict(carpeta='Importaciones', crudo='ImpBol2018-2026.csv', fecha='FECHA_PRESENTACION', empresa='NOMBRE_IMPORTADOR',
                nit='NIT_IMPORTADOR', pais='PAIS_ORIGEN', valor='VALOR_CIF_USD', aduana='ADUANA_PRESENTADA',
                col_empresa='id_empresa_imp', col_pais='id_pais_imp', col_prod='id_producto_imp', col_valor='valor_imp',
                n_empresa='empresa_name_imp', n_pais='pais_name_imp', n_prod='producto_name_imp', nit_col='nit_empresa_imp',
                old_empresa=('empresa_imp.xlsx', 'empresa importadora_name_imp', 'id_empresa importadora_imp'), old_pais=('pais_imp.csv', 'pais_name_imp', 'id_pais_imp')),
}


def leer_viejo(carpeta, spec):
    archivo, ncol, icol = spec
    ruta = ORIGINAL / carpeta / archivo
    if not ruta.exists():
        raise FileNotFoundError(f"Falta la dimensión de IDs preservados: {ruta}")
    d = pd.read_excel(ruta) if archivo.endswith('xlsx') else pd.read_csv(ruta)
    return dict(zip(d[ncol], d[icol].astype(int)))


def ids_estables(nombres, dim_nueva, semilla, col_nombre, col_id):
    """Cada nombre conserva su ID. Prioridad: la dimensión nueva ya generada, luego la del tablero actual.
    Los nombres que nunca se vieron reciben el siguiente número, en orden alfabético (reproducible)."""
    ids = dict(semilla)
    if dim_nueva.exists():
        d = pd.read_csv(dim_nueva)
        ids.update(dict(zip(d[col_nombre], d[col_id].astype(int))))
    siguiente = max(ids.values(), default=0) + 1
    for n in sorted(set(nombres) - set(ids)):
        ids[n] = siguiente
        siguiente += 1
    return ids


def capitulos():
    c = pd.read_excel(ENTRADA / 'Capitulo_arancel.xlsx').drop(columns=['Seccion_arancel', 'Descripción_seccion_arancel'], errors='ignore')
    c['Capitulo_arancel'] = c['Capitulo_arancel'].astype(int)
    return c.set_index('Capitulo_arancel')['Descripción_capitulo_arancel'].to_dict()


def construir(tipo):
    t = T[tipo]
    x = pd.read_csv(archivo_entrada("comercio_exterior", t["crudo"]), dtype=str)
    x['id_año'] = x[t['fecha']].str[:4].astype(int)
    x['id_mes'] = x[t['fecha']].str[4:6].astype(int)
    x['SUBPARTIDA'] = x['SUBPARTIDA'].str.zfill(10)
    x['cap'] = x['SUBPARTIDA'].str[:2].astype(int)
    x[t['valor']] = x[t['valor']].astype(float)
    cap = capitulos()
    sin_desc = sorted(set(x['cap']) - set(cap))
    x['producto'] = x['cap'].map(cap)
    x.loc[x['producto'].isna(), 'producto'] = x['cap'].map(lambda c: f'Capítulo {c:02d} sin descripción')

    out_dir = SALIDA / t['carpeta']
    out_dir.mkdir(parents=True, exist_ok=True)
    # --- empresa y país con IDs estables
    ie = ids_estables(x[t['empresa']].dropna(), out_dir / f"empresa_{tipo}.csv", leer_viejo(t['carpeta'], t['old_empresa']), t['n_empresa'], t['col_empresa'])
    ip = ids_estables(x[t['pais']].dropna(), out_dir / f"pais_{tipo}.csv", leer_viejo(t['carpeta'], t['old_pais']), t['n_pais'], t['col_pais'])
    nit_modal = x.dropna(subset=['NIT_EXPORTADOR' if tipo == 'exp' else 'NIT_IMPORTADOR']).groupby(t['empresa'])[t['nit']].agg(lambda s: s.mode().iat[0])
    dim_emp = pd.DataFrame({t['col_empresa']: list(ie.values()), t['n_empresa']: list(ie.keys())}).sort_values(t['col_empresa'])
    dim_emp[t['nit_col']] = dim_emp[t['n_empresa']].map(nit_modal)
    dim_pais = pd.DataFrame({t['col_pais']: list(ip.values()), t['n_pais']: list(ip.keys())}).sort_values(t['col_pais'])
    dim_prod = pd.DataFrame({t['col_prod']: sorted(x['cap'].unique())})
    dim_prod[t['n_prod']] = dim_prod[t['col_prod']].map(dict(zip(x['cap'], x['producto'])))
    # --- hecho: misma agrupación que el notebook, con las llaves nuevas
    x[t['col_empresa']] = x[t['empresa']].map(ie)
    x[t['col_pais']] = x[t['pais']].map(ip)
    x[t['col_prod']] = x['cap']
    llaves = ['id_año', 'id_mes', t['col_empresa'], t['col_prod'], t['col_pais'], 'SUBPARTIDA', t['aduana']]
    h = x.groupby(llaves, dropna=False)[t['valor']].sum().reset_index().rename(columns={t['valor']: t['col_valor']})
    h.insert(0, 'cod_divipola', COD_BOLIVAR)
    h = h[['cod_divipola', 'id_año', 'id_mes', t['col_empresa'], t['col_prod'], t['col_pais'], t['aduana'], 'SUBPARTIDA', t['col_valor']]]
    validar_llaves(h, mes='id_mes', nombre=f'Comercio exterior {tipo}')
    assert h[[t['col_empresa'], t['col_pais'], t['col_prod']]].notna().all().all(), 'hay llaves sin dimensión'

    h.to_csv(out_dir / f'Fact_{tipo}.csv', sep=';', decimal=',', index=False, encoding='utf-8')
    dim_emp.to_csv(out_dir / f'empresa_{tipo}.csv', index=False, encoding='utf-8')
    dim_pais.to_csv(out_dir / f'pais_{tipo}.csv', index=False, encoding='utf-8')
    dim_prod.to_csv(out_dir / f'producto_{tipo}.csv', index=False, encoding='utf-8')
    print(f"== {t['carpeta']}: {len(h):,} filas de hecho, {len(dim_emp):,} empresas ({len(set(ie) - set(leer_viejo(t['carpeta'], t['old_empresa'])))} nuevas), "
          f"{len(dim_pais)} países ({len(set(ip) - set(leer_viejo(t['carpeta'], t['old_pais'])))} nuevos), {len(dim_prod)} capítulos")
    if sin_desc:
        print(f'   capítulos sin descripción en Capitulo_arancel.xlsx: {sin_desc}')
    print((h.groupby('id_año')[t['col_valor']].sum() / 1e6).round(1).rename('USD millones').to_string())
    return h


def validar(tipo):
    """Compara el hecho nuevo con el que hoy publica el tablero (CSV_Indicadores_ORIGINAL), por año y por mes."""
    t = T[tipo]
    nuevo = pd.read_csv(SALIDA / t['carpeta'] / f'Fact_{tipo}.csv', sep=';', decimal=',', dtype={'cod_divipola': str, 'SUBPARTIDA': str})
    viejo = pd.read_csv(ORIGINAL / t['carpeta'] / f'Fact_{tipo}.csv', sep=';', decimal=',', dtype={'SUBPARTIDA': str})
    anos = pd.read_csv(ORIGINAL / t['carpeta'] / f'año_{tipo}.csv')
    viejo['id_año'] = viejo[f'id_año_{tipo}'].map(dict(zip(anos[anos.columns[1]], anos[anos.columns[0]]))) if anos.columns[0].startswith('id') is False else \
        viejo[f'id_año_{tipo}'].map(dict(zip(anos[anos.columns[0]], anos[anos.columns[1]])))
    mes = {m: i + 1 for i, m in enumerate(['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'])}
    viejo['id_mes'] = viejo['Mes'].map(mes)
    a = nuevo.groupby(['id_año', 'id_mes'])[t['col_valor']].sum().rename('nuevo')
    b = viejo.groupby(['id_año', 'id_mes'])[t['col_valor']].sum().rename('tablero_actual')
    r = pd.concat([a, b], axis=1)
    r['dif'] = (r['nuevo'].fillna(0) - r['tablero_actual'].fillna(0))
    pd.options.display.float_format = '{:,.0f}'.format
    por_anio = r.groupby('id_año').agg(nuevo=('nuevo', 'sum'), tablero_actual=('tablero_actual', 'sum'), dif=('dif', 'sum'), meses_con_dif=('dif', lambda s: int((s.abs() > 1).sum())))
    print(f"== Validación {t['carpeta']} (USD): nuevo vs tablero actual"); print(por_anio.to_string())
    return r


if __name__ == '__main__':
    tipos = [a for a in sys.argv[1:] if a in T] or ['exp', 'imp']
    for tipo in tipos:
        if not (archivo_entrada("comercio_exterior", T[tipo]["crudo"])).exists():
            print(f'{tipo}: falta {T[tipo]["crudo"]} (corre comercio_exterior_consolidar.py)')
            continue
        construir(tipo)
        if '--validar' in sys.argv:
            validar(tipo)
