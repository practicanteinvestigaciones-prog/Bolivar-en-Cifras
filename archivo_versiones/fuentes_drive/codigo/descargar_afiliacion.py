"""
Salud · Afiliación — descarga de las «Cifras de afiliación en salud» del Ministerio de Salud
Fuente: Ministerio de Salud y Protección Social, página «Cifras de afiliación en salud».
  Página: https://www.minsalud.gov.co/Proteccion-Social/Paginas/cifras-aseguramiento-salud.aspx
  Cada mes publica un ZIP con un Excel («CIFRAS DICIEMBRE-2025.xlsx») que trae la hoja
  «CoberturaDepartamento»: Contributivo, Subsidiado, Excepción & Especiales, Afiliados, Población
  (proyección DANE) y Cobertura por departamento. Es la misma fuente de `TABDEP SALUD.xlsx`: el corte de
  diciembre de 2025 reproduce exacto los valores de Bolívar 2025 de fact_afiliacion.
  Los nombres de los ZIP y sus carpetas cambian de un mes a otro («cifras-sep-2026.zip»,
  «cifras-afiliacion-salud-agosto2026.zip»…), así que no se arma la URL a mano: se lee la página y se
  toman todos los enlaces .zip de cifras.

  Límite de la fuente: la página solo enlaza los ZIP de jul-2025 en adelante. La serie dic-2018 a jun-2025
  existe solo en un tablero Tableau sin descarga programable; ese histórico queda en `TABDEP SALUD.xlsx`
  y este script no lo toca (acumula por período, no reemplaza: ver feedback de pipelines).

Uso:       python descargar_afiliacion.py            (baja solo los períodos que falten)
           python descargar_afiliacion.py --todo     (vuelve a bajar todos; el Ministerio puede revisar cifras)
Resultado: Data_original/_descargas_crudas/minsalud_afiliacion/afiliacion_departamento.csv
           (una fila por período AAAAMM y departamento; salud.py usa los cortes de diciembre)
Requiere:  requests, pandas y openpyxl (vienen con Anaconda)
"""

import io
import re
import sys
import zipfile
from urllib.parse import urljoin

import pandas as pd
import requests

from config import RUTA_DATA_ORIGINAL

PAGINA = "https://www.minsalud.gov.co/Proteccion-Social/Paginas/cifras-aseguramiento-salud.aspx"
RUTA_CRUDOS = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "minsalud_afiliacion"
ARCHIVO_ACUMULADO = RUTA_CRUDOS / "afiliacion_departamento.csv"
ENCABEZADOS = {"User-Agent": "Mozilla/5.0 (Camara de Comercio de Cartagena - Bolivar en Cifras)"}
HOJA = "CoberturaDepartamento"
COLUMNAS = ["IdDepartamento", "Departamento", "Contributivo", "Subsidiado", "Excepción & Especiales",
            "Afiliados", "Población", "Cobertura"]
PATRON_ZIP = re.compile(r'href="([^"]*cifras?[^"]*\.zip)"', re.IGNORECASE)

