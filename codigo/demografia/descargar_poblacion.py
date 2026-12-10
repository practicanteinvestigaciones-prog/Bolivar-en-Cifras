"""
Descarga automática — Población (DANE)
Reemplaza el paso manual de "alguien manda el Excel de población" por una
descarga directa desde la fuente oficial. Produce un archivo con la MISMA
forma que Data_original/Población_1.xlsx (DPMP, AÑO, Total Hombres,
Total Mujeres, Hombres 0 años ... Mujeres 100 años y más), para que
demografia.py no tenga que cambiar nada — solo se actualiza el insumo.

Fuente: DANE, "Proyecciones de población y estudios demográficos (PPED)",
serie municipal por área, sexo y edad simple 2018-2042. URL con patrón
estable (nombre de archivo no cambia por año — DANE actualiza el mismo
archivo cuando hay una nueva versión de las proyecciones, no publica uno
nuevo cada año).

Uso: python descargar_poblacion.py
Requiere: pip install pandas openpyxl requests
"""

import requests

import pandas as pd


from bolivar_en_cifras.procesamiento.config import descargas, intermedio

URL_DANE = (
    "https://www.dane.gov.co/files/censo2018/proyecciones-de-poblacion/"
    "Municipal/PPED-AreaSexoEdadMun-2018-2042_VP.xlsx"
)
RUTA_CRUDO = descargas("demografia", "PPED-AreaSexoEdadMun-2018-2042_VP.xlsx")
RUTA_SALIDA = intermedio("demografia", "Poblacion.xlsx")

HOJA = "PobMunicipalxÁreaSexoEdad"
FILA_GRUPO = 7  # fila con encabezados generales (DP, DPNOM, ..., TOTAL, HOMBRES, MUJERES)
FILA_DETALLE = 8  # fila con el nombre específico de cada columna (Hombres 0 años, ...)
DEPARTAMENTO_DIVIPOLA = "13"  # Bolívar


def descargar_archivo_dane():
    RUTA_CRUDO.parent.mkdir(parents=True, exist_ok=True)
    print(f"Descargando de DANE: {URL_DANE}")
    respuesta = requests.get(URL_DANE, timeout=120)
    respuesta.raise_for_status()
    RUTA_CRUDO.write_bytes(respuesta.content)
    print(f"Guardado en: {RUTA_CRUDO} ({len(respuesta.content) / 1e6:.1f} MB)")


def transformar_a_formato_actual():
    crudo = pd.read_excel(RUTA_CRUDO, sheet_name=HOJA, header=[FILA_GRUPO, FILA_DETALLE])

    # Aplanar el encabezado de dos filas: se usa la etiqueta específica
    # (fila de detalle) salvo para columnas de identificación (DP, DPNOM,
    # MPIO, DPMP, AÑO, ÁREA GEOGRÁFICA), donde no hay dos niveles reales.
    columnas_id = {"DP", "DPNOM", "MPIO", "DPMP", "AÑO", "ÁREA GEOGRÁFICA"}
    nuevas_columnas = []
    for general, detalle in crudo.columns:
        general = str(general).strip()
        if general in columnas_id:
            nuevas_columnas.append(general)
        elif general == "TOTAL":
            nuevas_columnas.append(f"Total {detalle}")  # "Total Hombres" / "Total Mujeres"
        else:
            nuevas_columnas.append(detalle)  # "Hombres 0 años", "Mujeres 1 año", ...
    crudo.columns = nuevas_columnas

    bolivar = crudo[(crudo["DP"] == DEPARTAMENTO_DIVIPOLA) & (crudo["ÁREA GEOGRÁFICA"] == "Total")].copy()
    if bolivar.empty:
        raise ValueError("El filtro por Bolívar (DP='13') y ÁREA GEOGRÁFICA='Total' no devolvió filas — "
                          "revisar si DANE cambió la estructura del archivo.")

    # Mismas columnas y orden que Data_original/Población_1.xlsx actual:
    # DPMP, AÑO, Total Hombres, Total Mujeres, Hombres 0 años ... Mujeres 100 años y más.
    # Se descartan las columnas "Total N años" (hombres+mujeres combinados) porque
    # el archivo actual no las trae y demografia.py no las usa.
    columnas_totales_por_edad = [c for c in bolivar.columns if str(c).startswith("Total ") and "año" in str(c)]
    columnas_finales = (
        ["DPMP", "AÑO", "Total Hombres", "Total Mujeres"]
        + [c for c in bolivar.columns if str(c).startswith("Hombres ")]
        + [c for c in bolivar.columns if str(c).startswith("Mujeres ")]
    )
    resultado = bolivar[columnas_finales].reset_index(drop=True)
    assert not columnas_totales_por_edad or all(c not in columnas_finales for c in columnas_totales_por_edad)
    return resultado


def main():
    descargar_archivo_dane()
    resultado = transformar_a_formato_actual()

    municipios_bolivar = resultado["DPMP"].nunique()
    print(f"Filas Bolívar (municipio x año): {len(resultado)}, municipios distintos: {municipios_bolivar} "
          "(se esperan 46)")

    RUTA_SALIDA.parent.mkdir(parents=True, exist_ok=True)
    resultado.to_excel(RUTA_SALIDA, index=False)
    print(f"Guardado en: {RUTA_SALIDA} — demografia.py puede correr normal a partir de aquí.")


if __name__ == "__main__":
    main()
