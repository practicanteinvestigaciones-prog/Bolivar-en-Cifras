"""
Educación — sedes, coberturas (y deserción) y matrícula por departamento
Reemplaza las celdas 751-772 del notebook.

Fuente: Data_original/Educación/base_Educación.xlsx (hojas SEDES, COBERTURAS, MATRICULAS).
  El notebook la leía desde la carpeta compartida del CEDEC. Aquí se usa una COPIA dentro del
  proyecto (la carpeta del CEDEC no se toca). Quién arma este Excel y de dónde salen las cifras
  está por confirmar con Marcela (ver bitácora): no coincide con el dataset abierto del MEN
  (datos.gov.co ji8i-4anb).

Llaves (modelo común, ENCARGO_6 §7): cod_divipola (texto; COLOMBIA -> "00") e id_año (año real).
Ya no se generan dpto_educacion.csv ni año_edu.csv: los reemplazan dim_territorio y dim_tiempo
(CSV_Indicadores/_dimensiones/).

Uso:       python educacion.py
Resultado: CSV_Indicadores/Educación/  sedes_Edu.csv, cobertura_Edu.csv, matricula_Edu.csv
Requiere:  pandas y openpyxl (vienen con Anaconda)
"""

import pandas as pd

from config import RUTA_CSV_INDICADORES, RUTA_DATA_ORIGINAL
from dimensiones import cod_territorio, validar_llaves

RUTA_ENTRADA = RUTA_DATA_ORIGINAL / "Educación" / "base_Educación.xlsx"
RUTA_SALIDA = RUTA_CSV_INDICADORES / "Educación"

# Columna del departamento en cada hoja (el Excel no usa el mismo nombre en todas)
COLUMNA_DEPTO = {"SEDES": "Entidad", "COBERTURAS": "DEPARTAMENTO", "MATRICULAS": "DEPARTAMENTO"}
COLUMNAS_FINALES = {
    "SEDES": ["Sector Zona", "SEDES"],
    "MATRICULAS": ["GRADO", "Oficial", "Contratada", "Privada"],
    "COBERTURAS": None,  # todas las columnas de cobertura y deserción, en el orden del Excel
}
SALIDAS = {"SEDES": "sedes_Edu.csv", "COBERTURAS": "cobertura_Edu.csv", "MATRICULAS": "matricula_Edu.csv"}


def leer_hoja(hoja):
    df = pd.read_excel(RUTA_ENTRADA, sheet_name=hoja)
    df = df.drop(columns=[c for c in df.columns if str(c).startswith("Unnamed")])
    col = COLUMNA_DEPTO[hoja]
    if col not in df.columns or "AÑO" not in df.columns:
        raise SystemExit(f"La hoja «{hoja}» no trae las columnas «{col}» y «AÑO». ¿Cambió el formato del Excel?")
    df = df.dropna(subset=[col, "AÑO"])
    # Nombres en mayúscula; «COLOMBIA» es el total nacional -> "00"
    df["cod_divipola"] = cod_territorio(df[col].astype(str).str.strip().str.upper(), nivel="departamento")
    df["id_año"] = df["AÑO"].astype(int)
    resto = COLUMNAS_FINALES[hoja] or [c for c in df.columns if c not in (col, "AÑO", "cod_divipola", "id_año")]
    return df[["cod_divipola", "id_año"] + resto].sort_values(["id_año", "cod_divipola"], kind="stable").reset_index(drop=True)


def main():
    if not RUTA_ENTRADA.exists():
        raise SystemExit(f"No encuentro {RUTA_ENTRADA}.\n"
                         "Copia base_Educación.xlsx desde la carpeta del CEDEC a Data_original/Educación/ (copiar, no mover).")
    print(f"Leyendo: {RUTA_ENTRADA.name}")
    tablas = {hoja: leer_hoja(hoja) for hoja in SALIDAS}

    # Sedes y matrícula tienen varias filas por departamento-año (una por sector/zona o grado):
    # se valida con esa columna como parte de la llave.
    for hoja, df in tablas.items():
        extra = {"SEDES": ["Sector Zona"], "MATRICULAS": ["GRADO"]}.get(hoja, [])
        repetidas = df.duplicated(["cod_divipola", "id_año"] + extra, keep=False)
        if repetidas.any():
            raise ValueError(f"Filas repetidas en «{hoja}»:\n{df[repetidas].head(10)}")
        validar_llaves(df, nombre=f"Educación · {hoja.lower()}")

    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    for obsoleto in ("dpto_educacion.csv", "año_edu.csv"):
        (RUTA_SALIDA / obsoleto).unlink(missing_ok=True)
    for hoja, df in tablas.items():
        df.to_csv(RUTA_SALIDA / SALIDAS[hoja], sep=";", decimal=",", index=False, encoding="utf-8-sig")
        print(f"  {SALIDAS[hoja]}: {len(df)} filas · años {df['id_año'].min()}-{df['id_año'].max()} · "
              f"{df['cod_divipola'].nunique()} lugares")

    cob = tablas["COBERTURAS"]
    for _, r in cob[cob["cod_divipola"] == "13"].tail(3).iterrows():
        print(f"  Bolívar {r['id_año']}: cobertura neta {r['COBERTURA NETA'] * 100:.1f} %")
    print(f"Guardado en: {RUTA_SALIDA}")
    print("Siguiente paso: python validar_dominio.py Educación --traducido")


if __name__ == "__main__":
    main()
