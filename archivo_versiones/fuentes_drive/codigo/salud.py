"""
Salud (parte 1) — afiliación al sistema de salud y coberturas de vacunación por departamento
Reemplaza las celdas 773-787 del notebook, sin capacidad instalada ni mortalidad (son la parte 2)
y sin «centro de atención» (datos personales: no se toca).

Fuentes (rastreadas el 13-oct-2026, ver bitácora):
  - Afiliación: Ministerio de Salud, «Cifras de afiliación en salud»
    (minsalud.gov.co/Proteccion-Social/Paginas/cifras-aseguramiento-salud.aspx). Las cinco medidas del
    tablero (Afiliados, Contributivo, Subsidiado, Excepción & Especiales, Población DANE) son las de la hoja
    «CoberturaDepartamento» de los ZIP mensuales. `python descargar_afiliacion.py` los baja (solo jul-2025
    en adelante); el corte de diciembre de cada año entra a fact_afiliacion y manda sobre el tablero.
    El histórico dic-2018 a dic-2024 solo existe en el tablero Tableau (sin descarga): sale de TABDEP SALUD.xlsx.
  - Vacunación (decisión de Marcela, 23-oct-2026): solo nivel departamental y solo el porcentaje de cobertura,
    12 vacunas aprobadas (sin influenza ni DPT3: la protección contra difteria-tos ferina-tétanos en menores de
    1 año se mide con PENTA3). Fuente: SISPRO-PAI del Ministerio de Salud, descarga manual de Liced
    (ENCARGO_8) en `vacunacion_sispro_departamento.csv`. Los años cuyo dato viene de otra fuente (Tdap
    gestantes 2018, 2021 y 2022: repositorio de coberturas del Ministerio) se rotulan en `fuente` y
    `nota_fuente`. Los municipios NO se publican hasta que el ENCARGO_8_1 consiga una fuente con la misma meta.
  Entradas: COPIAS en Data_original/salud/ de «TABDEP SALUD.xlsx» y `vacunacion_sispro_departamento.csv`
  (el notebook las leía de la carpeta del CEDEC, que no se toca).

Llaves (modelo común, ENCARGO_6 §8): cod_divipola (texto) e id_año (año real).
Ya no se generan tabla_año_salud.csv ni tabla_dpto_salud.csv (las reemplazan dim_tiempo y
dim_territorio). fact_afiliacion conserva las medidas COMO FILAS (columna «medidas»).

Uso:       python salud.py
Resultado: CSV_Indicadores/salud/  fact_afiliacion.csv, fact_vacunacion.csv
Requiere:  pandas y openpyxl (vienen con Anaconda)
"""

import pandas as pd

from config import RUTA_CSV_INDICADORES, RUTA_DATA_ORIGINAL
from dimensiones import cod_territorio, validar_llaves

RUTA_ENTRADA = RUTA_DATA_ORIGINAL / "salud"
ARCHIVO_AFILIACION = RUTA_ENTRADA / "TABDEP SALUD.xlsx"
ARCHIVO_VACUNACION = RUTA_ENTRADA / "vacunacion_sispro_departamento.csv"
ARCHIVO_AFILIACION_MINSALUD = (RUTA_DATA_ORIGINAL / "_descargas_crudas" / "minsalud_afiliacion"
                               / "afiliacion_departamento.csv")
ARCHIVO_CORRECCIONES = RUTA_ENTRADA / "correcciones_afiliacion.csv"
# Columnas de la hoja «CoberturaDepartamento» -> medidas de fact_afiliacion (la población ya se llama así)
MEDIDAS_MINISTERIO = ("Contributivo", "Subsidiado", "Excepción & Especiales", "Afiliados", "Población DANE")
RUTA_SALIDA = RUTA_CSV_INDICADORES / "salud"

# Los 8 departamentos del Caribe (el Excel de vacunación trae todo el país; el notebook filtraba así)
CARIBE = ["08", "13", "20", "23", "44", "47", "70", "88"]


def _llaves(df, col_depto, col_año, errores="raise"):
    df = df.dropna(subset=[col_depto, col_año]).copy()
    df["cod_divipola"] = cod_territorio(df[col_depto].astype(str).str.strip(), nivel="departamento",
                                        permitir_nacional=False, errores=errores)
    df["id_año"] = df[col_año].astype(int)
    return df


