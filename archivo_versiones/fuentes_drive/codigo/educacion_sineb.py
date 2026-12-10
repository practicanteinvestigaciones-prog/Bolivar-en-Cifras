"""
Educación — procesamiento de los indicadores del SINEB (los baja descargar_educacion_sineb.py)

Lo usa educacion.py. Produce, en el modelo común (cod_divipola, id_año):

  fact_educacion_sineb_departamento.csv   Colombia («00») + 8 departamentos del Caribe
  fact_educacion_sineb_municipio.csv      los municipios de Bolívar (13xxx)
      cod_divipola · id_año · indicador · sector · desglose · numerador · denominador · valor
      indicador: cobertura_bruta · cobertura_neta · matriculacion · fuera_sistema · aprobacion · reprobacion ·
                 desercion · repitencia · extraedad · bachilleres · transicion_niveles · sedes ·
                 matricula_todos_los_grados
      sector:    Total · Oficial · No oficial (los indicadores sin sector, como la cobertura, van en «Total»)
      desglose:  nivel educativo, rango de edad o grado, según el indicador
      valor:     proporción (0,925 = 92,5 %); en transicion_niveles es una razón que puede superar 1

  fact_saber11_departamento.csv           puntaje global y por prueba (E1, E2)
  fact_saber11_planteles_departamento.csv categorías de planteles (E3)

Reglas:
  - Cobertura (D1, D2, D3, D4) = cifras OFICIALES del Ministerio, con las proyecciones de población del DANE
    publicadas en julio de 2025. Solo existen desde 2018. La serie anterior de datos.gov.co (población previa)
    corresponde a la versión «no oficial» del SINEB y no se mezcla con ésta.
  - Los municipios de Bolívar: cobertura (D1 a D4) trae 42 de 46 (faltan Calamar, Córdoba, El Peñón y Villanueva:
    el Ministerio no los publica); los demás indicadores traen los 46.
  - Transición entre niveles (F7): el período «B2025_2024» se guarda como id_año 2025 (el año final).
  - Matrícula (C1) = matrícula_todos_los_grados: incluye ciclos de adultos, aceleración, normalista y formación
    complementaria, por eso es 6-7 % mayor que matricula_Edu.csv (prejardín a once). Se usa porque trae 2018, que
    el MEN no publica en datos.gov.co. «Oficial» incluye la matrícula contratada; «No oficial» es la privada.
    numerador = matrícula del sector, denominador = matrícula total, valor = participación del sector.
  - Bachilleres (F6): el grado 11 es el bachiller académico y el 26 es el ciclo 6 de adultos; se dejan separados.
"""

import importlib.util

import numpy as np
import pandas as pd

from config import RUTA_DATA_ORIGINAL

RUTA_SINEB = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "educacion_sineb"
CARIBE = ["08", "13", "20", "23", "44", "47", "70", "88"]
MOTOR = "calamine" if importlib.util.find_spec("python_calamine") else "openpyxl"  # calamine es mucho más rápido

SECTORES = {"Oficial": "Oficial", "No Oficial": "No oficial", "no oficial": "No oficial", "oficial": "Oficial",
            "Total": "Total"}
GRADOS_F5 = {"Quínto": "Quinto"}
GRADOS_F6 = {"11": "Grado 11", "26": "Ciclo 6 (adultos)"}

