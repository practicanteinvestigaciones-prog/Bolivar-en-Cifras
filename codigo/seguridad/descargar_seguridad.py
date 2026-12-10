"""
Descarga automática — Homicidios, Hurto y Extorsión (Policía Nacional)
Reemplaza por completo el enfoque anterior (un archivo por delito por año,
con un formato distinto cada año — ver seguridad.py, la versión "vieja").

Policía Nacional reorganizó su portal de estadística delictiva: "la
información a nivel de registro que anteriormente se publicaba
individualmente por delito, ahora lo encontrará en un solo archivo" — un
único Excel POR AÑO con TODOS los delitos juntos (Homicidio, Hurto,
Extorsión, Agresión, Amenaza, etc.), distinguidos por la columna `DELITOS`.
Mismas columnas de siempre (ARMAS MEDIOS, DEPARTAMENTO, MUNICIPIO, FECHA
HECHO, GENERO, *AGRUPA EDAD PERSONA*, CODIGO DANE, CANTIDAD) + `DELITOS`,
`MES` e `ICCS` nuevas.

Decisión de Marcela (24 sep 2026): reconstruir todo el histórico 2020-2026
con esta fuente nueva (más simple y consistente — mismo formato todos los
años) en vez de mezclarla con los archivos viejos 2014-2019, que quedan
fuera por ahora.

Las URLs no siguen un patrón 100% predecible de un año a otro (sufijos de
versión distintos, algunos años vienen en .zip) — hay que revisarlas en
https://www.policia.gov.co/estadistica-delictiva cuando se agregue un año
nuevo o cambie la versión publicada.

Esquema de salida (7 oct 2026, modelo de datos común): cod_divipola (texto, 5
dígitos), ARMAS MEDIOS, FECHA HECHO, GENERO, *AGRUPA EDAD PERSONA, CANTIDAD,
id_año. Ya no trae DEPARTAMENTO (todo es Bolívar), CODIGO DANE ni MUNICIPIO_ID:
los reemplaza cod_divipola. Los tres delitos salen en archivos separados
(Seguridad/homicidios.csv, hurtos.csv, extorsiones.csv): el tablero debe leer
cada uno de su archivo, no de la carpeta Homicidios.

Uso: python descargar_seguridad.py            (todo; usa la caché por año)
     python descargar_seguridad.py --extraer 2024   (solo llena la caché de un año)
Requiere: pip install pandas openpyxl requests
"""

import re
import zipfile
from io import BytesIO

import requests

import pandas as pd

from config import RUTA_CSV_INDICADORES, RUTA_DATA_ORIGINAL
from dimensiones import cod_territorio, validar_llaves

# URLs verificadas el 24 sep 2026 en policia.gov.co/estadistica-delictiva —
# revisar el sufijo de versión (ej. "_3", "_2") cuando se actualicen.
URLS_POR_ANO = {
    2020: "https://www.policia.gov.co/sites/default/files/INFORMACI%C3%93N_DE_DELITOS_A_NIVEL_DE_REGISTRO_A%C3%91O_2020_3.xlsx",
    2021: "https://www.policia.gov.co/sites/default/files/INFORMACI%C3%93N_DE_DELITOS_A_NIVEL_DE_REGISTRO_A%C3%91O_2021_3.xlsx",
    2022: "https://www.policia.gov.co/sites/default/files/INFORMACI%C3%93N_DE_DELITOS_A_NIVEL_DE_REGISTRO_A%C3%91O_2022.zip",
    2023: "https://www.policia.gov.co/sites/default/files/INFORMACI%C3%93N_DE_DELITOS_A_NIVEL_DE_REGISTRO_A%C3%91O_2023.zip",
    2024: "https://www.policia.gov.co/sites/default/files/INFORMACI%C3%93N_DE_DELITOS_A_NIVEL_DE_REGISTRO_A%C3%91O_2024_3.xlsx",
    2025: "https://www.policia.gov.co/sites/default/files/INFORMACI%C3%93N_DE_DELITOS_A_NIVEL_DE_REGISTRO_A%C3%91O_2025_3.xlsx",
    2026: "https://www.policia.gov.co/sites/default/files/INFORMACI%C3%93N_DELITOS_A_NIVEL_DE_REGISTRO_A%C3%91O_2026_2.xlsx",
}

# DELITOS (columna de la fuente) -> (dominio, nombre de archivo de salida)
DELITOS_OBJETIVO = {
    "(0101) Homicidio intencional": "homicidios",
    "(05022) Hurto a personas": "hurtos",
    "(02051) Extorsión": "extorsiones",
}

