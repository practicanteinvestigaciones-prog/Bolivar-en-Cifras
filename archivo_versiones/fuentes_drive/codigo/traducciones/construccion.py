"""
Traducción del ORIGINAL de Construcción a las llaves del modelo común, para que
`python validar_dominio.py Construcción --traducido` compare por valores.

El original identifica el año y el municipio con IDs propios del tema (tabla_año,
aux_municipio, tabla_año_ceed, tabl_mun_ceed): aquí se reescriben con id_año y
cod_divipola usando las mismas tablas del original. Las dimensiones propias
(destino, estrato, modalidad, VIS, estado, cambio de estado) no cambian y se
validan sin --traducido.

· fact_ceed son obras (una fila por obra): se comparan sumadas por las categorías.
· despacho_cemento no traía mes: se compara la suma del año por departamento.
· icoced.csv / ICOCED_.xlsx: el dominio geográfico sigue siendo texto; solo cambian
  el año y el mes.
"""

import pandas as pd

from config import RUTA_PROYECTO
from dimensiones import cod_territorio, id_mes

RUTA_ORIGINAL = RUTA_PROYECTO / "CSV_Indicadores_ORIGINAL" / "Construcción"


def _csv(nombre):
    return pd.read_csv(RUTA_ORIGINAL / nombre, sep=";", decimal=",", encoding="utf-8-sig")


def _con_año_y_municipio(df, tabla_año, col_año_id, col_año, tabla_mun, col_mun_id, col_mun):
    año = _csv(tabla_año)
    año[col_año] = año[col_año].astype(str).str.strip().astype(int)
    mun = _csv(tabla_mun)
    mun["cod_divipola"] = cod_territorio(mun[col_mun].astype(str).str.strip(), nivel="municipio", dpto="13")
    df = df.merge(año, left_on=col_año_id, right_on=col_año_id).merge(mun, left_on=col_mun_id, right_on=col_mun_id)
    return df.rename(columns={col_año: "id_año"})


def _elic():
    df = _con_año_y_municipio(_csv("fact_elic.csv"), "tabla_año.csv", "ID_Año", "Año",
                              "aux_municipio.csv", "ID_Municipio", "Municipio")
    return df[["id_año", "cod_divipola", "ID_Destino", "ID_Estrato", "ID_Modalidad", "ID_VisNoVis",
               "Área en m2", "Unidades aprobadas para vivienda", "Licencias aprobadas"]]


def _agregar_elic(df):
    """El hecho tiene varias filas por combinación de categorías (el anexo del DANE trae
    columnas que el tablero no usa): se comparan las sumas."""
    grupos = ["id_año", "cod_divipola", "ID_Destino", "ID_Estrato", "ID_Modalidad", "ID_VisNoVis"]
    return df.groupby(grupos, as_index=False)[["Área en m2", "Unidades aprobadas para vivienda", "Licencias aprobadas"]].sum()


def _ceed():
    df = _con_año_y_municipio(_csv("fact_ceed.csv"), "tabla_año_ceed.csv", "ID_AÑO", "AÑO",
                              "tabl_mun_ceed.csv", "ID_MUNICIPIO", "MUNICIPIO")
    return df[["id_año", "cod_divipola", "ID_Destino", "ID_ESTRATO", "ID_Estado", "ID_Movimiento", "No FORMULARIO",
               "NÚMERO DE UNIDADES DEL DESTINO", "ÁREA TOTAL CONSTRUÍDA DEL DESTINO"]]


def _agregar_ceed(df):
    df = df.copy()
    df["obras"] = 1
    grupos = ["id_año", "cod_divipola", "ID_Destino", "ID_ESTRATO", "ID_Estado", "ID_Movimiento"]
    return df.groupby(grupos, as_index=False, dropna=False).agg(
        obras=("obras", "sum"), unidades=("NÚMERO DE UNIDADES DEL DESTINO", "sum"),
        area=("ÁREA TOTAL CONSTRUÍDA DEL DESTINO", "sum"))


def _cemento():
    df = _csv("despacho_cemento.csv")
    df["Departamento"] = df["Departamento"].str.replace(r"(D\.C\.)1$", r"\1", regex=True)  # «BOGOTÁ, D.C.1» en 2013
    df["cod_divipola"] = cod_territorio(df["Departamento"], nivel="departamento")
    df["id_año"] = df["Año"].astype(int)
    return df[["id_año", "cod_divipola", "Granel"]]


def _agregar_cemento(df):
    df = df.copy()
    return df.groupby(["id_año", "cod_divipola"], as_index=False)["Granel"].sum()


def _icoced():
    df = _csv("icoced.csv")
    df = df.rename(columns={"Año": "id_año", "mes_numero": "id_mes"})
    return df[["id_año", "id_mes", "Ciudad", "Número índice", "fecha"]]


def _icoced_insumos():
    df = pd.read_excel(RUTA_ORIGINAL / "ICOCED_.xlsx")
    df["id_mes"] = id_mes(df["MES"])
    df = df.rename(columns={"AÑO": "id_año"}).drop(columns="MES")
    return df[["Código Dominio Geográfico", "Nombre Dominio Geográfico", "Grupos de costos", "Grupos de insumos",
               "Peso del insumo por dominio geográfico %", "Número índice", "Anual", "id_mes", "id_año"]]


ARCHIVOS = {
    "fact_elic.csv": {
        "claves": ["id_año", "cod_divipola", "ID_Destino", "ID_Estrato", "ID_Modalidad", "ID_VisNoVis"],
        "original": _elic, "agregar": _agregar_elic},
    "fact_ceed.csv": {
        "claves": ["id_año", "cod_divipola", "ID_Destino", "ID_ESTRATO", "ID_Estado", "ID_Movimiento"],
        "original": _ceed, "agregar": _agregar_ceed},
    "despacho_cemento.csv": {
        "claves": ["id_año", "cod_divipola"], "original": _cemento, "agregar": _agregar_cemento},
    "icoced.csv": {
        "claves": ["id_año", "id_mes", "Ciudad", "fecha"], "original": _icoced},
    "ICOCED_.xlsx": {
        "claves": ["id_año", "id_mes", "Código Dominio Geográfico", "Grupos de costos", "Grupos de insumos"],
        "original": _icoced_insumos},
}
