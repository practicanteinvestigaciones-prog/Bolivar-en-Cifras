"""
Traducción del ORIGINAL de Dinámica empresarial a las llaves del modelo común, para que
`python validar_dominio.py Dinamica --traducido` compare por valores.

El original trae Id_Año (2022=1, 2023=2, 2024=3) e Id_Municipio (el orden en que aparece cada nombre; 52 = vacío),
con año_dinamica.csv y municipio_dinamica.csv del propio original. Aquí cada fila se reescribe con id_año real y
cod_divipola. Las demás dimensiones (cámara, tamaño, sector, división, sección, organización) conservan sus Id.

Se quitan, igual que en el script nuevo, los municipios de Sucre de la Cámara de Magangué y la fila sin municipio.
Las tablas son de empresas individuales (no hay llave única): se compara por grupos, contando las filas y sumando
empleados, activos y la medida propia de cada tabla (ingresos o capital).
"""

import pandas as pd

from config import RUTA_PROYECTO
from dimensiones import cod_territorio

RUTA_ORIGINAL = RUTA_PROYECTO / "CSV_Indicadores_ORIGINAL" / "Dinamica"
SUCRE = {"BUENAVISTA", "CAIMITO", "GUARANDA", "MAJAGUAL", "SUCRE"}
GRUPO = ["cod_divipola", "id_año", "Id_Camara", "Id_Tamaño", "Id_Sector", "Id_división", "Id_seccion", "Id_Organizacion"]


def _csv(nombre, **kw):
    return pd.read_csv(RUTA_ORIGINAL / nombre, sep=";", decimal=",", encoding="utf-8-sig", **kw)


def _original(nombre):
    def leer():
        h = _csv(nombre)
        año = _csv("año_dinamica.csv").rename(columns={"Año": "id_año"})
        mun = _csv("municipio_dinamica.csv")
        mun["Municipio"] = mun["Municipio"].astype("string").str.strip()
        mun = mun[mun["Municipio"].notna() & (mun["Municipio"] != "") & ~mun["Municipio"].isin(SUCRE)].copy()
        mun["cod_divipola"] = cod_territorio(mun["Municipio"], nivel="municipio", dpto="13")
        h = h.merge(año, on="Id_Año").merge(mun[["Id_Municipio", "cod_divipola"]], on="Id_Municipio")  # inner: quita Sucre y vacío
        h = h.drop(columns=["Id_Año", "Id_Municipio"])
        return h
    return leer


CAMARA_REEMPLAZADA = 3   # Aguachica: desde 20-oct-2026 sale del registro completo de la cámara (Aguachica.csv), no del consolidado


def _agregar(d):
    d = d[d["Id_Camara"] != CAMARA_REEMPLAZADA]   # se compara todo menos Aguachica, que cambió a propósito
    medidas = [c for c in ("Empleados", "Activos", "Ingresos", "Capital") if c in d.columns]
    d = d.copy()
    for c in medidas:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    g = d.groupby(GRUPO, dropna=False)
    salida = g.size().rename("filas").to_frame()
    for c in medidas:
        salida[f"suma_{c}"] = g[c].sum(min_count=1)
    return salida.reset_index()


ARCHIVOS = {
    f"fact_{n}.csv": {"claves": GRUPO, "original": _original(f"fact_{n}.csv"), "agregar": _agregar}
    for n in ("activas", "constituidas", "liquidadas")
}
