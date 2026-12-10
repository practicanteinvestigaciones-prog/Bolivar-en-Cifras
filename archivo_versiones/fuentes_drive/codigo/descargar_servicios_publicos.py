"""
Descarga automática — Hogares según acceso a servicios públicos (DANE, ECV)
Reemplaza el insumo manual de la hoja "Servicios_públicos" de
Data_original/Matriz_Pobreza.xlsx. La hoja "Pobreza_departamentos" es otra
fuente (ver descargar_pobreza.py) y no se toca aquí.

Fuente real: Encuesta Nacional de Calidad de Vida (ECV) del DANE — la
documentación del proyecto decía "Superintendencia de Servicios Públicos",
pero el título de la hoja actual ("Hogares según acceso a servicios
públicos...") es literalmente el nombre del cuadro de la ECV. Corregido acá.

Ojo: el NÚMERO del cuadro cambia de un año a otro dentro del mismo anexo de
DANE (fue Cuadro 6 en la ECV 2023, Cuadro 5 en la ECV 2024) — este script lo
busca por TÍTULO ("Hogares según acceso a servicios públicos"), no por
número fijo de hoja.

Desde la ECV 2024, DANE dejó de publicar 2 de las 7 variables que traía este
cuadro antes: "Teléfono fijo" y "Ningún servicio" (confirmado comparando
contra el anexo ECV 2023, que sí las tenía). Decisión de Marcela (24 sep
2026): para el año más reciente, esas dos variables se dejan en blanco — NO
se rellenan con el último valor conocido (sería inventar un dato que DANE no
volvió a medir).

Como con nacimientos/defunciones, este script ACUMULA sobre lo que ya haya
en Data_original/Matriz_Pobreza.xlsx (quita solo las filas del año que se
está descargando, si las hay, y les agrega las nuevas) — nunca reemplaza el
histórico completo.

Uso: python descargar_servicios_publicos.py
Requiere: pip install pandas openpyxl requests
"""

import requests

import pandas as pd

from config import RUTA_DATA_ORIGINAL

ANO_ANEXO = 2025  # último año publicado por la ECV (24-nov-2026: el anexo 2025 ya existe; antes era 2024)

# ECV 2025: el DANE cambió el título del cuadro a "Hogares según acceso a servicios públicos, privados y comunales"
# (se sigue encontrando porque TITULO_CUADRO es una subcadena), volvió a publicar "Teléfono fijo" y renombró
# "Ningún servicio" como "Ninguno". Se normaliza al nombre que usa el proyecto (ID fijo 20 en pobreza.py).
RENOMBRE_VARIABLES_ECV = {"Ninguno": "Ningún servicio"}
URL_ANEXO = f"https://www.dane.gov.co/files/operaciones/ECV/anex-ECV-{ANO_ANEXO}.xlsx"

RUTA_CRUDOS = RUTA_DATA_ORIGINAL / "_descargas_crudas"
RUTA_SALIDA = RUTA_DATA_ORIGINAL / "Matriz_Pobreza.xlsx"

DEPARTAMENTOS_OBJETIVO = [
    "Atlántico", "Bolívar", "Cesar", "Córdoba", "La Guajira", "Magdalena", "San Andrés", "Sucre", "Total Nacional",
]

# Nombre exacto del cuadro (varía de posición pero no de título entre años).
TITULO_CUADRO = "Hogares según acceso a servicios públicos"

# Grupos que este cuadro SIEMPRE trae; "Teléfono fijo" y "Ningún servicio" se
# agregan aparte solo si existen en el año descargado (ver detectar_grupos).
GRUPOS_BASE = ["Total hogares", "Energía", "Gas natural", "Acueducto", "Alcantarillado", "Recolección de basura"]


def descargar_anexo():
    RUTA_CRUDOS.mkdir(parents=True, exist_ok=True)
    ruta = RUTA_CRUDOS / f"anex-ECV-{ANO_ANEXO}.xlsx"
    print(f"Descargando: {URL_ANEXO}")
    respuesta = requests.get(URL_ANEXO, timeout=180)
    respuesta.raise_for_status()
    ruta.write_bytes(respuesta.content)
    print(f"Guardado en: {ruta} ({len(respuesta.content) / 1e6:.1f} MB)")
    return ruta


def encontrar_hoja_cuadro(ruta_archivo):
    xl = pd.ExcelFile(ruta_archivo)
    indice = xl.parse("Índice", header=None)
    for _, fila in indice.iterrows():
        celdas = [str(v) for v in fila if pd.notna(v)]
        texto = " | ".join(celdas)
        if TITULO_CUADRO in texto and "Cuadro" in texto:
            for celda in celdas:
                if celda.startswith("Cuadro "):
                    return celda.replace("Cuadro ", "Cuadro ").strip()  # "Cuadro 5", etc.
    raise ValueError(f"No se encontró en el índice ningún cuadro con título '{TITULO_CUADRO}'.")