DEPARTAMENTO_OBJETIVO = "BOLÍVAR"

# Mismos delitos, pero cada año (y en 2026, cada corte del mismo año) trae
# nombres de columna algo distintos — normalizados (mayúsculas, sin tildes,
# sin espacios de más) contra un único diccionario canónico.
RENOMBRE_COLUMNAS = {
    "ARMASMEDIOS": "ARMAS MEDIOS",
    "ARMAMEDIO": "ARMAS MEDIOS",
    "DEPARTAMENTO": "DEPARTAMENTO",
    "MUNICIPIO": "MUNICIPIO",
    "FECHAHECHO": "FECHA HECHO",
    "FECHAISO": "FECHA HECHO",
    "FECHAISSO": "FECHA HECHO",  # typo visto en el archivo 2026
    "GENERO": "GENERO",
    "AGRUPAEDADPERSONA": "*AGRUPA EDAD PERSONA",
    "EDADETARIA": "*AGRUPA EDAD PERSONA",
    "CODIGODANE": "CODIGO DANE",
    "CODIGODIVIPOLA": "CODIGO DANE",
    "DELITOS": "DELITOS",
    "MES": "MES",
    "CANTIDAD": "CANTIDAD",
    "ICCS": "ICCS",
}


def _normalizar_nombre_columna(nombre):
    import unicodedata
    texto = str(nombre).strip().upper().rstrip("*")
    texto = "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")
    return re.sub(r"[\s_*]+", "", texto)

RUTA_CRUDOS = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "seguridad"
RUTA_CACHE = RUTA_CRUDOS / "_bolivar_por_delito"
RUTA_SALIDA = RUTA_CSV_INDICADORES / "Seguridad"

COLUMNAS_FINALES = ["CODIGO DANE", "ARMAS MEDIOS", "MUNICIPIO", "FECHA HECHO", "GENERO", "*AGRUPA EDAD PERSONA", "CANTIDAD", "AÑO"]
# Esquema de salida (modelo común): cod_divipola e id_año reemplazan a CODIGO DANE,
# MUNICIPIO_ID/id_municipio, DEPARTAMENTO y AÑO. Separador coma, como siempre en Seguridad.
COLUMNAS_MODELO = ["cod_divipola", "ARMAS MEDIOS", "FECHA HECHO", "GENERO", "*AGRUPA EDAD PERSONA", "CANTIDAD", "id_año"]


def descargar_ano(ano, url):
    RUTA_CRUDOS.mkdir(parents=True, exist_ok=True)
    ruta_xlsx = RUTA_CRUDOS / f"delitos_{ano}.xlsx"
    print(f"[{ano}] Descargando: {url}")
    respuesta = requests.get(url, timeout=300)
    respuesta.raise_for_status()

    if url.lower().endswith(".zip"):
        with zipfile.ZipFile(BytesIO(respuesta.content)) as zf:
            nombres_xlsx = [n for n in zf.namelist() if n.lower().endswith(".xlsx")]
            if len(nombres_xlsx) != 1:
                raise ValueError(f"[{ano}] Se esperaba 1 .xlsx dentro del .zip, hay {len(nombres_xlsx)}: {nombres_xlsx}")
            ruta_xlsx.write_bytes(zf.read(nombres_xlsx[0]))
    else:
        ruta_xlsx.write_bytes(respuesta.content)

    print(f"[{ano}] Guardado en: {ruta_xlsx} ({ruta_xlsx.stat().st_size / 1e6:.1f} MB)")
    return ruta_xlsx


def extraer_bolivar(ruta_archivo, ano):
    hoja = pd.ExcelFile(ruta_archivo).sheet_names[0]
    crudo = pd.read_excel(ruta_archivo, sheet_name=hoja, header=None)

    filas_encabezado = crudo.apply(lambda fila: fila.astype(str).str.strip().eq("DEPARTAMENTO").any(), axis=1)
    if not filas_encabezado.any():
        raise ValueError(f"[{ano}] No se encontró la fila de encabezado ('DEPARTAMENTO') en {ruta_archivo.name}.")
    fila_encabezado = filas_encabezado.idxmax()

    crudo.columns = [
        RENOMBRE_COLUMNAS.get(_normalizar_nombre_columna(c), str(c).strip().rstrip("*"))
        for c in crudo.iloc[fila_encabezado]
    ]
    datos = crudo.iloc[fila_encabezado + 1:].reset_index(drop=True)

    faltantes = [c for c in ("DEPARTAMENTO", "DELITOS") if c not in datos.columns]
    if faltantes:
        raise ValueError(f"[{ano}] Faltan columnas esperadas: {faltantes}. Columnas encontradas: {list(datos.columns)}")

    datos = datos[datos["DEPARTAMENTO"].astype(str).str.strip() == DEPARTAMENTO_OBJETIVO].copy()
    datos["AÑO"] = ano
    return datos