def afiliacion_ministerio():
    """Cortes de diciembre bajados por descargar_afiliacion.py, en la forma de fact_afiliacion (o None)."""
    if not ARCHIVO_AFILIACION_MINSALUD.exists():
        return None
    df = pd.read_csv(ARCHIVO_AFILIACION_MINSALUD, sep=";", decimal=",", dtype={"IdDepartamento": str})
    df = df[df["periodo"] % 100 == 12].copy()
    if df.empty:
        return None
    df["id_año"] = df["periodo"] // 100
    # «SIN UBICACIÓN», el total nacional, etc. no se reconocen y quedan vacíos; luego nos quedamos con el Caribe
    df["cod_divipola"] = cod_territorio(df["Departamento"], nivel="departamento",
                                        permitir_nacional=False, errores="nan")
    df = df[df["cod_divipola"].isin(CARIBE)]
    for año, g in df.groupby("id_año"):
        faltan = sorted(set(CARIBE) - set(g["cod_divipola"]))
        if faltan:
            raise SystemExit(f"En la afiliación del Ministerio {año} no reconocí estos departamentos del Caribe: "
                             f"{faltan}. Revisa los nombres en {ARCHIVO_AFILIACION_MINSALUD.name}.")
    df = df.rename(columns={"Población": "Población DANE"})
    largo = df.melt(id_vars=["cod_divipola", "id_año"], value_vars=list(MEDIDAS_MINISTERIO),
                    var_name="medidas", value_name="Valor")
    return largo.dropna(subset=["Valor"])


def afiliacion():
    # Histórico dic-2018 a dic-2025: «TABDEP SALUD.xlsx» (viene del tablero del Ministerio, sin descarga).
    # Años nuevos: cortes de diciembre de los ZIP del Ministerio. Si un año está en los dos, manda el
    # Ministerio (publicación oficial más reciente) y se avisa si no coinciden.
    df = pd.read_excel(ARCHIVO_AFILIACION)
    df = _llaves(df, "Departamento", "AÑO")
    df = df[["cod_divipola", "id_año", "medidas", "Valor"]]
    nuevo = afiliacion_ministerio()
    if nuevo is not None:
        llaves = ["cod_divipola", "id_año", "medidas"]
        comun = df.merge(nuevo, on=llaves, suffixes=("_tablero", "_ministerio"))
        distintos = comun[(comun["Valor_tablero"] - comun["Valor_ministerio"]).abs() > 0.5]
        print(f"  Afiliación: {len(comun)} valores en común con el Ministerio "
              f"(años {sorted(comun['id_año'].unique())}), {len(distintos)} distintos")
        for _, f in distintos.head(10).iterrows():
            print(f"    OJO: {f['cod_divipola']} {f['id_año']} {f['medidas']}: tablero {f['Valor_tablero']:,.0f} "
                  f"· Ministerio {f['Valor_ministerio']:,.0f}")
        df = pd.concat([df.merge(nuevo[llaves], on=llaves, how="left", indicator=True)
                          .query("_merge == 'left_only'").drop(columns="_merge"), nuevo], ignore_index=True)
    df = aplicar_correcciones(df)
    return df.sort_values(["id_año", "cod_divipola", "medidas"]).reset_index(drop=True)


def aplicar_correcciones(df):
    """Correcciones puntuales documentadas en `correcciones_afiliacion.csv` (valor del archivo que la fuente
    oficial desmiente). Solo se aplica si el valor todavía es el del archivo: si la fuente ya cambió, avisa."""
    if not ARCHIVO_CORRECCIONES.exists():
        return df
    df = df.copy()
    for c in pd.read_csv(ARCHIVO_CORRECCIONES, dtype={"cod_divipola": str}).itertuples():
        filtro = ((df["cod_divipola"] == c.cod_divipola) & (df["id_año"] == c.id_año)
                  & (df["medidas"] == c.medidas))
        actual = df.loc[filtro, "Valor"]
        if len(actual) != 1 or abs(actual.iloc[0] - c.valor_en_archivo) > 0.5:
            print(f"  OJO: la corrección de {c.cod_divipola} {c.id_año} {c.medidas} no se aplicó: el valor actual "
                  f"({actual.iloc[0] if len(actual) == 1 else 'no existe'}) ya no es {c.valor_en_archivo:,.0f}. "
                  "Revisa correcciones_afiliacion.csv.")
            continue
        df.loc[filtro, "Valor"] = c.valor_corregido
        print(f"  Corrección aplicada: {c.cod_divipola} {c.id_año} {c.medidas}: "
              f"{c.valor_en_archivo:,.0f} -> {c.valor_corregido:,.0f}")
    return df


