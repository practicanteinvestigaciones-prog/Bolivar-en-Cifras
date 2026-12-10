"""
Indicadores de Pobreza y Servicios Públicos
Refactor de la sección "Indicadores Pobreza y Servicios Públicos" del
notebook original — misma lógica de limpieza, sin cambios de fondo. Cambios:
ruta base como variable (config.py), función reutilizable para las 3
dimensiones (departamentos/año/variable, ya existía en el original), y
exportación consistente (siempre index=False; el original no lo tenía en
3 de las 4 tablas, lo que dejaba una columna "Unnamed: 0" de basura en el CSV).

Fuente: Data_original/Matriz_Pobreza.xlsx (hojas "Pobreza_departamentos" y
"Servicios_públicos"). Nivel departamental (Bolívar vs. otros departamentos),
no municipal — no usa dim_municipios.

Uso: python pobreza.py
"""

import pandas as pd

from bolivar_en_cifras.procesamiento.dimensiones import cod_territorio, validar_llaves

# IDs de variable FIJOS: son los del tablero original (1 a 20). Antes se asignaban
# por orden de aparición y se corrieron al cambiar la fuente (2 y 3 se
# intercambiaron). Una variable nueva va al FINAL de esta lista.
from bolivar_en_cifras.procesamiento.config import archivo_entrada, salida

VARIABLES_EN_ORDEN = [
    'Incidencia de la Pobreza Monetaria',
    'Incidencia de la Pobreza Monetaria Extrema',
    'Personas en situación de Pobreza Monetaria (miles de personas)',
    'Personas en situación de Pobreza Monetaria Extrema (miles de personas)',
    'Coeficiente de Gini',
    'Promedio del Ingreso per cápita de la unidad de gasto de la población(cifras en pesos corrientes',
    'Líneas de Pobreza Monetaria (valores mensuales por persona) (cifras en pesos corrientes)',
    'Líneas de Pobreza Monetaria  Extrema (valores mensuales por persona) (cifras en pesos corrientes)',
    'Incidencia de pobreza monetaria en hombres',
    'Incidencia de pobreza monetaria en mujeres',
    'Incidencia de pobreza monetaria extrema en hombres',
    'Incidencia de pobreza monetaria extrema en mujeres',
    'Total hogares',
    'Servicio de Energía Eléctrica',
    'Servicio de Gas Natural',
    'Servicio de Acueducto',
    'Servicio de Alcantarillado',
    'Servicio de Recolección de basura',
    'Servicio de Teléfono fijo',
    'Ningún servicio',
]
ID_VARIABLE = {nombre: i for i, nombre in enumerate(VARIABLES_EN_ORDEN, start=1)}

RUTA_MATRIZ = archivo_entrada("pobreza", "Matriz_Pobreza.xlsx")
RUTA_SALIDA = salida("pobreza")

RENOMBRE_SERVICIOS = {
    "Energía": "Servicio de Energía Eléctrica",
    "Gas natural": "Servicio de Gas Natural",
    "Acueducto": "Servicio de Acueducto",
    "Alcantarillado": "Servicio de Alcantarillado",
    "Recolección de basura": "Servicio de Recolección de basura",
    "Teléfono fijo": "Servicio de Teléfono fijo",
}


def cargar_pobreza():
    df = pd.read_excel(RUTA_MATRIZ, sheet_name="Pobreza_departamentos")
    df = df.dropna(axis=1, how="all")  # columnas totalmente vacías, no solo las que pandas llamó "Unnamed"
    return df.rename(columns={"Nombre de la variable ": "variable"})


def cargar_servicios_publicos():
    # Desde que esta hoja se genera con descargar_servicios_publicos.py, ya
    # trae encabezados limpios en la fila 0 — el shift de una fila que hacía
    # falta con el Excel manual original ya no aplica.
    df = pd.read_excel(RUTA_MATRIZ, sheet_name="Servicios_públicos")
    df = df[df["Área"] == "Total"].drop(columns=["Área"])
    df = df.rename(columns={
        "Número de hogares expresado en miles": "Valor",
        "Nombre de la variable": "variable",
        "Departamento": "Departamentos",
    })
    return df


def crear_dim_variable(total):
    """Variable -> ID FIJO (los 20 IDs del tablero original; nunca por orden de
    aparición, que fue lo que corrió los IDs al agregar 2025). Una variable nueva
    se detiene con error: se agrega al final de VARIABLES_EN_ORDEN."""
    nuevas = sorted(set(total["variable"].dropna()) - set(ID_VARIABLE))
    if nuevas:
        raise ValueError(f"Variables sin ID fijo (agrégalas al final de VARIABLES_EN_ORDEN): {nuevas}")
    return pd.DataFrame({"variable_name": list(ID_VARIABLE), "id_variable": list(ID_VARIABLE.values())})


def main():
    pobreza = cargar_pobreza()
    servicios = cargar_servicios_publicos()
    total = pd.concat([pobreza, servicios], ignore_index=True)
    total["variable"] = total["variable"].replace(RENOMBRE_SERVICIOS)

    # Territorio: "Total Nacional"/"Total nacional" -> "00"; los demás -> código de departamento.
    total["cod_divipola"] = cod_territorio(total["Departamentos"], nivel="departamento")
    total["id_año"] = total["Año"].astype(int)
    total["id_variable"] = total["variable"].map(ID_VARIABLE)
    dim_variable = crear_dim_variable(total)

    fact = total[["cod_divipola", "id_año", "Valor", "id_variable"]].rename(columns={"Valor": "valor_pobreza"})
    fact["valor_pobreza"] = fact["valor_pobreza"].astype(float)
    duplicadas = fact.duplicated(["cod_divipola", "id_año", "id_variable"], keep=False)
    if duplicadas.any():
        raise ValueError(f"{int(duplicadas.sum())} filas repetidas (lugar, año, variable):\n{fact[duplicadas].head(10)}")
    validar_llaves(fact, nombre="Pobreza")

    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    # Ya no hay Departamentos_ind_pobreza ni Año_ind_pobreza: son dim_territorio y dim_tiempo.
    for obsoleto in ("Departamentos_ind_pobreza.csv", "Año_ind_pobreza.csv"):
        (RUTA_SALIDA / obsoleto).unlink(missing_ok=True)
    dim_variable.to_csv(RUTA_SALIDA / "Variable_ind_pobreza.csv", index=False)
    fact.to_csv(RUTA_SALIDA / "Fact_ind_pobreza.csv", sep=";", decimal=",", index=False)

    print(f"Pobreza: {len(fact)} filas en la tabla fact, {fact['cod_divipola'].nunique()} lugares, "
          f"{fact['id_año'].nunique()} años, {fact['id_variable'].nunique()} variables.")
    print(f"Guardado en: {RUTA_SALIDA}")


if __name__ == "__main__":
    main()
