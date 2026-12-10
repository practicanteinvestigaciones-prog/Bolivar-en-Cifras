"""
Traducción del ORIGINAL de Inflación a las llaves del modelo común, para que
`python validar_dominio.py Inflación --traducido` compare por valores.

El original usa IDs propios del tema para año, mes, municipio, departamento y ciudad
(tabla_año_*, tabla_mes_*, tabla_mun_*, tabla_dpto_*, tabla_ciudad_*). Aquí cada fila se
reescribe con id_año, id_mes y cod_divipola usando esas mismas tablas del original. En
área sembrada y pecuario el departamento de cada fila decide a qué municipio se refiere el
nombre (el original fusionaba homónimos bajo un solo ID: Villanueva, Buenavista).

Las dimensiones propias (cultivo, especie, artículo, división) no cambian y se validan
sin --traducido. Los hechos con varias filas por llave (área sembrada: semestres A y B) se
comparan sumados.
"""

import pandas as pd

from config import RUTA_PROYECTO
from dimensiones import cod_territorio, id_mes

RUTA_ORIGINAL = RUTA_PROYECTO / "CSV_Indicadores_ORIGINAL" / "Inflación"


def _csv(nombre):
    return pd.read_csv(RUTA_ORIGINAL / nombre, sep=";", decimal=",", encoding="utf-8-sig")


def _unir(df, tabla, col_id, col_texto, nuevo):
    """Agrega al hecho el texto de una dimensión del original (columna `nuevo`)."""
    t = _csv(tabla)[[col_id, col_texto]].rename(columns={col_texto: nuevo})
    return df.merge(t, on=col_id, how="left")


def _municipal(hecho, año, municipio, dpto, id_dpto):
    df = _csv(hecho)
    df = _unir(df, año[0], año[1], año[2], "_año")
    df = _unir(df, municipio[0], municipio[1], municipio[2], "_municipio")
    df = _unir(df, dpto[0], dpto[1], dpto[2], "_dpto")
    df["id_año"] = df["_año"].astype(int)
    df["_cod_dpto"] = cod_territorio(df["_dpto"], nivel="departamento")
    df["cod_divipola"] = cod_territorio(df["_municipio"], nivel="municipio", dpto=df["_cod_dpto"])
    return df


def _asem():
    df = _municipal("fact_asem.csv", ("tabla_año_asem.csv", "Id_Año", "Año"),
                    ("tabla_mun_asem.csv", "Id_Municipio", "MUNICIPIO"),
                    ("tabla_dpto_asem.csv", "Id_Dpto", "Departamento"), "Id_Dpto")
    return df[["id_año", "cod_divipola", "Id_Cultivo", "Área sembrada (ha)", "Área cosechada (ha)",
               "Producción (t)", "Rendimiento (t/ha)"]]


def _agregar_asem(df):
    df = df.copy()
    df["registros"] = 1
    medidas = ["Área sembrada (ha)", "Área cosechada (ha)", "Producción (t)", "Rendimiento (t/ha)", "registros"]
    return df.groupby(["id_año", "cod_divipola", "Id_Cultivo"], as_index=False)[medidas].sum()


def _pecuario():
    df = _municipal("fact_pecuario.csv", ("tabla_año_pecuar.csv", "Id_Año", "Año"),
                    ("tabla_mun_pec.csv", "Id_Municipio", "MUNICIPIO"),
                    ("tabla_dpto_pec.csv", "Id_dpto", "Departamento"), "Id_dpto")
    df["TOTAL"] = pd.to_numeric(df["TOTAL"], errors="coerce")  # el original trae un «No disponible» como texto
    return df[["id_año", "cod_divipola", "Id_especie", "TOTAL"]]


def _ipc_anual():
    df = _csv("fact_IPC_anual.csv")
    df["id_año"] = df["Año"].astype(int)
    df["id_mes"] = id_mes(df["Mes"].str.strip())
    df["cod_divipola"] = cod_territorio(df["Ciudad"].str.strip(), nivel="ciudad_ipc")
    return df[["id_año", "id_mes", "cod_divipola", "Variación Anual"]]


def _ipcgrupo():
    df = _csv("fact_ipcgrupo.csv")
    df = _unir(df, "tabla_año_ipcgrupo.csv", "Id_Año", "Año", "_año")
    df = _unir(df, "tabla_mes_ipcgrupo.csv", "Id_Mes", "Mes", "_mes")
    df = _unir(df, "tabla_ciudad_ipcgrupo.csv", "Id_Ciudad", "Ciudad", "_ciudad")
    df["id_año"] = df["_año"].astype(int)
    df["id_mes"] = id_mes(df["_mes"].str.strip())
    df["cod_divipola"] = cod_territorio(df["_ciudad"].str.strip(), nivel="ciudad_ipc")
    return df[["id_año", "id_mes", "cod_divipola", "Id_division", "Variación Anual", "Contribución Anual", "Código división"]]


def _abastecimiento():
    df = _csv("fact_cent_abast.csv")
    df["id_año"] = df["AÑO"].astype(int)
    df["id_mes"] = id_mes(df["MES"].str.strip())
    return df[["id_año", "id_mes", "Cartagena, Bazurto"]]


def _precios():
    df = _csv("fact_pprom.csv")
    df = _unir(df, "tabla_año_pprom.csv", "Id_Año", "año", "_año")
    df = _unir(df, "tabla_mes_pprom.csv", "Id_MES", "mes", "_mes")
    df["id_año"] = df["_año"].astype(int)
    df["id_mes"] = id_mes(df["_mes"].str.strip())
    return df[["id_mes", "id_año", "Id_Articulo", "PROMEDIO", "MINIMO", "MAXIMO"]]


ARCHIVOS = {
    "fact_asem.csv": {"claves": ["id_año", "cod_divipola", "Id_Cultivo"], "original": _asem, "agregar": _agregar_asem},
    "fact_pecuario.csv": {"claves": ["id_año", "cod_divipola", "Id_especie"], "original": _pecuario},
    "fact_IPC_anual.csv": {"claves": ["id_año", "id_mes", "cod_divipola"], "original": _ipc_anual},
    "fact_ipcgrupo.csv": {"claves": ["id_año", "id_mes", "cod_divipola", "Id_division"], "original": _ipcgrupo},
    "fact_cent_abast.csv": {"claves": ["id_año", "id_mes"], "original": _abastecimiento},
    "fact_pprom.csv": {"claves": ["id_año", "id_mes", "Id_Articulo"], "original": _precios},
}
