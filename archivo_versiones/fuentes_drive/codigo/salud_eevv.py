"""
Salud · Mortalidad infantil, en la niñez, materna, IRA, EDA, desnutrición y suicidio — DANE, Estadísticas Vitales
FUENTE OFICIAL de estos indicadores (decisión de Marcela, 19-oct-2026): microdatos de nacimientos y defunciones no
fetales del DANE por municipio de RESIDENCIA, 2019 en adelante (los baja y agrega `descargar_eevv_microdatos.py`).
Reemplaza a la serie del SIIS-PDSP y a las cifras que traía el archivo de la Gobernación para estos indicadores.

Indicadores (el ID es el del PDSP, solo como identificador estable):
  6260  mortalidad infantil        defunciones <1 año ÷ nacidos vivos × 1.000
  6261  mortalidad en la niñez     defunciones <5 años ÷ nacidos vivos × 1.000
  6249  razón de mortalidad materna a 42 días: muertes con causa básica O00-O95 y O98-O99 (sin las tardías O96-O97)
        ÷ nacidos vivos × 100.000
  6265  mortalidad por IRA <5 años      (CAUSA_667 108) ÷ población <5 años × 100.000
  6264  mortalidad por EDA <5 años      (CAUSA_667 101) ÷ población <5 años × 100.000
  6611  mortalidad por desnutrición <5  (CAUSA_667 602) ÷ población <5 años × 100.000
  9263  mortalidad por suicidio         (CAUSA_667 511) ÷ población total × 100.000
Población: proyecciones DANE por municipio y edad simple (PPED, 2018-2042), la misma que usa Demografía. Nacidos vivos
y defunciones: por residencia de la madre / del fallecido.

Cifras: definitivas hasta 2024; 2025 es preliminar (AÑO_PRELIMINAR). Cuando el DANE publique el definitivo de 2025,
volver a bajarlo (`python descargar_eevv_microdatos.py 2025`) y subir AÑO_PRELIMINAR.
Con pocos casos las tasas municipales saltan mucho (una muerte entre 150 nacimientos son 6,7 por mil): por eso cada fila
trae numerador y denominador.

Salidas (CSV_Indicadores/salud/, sep=";", decimal=","):
  fact_mortalidad_eevv_municipio.csv      46 municipios de Bolívar (con Cartagena)
  fact_mortalidad_eevv_departamento.csv   8 departamentos del Caribe y el total nacional («00»)
  indicadores_mortalidad_eevv.csv         id_indicador, indicador, unidad, definición
  Columnas de los hechos: cod_divipola, id_año, id_indicador, numerador, denominador, valor, Estado_cifra

Uso:       python descargar_eevv_microdatos.py     (una vez, o cuando el DANE publique un año)
           python salud_eevv.py
Requiere:  pandas y python-calamine (la primera vez lee el Excel de población de 125 MB y guarda un resumen)
"""

import pandas as pd

from config import RUTA_CSV_INDICADORES, RUTA_DATA_ORIGINAL
from dimensiones import CARIBE, validar_llaves

RUTA_EEVV = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "eevv_microdatos"
RUTA_PPED = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "PPED-AreaSexoEdadMun-2018-2042_VP.xlsx"
CACHE_POBLACION = RUTA_EEVV / "poblacion_menores_5.csv"
RUTA_SALIDA = RUTA_CSV_INDICADORES / "salud"
AÑO_PRELIMINAR = 2025
HOJA_PPED = "PobMunicipalxÁreaSexoEdad"

