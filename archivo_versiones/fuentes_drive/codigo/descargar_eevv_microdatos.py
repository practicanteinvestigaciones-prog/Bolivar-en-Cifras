"""
Salud · Estadísticas Vitales (DANE) — descarga y agregación de los microdatos de nacimientos y defunciones
Fuente: DANE, Estadísticas Vitales (EEVV), catálogo de microdatos (acceso público y gratuito, sin login).
  Catálogo: https://microdatos.dane.gov.co/index.php/catalog/DEM-Microdatos  (búsqueda «Estadísticas Vitales»)
  Cada año es un estudio con tres ZIP: nacimientos, defunciones no fetales y defunciones fetales. Los enlaces
  `.../catalog/<id>/download/<n>` cambian con cada publicación, así que se leen de la página «Obtener microdatos»
  de cada estudio (no se arman a mano).

Los ZIP pesan 30-40 MB y el CSV 60-80 MB por año: se procesan en una carpeta temporal LOCAL (no en Drive, donde los
procesos pesados se han colgado) y solo se guarda un agregado pequeño por año en
Data_original/_descargas_crudas/eevv_microdatos/eevv_AAAA.csv, con una fila por municipio de RESIDENCIA e indicador:

  nv                  nacidos vivos (residencia de la madre)
  def_total           defunciones no fetales
  def_menor1          defunciones de menores de 1 año            (GRU_ED1 00-06)
  def_1a4             defunciones de 1 a 4 años                  (GRU_ED1 07-08)
  mat_temprana        muertes maternas tempranas: causa básica O00-O95 y O98-O99 (se excluyen O96 y O97, que son
                      muertes maternas tardías, 43 días a 1 año). Es la definición de la razón de mortalidad materna.
  mat_o_todas         todas las muertes con causa básica O00-O99 (incluye tardías; ≈ grupo 612 del DANE)
  ira_menor5, eda_menor5, desnutricion_menor5   defunciones de menores de 5 años por IRA (CAUSA_667 108), EDA (101) y
                      deficiencias nutricionales (602)
  suicidio            defunciones por lesiones autoinfligidas (CAUSA_667 511), todas las edades

Comprobado el 19-oct-2026: mat_temprana reproduce la serie de la Gobernación (2023: Bolívar 18, Cartagena 10; 2024: 3 y 0);
def_menor1 y def_1a4 reproducen el Cuadro 5 del cuadro unificado (2023: Bolívar 369 y 59; 2024: 279 y 55).

Uso:       python descargar_eevv_microdatos.py                 (años que falten, 2019 en adelante)
           python descargar_eevv_microdatos.py 2024 2025       (años concretos, vuelve a bajarlos)
Resultado: Data_original/_descargas_crudas/eevv_microdatos/eevv_AAAA.csv
Requiere:  requests y pandas
"""

import io
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

import pandas as pd
import requests

from config import RUTA_DATA_ORIGINAL

RUTA_CRUDOS = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "eevv_microdatos"
ENCABEZADOS = {"User-Agent": "Mozilla/5.0 (Camara de Comercio de Cartagena - Bolivar en Cifras)"}
# Estudios del catálogo de microdatos del DANE (el 2025 se publicó en sept-2026; los nuevos años hay que sumarlos)
ESTUDIOS = {2019: 696, 2020: 732, 2021: 775, 2022: 807, 2023: 876, 2024: 878, 2025: 915}
AÑO_INICIO = 2019

COLUMNAS_DEF = ["ANO", "CODPTORE", "CODMUNRE", "GRU_ED1", "C_BAS1", "CAUSA_667"]
COLUMNAS_NAC = ["ANO", "CODPTORE", "CODMUNRE"]
GRUPOS_MENOR1 = {"00", "01", "02", "03", "04", "05", "06"}
GRUPOS_1A4 = {"07", "08"}


def enlaces(estudio):
    """(nombre del archivo, URL de descarga) de cada ZIP de microdatos de un estudio."""
    t = requests.get(f"https://microdatos.dane.gov.co/index.php/catalog/{estudio}/get-microdata",
                     headers=ENCABEZADOS, timeout=60).text
    return {url.strip(): nombre for nombre, url in re.findall(r"mostrarModal\('([^']+)'\s*,\s*'([^']+?)\s*'\)", t)}


def elegir(archivos):
    """Distingue nacimientos y defunciones NO fetales por el nombre (cambia de año a año)."""
    nac = nof = None
    for url, nombre in archivos.items():
        n = nombre.lower()
        if "nac" in n:
            nac = url
        elif "nofetal" in n or n.startswith("defunciones"):
            nof = url
    if not (nac and nof):
        raise SystemExit(f"No reconocí los archivos de nacimientos y defunciones no fetales entre: {list(archivos.values())}")
    return nac, nof


def bajar(url, destino, intentos=4):
    """Descarga a disco con reintentos: el servidor del DANE a veces corta las descargas largas."""
    for i in range(1, intentos + 1):
        try:
            with requests.get(url, headers=ENCABEZADOS, timeout=(30, 120), stream=True) as r:
                r.raise_for_status()
                with open(destino, "wb") as f:
                    for trozo in r.iter_content(1 << 20):
                        f.write(trozo)
            return
        except requests.RequestException as e:
            print(f"    intento {i}/{intentos} falló: {type(e).__name__}")
            if i == intentos:
                raise


