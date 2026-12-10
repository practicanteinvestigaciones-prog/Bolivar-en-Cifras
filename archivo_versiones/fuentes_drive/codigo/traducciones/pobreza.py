"""
Traducción del ORIGINAL de Pobreza a las llaves del modelo común, para que
`python validar_dominio.py Pobreza --traducido` compare por valores.

El original trae id_departamentos / id_año / id_variable (IDs sin significado
fuera del tablero). Aquí se vuelve a escribir cada fila con cod_divipola, el año
real y el id_variable fijo de pobreza.py, usando las tablas del propio original.
"""

import pandas as pd

from config import RUTA_PROYECTO
from dimensiones import cod_territorio
from pobreza import ID_VARIABLE

RUTA_ORIGINAL = RUTA_PROYECTO / "CSV_Indicadores_ORIGINAL" / "Pobreza"


def _leer(nombre, **kw):
    return pd.read_csv(RUTA_ORIGINAL / nombre, encoding="utf-8-sig", **kw)


def fact_original():
    fact = _leer("Fact_ind_pobreza.csv", sep=";", decimal=",")
    dptos = _leer("Departamentos_ind_pobreza.csv").drop(columns="Unnamed: 0")
    años = _leer("Año_ind_pobreza.csv").drop(columns="Unnamed: 0")
    variables = _leer("Variable_ind_pobreza.csv").drop(columns="Unnamed: 0")

    dptos["cod_divipola"] = cod_territorio(dptos["departamentos_name"], nivel="departamento")
    variables["id_variable_nuevo"] = variables["variable_name"].map(ID_VARIABLE)

    df = (fact.merge(dptos, on="id_departamentos").merge(años, on="id_año").merge(variables, on="id_variable"))
    df = df.rename(columns={"año_name": "id_año_real"})
    df = df[["cod_divipola", "id_año_real", "id_variable_nuevo", "valor_pobreza"]]
    df.columns = ["cod_divipola", "id_año", "id_variable", "valor_pobreza"]
    df = df.astype({"id_año": int, "id_variable": int})
    return df


ARCHIVOS = {
    "Fact_ind_pobreza.csv": {
        "claves": ["cod_divipola", "id_año", "id_variable"],
        "original": fact_original,
    },
}
