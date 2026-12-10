"""
Descarga automática — Pobreza Monetaria departamental (DANE)
Reemplaza el insumo manual de la hoja "Pobreza_departamentos" de
Data_original/Matriz_Pobreza.xlsx (la hoja "Servicios_públicos" es de otra
fuente —Superintendencia de Servicios Públicos— y NO se toca aquí; queda
pendiente automatizarla aparte).

Fuente: DANE, anexo departamental de pobreza monetaria y desigualdad,
URL con el año en el nombre (`anex-PMDepartamental-{año}.xlsx`, se actualiza
cuando DANE publica cifras nuevas, normalmente en el segundo semestre del año
siguiente). Trae 12 hojas relevantes, cada una con uno o dos "cuadros" (título
+ tabla departamento x año, a veces con un segundo bloque más abajo en la
misma hoja, ej. incidencia Y personas en miles en la misma hoja). Se leen los
12 indicadores que ya usaba el proyecto (ver Variable_ind_pobreza.csv):
incidencia y personas en pobreza/pobreza extrema, Gini, ingreso per cápita,
líneas de pobreza/indigencia, e incidencia por sexo.

Se filtra a los departamentos que ya usaba el proyecto (Caribe + Total
Nacional) — de paso se corrige un bug real de la fuente anterior: traía
"Total Nacional" y "Total nacional" como dos categorías distintas por
diferencia de mayúsculas.

Uso: python descargar_pobreza.py
Requiere: pip install pandas openpyxl requests
"""

from datetime import date

import requests

import shutil

import pandas as pd


from bolivar_en_cifras.procesamiento.config import archivo_entrada, descargas, intermedio

ANO_ANEXO = 2025  # año de cifras definitivas más reciente publicado por DANE
URL_ANEXO = f"https://www.dane.gov.co/files/operaciones/PM/anex-PMDepartamental-{ANO_ANEXO}.xlsx"

RUTA_CRUDOS = descargas("pobreza")
RUTA_SALIDA = intermedio("pobreza", "Matriz_Pobreza.xlsx")

DEPARTAMENTOS_OBJETIVO = [
    "Atlántico", "Bolívar", "Cesar", "Córdoba", "La Guajira", "Magdalena", "Sucre", "Total Nacional",
]

COL_VARIABLE = "Nombre de la variable "  # ojo: espacio final, así está en la fuente original


def descargar_anexo():
    RUTA_CRUDOS.mkdir(parents=True, exist_ok=True)
    ruta = RUTA_CRUDOS / f"anex-PMDepartamental-{ANO_ANEXO}.xlsx"
    print(f"Descargando: {URL_ANEXO}")
    respuesta = requests.get(URL_ANEXO, timeout=180)
    respuesta.raise_for_status()
    ruta.write_bytes(respuesta.content)
    print(f"Guardado en: {ruta} ({len(respuesta.content) / 1e6:.1f} MB)")
    return ruta


def _fila_encabezado_anios(hoja_df, desde_fila):
    """Busca, a partir de desde_fila, la fila donde la columna 0 está vacía y
    las siguientes traen años (2015-2035) — es el encabezado de cada bloque."""
    for i in range(desde_fila, len(hoja_df)):
        fila = hoja_df.iloc[i]
        if pd.isna(fila[0]):
            valores = pd.to_numeric(fila[1:], errors="coerce").dropna()
            if len(valores) and valores.between(2015, 2035).all():
                return i
    raise ValueError(f"No se encontró fila de encabezado de años a partir de la fila {desde_fila}.")


def leer_bloque_simple(ruta_archivo, hoja, nombre_variable, desde_fila=0):
    """Bloque dept x año de una sola fila por departamento (la mayoría de los
    indicadores). Devuelve (df_largo, fila_donde_terminó) para poder buscar un
    segundo bloque en la misma hoja a partir de ahí."""
    cruda = pd.read_excel(ruta_archivo, sheet_name=hoja, header=None)
    fila_anios = _fila_encabezado_anios(cruda, desde_fila)
    anios = pd.to_numeric(cruda.iloc[fila_anios, 1:], errors="coerce").dropna()

    filas = []
    fila_actual = fila_anios + 1
    while fila_actual < len(cruda) and isinstance(cruda.iloc[fila_actual, 0], str) and cruda.iloc[fila_actual, 0].strip():
        departamento = cruda.iloc[fila_actual, 0].strip()
        for col, anio in anios.items():
            filas.append({"Departamentos": departamento, "Año": int(anio), "Valor": cruda.iloc[fila_actual, col]})
        fila_actual += 1

    largo = pd.DataFrame(filas)
    largo[COL_VARIABLE] = nombre_variable
    return largo, fila_actual