def separar_por_delito(datos_bolivar, ano):
    resultado = {}
    for delito, nombre_salida in DELITOS_OBJETIVO.items():
        subconjunto = datos_bolivar[datos_bolivar["DELITOS"].astype(str).str.strip() == delito].copy()
        columnas_disponibles = [c for c in COLUMNAS_FINALES if c in subconjunto.columns]
        faltan = [c for c in COLUMNAS_FINALES if c not in subconjunto.columns]
        if faltan:
            print(f"⚠ [{ano}] {nombre_salida}: faltan columnas {faltan}, se omiten.")
        resultado[nombre_salida] = subconjunto[columnas_disponibles]
        print(f"  [{ano}] {nombre_salida} ({delito}): {len(subconjunto)} filas")
    return resultado


def a_modelo(df, nombre):
    """Esquema del modelo común: cod_divipola (texto, 5 dígitos), id_año (entero).
    El municipio se resuelve por nombre y se cruza con el código que trae la fuente
    (CODIGO DANE, recortado a 5 dígitos): si discrepan, avisa."""
    df = df.copy()
    df["cod_divipola"] = cod_territorio(df["MUNICIPIO"].astype(str).str.strip(), nivel="municipio", dpto="13")
    if "CODIGO DANE" in df.columns:
        de_la_fuente = df["CODIGO DANE"].astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(5).str[:5]
        distintos = int((de_la_fuente != df["cod_divipola"]).sum())
        if distintos:
            print(f"⚠ {nombre}: {distintos} filas donde el CODIGO DANE de la fuente no coincide con el municipio por nombre")
    df["FECHA HECHO"] = pd.to_datetime(df["FECHA HECHO"], errors="coerce").dt.date
    df = df.rename(columns={"AÑO": "id_año"})
    df["id_año"] = df["id_año"].astype(int)
    df = df[COLUMNAS_MODELO]
    validar_llaves(df, nombre=nombre)
    return df


def extraer_en_cache(ano):
    """Filas de Bolívar de un año (ya separadas por delito) -> una carpeta de caché pequeña.
    Leer el Excel de ~650.000 filas es lo lento; se hace una sola vez por año."""
    RUTA_CACHE.mkdir(parents=True, exist_ok=True)
    ruta_archivo = RUTA_CRUDOS / f"delitos_{ano}.xlsx"
    if not ruta_archivo.exists():
        ruta_archivo = descargar_ano(ano, URLS_POR_ANO[ano])
    por_delito = separar_por_delito(extraer_bolivar(ruta_archivo, ano), ano)
    for nombre, tabla in por_delito.items():
        tabla.to_csv(RUTA_CACHE / f"{nombre}_{ano}.csv", index=False)


def main(solo_extraer=None):
    """Sin argumentos: usa/crea la caché de cada año y escribe los 3 CSV.
    `--extraer 2024`: solo llena la caché de ese año (para correr un año por vez
    en equipos donde procesar los 7 de una sola corrida se cuelga)."""
    if solo_extraer:
        extraer_en_cache(solo_extraer)
        return

    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    for ano in sorted(URLS_POR_ANO):
        if not all((RUTA_CACHE / f"{nombre}_{ano}.csv").exists() for nombre in DELITOS_OBJETIVO.values()):
            print(f"[{ano}] Sin caché, se extrae del Excel")
            extraer_en_cache(ano)
        else:
            print(f"[{ano}] Caché lista, se reutiliza")

    for nombre in DELITOS_OBJETIVO.values():
        tablas = [pd.read_csv(RUTA_CACHE / f"{nombre}_{ano}.csv", dtype=str) for ano in sorted(URLS_POR_ANO)]
        combinado = a_modelo(pd.concat(tablas, ignore_index=True), nombre)
        combinado.to_csv(RUTA_SALIDA / f"{nombre}.csv", index=False)
        print(f"{nombre}: {len(combinado)} filas totales (2020-2026) -> {RUTA_SALIDA / f'{nombre}.csv'}")


if __name__ == "__main__":
    import sys
    main(solo_extraer=int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == "--extraer" else None)
