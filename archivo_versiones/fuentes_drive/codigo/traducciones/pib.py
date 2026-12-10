"""
Traducción del ORIGINAL de PIB a las llaves del modelo común, para que
`python validar_dominio.py PIB --traducido` compare por valores.

El original identifica el departamento por «Código Departamento (DIVIPOLA)» (número,
8,0 en vez de 08) y por nombre, y el año como «Año»; aquí se reescribe con
cod_divipola (por nombre) e id_año. tabla_actividades.csv no cambia (se valida
sin --traducido).
"""

import pandas as pd

from config import RUTA_PROYECTO
from dimensiones import cod_territorio

RUTA_ORIGINAL = RUTA_PROYECTO / "CSV_Indicadores_ORIGINAL" / "PIB"


def _original(nombre):
    def leer():
        df = pd.read_csv(RUTA_ORIGINAL / nombre, sep=";", decimal=",", encoding="utf-8-sig")
        df["cod_divipola"] = cod_territorio(df["DEPARTAMENTOS"], nivel="departamento")
        df["id_año"] = df["Año"].astype(int)
        columnas = ["cod_divipola", "id_año", "Valor"] + (["ID_Actividad"] if "ID_Actividad" in df.columns else [])
        return df[columnas]
    return leer


ARCHIVOS = {
    "pib_bolivar.csv": {"claves": ["cod_divipola", "id_año"], "original": _original("pib_bolivar.csv")},
    "tasa_crecimiento.csv": {"claves": ["cod_divipola", "id_año"], "original": _original("tasa_crecimiento.csv")},
    "per_capita.csv": {"claves": ["cod_divipola", "id_año"], "original": _original("per_capita.csv")},
    "act_economica.csv": {"claves": ["cod_divipola", "id_año", "ID_Actividad"], "original": _original("act_economica.csv")},
    "tasa_act_economica.csv": {"claves": ["cod_divipola", "id_año", "ID_Actividad"], "original": _original("tasa_act_economica.csv")},
}
