"""
Traducción del ORIGINAL de Salud (parte 1) a las llaves del modelo común, para que
`python validar_dominio.py salud --traducido` compare por valores.

El original trae Id_año (1-8) e Id_dpto (1-8), que solo tienen sentido con
tabla_año_salud.csv y tabla_dpto_salud.csv. Aquí se reescribe cada fila con el año real
y el cod_divipola, usando esas dos tablas del propio original.

Parte 2 (municipal): mortalidad_dpto trae MUNICIPIO_ID, el ID secuencial de
Seguridad/Homicidios/tabla_municipio.csv; se traduce por nombre a cod_divipola. La capacidad
instalada no tiene llave única (una fila por servicio del REPS): se compara la suma de «cantidad»
por municipio, prestador, sede, naturaleza jurídica, grupo y concepto.
"""

import pandas as pd

from config import RUTA_PROYECTO
from dimensiones import cod_territorio

RUTA_ORIGINAL = RUTA_PROYECTO / "CSV_Indicadores_ORIGINAL" / "salud"


def _leer(nombre):
    return pd.read_csv(RUTA_ORIGINAL / nombre, sep=";", decimal=",", encoding="utf-8-sig")


def _original(nombre):
    def leer():
        hechos = _leer(nombre)
        años = _leer("tabla_año_salud.csv")
        dptos = _leer("tabla_dpto_salud.csv")
        dptos["cod_divipola"] = cod_territorio(dptos["Departamento"], nivel="departamento", permitir_nacional=False)
        df = hechos.merge(años, on="Id_año").merge(dptos[["Id_dpto", "cod_divipola"]], on="Id_dpto")
        df["id_año"] = df["AÑO"].astype(int)
        df = df.drop(columns=["Id_año", "Id_dpto", "AÑO"])
        return df[["cod_divipola", "id_año"] + [c for c in df.columns if c not in ("cod_divipola", "id_año")]]
    return leer


RUTA_MUNICIPIOS = RUTA_PROYECTO / "CSV_Indicadores_ORIGINAL" / "Seguridad" / "Homicidios" / "tabla_municipio.csv"
CLAVES_CAP = ["cod_divipola", "id_año", "nombre_prestador", "sede_nombre", "naju_nombre", "grupo_capacidad", "coca_nombre"]


def _mortalidad():
    df = pd.read_csv(RUTA_ORIGINAL / "mortalidad_dpto.csv", encoding="utf-8-sig")  # este sí sale con «,» y «.»
    mun = pd.read_csv(RUTA_MUNICIPIOS, encoding="utf-8-sig")
    mun["cod_divipola"] = cod_territorio(mun["MUNICIPIO"], nivel="municipio", dpto="13")
    df = df.merge(mun[["ID_MUNICIPIO", "cod_divipola"]], left_on="MUNICIPIO_ID", right_on="ID_MUNICIPIO", how="left")
    df["id_año"] = df["AÑO"].astype(int)
    for c in ("Numerador", "Denominador", "Resultado"):  # el original mezcla números y texto («0,00»)
        df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", ".", regex=False), errors="coerce")
    from salud_municipal import estado_cifra, sin_indicadores_del_dane   # columna nueva (16-oct-2026): misma regla para comparar
    df["Estado_cifra"] = estado_cifra(df["id_año"])
    df["Indicador"] = df["Indicador"].astype(str).str.strip()
    df = df[["cod_divipola", "id_año", "Indicador", "Numerador", "Denominador", "Resultado", "Estado_cifra"]]
    return sin_indicadores_del_dane(df)   # materna y desnutrición ahora salen del DANE: no se comparan aquí


def _capacidad():
    df = _leer("fact_capinstalada.csv")
    df["cod_divipola"] = cod_territorio(df["Municipio"].str.strip(), nivel="municipio", dpto="13")
    return df


def _agregar_cap(df):
    df = df.copy()
    df["cantidad"] = pd.to_numeric(df["cantidad"])
    df["id_año"] = 2025  # foto del REPS (corte sep-2025); el validador necesita un año
    return df.groupby(CLAVES_CAP, as_index=False, dropna=False)["cantidad"].sum()


VACUNAS_ORIGINALES = ["BCG - Antituberculosa recien nacido", "PENTA3 - Pentavalente menor a 1 año 3ra dosis",
                      "FA - Fiebre amarilla 1 año unica dosis"]


def _agregar_vacunacion(df):
    """El tablero nuevo agrega vacunas y columnas de fuente/notas (23-oct-2026; DPT3 e influenza salen):
    se comparan solo la cobertura de las tres vacunas que ya estaban en el original."""
    return df[df["biológico"].isin(VACUNAS_ORIGINALES)][["cod_divipola", "id_año", "biológico", "cobertura"]]


ARCHIVOS = {
    "fact_capinstalada.csv": {"claves": CLAVES_CAP, "original": _capacidad, "agregar": _agregar_cap},
    "fact_afiliacion.csv": {"claves": ["cod_divipola", "id_año", "medidas"], "original": _original("fact_afiliacion.csv")},
    "fact_vacunacion.csv": {"claves": ["cod_divipola", "id_año", "biológico"], "original": _original("fact_vacunacion.csv"),
                           "agregar": _agregar_vacunacion},
}

# Dengue (mortalidad_dpto.csv): solo se compara si se vuelve a publicar (salud_municipal.PUBLICAR_DENGUE = True)
from salud_municipal import PUBLICAR_DENGUE   # noqa: E402
if PUBLICAR_DENGUE:
    ARCHIVOS["mortalidad_dpto.csv"] = {"claves": ["cod_divipola", "id_año", "Indicador"], "original": _mortalidad}
