"""
Descarga automática — Nacimientos y Defunciones (DANE, Estadísticas Vitales)
Reemplaza el insumo manual Data_original/Nacimientos_defunciones.xlsx.

A diferencia de Población, DANE ya NO publica un cuadro histórico multi-año
descargable para esto (desde 2022 lo reemplazó por un visor interactivo no
programable) — lo que sí sigue publicando cada año es el "cuadro unificado"
del año más reciente, con desglose por departamento y municipio de
residencia.

Por eso este script NO reemplaza Data_original/Nacimientos_defunciones.xlsx
— lo trata como un histórico acumulado: si ya existe, carga lo que haya, le
quita las filas del año que se está descargando (por si se vuelve a correr
el mismo año) y le agrega las filas nuevas. Cada corrida suma un año más,
nunca se pierde lo ya construido.

Fuentes (URL con el año en el nombre — hay que ajustarla cuando DANE publique
el siguiente año):
- Nacimientos, Cuadro 3 "por área y sexo, según depto/municipio de RESIDENCIA
  de la madre" — ya viene con Total/Hombres/Mujeres/Indeterminado por
  municipio, sin desglose por edad.
- Defunciones no fetales, Cuadro 4 "por grupos de edad y sexo, según depto,
  municipio y área de RESIDENCIA" — viene con desglose por área (Total/
  Cabecera/Centro poblado/Rural disperso/Sin información) y por grupo de
  edad; aquí solo se usa la fila "Total" (área) y las columnas de total por
  sexo, para calzar con el formato actual.

En ambos casos se identifican las filas de Bolívar por su código DIVIPOLA
(columna numérica de 5 dígitos), cruzando contra dim_municipios.py — no por
texto, que cambia de formato entre cuadros.

Uso: python descargar_nacimientos_defunciones.py
Requiere: pip install pandas openpyxl requests
"""

import requests

import pandas as pd

from bolivar_en_cifras.procesamiento.dim_municipios import cargar_dim_municipios

from bolivar_en_cifras.procesamiento.config import archivo_entrada, descargas, intermedio

ANO = 2025  # último año con cifras definitivas al momento de escribir esto

URL_NACIMIENTOS = (
    f"https://www.dane.gov.co/files/operaciones/EEVV/2026/24-sep-2026/"
    f"anex-EEVV-NacimientosCuadroAcumulado-{ANO}.xlsx"
)
URL_DEFUNCIONES = (
    f"https://www.dane.gov.co/files/operaciones/EEVV/2026/24-sep-2026/"
    f"anex-EEVV-DefuncionesNoFetalesCuadroUnificado-{ANO}.xlsx"
)

RUTA_CRUDOS = descargas("demografia")
RUTA_SALIDA = intermedio("demografia", "Nacimientos_defunciones.xlsx")


def descargar(url, nombre_archivo):
    RUTA_CRUDOS.mkdir(parents=True, exist_ok=True)
    ruta = RUTA_CRUDOS / nombre_archivo
    print(f"Descargando: {url}")
    respuesta = requests.get(url, timeout=180)
    respuesta.raise_for_status()
    ruta.write_bytes(respuesta.content)
    print(f"Guardado en: {ruta} ({len(respuesta.content) / 1e6:.1f} MB)")
    return ruta


def codigos_bolivar():
    dim = cargar_dim_municipios()
    return set(dim["id_municipio"].astype(int))


def extraer_nacimientos(ruta_archivo):
    """Cuadro 3: una fila por municipio, con Total/Hombres/Mujeres/Indeterminado
    ya en columnas separadas (sin desglose por área)."""
    df = pd.read_excel(ruta_archivo, sheet_name="Cuadro3", header=None)
    codigo = pd.to_numeric(df[1], errors="coerce")
    filas_bolivar = df[codigo.isin(codigos_bolivar())].copy()
    filas_bolivar["CÓDIGO"] = codigo[filas_bolivar.index].astype(int)

    resultado = filas_bolivar[["CÓDIGO"]].copy()
    resultado["AÑO"] = ANO
    resultado["TOTAL"] = filas_bolivar[4].astype(int)
    resultado["Hombres"] = filas_bolivar[5].astype(int)
    resultado["Mujeres"] = filas_bolivar[6].astype(int)
    resultado["Indeterminado"] = filas_bolivar[7].astype(int)
    return resultado.reset_index(drop=True)


