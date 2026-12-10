"""
Seguridad — Homicidios, Hurto y Extorsión
Refactor de la sección "índice Seguridad" del notebook original — es el
dominio con el patrón más repetitivo de todo el proyecto: ~80 variables
año-por-año (hom_2014...hom_2025, con lo mismo para hurtos y extorsión) y 39
pd.concat manuales, cada año con su propio número de filas a saltar/recortar
y su propio diccionario de renombre de columnas (porque Policía Nacional no
usa encabezados consistentes de un año a otro: "CODIGO_DANE" vs
"CODIGO DANE " vs "CODIGO DANE", etc.).

En vez de un bloque de código por año, un solo loader genérico
(cargar_archivo_seguridad) que para cada archivo:
1. Usa la ÚLTIMA hoja del libro (los años con 2 hojas traen los datos en la
   segunda; los años con 1 sola hoja, en esa) — patrón verificado, no
   inventado, contra los 13 archivos de Homicidios.
2. Busca la fila de encabezado real buscando "DEPARTAMENTO" en vez de asumir
   un número fijo de filas a saltar (que cambiaba de 8 a 9 según el año).
3. Normaliza nombres de columna (mayúsculas, sin espacios/guiones bajos de
   más) contra un único diccionario canónico, en vez de un diccionario de
   renombre distinto por año.
4. Corta las filas de pie de página (notas, "Fuente:", etc.) quedándose solo
   con filas que tengan DEPARTAMENTO no vacío — en vez de un `.iloc[:-N]`
   distinto por año que se rompe si el pie de página cambia de tamaño.

La tabla de municipios usa dim_municipios.py (46 municipios, código DIVIPOLA
real) en vez de derivarse de aquí mismo — Demografía y Salud ya dependían
silenciosamente de esta tabla en el notebook original, ahora es al revés
(dim_municipios es independiente y todos la reutilizan).

Uso: python seguridad.py
"""

import re
from pathlib import Path

import pandas as pd

from bolivar_en_cifras.procesamiento.dim_municipios import ALIAS_MUNICIPIOS, cargar_dim_municipios

from bolivar_en_cifras.procesamiento.config import entrada, salida

RUTA_SEGURIDAD = entrada("seguridad")
RUTA_SALIDA = salida("seguridad")

DEPARTAMENTO_OBJETIVO = "BOLÍVAR"

# Todas las variantes de encabezado vistas en los 13 archivos de Homicidios
# (2014-2025) + Hurto y Extorsión, normalizadas (mayúsculas, sin espacios ni
# guiones bajos de más) -> nombre canónico único.
RENOMBRE_COLUMNAS = {
    "CODIGODANE": "CODIGO DANE",
    "ARMASMEDIOS": "ARMAS MEDIOS",
    "ARMAMEDIO": "ARMAS MEDIOS",
    "DEPARTAMENTO": "DEPARTAMENTO",
    "MUNICIPIO": "MUNICIPIO",
    "FECHA": "FECHA HECHO",
    "FECHAHECHO": "FECHA HECHO",
    "GENERO": "GENERO",
    "AGRUPAEDADPERSONA": "*AGRUPA EDAD PERSONA",
    "*AGRUPAEDADPERSONA": "*AGRUPA EDAD PERSONA",
    "*AGRUPAEDADPERSONA*": "*AGRUPA EDAD PERSONA",
    "CANTIDAD": "CANTIDAD",
}

COLUMNAS_FINALES = ["CODIGO DANE", "ARMAS MEDIOS", "MUNICIPIO", "FECHA HECHO", "GENERO", "*AGRUPA EDAD PERSONA", "CANTIDAD"]


def _normalizar_nombre_columna(nombre):
    return re.sub(r"[\s_*]+", "", str(nombre).strip().upper())