# id -> (nombre, unidad, factor, indicador del numerador, denominador, definición)
INDICADORES = {
    "6260": ("Tasa de mortalidad infantil (menores de 1 año)", "por 1.000 nacidos vivos", 1_000,
             ["def_menor1"], "nv", "Defunciones de menores de 1 año ÷ nacidos vivos, por residencia"),
    "6261": ("Tasa de mortalidad en la niñez (menores de 5 años)", "por 1.000 nacidos vivos", 1_000,
             ["def_menor1", "def_1a4"], "nv", "Defunciones de menores de 5 años ÷ nacidos vivos, por residencia"),
    "6249": ("Razón de mortalidad materna a 42 días", "por 100.000 nacidos vivos", 100_000,
             ["mat_temprana"], "nv", "Muertes con causa básica O00-O95 y O98-O99 (sin tardías O96-O97) ÷ nacidos vivos"),
    "6265": ("Tasa de mortalidad por IRA en menores de 5 años", "por 100.000 menores de 5 años", 100_000,
             ["ira_menor5"], "pob_menor5", "Defunciones por infecciones respiratorias agudas (grupo 108) ÷ población <5 años"),
    "6264": ("Tasa de mortalidad por EDA en menores de 5 años", "por 100.000 menores de 5 años", 100_000,
             ["eda_menor5"], "pob_menor5", "Defunciones por enfermedades infecciosas intestinales (grupo 101) ÷ población <5 años"),
    "6611": ("Tasa de mortalidad por desnutrición en menores de 5 años", "por 100.000 menores de 5 años", 100_000,
             ["desnutricion_menor5"], "pob_menor5", "Defunciones por deficiencias y anemias nutricionales (grupo 602) ÷ población <5 años"),
    "9263": ("Tasa de mortalidad por suicidio", "por 100.000 habitantes", 100_000,
             ["suicidio"], "pob_total", "Defunciones por lesiones autoinfligidas (grupo 511) ÷ población total"),
}


def poblacion():
    """Población <5 años y total por municipio y año (PPED, fila de área «Total»). Guarda un resumen pequeño."""
    if CACHE_POBLACION.exists():
        return pd.read_csv(CACHE_POBLACION, sep=";", dtype={"cod_divipola": str})
    if not RUTA_PPED.exists():
        raise SystemExit(f"Falta {RUTA_PPED.name}. Se baja con: python descargar_poblacion.py")
    print("  Leyendo las proyecciones de población (125 MB, ~1 minuto)…")
    cab = pd.read_excel(RUTA_PPED, sheet_name=HOJA_PPED, header=None, engine="calamine", nrows=10)
    nombres = [str(x) if pd.notna(x) else "" for x in cab.iloc[8].tolist()]
    edades = {i: n for i, n in enumerate(nombres)
              if n.startswith("Total ") and len(n.split()) > 1 and n.split()[1].isdigit() and int(n.split()[1]) <= 4}
    if len(edades) != 5:
        raise SystemExit(f"No encontré las columnas «Total 0..4 años» en la hoja de población: {edades}")
    cols = [2, 4, 5, 6] + list(edades)
    df = pd.read_excel(RUTA_PPED, sheet_name=HOJA_PPED, header=None, engine="calamine", skiprows=9, usecols=cols)
    df.columns = ["cod_divipola", "id_año", "area", "pob_total"] + [f"e{i}" for i in range(5)]
    df = df[df["area"].astype(str).str.strip() == "Total"].copy()
    df["cod_divipola"] = (pd.to_numeric(df["cod_divipola"], errors="coerce").dropna().astype(int)
                          .astype(str).str.zfill(5))
    df = df.dropna(subset=["cod_divipola"])
    df["id_año"] = pd.to_numeric(df["id_año"], errors="coerce").astype(int)
    df["pob_menor5"] = df[[f"e{i}" for i in range(5)]].apply(pd.to_numeric, errors="coerce").sum(axis=1)
    df["pob_total"] = pd.to_numeric(df["pob_total"], errors="coerce")
    out = df[["cod_divipola", "id_año", "pob_menor5", "pob_total"]]
    out.to_csv(CACHE_POBLACION, sep=";", index=False)
    return out


def conteos():
    archivos = sorted(RUTA_EEVV.glob("eevv_*.csv"))
    if not archivos:
        raise SystemExit(f"No hay agregados en {RUTA_EEVV}. Corre primero: python descargar_eevv_microdatos.py")
    df = pd.concat([pd.read_csv(a, sep=";", dtype={"cod_divipola": str}) for a in archivos], ignore_index=True)
    return df.pivot_table(index=["cod_divipola", "id_año"], columns="indicador", values="valor", aggfunc="sum",
                          fill_value=0).reset_index()


def tabla(base, territorios):
    """base: una fila por (cod_divipola, id_año) con conteos y población; territorios: códigos a publicar."""
    b = base[base["cod_divipola"].isin(territorios)]
    filas = []
    for i, (nombre, unidad, factor, num_cols, den_col, _) in INDICADORES.items():
        t = b[["cod_divipola", "id_año"]].copy()
        t["id_indicador"] = i
        t["numerador"] = b[num_cols].sum(axis=1)
        t["denominador"] = b[den_col]
        t["valor"] = (t["numerador"] / t["denominador"] * factor).where(t["denominador"] > 0)
        filas.append(t)
    out = pd.concat(filas, ignore_index=True)
    out["Estado_cifra"] = out["id_año"].map(lambda a: "Preliminar" if a >= AÑO_PRELIMINAR else "Definitiva")
    return out.sort_values(["id_indicador", "cod_divipola", "id_año"]).reset_index(drop=True)