def leer_bloque_sexo(ruta_archivo, hoja, nombre_variable_hombres, nombre_variable_mujeres):
    """IP_Sexo / IPE_Sexo: encabezado de dos filas (año, luego Hombre/Mujer
    repetido por año) — un valor de sexo por columna, no una columna por año."""
    cruda = pd.read_excel(ruta_archivo, sheet_name=hoja, header=None)
    fila_anios = _fila_encabezado_anios(cruda, 0)
    fila_sexo = fila_anios + 1

    anio_actual = None
    columnas = {}  # col -> (año, sexo)
    for col in range(1, cruda.shape[1]):
        valor_anio = cruda.iloc[fila_anios, col]
        if pd.notna(valor_anio):
            anio_actual = int(valor_anio)
        sexo = cruda.iloc[fila_sexo, col]
        if pd.notna(sexo) and anio_actual is not None:
            columnas[col] = (anio_actual, str(sexo).strip())

    filas = []
    fila_actual = fila_sexo + 1
    while fila_actual < len(cruda) and isinstance(cruda.iloc[fila_actual, 0], str) and cruda.iloc[fila_actual, 0].strip():
        departamento = cruda.iloc[fila_actual, 0].strip()
        for col, (anio, sexo) in columnas.items():
            nombre_variable = nombre_variable_hombres if sexo == "Hombre" else nombre_variable_mujeres
            filas.append({
                "Departamentos": departamento, "Año": anio, "Valor": cruda.iloc[fila_actual, col],
                COL_VARIABLE: nombre_variable,
            })
        fila_actual += 1

    return pd.DataFrame(filas)


def construir_pobreza_departamentos(ruta_archivo):
    bloques = []

    b1, siguiente = leer_bloque_simple(ruta_archivo, "Pobreza Monetaria Act.Met.", "Incidencia de la Pobreza Monetaria")
    bloques.append(b1)
    b2, _ = leer_bloque_simple(ruta_archivo, "Pobreza Monetaria Act.Met.",
                                "Personas en situación de Pobreza Monetaria (miles de personas)", siguiente)
    bloques.append(b2)

    b3, siguiente = leer_bloque_simple(ruta_archivo, "Pobreza Extrema Act.Met.", "Incidencia de la Pobreza Monetaria Extrema")
    bloques.append(b3)
    b4, _ = leer_bloque_simple(ruta_archivo, "Pobreza Extrema Act.Met.",
                                "Personas en situación de Pobreza Monetaria Extrema (miles de personas)", siguiente)
    bloques.append(b4)

    b5, _ = leer_bloque_simple(ruta_archivo, "Gini", "Coeficiente de Gini")
    bloques.append(b5)

    b6, _ = leer_bloque_simple(
        ruta_archivo, "Ingpc Act.Met.",
        "Promedio del Ingreso per cápita de la unidad de gasto de la población(cifras en pesos corrientes",
    )
    bloques.append(b6)

    b7, siguiente = leer_bloque_simple(
        ruta_archivo, "LP_LI Act.Met.",
        "Líneas de Pobreza Monetaria (valores mensuales por persona) (cifras en pesos corrientes)",
    )
    bloques.append(b7)
    b8, _ = leer_bloque_simple(
        ruta_archivo, "LP_LI Act.Met.",
        "Líneas de Pobreza Monetaria  Extrema (valores mensuales por persona) (cifras en pesos corrientes)", siguiente,
    )
    bloques.append(b8)

    b9 = leer_bloque_sexo(ruta_archivo, "IP_Sexo Act.Met.",
                           "Incidencia de pobreza monetaria en hombres", "Incidencia de pobreza monetaria en mujeres")
    bloques.append(b9)
    b10 = leer_bloque_sexo(ruta_archivo, "IPE_Sexo Act.Met.",
                            "Incidencia de pobreza monetaria extrema en hombres",
                            "Incidencia de pobreza monetaria extrema en mujeres")
    bloques.append(b10)

    total = pd.concat(bloques, ignore_index=True)

    # Normaliza "Total Nacional"/"Total nacional" a una sola categoría (bug de
    # la fuente anterior) y filtra a los departamentos que ya usaba el proyecto.
    total["Departamentos"] = total["Departamentos"].replace({"Total nacional": "Total Nacional"})
    total = total[total["Departamentos"].isin(DEPARTAMENTOS_OBJETIVO)].reset_index(drop=True)
    return total[["Departamentos", "Valor", COL_VARIABLE, "Año"]]


def main():
    ruta_anexo = descargar_anexo()
    pobreza_departamentos = construir_pobreza_departamentos(ruta_anexo)

    print(f"Filas: {len(pobreza_departamentos)}")
    print(f"Departamentos: {sorted(pobreza_departamentos['Departamentos'].unique())}")
    print(f"Años: {sorted(pobreza_departamentos['Año'].unique())}")
    print(f"Variables: {pobreza_departamentos[COL_VARIABLE].nunique()} (se esperan 12)")

    RUTA_SALIDA.parent.mkdir(parents=True, exist_ok=True)
    previo = archivo_entrada("pobreza", "Matriz_Pobreza.xlsx")
    if not RUTA_SALIDA.exists() and previo.is_file():
        shutil.copy2(previo, RUTA_SALIDA)
    modo = "a" if RUTA_SALIDA.exists() else "w"
    kwargs = {"if_sheet_exists": "replace"} if modo == "a" else {}
    with pd.ExcelWriter(RUTA_SALIDA, engine="openpyxl", mode=modo, **kwargs) as writer:
        pobreza_departamentos.to_excel(writer, sheet_name="Pobreza_departamentos", index=False)
    print(f"Guardado en: {RUTA_SALIDA} (hoja Pobreza_departamentos — Servicios_públicos no se tocó)")


if __name__ == "__main__":
    main()
