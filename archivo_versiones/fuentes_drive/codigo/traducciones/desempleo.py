"""
Traducción del ORIGINAL de Mercado laboral (carpeta Desempleo) a las llaves del modelo común,
para que `python validar_dominio.py Desempleo --traducido` compare por valores.

El original trae Años_id (1, 2, 3) y Dep_id (1 a 24), que solo tienen sentido con
año_mercado.csv y dep_mercado.csv. Aquí cada fila se reescribe con el año real y el
cod_divipola del departamento, usando esas dos tablas del propio original.

Bloque 1: fact_td, fact_tgp, fact_to. Bloque 2: fact_ocu_act, fact_ocu_ing, fact_ocu_edu (sus IDs
propios ACT_id, sect_id y edu_id no cambian). En el original del Bloque 2 hay llaves repetidas:
fact_ocu_edu trae una fila por código P3042 (Media y Posgrado agrupan 3 códigos cada uno) y
ACT_id 1 junta dos códigos sin nombre (0 y 12). Para actividad y educación se suman los ocupados
de cada llave; para el ingreso promedio (que no se puede sumar) se deja la primera fila.

Ojo: «BOGOTÁ» del original se traduce a 11 (Bogotá D.C.) porque así se llama, aunque en
realidad era un pedazo de Cundinamarca (ver bitácora). Por eso aparece como «solo en el
original» y Cundinamarca 2023-2024 sale con diferencias: es esperable, no se ajusta.
"""

import pandas as pd

from config import RUTA_PROYECTO
from dimensiones import cod_territorio

RUTA_ORIGINAL = RUTA_PROYECTO / "CSV_Indicadores_ORIGINAL" / "Desempleo"


def _leer(nombre):
    return pd.read_csv(RUTA_ORIGINAL / nombre, sep=";", decimal=",", encoding="utf-8-sig")


def _original(nombre):
    def leer():
        hechos = _leer(nombre)
        años = _leer("año_mercado.csv")
        dptos = _leer("dep_mercado.csv")
        dptos["cod_divipola"] = cod_territorio(dptos["DEPARTAMENTO"], nivel="departamento", permitir_nacional=False)
        df = hechos.merge(años, on="Años_id").merge(dptos[["Dep_id", "cod_divipola"]], on="Dep_id")
        df["id_año"] = df["AÑO"].astype(int)
        df = df.drop(columns=["Años_id", "Dep_id", "AÑO"])
        columnas = ["cod_divipola", "id_año"] + [c for c in df.columns if c not in ("cod_divipola", "id_año")]
        return df[columnas]
    return leer


def _sumar(claves):
    def agregar(df):
        df = df.copy()
        df["OCU_Expandida"] = pd.to_numeric(df["OCU_Expandida"])
        return df.groupby(claves, as_index=False)["OCU_Expandida"].sum()
    return agregar


CLAVES_ACT = ["cod_divipola", "id_año", "ACT_id", "sect_id"]
CLAVES_EDU = ["cod_divipola", "id_año", "edu_id"]

ARCHIVOS = {
    nombre: {"claves": ["cod_divipola", "id_año"], "original": _original(nombre)}
    for nombre in ("fact_td.csv", "fact_tgp.csv", "fact_to.csv")
}
ARCHIVOS["fact_ocu_act.csv"] = {"claves": CLAVES_ACT, "original": _original("fact_ocu_act.csv"), "agregar": _sumar(CLAVES_ACT)}
ARCHIVOS["fact_ocu_ing.csv"] = {"claves": CLAVES_ACT, "original": _original("fact_ocu_ing.csv")}
ARCHIVOS["fact_ocu_edu.csv"] = {"claves": CLAVES_EDU, "original": _original("fact_ocu_edu.csv"), "agregar": _sumar(CLAVES_EDU)}
