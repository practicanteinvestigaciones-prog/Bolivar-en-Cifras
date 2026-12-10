"""
Demografía — población, pirámide poblacional, nacimientos y defunciones
Refactor de la sección "índice Demografía" del notebook original. Cambios de
fondo (a diferencia de Pobreza, que fue una traducción 1:1):
- Usa dim_municipios (tabla fija con código DIVIPOLA real) en vez de la tabla
  de municipios derivada dinámicamente de los datos de Seguridad — ver
  dim_municipios.py para el porqué.
- Se mantienen las DOS salidas que confirmó Marcela que sí usa el Power BI:
  la tabla demográfica cruda (por municipio/año/sexo/edad simple) y la
  pirámide poblacional (agrupada en rangos de 5 años). La pirámide se exporta
  ahora como .csv, no .xlsx — es la única tabla de todo el proyecto que
  salía en Excel, sin razón aparente distinta al resto.
- Mortalidad por departamento (mortalidad_dpto, de Data_original/salud/) NO
  se incluye aquí: es un dato de Salud, no de Demografía — el notebook
  original lo procesaba junto por estar en el mismo bloque de celdas, pero
  pertenece al dominio de Salud (pendiente cuando se aborde ese dominio).

Fuentes: Data_original/Población_1.xlsx, Data_original/Nacimientos_defunciones.xlsx
Uso: python demografia.py
"""

from datetime import date

import pandas as pd

from bolivar_en_cifras.procesamiento.dimensiones import cod_territorio, validar_llaves

from bolivar_en_cifras.procesamiento.config import archivo_entrada, salida

RUTA_POBLACION = archivo_entrada("demografia", "Poblacion.xlsx")
RUTA_NAC_DEF = archivo_entrada("demografia", "Nacimientos_defunciones.xlsx")
RUTA_SALIDA = salida("demografia")

TAMANO_RANGO_EDAD = 5


def a_modelo(df, nombre, columna_municipio="MUNICIPIO", columna_codigo=None):
    """Llaves del modelo común: cod_divipola (texto, 5 dígitos) e id_año (entero).
    El municipio se traduce por nombre con cod_territorio (se detiene si algún
    nombre no calza); si la fuente ya trae el código DIVIPOLA, se usa ese.
    Los dos van al frente de la tabla; AÑO y el nombre ya no se guardan."""
    trabajo = df.copy()
    if columna_codigo:
        trabajo["cod_divipola"] = trabajo[columna_codigo].astype(int).astype(str).str.zfill(5)
        trabajo = trabajo.drop(columns=[columna_codigo])
        trabajo = trabajo.drop(columns=[c for c in (columna_municipio,) if c in trabajo.columns])
    else:
        trabajo["cod_divipola"] = cod_territorio(trabajo[columna_municipio], nivel="municipio", dpto="13")
        trabajo = trabajo.drop(columns=[columna_municipio])
    trabajo["id_año"] = trabajo["AÑO"].astype(int)
    trabajo = trabajo.drop(columns=["AÑO"])
    frente = ["cod_divipola", "id_año"]
    trabajo = trabajo[frente + [c for c in trabajo.columns if c not in frente]]
    validar_llaves(trabajo, nombre=nombre)
    return trabajo


def cargar_poblacion():
    """La fuente (DANE) trae proyecciones hasta 2042. Decisión de Marcela
    (7 oct 2026): el tablero solo muestra hasta el año actual."""
    df = pd.read_excel(RUTA_POBLACION)
    df = df.rename(columns={"DPMP": "MUNICIPIO"})
    return df[df["AÑO"] <= date.today().year].reset_index(drop=True)


def construir_piramide(poblacion):
    largo = poblacion.melt(id_vars=["MUNICIPIO", "AÑO"], var_name="columna", value_name="POBLACION")
    largo["SEXO"] = largo["columna"].str.extract(r"^(Hombres|Mujeres)")
    largo["EDAD"] = largo["columna"].str.extract(r"(\d+)").astype("Int64")
    largo = largo.drop(columns="columna").dropna(subset=["SEXO", "EDAD"])

    edad_max = largo["EDAD"].max()
    limites = list(range(0, edad_max + TAMANO_RANGO_EDAD, TAMANO_RANGO_EDAD))
    etiquetas = [f"{i}-{i + TAMANO_RANGO_EDAD - 1}" for i in range(0, edad_max, TAMANO_RANGO_EDAD)]
    largo["GRUPO_EDAD"] = pd.cut(largo["EDAD"], bins=limites, right=False, labels=etiquetas)

    piramide = largo.groupby(["MUNICIPIO", "AÑO", "SEXO", "GRUPO_EDAD"], as_index=False, observed=True)["POBLACION"].sum()
    piramide_ancha = piramide.pivot_table(
        index=["MUNICIPIO", "AÑO", "GRUPO_EDAD"], columns="SEXO", values="POBLACION", fill_value=0
    ).reset_index()
    piramide_ancha.columns.name = None
    return piramide_ancha


def cargar_nacimientos_defunciones():
    """Desde que estos dos insumos se descargan con descargar_nacimientos_defunciones.py
    (DANE, Cuadro por municipio de RESIDENCIA), ya traen el código DIVIPOLA
    directo en la columna CÓDIGO — no hay que pasar por el mapeo de alias de
    nombres en mayúsculas que sí hacía falta con el Excel manual anterior."""
    nacimientos = pd.read_excel(RUTA_NAC_DEF, sheet_name="Nacimientos")
    defunciones = pd.read_excel(RUTA_NAC_DEF, sheet_name="Defunciones")
    return nacimientos, defunciones


def main():
    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)

    poblacion = cargar_poblacion()
    piramide = construir_piramide(poblacion)

    poblacion_con_id = a_modelo(poblacion, "Demografía · población")
    piramide_con_id = a_modelo(piramide, "Demografía · pirámide")

    nacimientos, defunciones = cargar_nacimientos_defunciones()
    nacimientos_con_id = a_modelo(nacimientos, "Demografía · nacimientos", columna_codigo="CÓDIGO")
    defunciones_con_id = a_modelo(defunciones, "Demografía · defunciones", columna_codigo="CÓDIGO")

    poblacion_con_id.to_csv(RUTA_SALIDA / "demografia.csv", index=False)
    piramide_con_id.to_csv(RUTA_SALIDA / "piramide_poblacional.csv", index=False)
    nacimientos_con_id.to_csv(RUTA_SALIDA / "nacimientos.csv", index=False)
    defunciones_con_id.to_csv(RUTA_SALIDA / "defunciones.csv", index=False)

    print(f"Demografía: {len(poblacion_con_id)} filas población, {len(piramide_con_id)} filas pirámide, "
          f"{len(nacimientos_con_id)} nacimientos, {len(defunciones_con_id)} defunciones.")
    print(f"Guardado en: {RUTA_SALIDA}")


if __name__ == "__main__":
    main()