def cargar_archivo_seguridad(ruta_archivo):
    ultima_hoja = pd.ExcelFile(ruta_archivo).sheet_names[-1]
    crudo = pd.read_excel(ruta_archivo, sheet_name=ultima_hoja, header=None)

    filas_con_encabezado = crudo.apply(
        lambda fila: fila.astype(str).str.strip().eq("DEPARTAMENTO").any(), axis=1
    )
    if not filas_con_encabezado.any():
        raise ValueError(f"No se encontró la fila de encabezado (columna 'DEPARTAMENTO') en {ruta_archivo.name}.")
    fila_encabezado = filas_con_encabezado.idxmax()

    crudo.columns = crudo.iloc[fila_encabezado]
    datos = crudo.iloc[fila_encabezado + 1:].reset_index(drop=True)
    datos = datos.rename(columns=lambda c: RENOMBRE_COLUMNAS.get(_normalizar_nombre_columna(c), c))

    faltantes = [c for c in COLUMNAS_FINALES if c not in datos.columns]
    if faltantes:
        raise ValueError(f"{ruta_archivo.name}: faltan columnas esperadas tras normalizar: {faltantes}")

    # Corta el pie de página (notas, "Fuente: ...") — son filas sin DEPARTAMENTO.
    datos = datos[datos["DEPARTAMENTO"].notna()]
    datos = datos[datos["DEPARTAMENTO"].astype(str).str.strip() == DEPARTAMENTO_OBJETIVO].reset_index(drop=True)
    return datos[COLUMNAS_FINALES]


def cargar_dominio(carpeta):
    archivos = sorted(Path(carpeta).glob("*.xls*"))
    # Descarta reportes parciales/preliminares (ej. "enero a junio 2024") que
    # quedaron en la carpeta pero fueron reemplazados por el reporte completo
    # del mismo año — el notebook original nunca los cargaba; si se incluyen
    # aquí, duplican el conteo de ese año.
    archivos = [a for a in archivos if not re.search(r"enero a", a.stem, re.IGNORECASE)]
    if not archivos:
        raise FileNotFoundError(f"No hay archivos .xls/.xlsx en {carpeta}")
    tablas = []
    for archivo in archivos:
        try:
            tabla = cargar_archivo_seguridad(archivo)
        except Exception as error:
            raise RuntimeError(f"Error procesando {archivo.name}: {error}") from error
        tabla["_archivo_origen"] = archivo.name
        tablas.append(tabla)
        print(f"  {archivo.name}: {len(tabla)} filas de {DEPARTAMENTO_OBJETIVO}")
    return pd.concat(tablas, ignore_index=True)


def estandarizar_municipio_y_fecha(df):
    df = df.copy()
    municipio_original = df["MUNICIPIO"].astype(str).str.strip()
    df["MUNICIPIO"] = municipio_original.str.upper().map(ALIAS_MUNICIPIOS)
    sin_match = municipio_original[df["MUNICIPIO"].isna()].unique()
    if len(sin_match):
        print(f"⚠ {len(sin_match)} municipio(s) sin reconocer en ALIAS_MUNICIPIOS: {sorted(sin_match)}")
    df["FECHA HECHO"] = pd.to_datetime(df["FECHA HECHO"], errors="coerce").dt.date
    dim = cargar_dim_municipios()
    df = df.merge(dim, left_on="MUNICIPIO", right_on="municipio_name", how="left")
    return df.drop(columns=["MUNICIPIO", "municipio_name", "_archivo_origen"])


def main():
    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)

    for etiqueta, carpeta, archivo_salida in [
        ("Homicidios", "homicidios", "homicidios.csv"),
        ("Hurto", "hurtos", "hurtos.csv"),
        ("Extorsión", "extorsiones", "extorsiones.csv"),
    ]:
        print(f"{etiqueta}:")
        tabla = estandarizar_municipio_y_fecha(cargar_dominio(RUTA_SEGURIDAD / carpeta))
        tabla.to_csv(RUTA_SALIDA / archivo_salida, index=False)
        print(f"Total {etiqueta.lower()} Bolívar: {len(tabla)}\n")


if __name__ == "__main__":
    main()