# indicador del tablero: (archivo, columna de sector o None, columna de desglose, numerador, denominador, valor)
INDICADORES = {
    "cobertura_bruta":    ("D1", None, "NIVEL EDUCATIVO", "MATRICULA", "POBLACION", "TASA"),
    "cobertura_neta":     ("D2", None, "NIVEL EDUCATIVO", "MATRICULA", "POBLACION", "TASA"),
    "matriculacion":      ("D3", None, "RANGO EDAD", "MATRICULA", "POBLACION", "TASA"),
    "fuera_sistema":      ("D4", None, "RANGO EDAD", None, "POBLACION", "TASA"),
    "aprobacion":         ("F1", "SECTOR", "NIVEL", "APROBADOS", "TOTAL", "TASA"),
    "reprobacion":        ("F2", "SECTOR", "NIVEL", "REPROBADOS", "TOTAL", "TASA"),
    "desercion":          ("F3", "SECTOR", "NIVEL EDUCATIVO", "DESERTORES", "TOTAL", "TASA"),
    "repitencia":         ("F4", "SECTOR", "NIVEL EDUCATIVO", "REPITENTES", "TOTAL", "TASA"),
    "extraedad":          ("F5", "SECTOR", "GRADO", None, None, "TASA"),
    "bachilleres":        ("F6", "SECTOR", "GRADO", "BACHILLERES", None, None),
    "transicion_niveles": ("F7", None, "NIVEL", None, None, "TASA"),
    "matricula_todos_los_grados": ("C1", "SECTOR", "NIVEL EDUCATIVO", "MATRICULA SECTOR", "MATRICULA TOTAL", "MATRICULA SOBRE SECTOR"),
    "sedes":              ("B1", "SECTOR", "NIVEL EDUCATIVO", "NUM SEDES SECTOR", "NUM SEDES TOTAL", "PARTICIPACION SEDES"),
}


def leer_excel(codigo):
    ruta = RUTA_SINEB / f"{codigo}.xlsx"
    if not ruta.exists():
        raise SystemExit(f"No encuentro {ruta}. Corre primero: python descargar_educacion_sineb.py")
    return pd.read_excel(ruta, sheet_name=0, header=5, dtype={"CODIGO DANE": str}, engine=MOTOR)


def territorio(d):
    """cod_divipola: Colombia «00», departamentos del Caribe (2 dígitos) y municipios de Bolívar (5 dígitos).
    Las filas por secretaría (ETC) no se usan: Cartagena y Magangué entran como municipios."""
    cod = d["CODIGO DANE"].astype(str).str.strip()
    t = d["TERRITORIO"]
    # Defecto del SINEB: en municipios con el mismo nombre en varios departamentos, el código de otro departamento
    # queda repetido (p. ej. Morales de Cauca sale con 13473, el de Morales de Bolívar). Por eso, además del código,
    # se exige que la columna DEPARTAMENTO sea Bolívar.
    en_bolivar = d["DEPARTAMENTO"].astype(str).str.strip().str.lower() == "bolívar"
    d = d.assign(cod_divipola=np.select(
        [t == "NACIONAL", (t == "DEPARTAMENTO") & cod.str.zfill(2).isin(CARIBE),
         (t == "MUNICIPIO") & en_bolivar & cod.str.zfill(5).str.startswith("13")],
        ["00", cod.str.zfill(2), cod.str.zfill(5)], default=""))
    return d[d["cod_divipola"] != ""]


def indicador(nombre):
    codigo, c_sector, c_desglose, c_num, c_den, c_val = INDICADORES[nombre]
    d = territorio(leer_excel(codigo))
    if codigo == "F7":
        d["id_año"] = d["PERIODO"].str.extract(r"B(\d{4})_")[0].astype(int)
    else:
        d["id_año"] = d["AÑO"].astype(int)
    sector = d[c_sector].astype(str).str.strip().map(SECTORES) if c_sector else pd.Series("Total", index=d.index)
    if sector.isna().any():
        raise ValueError(f"{codigo}: sector desconocido {d.loc[sector.isna(), c_sector].unique()}")
    desglose = d[c_desglose].astype(str).str.strip()
    if codigo == "F5":
        desglose = desglose.replace(GRADOS_F5)
    if codigo == "F6":
        desglose = desglose.str.replace(r"\.0$", "", regex=True).map(GRADOS_F6)
        if desglose.isna().any():
            raise ValueError("F6: apareció un grado que el script no conoce")
    num = pd.to_numeric(d[c_num], errors="coerce") if c_num else np.nan
    den = pd.to_numeric(d[c_den], errors="coerce") if c_den else np.nan
    val = pd.to_numeric(d[c_val], errors="coerce") if c_val else np.nan
    return pd.DataFrame({"cod_divipola": d["cod_divipola"], "id_año": d["id_año"], "indicador": nombre,
                         "sector": sector, "desglose": desglose, "numerador": num, "denominador": den,
                         "valor": val})