MESES = {"enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6, "julio": 7,
         "agosto": 8, "septiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12}
# Abreviaturas que aparecen en los nombres de los ZIP («cifras-sep-2026», «…-jun-2026», «…-oct2025»)
ABREV = {m[:3]: n for m, n in MESES.items()} | {"sept": 9}
PATRON_MES = re.compile(r"[-_](" + "|".join(sorted(list(MESES) + list(ABREV), key=len, reverse=True))
                        + r")(?=[-_.\d]|$)")


def periodo_de_nombre(url):
    """AAAAMM a partir del nombre del archivo, o None si no se reconoce."""
    nombre = url.rsplit("/", 1)[-1].lower()
    año = re.search(r"(20\d{2})", nombre)
    mes = PATRON_MES.search(nombre)
    if not (año and mes):
        return None
    m = MESES.get(mes.group(1)) or ABREV[mes.group(1)]
    return int(año.group(1)) * 100 + m


def periodo_de_titulo(titulo):
    """AAAAMM a partir del título de la hoja («CIFRAS DICIEMBRE-2025»), o None."""
    t = str(titulo).lower()
    mes = next((n for m, n in MESES.items() if m in t), None)
    año = re.search(r"(20\d{2})", t)
    return int(año.group(1)) * 100 + mes if (mes and año) else None


def leer_zip(contenido, periodo_nombre):
    """Lee la hoja CoberturaDepartamento del Excel que viene dentro del ZIP."""
    with zipfile.ZipFile(io.BytesIO(contenido)) as z:
        xlsx = [n for n in z.namelist() if n.lower().endswith(".xlsx") and not n.startswith("__MACOSX")]
        if not xlsx:
            raise ValueError("El ZIP no trae ningún .xlsx")
        crudo = pd.read_excel(io.BytesIO(z.read(xlsx[0])), sheet_name=HOJA, header=None)
    # Fila 0 = título del corte; fila del encabezado = la que empieza por «Departamento»
    periodo = periodo_de_titulo(crudo.iloc[0, 0]) or periodo_nombre
    if periodo_nombre and periodo != periodo_nombre:
        print(f"  OJO: el nombre del archivo dice {periodo_nombre} pero el título de la hoja dice {periodo}; "
              "uso el título.")
    # Desde 2026 la hoja trae una primera columna «IdDepartamento» (DIVIPOLA) y una fila «SIN UBICACIÓN»;
    # antes empezaba directo en «Departamento». Las columnas se ubican por nombre, no por posición.
    fila = crudo.index[(crudo.astype(str).apply(lambda c: c.str.strip().str.lower()) == "departamento").any(axis=1)]
    if len(fila) == 0:
        raise ValueError(f"No encontré la fila «Departamento» en la hoja {HOJA}")
    df = crudo.iloc[fila[0] + 1:].copy()
    df.columns = [str(c).strip() for c in crudo.iloc[fila[0]]]
    faltan = [c for c in COLUMNAS if c != "IdDepartamento" and c not in df.columns]
    if faltan:
        raise ValueError(f"En la hoja {HOJA} faltan las columnas {faltan}; ¿cambió el formato? Trae: {list(df.columns)}")
    if "IdDepartamento" not in df.columns:
        df["IdDepartamento"] = ""
    df = df[COLUMNAS].copy()
    df["Departamento"] = df["Departamento"].astype(str).str.strip()
    df = df[~df["Departamento"].isin(["", "nan"])]
    for c in COLUMNAS[2:]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df.insert(0, "periodo", periodo)
    return periodo, df


def main():
    todo = "--todo" in sys.argv
    print(f"Leyendo: {PAGINA}")
    r = requests.get(PAGINA, headers=ENCABEZADOS, timeout=60)
    r.raise_for_status()
    enlaces = sorted({urljoin(PAGINA, e) for e in PATRON_ZIP.findall(r.text)})
    if not enlaces:
        raise SystemExit("No encontré ZIP de cifras en la página del Ministerio. Revisa si cambió la página.")
    sin_periodo = [e for e in enlaces if periodo_de_nombre(e) is None]
    if sin_periodo:
        print("  OJO: no pude leer el mes/año del nombre de estos enlaces (se leerá del título de la hoja):")
        for e in sin_periodo:
            print("   ", e)

    previo = (pd.read_csv(ARCHIVO_ACUMULADO, sep=";", decimal=",", dtype={"IdDepartamento": str})
              if ARCHIVO_ACUMULADO.exists() else None)
    ya = set(previo["periodo"]) if previo is not None else set()

    nuevos = []
    for url in sorted(enlaces, key=lambda e: periodo_de_nombre(e) or 0):
        p_nombre = periodo_de_nombre(url)
        if p_nombre in ya and not todo:
            continue
        print(f"Descargando {p_nombre or '?'}: {url}")
        datos = requests.get(url, headers=ENCABEZADOS, timeout=180)
        datos.raise_for_status()
        periodo, df = leer_zip(datos.content, p_nombre)
        nuevos.append(df)
        print(f"  corte {periodo}: {len(df)} filas")

    if not nuevos:
        print(f"Sin períodos nuevos. Ya tengo: {', '.join(str(p) for p in sorted(ya))}")
        return
    nuevos = pd.concat(nuevos, ignore_index=True)
    # Acumular: se quitan solo los períodos que se acaban de bajar y se suman los nuevos
    if previo is not None:
        previo = previo[~previo["periodo"].isin(nuevos["periodo"].unique())]
        nuevos = pd.concat([previo, nuevos], ignore_index=True)
    nuevos = nuevos.sort_values(["periodo", "Departamento"]).reset_index(drop=True)
    RUTA_CRUDOS.mkdir(parents=True, exist_ok=True)
    nuevos.to_csv(ARCHIVO_ACUMULADO, sep=";", decimal=",", index=False)
    periodos = sorted(int(p) for p in nuevos["periodo"].unique())
    print(f"Guardado en: {ARCHIVO_ACUMULADO}")
    print(f"Períodos: {periodos[0]} a {periodos[-1]} ({len(periodos)}); cortes de diciembre: "
          f"{[p for p in periodos if p % 100 == 12] or 'ninguno todavía'}")
    print("Siguiente paso: python salud.py")


if __name__ == "__main__":
    main()