# Las 12 vacunas aprobadas por Marcela (23-oct-2026): código SISPRO -> nombre en el tablero. Las tres que ya
# estaban (BCG, PENTA3, FA) conservan su nombre de siempre para no romper los visuales existentes.
VACUNAS = {
    "BCG": "BCG - Antituberculosa recien nacido",
    "PENTA3": "PENTA3 - Pentavalente menor a 1 año 3ra dosis",
    "R2D": "Rotavirus menor a 1 año 2da dosis",
    "N2Dm": "Neumococo menor a 1 año 2da dosis",
    "TV": "Triple viral (SRP) 1 año 1ra dosis",
    "FA": "FA - Fiebre amarilla 1 año unica dosis",
    "HA.UD": "Hepatitis A 1 año dosis unica",
    "DPT.1R": "Pentavalente 1er refuerzo (18 meses)",
    "TVR18M": "Triple viral refuerzo 18 meses",
    "DPT.2R": "DPT 2do refuerzo 5 años",
    "VAR2REF5A": "Varicela refuerzo 5 años",
    "TdaP_Gest": "Tdap gestantes",
}
# Rótulo provisional de la fuente por fila mientras el CSV no traiga su propia columna `fuente`
# (la entrega el ENCARGO_8_1). Solo lo verificado contra los XML de SISPRO o dicho en la bitácora de la entrega;
# lo demás queda «Por confirmar» para que no se publique una fuente adivinada.
FUENTE_SISPRO = "SISPRO-PAI (Ministerio de Salud)"
FUENTE_REPOSITORIO = "Repositorio de coberturas del Ministerio de Salud"
VERIFICADAS_SISPRO = {"BCG", "PENTA3", "R2D", "N2Dm", "TV", "FA", "TVR18M"}   # 2018-2025 iguales a los XML
NOTA_2020 = "Cifra de SISPRO; el repositorio del Ministerio usa una meta menor y da otra cobertura."
NOTA_2025 = ("No comparable con años anteriores: cambió la población meta "
             "(BCG y Tdap: recién nacidos; fiebre amarilla: susceptibles de 9 a 23 meses).")
NOTA_2026 = "Avance enero-agosto frente a la meta anual; no comparable con años completos."
NOTA_TDAP_REPOSITORIO = "SISPRO trae 0 para esta vacuna en este año; la cifra es del repositorio del Ministerio."


def _fuente_provisional(df):
    fuente = pd.Series("Por confirmar (ENCARGO_8_1)", index=df.index)
    fuente[(df["corte"] != "anual")] = FUENTE_SISPRO + " · reporte mensual"
    anual = df["corte"] == "anual"
    fuente[anual & df["cod_biologico"].isin(VERIFICADAS_SISPRO)] = FUENTE_SISPRO
    tdap_repositorio = anual & (df["cod_biologico"] == "TdaP_Gest") & df["id_año"].isin([2018, 2021, 2022])
    fuente[tdap_repositorio] = FUENTE_REPOSITORIO
    return fuente, tdap_repositorio


