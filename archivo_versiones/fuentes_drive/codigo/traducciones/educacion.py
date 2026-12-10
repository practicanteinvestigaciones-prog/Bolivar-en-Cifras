"""
Traducción del ORIGINAL de Educación a las llaves del modelo común, para que
`python validar_dominio.py Educación --traducido` compare por valores.

El original trae DepartamentoID (1-9) y AñoID (1-11), que solo tienen sentido con
dpto_educacion.csv y año_edu.csv. Aquí se reescribe cada fila con cod_divipola
(COLOMBIA -> "00") y el año real, usando esas dos tablas del propio original.
"""

import pandas as pd

from config import RUTA_PROYECTO
from dimensiones import cod_territorio

RUTA_ORIGINAL = RUTA_PROYECTO / "CSV_Indicadores_ORIGINAL" / "Educación"


def _leer(nombre):
    ruta = RUTA_ORIGINAL / nombre
    with open(ruta, encoding="utf-8-sig") as f:
        sep = ";" if ";" in f.readline() else ","
    return pd.read_csv(ruta, sep=sep, decimal="," if sep == ";" else ".", encoding="utf-8-sig")


def _original(nombre):
    def leer():
        hechos = _leer(nombre)
        años = _leer("año_edu.csv")
        dptos = _leer("dpto_educacion.csv")
        dptos["cod_divipola"] = cod_territorio(dptos["Departamento"].str.upper(), nivel="departamento")
        df = hechos.merge(años, on="AñoID").merge(dptos[["DepartamentoID", "cod_divipola"]], on="DepartamentoID")
        df["id_año"] = df["AÑO"].astype(int)
        df = df.drop(columns=["AñoID", "DepartamentoID", "AÑO"])
        return df[["cod_divipola", "id_año"] + [c for c in df.columns if c not in ("cod_divipola", "id_año")]]
    return leer


ARCHIVOS = {
    "sedes_Edu.csv": {"claves": ["cod_divipola", "id_año", "Sector Zona"], "original": _original("sedes_Edu.csv")},
    "cobertura_Edu.csv": {"claves": ["cod_divipola", "id_año"], "original": _original("cobertura_Edu.csv")},
    "matricula_Edu.csv": {"claves": ["cod_divipola", "id_año", "GRADO"], "original": _original("matricula_Edu.csv")},
}