def hechos_sineb():
    """(departamentos, municipios) de todos los indicadores en un solo formato largo."""
    t = pd.concat([indicador(n) for n in INDICADORES], ignore_index=True)
    claves = ["cod_divipola", "id_año", "indicador", "sector", "desglose"]
    if t.duplicated(claves).any():
        raise ValueError(f"Filas repetidas en el SINEB:\n{t[t.duplicated(claves, keep=False)].head(10)}")
    orden = {n: i for i, n in enumerate(INDICADORES)}
    t = t.sort_values(["id_año", "cod_divipola", "indicador", "sector", "desglose"],
                      key=lambda s: s.map(orden) if s.name == "indicador" else s).reset_index(drop=True)
    municipal = t["cod_divipola"].str.len() == 5
    return t[~municipal].reset_index(drop=True), t[municipal].reset_index(drop=True)


def saber11():
    """(puntajes, planteles) por departamento: Colombia + Caribe. Saber 11 no se publica por municipio."""
    e1 = territorio(leer_excel("E1"))
    p1 = pd.DataFrame({"cod_divipola": e1["cod_divipola"], "id_año": e1["AÑO"].astype(int),
                       "semestre": e1["SEMESTRE PRUEBA SABER"].astype(int),
                       "sector": e1["SECTOR"].map(SECTORES), "prueba": "Global",
                       "puntaje": pd.to_numeric(e1["PUNTAJE PRUEBA SABER"], errors="coerce")})
    e2 = territorio(leer_excel("E2"))
    p2 = pd.DataFrame({"cod_divipola": e2["cod_divipola"], "id_año": e2["AÑO"].astype(int),
                       "semestre": e2["SEMESTRE"].astype(int),
                       "sector": e2["SECTOR DE ATENCIÓN"].map(SECTORES), "prueba": e2["PRUEBA"].str.strip(),
                       "puntaje": pd.to_numeric(e2["PUNTAJE"], errors="coerce")})
    puntajes = pd.concat([p1, p2], ignore_index=True)
    claves = ["cod_divipola", "id_año", "semestre", "sector", "prueba"]
    if puntajes["sector"].isna().any() or puntajes.duplicated(claves).any():
        raise ValueError("Saber 11 (E1/E2): sector desconocido o filas repetidas")
    puntajes = puntajes.sort_values(["id_año", "cod_divipola", "semestre", "sector", "prueba"]).reset_index(drop=True)

    e3 = territorio(leer_excel("E3"))
    planteles = pd.DataFrame({"cod_divipola": e3["cod_divipola"], "id_año": e3["AÑO"].astype(int),
                              "sector": e3["SECTOR DE ATENCION"].map(SECTORES), "categoria": e3["CATEGORIA"].astype(str).str.strip(),
                              "numerador": pd.to_numeric(e3["NUM POR CATEGORIA"], errors="coerce"),
                              "denominador": pd.to_numeric(e3["NUM TOTAL"], errors="coerce"),
                              "valor": pd.to_numeric(e3["PORCENTAJE"], errors="coerce")})
    if planteles["sector"].isna().any() or planteles.duplicated(["cod_divipola", "id_año", "sector", "categoria"]).any():
        raise ValueError("Saber 11 (E3): sector desconocido o filas repetidas")
    planteles = planteles.sort_values(["id_año", "cod_divipola", "sector", "categoria"]).reset_index(drop=True)
    return puntajes, planteles