def extraer_defunciones(ruta_archivo):
    """Cuadro 4: varias filas por municipio (una por área geográfica) — se usa
    solo la fila de área = "Total". Columnas 5-8 son el total por sexo."""
    df = pd.read_excel(ruta_archivo, sheet_name="Cuadro4", header=None)
    codigo = pd.to_numeric(df[1], errors="coerce")
    es_bolivar = codigo.isin(codigos_bolivar())
    es_fila_total_area = df[4].astype(str).str.strip() == "Total"
    filas = df[es_bolivar & es_fila_total_area].copy()
    filas["CÓDIGO"] = codigo[filas.index].astype(int)

    resultado = filas[["CÓDIGO"]].copy()
    resultado["AÑO"] = ANO
    resultado["TOTAL"] = filas[5].astype(int)
    resultado["Hombres"] = filas[6].astype(int)
    resultado["Mujeres"] = filas[7].astype(int)
    resultado["Indeterminado"] = filas[8].astype(int)
    return resultado.reset_index(drop=True)


def agregar_nombre_municipio(df):
    """Mismo esquema que el histórico ya existente: CÓDIGO, MUNICIPIO, AÑO, ..."""
    dim = cargar_dim_municipios().rename(columns={"municipio_name": "MUNICIPIO", "id_municipio": "CÓDIGO"})
    con_nombre = df.merge(dim, on="CÓDIGO", how="left")
    return con_nombre[["CÓDIGO", "MUNICIPIO", "AÑO", "TOTAL", "Hombres", "Mujeres", "Indeterminado"]]


def acumular_historico(hoja, filas_nuevas):
    """Si Data_original/Nacimientos_defunciones.xlsx ya existe, le quita las
    filas del año que se está descargando (por si se repite la corrida) y le
    agrega las nuevas — nunca reemplaza años anteriores."""
    previo = RUTA_SALIDA if RUTA_SALIDA.exists() else archivo_entrada("demografia", "Nacimientos_defunciones.xlsx")
    if not previo.exists():
        print(f"No existe histórico previo en {RUTA_SALIDA} — se crea uno nuevo empezando en {ANO}.")
        return filas_nuevas.sort_values(["AÑO", "CÓDIGO"]).reset_index(drop=True)

    historico = pd.read_excel(previo, sheet_name=hoja)
    anios_previos = sorted(historico["AÑO"].unique().tolist())
    historico_sin_ano_actual = historico[historico["AÑO"] != ANO]
    combinado = pd.concat([historico_sin_ano_actual, filas_nuevas], ignore_index=True)
    combinado = combinado.sort_values(["AÑO", "CÓDIGO"]).reset_index(drop=True)
    print(f"{hoja}: histórico previo tenía años {anios_previos} ({len(historico)} filas) "
          f"-> queda con años {sorted(combinado['AÑO'].unique().tolist())} ({len(combinado)} filas).")
    return combinado


def main():
    ruta_nac = descargar(URL_NACIMIENTOS, f"anex-EEVV-Nacimientos-{ANO}.xlsx")
    ruta_def = descargar(URL_DEFUNCIONES, f"anex-EEVV-Defunciones-{ANO}.xlsx")

    nacimientos = agregar_nombre_municipio(extraer_nacimientos(ruta_nac))
    defunciones = agregar_nombre_municipio(extraer_defunciones(ruta_def))

    codigos = codigos_bolivar()
    faltan_nac = codigos - set(nacimientos["CÓDIGO"])
    faltan_def = codigos - set(defunciones["CÓDIGO"])
    if faltan_nac:
        print(f"⚠ Municipios sin fila en nacimientos {ANO}: {sorted(faltan_nac)}")
    if faltan_def:
        print(f"⚠ Municipios sin fila en defunciones {ANO}: {sorted(faltan_def)}")

    nacimientos_final = acumular_historico("Nacimientos", nacimientos)
    defunciones_final = acumular_historico("Defunciones", defunciones)

    RUTA_SALIDA.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(RUTA_SALIDA, engine="openpyxl") as writer:
        nacimientos_final.to_excel(writer, sheet_name="Nacimientos", index=False)
        defunciones_final.to_excel(writer, sheet_name="Defunciones", index=False)
    print(f"Guardado en: {RUTA_SALIDA}")


if __name__ == "__main__":
    main()
