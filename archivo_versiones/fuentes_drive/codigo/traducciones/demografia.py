"""
Traducción del ORIGINAL de Demografía a las llaves del modelo común, para que
`python validar_dominio.py Demografia --traducido` compare por valores.

El original identifica el municipio por NOMBRE (demografía y pirámide) o por
CÓDIGO (nacimientos y defunciones) y el año como AÑO; aquí se reescribe todo con
cod_divipola e id_año. La pirámide original es un .xlsx (ahora es .csv).
"""

import pandas as pd

from config import RUTA_PROYECTO
from dimensiones import cod_territorio

RUTA_ORIGINAL = RUTA_PROYECTO / "CSV_Indicadores_ORIGINAL" / "Demografia"


def _por_nombre(df):
    df = df.copy()
    df["cod_divipola"] = cod_territorio(df["MUNICIPIO"], nivel="municipio", dpto="13")
    df["id_año"] = df["AÑO"].astype(int)
    return df.drop(columns=["MUNICIPIO", "AÑO"])


def _por_codigo(df):
    df = df.copy()
    df["cod_divipola"] = df["CÓDIGO"].astype(int).astype(str).str.zfill(5)
    df["id_año"] = df["AÑO"].astype(int)
    return df.drop(columns=["CÓDIGO", "AÑO", "MUNICIPIO_ID"], errors="ignore")


def _demografia():
    return _por_nombre(pd.read_csv(RUTA_ORIGINAL / "demografia.csv", encoding="utf-8-sig"))


def _piramide():
    return _por_nombre(pd.read_excel(RUTA_ORIGINAL / "piramide_poblacional.xlsx"))


def _nacimientos():
    return _por_codigo(pd.read_csv(RUTA_ORIGINAL / "nacimientos.csv", encoding="utf-8-sig"))


def _defunciones():
    return _por_codigo(pd.read_csv(RUTA_ORIGINAL / "defunciones.csv", encoding="utf-8-sig"))


ARCHIVOS = {
    "demografia.csv": {"claves": ["cod_divipola", "id_año"], "original": _demografia},
    "piramide_poblacional.csv": {"claves": ["cod_divipola", "id_año", "GRUPO_EDAD"], "original": _piramide},
    "nacimientos.csv": {"claves": ["cod_divipola", "id_año"], "original": _nacimientos},
    "defunciones.csv": {"claves": ["cod_divipola", "id_año"], "original": _defunciones},
}