def extraer_csv(ruta_zip, carpeta):
    """Ruta del primer CSV dentro del ZIP; abre ZIP dentro de ZIP (en 2019 viene anidado)."""
    with zipfile.ZipFile(ruta_zip) as z:
        csv = [n for n in z.namelist() if n.lower().endswith(".csv")]
        if csv:
            z.extract(csv[0], carpeta)
            return Path(carpeta) / csv[0]
        for interno in [n for n in z.namelist() if n.lower().endswith(".zip")]:
            z.extract(interno, carpeta)
            ruta = extraer_csv(Path(carpeta) / interno, carpeta)
            if ruta:
                return ruta
    return None


def leer_csv_del_zip(url, columnas, carpeta):
    zip_local = Path(carpeta) / "descarga.zip"
    bajar(url, zip_local)
    ruta = extraer_csv(zip_local, carpeta)
    zip_local.unlink()
    if ruta is None:
        raise SystemExit("El ZIP no trae ningún CSV (ni anidado).")
    cab = ruta.open(encoding="latin-1").readline()
    sep = ";" if cab.count(";") > cab.count(",") else ","
    todas = [c.strip().strip('"') for c in cab.strip().split(sep)]   # los encabezados vienen entre comillas
    faltan = [c for c in columnas if c not in todas]
    if faltan:
        raise SystemExit(f"Faltan las columnas {faltan} en {csv[0]}. Trae: {todas}")
    return pd.read_csv(ruta, sep=sep, dtype=str, encoding="latin-1", usecols=columnas, low_memory=False)


def codigo_residencia(df):
    return df["CODPTORE"].fillna("").str.strip().str.zfill(2) + df["CODMUNRE"].fillna("").str.strip().str.zfill(3)


def agregar_año(año):
    with tempfile.TemporaryDirectory(prefix="eevv_") as tmp:
        nac_url, def_url = elegir(enlaces(ESTUDIOS[año]))
        print(f"  {año}: bajando defunciones no fetales y nacimientos…")
        d = leer_csv_del_zip(def_url, COLUMNAS_DEF, tmp)
        n = leer_csv_del_zip(nac_url, COLUMNAS_NAC, tmp)

    d = d[d["ANO"].str.strip() == str(año)].copy()
    n = n[n["ANO"].str.strip() == str(año)].copy()
    d["cod"] = codigo_residencia(d)
    n["cod"] = codigo_residencia(n)
    d["bas"] = d["C_BAS1"].fillna("").str.upper().str.strip()
    g = d["GRU_ED1"].fillna("").str.strip().str.zfill(2)
    c667 = d["CAUSA_667"].fillna("").str.strip()
    obst = d["bas"].str.startswith("O")
    menor5 = g.isin(GRUPOS_MENOR1 | GRUPOS_1A4)

    conteos = {
        "nv": n["cod"],
        "def_total": d["cod"],
        "def_menor1": d.loc[g.isin(GRUPOS_MENOR1), "cod"],
        "def_1a4": d.loc[g.isin(GRUPOS_1A4), "cod"],
        "mat_temprana": d.loc[obst & ~d["bas"].str[:3].isin(["O96", "O97"]), "cod"],
        "mat_o_todas": d.loc[obst, "cod"],
        "ira_menor5": d.loc[menor5 & (c667 == "108"), "cod"],
        "eda_menor5": d.loc[menor5 & (c667 == "101"), "cod"],
        "desnutricion_menor5": d.loc[menor5 & (c667 == "602"), "cod"],
        "suicidio": d.loc[c667 == "511", "cod"],
    }
    filas = []
    for ind, serie in conteos.items():
        vc = serie.value_counts()
        filas.append(pd.DataFrame({"id_año": año, "cod_divipola": vc.index, "indicador": ind, "valor": vc.values}))
    out = pd.concat(filas, ignore_index=True)
    out = out[out["cod_divipola"].str.fullmatch(r"\d{5}")]       # sin residencia en el exterior ni sin dato
    print(f"  {año}: {len(n):,} nacimientos y {len(d):,} defunciones no fetales; "
          f"Bolívar: NV {int(out[(out.indicador=='nv') & out.cod_divipola.str.startswith('13')].valor.sum()):,}, "
          f"muertes <1 año {int(out[(out.indicador=='def_menor1') & out.cod_divipola.str.startswith('13')].valor.sum()):,}, "
          f"maternas tempranas {int(out[(out.indicador=='mat_temprana') & out.cod_divipola.str.startswith('13')].valor.sum())}")
    return out


def main():
    pedidos = [int(a) for a in sys.argv[1:]]
    años = pedidos or [a for a in ESTUDIOS if a >= AÑO_INICIO and not (RUTA_CRUDOS / f"eevv_{a}.csv").exists()]
    if not años:
        print("Ya están todos los años. Para volver a bajar uno: python descargar_eevv_microdatos.py 2025")
        return
    RUTA_CRUDOS.mkdir(parents=True, exist_ok=True)
    for año in años:
        if año not in ESTUDIOS:
            raise SystemExit(f"No conozco el estudio de {año}: agrégalo a ESTUDIOS (ID del catálogo de microdatos del DANE).")
        agregar_año(año).to_csv(RUTA_CRUDOS / f"eevv_{año}.csv", sep=";", index=False)
    print(f"Guardado en: {RUTA_CRUDOS}")
    print("Siguiente paso: python salud_eevv.py")


if __name__ == "__main__":
    main()