def vacunacion():
    df = pd.read_csv(ARCHIVO_VACUNACION, dtype={"cod_divipola": str})
    df = df[df["cod_divipola"].isin(CARIBE)].copy()
    faltan = sorted(set(CARIBE) - set(df["cod_divipola"]))
    if faltan:
        raise SystemExit(f"En vacunación no están estos departamentos del Caribe: {faltan}. Revisa {ARCHIVO_VACUNACION.name}.")
    sin_nombre = sorted(set(df["biológico"]) - set(VACUNAS))
    if sin_nombre:
        print(f"  OJO: vacunas fuera de la lista aprobada, se descartan: {sin_nombre}")
    df = df[df["biológico"].isin(VACUNAS)].copy()
    df["cod_biologico"] = df["biológico"]
    df["biológico"] = df["cod_biologico"].map(VACUNAS)

    # Fuente: la columna propia del CSV cuando exista (ENCARGO_8_1); si no, el rótulo provisional.
    if "fuente" in df.columns:
        notas = df["nota_fuente"].fillna("") if "nota_fuente" in df.columns else pd.Series("", index=df.index)
    else:
        df["fuente"], tdap_repositorio = _fuente_provisional(df)
        notas = pd.Series("", index=df.index)
        notas[tdap_repositorio] = NOTA_TDAP_REPOSITORIO
        print(f"  Vacunación: fuente provisional; {(df['fuente'].str.startswith('Por confirmar')).sum()} filas "
              "por confirmar hasta que llegue la columna `fuente` del ENCARGO_8_1")
    # Notas del tablero: se suman a las que ya traiga el CSV
    extra = pd.Series("", index=df.index)
    extra[df["id_año"] == 2020] = NOTA_2020
    extra[(df["id_año"] == 2025) & df["cod_biologico"].isin(["BCG", "TdaP_Gest", "FA"])] = NOTA_2025
    extra[df["corte"] != "anual"] = NOTA_2026
    df["nota_fuente"] = [" ".join(t for t in (a, b) if t) for a, b in zip(notas, extra)]

    df["id_año"] = df["id_año"].astype(int)
    df = df[["cod_divipola", "id_año", "cobertura", "biológico", "cod_biologico", "corte", "fuente", "nota_fuente"]]
    return df.sort_values(["id_año", "cod_divipola", "biológico"]).reset_index(drop=True)


def main():
    faltan = [p.name for p in (ARCHIVO_AFILIACION, ARCHIVO_VACUNACION) if not p.exists()]
    if faltan:
        raise SystemExit(f"Faltan en {RUTA_ENTRADA}: {', '.join(faltan)}.\n"
                         "Copia los archivos desde la carpeta salud del CEDEC (copiar, no mover).")
    tablas = {"fact_afiliacion.csv": (afiliacion(), ["medidas"]),
              "fact_vacunacion.csv": (vacunacion(), ["biológico"])}

    for nombre, (df, extra) in tablas.items():
        repetidas = df.duplicated(["cod_divipola", "id_año"] + extra, keep=False)
        if repetidas.any():
            raise ValueError(f"Filas repetidas en {nombre}:\n{df[repetidas].head(10)}")
        validar_llaves(df, nombre=f"Salud · {nombre}")

    # Revisión: Afiliados = Contributivo + Subsidiado + Excepción & Especiales
    p = tablas["fact_afiliacion.csv"][0].pivot_table(index=["cod_divipola", "id_año"], columns="medidas", values="Valor")
    if {"Afiliados", "Contributivo", "Subsidiado", "Excepción & Especiales"} <= set(p.columns):
        dif = p["Afiliados"] - p[["Contributivo", "Subsidiado", "Excepción & Especiales"]].sum(axis=1)
        for (cod, año), d in dif[dif.abs() > 0.5].items():
            print(f"  OJO: {cod} {año}: Afiliados no es la suma de los regímenes (diferencia {d:,.0f})")

    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    for obsoleto in ("tabla_año_salud.csv", "tabla_dpto_salud.csv"):
        (RUTA_SALIDA / obsoleto).unlink(missing_ok=True)
    for nombre, (df, _) in tablas.items():
        df.to_csv(RUTA_SALIDA / nombre, sep=";", decimal=",", index=False)
        print(f"  {nombre}: {len(df)} filas · años {df['id_año'].min()}-{df['id_año'].max()} · "
              f"{df['cod_divipola'].nunique()} departamentos")
    print(f"Guardado en: {RUTA_SALIDA}")
    print("Siguiente paso: python validar_dominio.py salud --traducido")


if __name__ == "__main__":
    main()