def detectar_grupos(fila_encabezado):
    """Column -> nombre del grupo (servicio), a partir de la fila de
    encabezado general. No asume posiciones fijas — así funciona igual si
    DANE agrega o quita columnas."""
    grupos = {}
    for col, valor in fila_encabezado.items():
        if col in (0, 1) or pd.isna(valor):
            continue
        grupos[col] = RENOMBRE_VARIABLES_ECV.get(str(valor).strip(), str(valor).strip())
    return grupos


def extraer_servicios(ruta_archivo, nombre_hoja):
    cruda = pd.read_excel(ruta_archivo, sheet_name=nombre_hoja, header=None)

    # La fila de encabezado general es la que trae "Departamento" en la
    # columna 0 (no depende de un número de fila fijo).
    fila_enc = cruda[cruda[0].astype(str).str.strip() == "Departamento"].index[0]
    grupos = detectar_grupos(cruda.iloc[fila_enc])
    variables_disponibles = list(grupos.values())
    print(f"Variables encontradas en {ANO_ANEXO}: {variables_disponibles}")
    faltantes = [v for v in ["Teléfono fijo", "Ningún servicio"] if v not in variables_disponibles]
    if faltantes:
        print(f"⚠ DANE no publicó estas variables en {ANO_ANEXO} (se dejan en blanco, no se inventan): {faltantes}")

    filas = []
    departamento_actual = None
    for i in range(fila_enc + 2, len(cruda)):  # +2: se salta también la fila de subencabezados (Total/L Inf/L Sup/...)
        dpto_celda = cruda.iloc[i, 0]
        if isinstance(dpto_celda, str) and dpto_celda.strip():
            departamento_actual = dpto_celda.strip()
            if departamento_actual == "Total nacional":  # misma corrección de mayúsculas que descargar_pobreza.py
                departamento_actual = "Total Nacional"
        area = cruda.iloc[i, 1]
        if pd.isna(area) or departamento_actual is None:
            continue
        if departamento_actual not in DEPARTAMENTOS_OBJETIVO or str(area).strip() != "Total":
            continue
        for col, nombre_variable in grupos.items():
            filas.append({
                "Departamento": departamento_actual,
                "Área": "Total",
                "Número de hogares expresado en miles": cruda.iloc[i, col],
                "Nombre de la variable": nombre_variable,
                "Año": ANO_ANEXO,
            })

    return pd.DataFrame(filas)


def acumular_historico(filas_nuevas):
    if not RUTA_SALIDA.exists():
        print(f"No existe {RUTA_SALIDA} — se crea uno nuevo empezando en {ANO_ANEXO}.")
        return filas_nuevas

    historico = pd.read_excel(RUTA_SALIDA, sheet_name="Servicios_públicos")
    if "Año" not in historico.columns:
        # Formato del Excel manual original: el encabezado real venía una fila más abajo.
        historico.columns = historico.iloc[0]
        historico = historico.drop(historico.index[0]).reset_index(drop=True)
    # Si ya trae encabezados limpios (la hoja que escribe este mismo script), se usa tal cual:
    # sin este chequeo la segunda corrida fallaba con KeyError: 'Año'.
    historico = historico.loc[:, historico.columns.notna()]
    historico["Año"] = pd.to_numeric(historico["Año"], errors="coerce")

    anios_previos = sorted(historico["Año"].dropna().unique().tolist())
    historico_sin_ano_actual = historico[historico["Año"] != ANO_ANEXO]
    combinado = pd.concat([historico_sin_ano_actual, filas_nuevas], ignore_index=True)
    print(f"Histórico previo tenía años {anios_previos} ({len(historico)} filas) -> "
          f"queda con {len(combinado['Año'].unique())} años distintos ({len(combinado)} filas).")
    return combinado


def main():
    ruta_anexo = descargar_anexo()
    nombre_hoja = encontrar_hoja_cuadro(ruta_anexo)
    print(f"Cuadro de servicios públicos en {ANO_ANEXO}: {nombre_hoja}")

    nuevas = extraer_servicios(ruta_anexo, nombre_hoja)
    print(f"Filas nuevas ({ANO_ANEXO}): {len(nuevas)}")

    combinado = acumular_historico(nuevas)

    modo = "a" if RUTA_SALIDA.exists() else "w"
    kwargs = {"if_sheet_exists": "replace"} if modo == "a" else {}
    with pd.ExcelWriter(RUTA_SALIDA, engine="openpyxl", mode=modo, **kwargs) as writer:
        combinado.to_excel(writer, sheet_name="Servicios_públicos", index=False)
    print(f"Guardado en: {RUTA_SALIDA} (hoja Servicios_públicos — Pobreza_departamentos no se tocó)")


if __name__ == "__main__":
    main()
