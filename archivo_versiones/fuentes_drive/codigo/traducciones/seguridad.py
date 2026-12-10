"""
Traducción del ORIGINAL de Seguridad a las llaves del modelo común, para que
`python validar_dominio.py Seguridad --traducido` compare por valores.

Los hechos de Seguridad son eventos (una fila por caso), sin llave única; por eso
se comparan agregados: suma de CANTIDAD por (cod_divipola, id_año). Se compara
contra los tres archivos de la carpeta Homicidios/ del original, que son los que
lee hoy el tablero (homicidios, hurtos y extorsiones). El municipio del original
es un ID secuencial: se traduce por nombre con Homicidios/tabla_municipio.csv.
"""

import pandas as pd

from config import RUTA_PROYECTO
from dimensiones import cod_territorio

RUTA_ORIGINAL = RUTA_PROYECTO / "CSV_Indicadores_ORIGINAL" / "Seguridad" / "Homicidios"


def _original(nombre):
    def leer():
        hechos = pd.read_csv(RUTA_ORIGINAL / nombre, encoding="utf-8-sig")
        tabla = pd.read_csv(RUTA_ORIGINAL / "tabla_municipio.csv", encoding="utf-8-sig")
        tabla["cod_divipola"] = cod_territorio(tabla["MUNICIPIO"], nivel="municipio", dpto="13")
        df = hechos.merge(tabla[["ID_MUNICIPIO", "cod_divipola"]], left_on="MUNICIPIO_ID", right_on="ID_MUNICIPIO")
        df["id_año"] = pd.to_datetime(df["FECHA HECHO"]).dt.year
        return df[["cod_divipola", "id_año", "CANTIDAD"]]
    return leer


def _agregar(df):
    df = df.copy()
    df["CANTIDAD"] = pd.to_numeric(df["CANTIDAD"])
    df["id_año"] = pd.to_numeric(df["id_año"]).astype(int)
    return df.groupby(["cod_divipola", "id_año"], as_index=False)["CANTIDAD"].sum()


ARCHIVOS = {
    nombre: {"claves": ["cod_divipola", "id_año"], "original": _original(nombre), "agregar": _agregar}
    for nombre in ("homicidios.csv", "hurtos.csv", "extorsiones.csv")
}
