"""
Traducción del ORIGINAL de Finanzas Públicas a las llaves del modelo común, para que
`python validar_dominio.py "Finanzas Públicas" --traducido` compare por valores.

El original solo cambia en dos columnas: «Año» -> id_año y la nueva cod_divipola = "13"
(toda la ejecución es del Departamento de Bolívar). Se comparan los montos por
(entidad, vigencia, código de cuenta, año, trimestre).
"""

import pandas as pd

from config import RUTA_PROYECTO
from dimensiones import COD_BOLIVAR

RUTA_ORIGINAL = RUTA_PROYECTO / "CSV_Indicadores_ORIGINAL" / "Finanzas Públicas"


def _fact():
    df = pd.read_csv(RUTA_ORIGINAL / "FinanzasPublicas1.csv", encoding="utf-8-sig")
    df = df.rename(columns={"Año": "id_año"})
    df["cod_divipola"] = COD_BOLIVAR
    df["Código"] = df["Código"].astype(str).str.replace('"', "", regex=False).str.strip()  # el nuevo lo escribe limpio
    return df[["Entidad territorial", "Vigencia", "Código", "Nombre", "id_año", "TRIMESTRE", "Monto - corrientes", "cod_divipola"]]


def _sin_nombre(df):
    """El nombre de la cuenta puede cambiar de redacción entre fuentes: no es llave."""
    return df.drop(columns=["Nombre"], errors="ignore")


ARCHIVOS = {
    "FinanzasPublicas1.csv": {
        "claves": ["Entidad territorial", "Vigencia", "Código", "id_año", "TRIMESTRE", "cod_divipola"],
        "original": _fact,
        "agregar": _sin_nombre,
    },
}
