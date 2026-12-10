"""
Traducción del ORIGINAL del IDC a las llaves del modelo común, para que
`python validar_dominio.py IDC --traducido` compare por valores.

El original es «CSV_Indicadores_ORIGINAL/Industria/BASE IDC.xlsx» (tabla «ranking idc» de Power BI):
Departamento y Año -> cod_divipola e id_año. Es la edición 2025 del CPC: para que coincida exacto hay
que generar la salida con `python idc.py 2025`; con la edición 2026 las diferencias son la revisión
de la serie que hace el CPC en cada edición.
"""

import pandas as pd

from config import RUTA_PROYECTO
from dimensiones import cod_territorio
from idc import ALIAS_CPC

RUTA_ORIGINAL = RUTA_PROYECTO / "CSV_Indicadores_ORIGINAL" / "Industria" / "BASE IDC.xlsx"


def fact_original():
    d = pd.read_excel(RUTA_ORIGINAL)
    d.insert(0, "cod_divipola", cod_territorio(d["Departamento"].replace(ALIAS_CPC), nivel="departamento", permitir_nacional=False))
    d = d.rename(columns={"Año": "id_año"}).drop(columns="Departamento")
    d["id_año"] = d["id_año"].astype(int)
    return d


ARCHIVOS = {
    "fact_idc.csv": {"claves": ["cod_divipola", "id_año"], "original": fact_original},
}