def main():
    c = conteos()
    p = poblacion()
    años = sorted(c["id_año"].unique())
    dim = pd.read_csv(RUTA_CSV_INDICADORES / "_dimensiones" / "dim_territorio.csv", sep=";", dtype=str)
    municipios_validos = set(dim.loc[dim["cod_divipola"].str.len() == 5, "cod_divipola"])
    # Se descartan residencias sin dato o fuera de la DIVIPOLA (p. ej. «00000», «99999»): no son un municipio
    descartados = c[~c["cod_divipola"].isin(municipios_validos)]
    if len(descartados):
        print(f"  Se dejan fuera {len(descartados)} filas con residencia sin municipio válido "
              f"({descartados['cod_divipola'].nunique()} códigos, p. ej. {sorted(descartados['cod_divipola'].unique())[:4]})")
    c = c[c["cod_divipola"].isin(municipios_validos)]
    base = c.merge(p, on=["cod_divipola", "id_año"], how="left")
    bolivar = sorted(dim.loc[(dim["cod_divipola"].str.len() == 5) & dim["cod_divipola"].str.startswith("13"), "cod_divipola"])
    if len(bolivar) != 46:
        raise SystemExit(f"dim_territorio trae {len(bolivar)} municipios de Bolívar, no 46")
    # municipios sin ningún evento en un año no aparecen en los conteos: se completan en cero
    malla = pd.MultiIndex.from_product([bolivar, años], names=["cod_divipola", "id_año"]).to_frame(index=False)
    base_mun = malla.merge(base, on=["cod_divipola", "id_año"], how="left")
    cols_cuenta = [c_ for c_ in c.columns if c_ not in ("cod_divipola", "id_año")]
    base_mun[cols_cuenta] = base_mun[cols_cuenta].fillna(0)

    # departamentos: suma de sus municipios; «00» = todo el país (con residencia en un municipio de Colombia)
    pob_cols = ["pob_menor5", "pob_total"]
    base["cod_dpto"] = base["cod_divipola"].str[:2]
    dep = base.groupby(["cod_dpto", "id_año"])[cols_cuenta + pob_cols].sum().reset_index().rename(columns={"cod_dpto": "cod_divipola"})
    nac = base.groupby("id_año")[cols_cuenta + pob_cols].sum().reset_index()
    nac.insert(0, "cod_divipola", "00")
    base_dep = pd.concat([dep, nac], ignore_index=True)

    hechos = {"fact_mortalidad_eevv_municipio.csv": tabla(base_mun, bolivar),
              "fact_mortalidad_eevv_departamento.csv": tabla(base_dep, list(CARIBE) + ["00"])}
    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    for nombre, df in hechos.items():
        if df.duplicated(["cod_divipola", "id_año", "id_indicador"]).any():
            raise ValueError(f"Filas repetidas en {nombre}")
        validar_llaves(df, nombre=f"Salud EEVV · {nombre}")
        df.to_csv(RUTA_SALIDA / nombre, sep=";", decimal=",", index=False)
        print(f"  {nombre}: {len(df)} filas · {df['cod_divipola'].nunique()} territorios · años {df['id_año'].min()}-{df['id_año'].max()} "
              f"· {df['id_indicador'].nunique()} indicadores")
    cat = pd.DataFrame([(i, v[0], v[1], v[5]) for i, v in INDICADORES.items()],
                       columns=["id_indicador", "indicador", "unidad", "definicion"])
    cat["fuente"] = "DANE, Estadísticas Vitales (microdatos)"
    cat.to_csv(RUTA_SALIDA / "indicadores_mortalidad_eevv.csv", sep=";", index=False)
    sin_pob = base_mun[base_mun["pob_menor5"].isna()]
    if len(sin_pob):
        print(f"  OJO: {len(sin_pob)} municipio-año sin población en el PPED (se deja la tasa vacía)")
    print(f"Guardado en: {RUTA_SALIDA}")


if __name__ == "__main__":
    main()
