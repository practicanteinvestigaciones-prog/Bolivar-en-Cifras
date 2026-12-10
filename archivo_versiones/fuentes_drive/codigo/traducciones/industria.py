"""
Traducción del ORIGINAL de Industria a las llaves del modelo común, para que
`python validar_dominio.py Industria --traducido` compare por valores.

El original trae Id_Departamento (1-13), Id_Año (2025=1, 2024=2… al revés) e Id_Mes (Junio=1,
Mayo=2… al revés; «Febrero » con espacio es el 13). Aquí cada fila se reescribe con cod_divipola,
id_año real e id_mes (1-12) usando dep_industria, año_industria y mes_industria del propio original.
Id_ClasesInd y Codigo (grupo CIIU) no cambian.

Errores conocidos del original (la comparación los muestra como diferencias):
  - EMMET: feb, mar y abr de 2023 quedaron con el año 2024 (filas repetidas en 2024) y ene-2023 no está.
  - EAM: en 2022 las filas de Sucre quedaron sin departamento.
"""

import pandas as pd

from config import RUTA_PROYECTO
from dimensiones import cod_territorio, id_mes

RUTA_ORIGINAL = RUTA_PROYECTO / "CSV_Indicadores_ORIGINAL" / "Industria"


def _csv(nombre):
    return pd.read_csv(RUTA_ORIGINAL / nombre, sep=";", decimal=",", encoding="utf-8-sig")


def _llaves(df, con_mes):
    dep = _csv("dep_industria.csv")
    dep["cod_divipola"] = cod_territorio(dep["Departamento"].str.strip(), nivel="departamento")
    año = _csv("año_industria.csv").rename(columns={"Año": "id_año"})
    df = df.merge(dep[["Id_Departamento", "cod_divipola"]], on="Id_Departamento", how="left")
    df = df.merge(año, on="Id_Año", how="left")
    df = df.drop(columns=["Id_Departamento", "Id_Año"])
    if con_mes:
        mes = _csv("mes_industria.csv")
        mes["id_mes"] = id_mes(mes["Mes"].str.strip())
        df = df.merge(mes[["Id_Mes", "id_mes"]], on="Id_Mes", how="left").drop(columns=["Id_Mes"])
    return df


def _emmet(nombre):
    def leer():
        df = _llaves(_csv(nombre), con_mes=True)
        return df[["cod_divipola", "id_año", "id_mes", "Id_ClasesInd"]
                  + [c for c in df.columns if c not in ("cod_divipola", "id_año", "id_mes", "Id_ClasesInd")]]
    return leer


def _eam():
    df = _csv("fact_ind5.csv")
    df["Id_Departamento"] = df["Id_Departamento"].astype("Int64")
    df = _llaves(df, con_mes=False)
    return df[["cod_divipola", "id_año", "Codigo"]
              + [c for c in df.columns if c not in ("cod_divipola", "id_año", "Codigo")]]


def _productividad():
    """El original está a precios de dic-2022. Se pasa al año base del script nuevo (el último año de la
    EAM) con el mismo IPP, para comparar valor por valor."""
    from industria import AÑO_BASE_PRECIOS, eam, ipp_industria_diciembre
    df = _llaves(_csv("fact_ind4.csv"), con_mes=False)
    ipp = ipp_industria_diciembre()
    base = AÑO_BASE_PRECIOS or int(eam()["id_año"].max())
    df["Productividad media laboral"] = df["Productividad media laboral"] * ipp[base] / ipp[2022]
    return df[["cod_divipola", "id_año", "Codigo", "Productividad media laboral"]]


CLAVES_EMMET = ["cod_divipola", "id_año", "id_mes", "Id_ClasesInd"]
ARCHIVOS = {
    "fact_ind1.csv": {"claves": CLAVES_EMMET, "original": _emmet("fact_ind1.csv")},
    "fact_ind2.csv": {"claves": CLAVES_EMMET, "original": _emmet("fact_ind2.csv")},
    "fact_ind3.csv": {"claves": CLAVES_EMMET, "original": _emmet("fact_ind3.csv")},
    "fact_ind4.csv": {"claves": ["cod_divipola", "id_año", "Codigo"], "original": _productividad},
    "fact_ind5.csv": {"claves": ["cod_divipola", "id_año", "Codigo"], "original": _eam},
}
