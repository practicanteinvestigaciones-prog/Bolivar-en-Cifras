"""
PIB departamental — arma los 6 archivos que lee Power BI
Fuente: DANE, Cuentas Nacionales Departamentales, base 2015 (anexos que baja descargar_pib.py)
        https://www.dane.gov.co/estadisticas-por-tema/cuentas-nacionales/cuentas-nacionales-departamentales
        · TotalDep, Cuadro 2: PIB en series encadenadas de volumen (ref. 2015). Tiene tres
          bloques lado a lado: valores | variación % anual | contribución (no se usa).
        · TotalDep, Cuadro 3: PIB por habitante a precios corrientes.
        · Activecono, Cuadro 2: valor agregado por actividad, una sección por actividad
          (15, una debajo de otra), cada una con dos bloques: valores | variación %.
Qué reemplaza del notebook original: celdas 389-421 y el Excel armado a mano
"Data_original/PIB/datos limpios PIB.xlsx".

Comprobado el 5-oct-2026 (ver Asistente/entregas/PIB_bitacora.md): las cifras del
tablero salen exactamente de estos cuadros; la tasa de crecimiento es el bloque de
variación % que ya publica el DANE (no hace falta calcularla).

Llaves (modelo de datos común, 7-oct-2026): los hechos traen cod_divipola (texto,
Colombia = "00"), id_año (entero), Valor y, en los de actividad, ID_Actividad.
Ya no traen «Código Departamento (DIVIPOLA)», DEPARTAMENTOS ni Año: los reemplazan
dim_territorio y dim_tiempo. tabla_actividades.csv se queda (es propia del tema).

Uso:     python pib.py           (después de python descargar_pib.py)
Salidas: CSV_Indicadores/PIB/ pib_bolivar, tasa_crecimiento, act_economica,
         tasa_act_economica, tabla_actividades, per_capita (.csv, sep=";", decimal=",")
"""

import re

import pandas as pd

from config import RUTA_CSV_INDICADORES, RUTA_DATA_ORIGINAL
from dimensiones import cod_territorio, validar_llaves

RUTA_CRUDOS = RUTA_DATA_ORIGINAL / "_descargas_crudas"
RUTA_SALIDA = RUTA_CSV_INDICADORES / "PIB"

ENCABEZADO = "Código Departamento (DIVIPOLA)"
COL_CODIGO, COL_DEPTO = "Código Departamento (DIVIPOLA)", "DEPARTAMENTOS"

# Mismos departamentos que ya tenía el tablero (nombres tal como vienen en el anexo del DANE).
CARIBE = ["Atlántico", "Bolívar", "Cesar", "Córdoba", "La Guajira", "Magdalena",
          "San Andrés, Providencia y Santa Catalina (Archipiélago)", "Sucre"]
TOTAL_PAIS = "COLOMBIA"
BOLIVAR = "Bolívar"

# Nombres y números de actividad del tablero actual (tabla_actividades.csv original).
# No se toman del anexo porque el DANE escribe algunos distinto («Valor agregado» vs
# «Valor agregado bruto», «Producto Interno Bruto» vs «PIB DEPARTAMENTAL») y cambiar el
# texto rompería las etiquetas en Power BI. Se asignan por el orden de las secciones,
# que es el mismo en el anexo; comprobar_actividades() avisa si el orden cambia.
ACTIVIDADES = [
    "Agricultura, ganadería, caza, silvicultura y pesca",
    "Explotación de minas y canteras",
    "Industrias manufactureras",
    "Suministro de electricidad, gas, vapor y aire acondicionado; Distribución de agua; evacuación y tratamiento de aguas residuales, gestión de desechos y actividades de saneamiento ambiental",
    "Construcción",
    "Comercio al por mayor y al por menor; reparación de vehículos automotores y motocicletas; Transporte y almacenamiento; Alojamiento y servicios de comida",
    "Información y comunicaciones",
    "Actividades financieras y de seguros",
    "Actividades inmobiliarias",
    "Actividades profesionales, científicas y técnicas; Actividades de servicios administrativos y de apoyo",
    "Administración pública y defensa; planes de seguridad social de afiliación obligatoria; Educación; Actividades de atención de la salud humana y de servicios sociales",
    "Actividades artísticas, de entretenimiento y recreación y otras actividades de servicios; Actividades de los hogares individuales en calidad de empleadores; actividades no diferenciadas de los hogares individuales como productores de bienes y servicios para uso propio",
    "Valor agregado bruto",
    "Impuestos",
    "PIB DEPARTAMENTAL",
]


# ---------------------------------------------------------------- lectura del anexo

def ultimo_anexo(nombre_corto):
    """El archivo más reciente que dejó descargar_pib.py (el año va al inicio del nombre)."""
    archivos = sorted(RUTA_CRUDOS.glob(f"*_dane_pib-departamental-{nombre_corto}.xlsx"))
    if not archivos:
        raise FileNotFoundError(f"No hay anexo «{nombre_corto}» en {RUTA_CRUDOS}. Corre primero: python descargar_pib.py")
    return archivos[-1]


def anio_de(valor):
    """2005 -> 2005 · 2005.0 -> 2005 (así lo lee Excel) · '2024p' -> 2024 · '2025pr' -> 2025 · otra cosa -> None."""
    m = re.fullmatch(r"\s*(\d{4})(\.0)?\s*(p|pr)?\s*", str(valor))
    return int(m.group(1)) if m else None


def filas_encabezado(cruda):
    """Filas donde empieza una tabla: las que dicen «Código Departamento (DIVIPOLA)» en la columna A."""
    return [i for i in range(len(cruda)) if str(cruda.iat[i, 0]).strip() == ENCABEZADO]


def columnas_bloque(cruda, fila):
    """Columnas donde empieza cada bloque lado a lado dentro de una misma tabla."""
    return [c for c in range(cruda.shape[1]) if str(cruda.iat[fila, c]).strip() == ENCABEZADO]


def leer_bloque(cruda, fila_enc, col_ini):
    """Lee un bloque (código, departamento, un año por columna) y lo devuelve en formato
    largo: una fila por departamento y año. Se detiene en la primera fila sin departamento
    (ahí empiezan las notas «Fuente: DANE…»), así no depende de cuántas filas tenga."""
    encabezado = cruda.iloc[fila_enc]
    anios = []
    c = col_ini + 2
    while c < cruda.shape[1] and anio_de(encabezado.iat[c]) is not None:
        anios.append((c, anio_de(encabezado.iat[c])))
        c += 1

    filas = []
    f = fila_enc + 1
    while f < len(cruda) and pd.notna(cruda.iat[f, col_ini + 1]) and str(cruda.iat[f, col_ini + 1]).strip():
        codigo = pd.to_numeric(cruda.iat[f, col_ini], errors="coerce")  # "05" -> 5 ; Colombia no tiene código
        depto = str(cruda.iat[f, col_ini + 1]).strip()
        for col, anio in anios:
            filas.append({COL_CODIGO: codigo, COL_DEPTO: depto, "Año": anio,
                          "Valor": pd.to_numeric(cruda.iat[f, col], errors="coerce")})
        f += 1
    return pd.DataFrame(filas)


def titulo_seccion(cruda, fila_enc):
    """Primera línea del título que está encima de la tabla de cada actividad."""
    for k in range(fila_enc - 1, max(-1, fila_enc - 9), -1):
        v = cruda.iat[k, 0]
        if isinstance(v, str) and v.strip() and not re.match(r"(Producto Interno Bruto por departamento - Base|Fuente|Actualizado|p)", v.strip()):
            return v.splitlines()[0].strip()
    return ""


def comprobar_actividades(titulos):
    if len(titulos) != len(ACTIVIDADES):
        raise ValueError(f"El anexo trae {len(titulos)} actividades y el tablero usa {len(ACTIVIDADES)}. Revisa el anexo y avísale a Marcela.")
    for i, (dane, tablero) in enumerate(zip(titulos, ACTIVIDADES), start=1):
        if dane.lower()[:10] != tablero.lower()[:10] and i <= 12:
            raise ValueError(f"La sección {i} del anexo es «{dane}», pero el tablero espera «{tablero}». El orden cambió: revisa antes de seguir.")


# ---------------------------------------------------------------- armado de tablas

def construir_totaldep(ruta):
    c2 = pd.read_excel(ruta, sheet_name="Cuadro 2", header=None)
    fila = filas_encabezado(c2)[0]
    col_valor, col_variacion = columnas_bloque(c2, fila)[:2]
    pib = leer_bloque(c2, fila, col_valor)
    tasa = leer_bloque(c2, fila, col_variacion)

    c3 = pd.read_excel(ruta, sheet_name="Cuadro 3", header=None)
    per_capita = leer_bloque(c3, filas_encabezado(c3)[0], 0)

    seleccion = [TOTAL_PAIS] + CARIBE
    pib = pib[pib[COL_DEPTO].isin(seleccion)]
    tasa = tasa[tasa[COL_DEPTO].isin(seleccion)]
    per_capita = per_capita[per_capita[COL_DEPTO] != TOTAL_PAIS]  # el original trae los 33 departamentos, sin Colombia
    return pib, tasa, per_capita


def construir_activecono(ruta):
    c2 = pd.read_excel(ruta, sheet_name="Cuadro 2", header=None)
    filas = filas_encabezado(c2)
    comprobar_actividades([titulo_seccion(c2, f) for f in filas])

    valores, variaciones = [], []
    for id_actividad, fila in enumerate(filas, start=1):
        col_valor, col_variacion = columnas_bloque(c2, fila)[:2]
        valores.append(leer_bloque(c2, fila, col_valor).assign(ID_Actividad=id_actividad))
        variaciones.append(leer_bloque(c2, fila, col_variacion).assign(ID_Actividad=id_actividad))
    valores, variaciones = pd.concat(valores, ignore_index=True), pd.concat(variaciones, ignore_index=True)

    act = valores[valores[COL_DEPTO] == BOLIVAR].copy()                 # solo Bolívar, como el original
    tasa_act = variaciones[variaciones[COL_DEPTO].isin(CARIBE)].copy()   # los 8 del Caribe, como el original
    for df in (act, tasa_act):
        df[COL_CODIGO] = df[COL_CODIGO].astype("Int64")                 # el original los trae como entero (13, no 13,0)
    tabla_act = pd.DataFrame({"ACTIVIDADES ECONÓMICAS": ACTIVIDADES, "ID_Actividad": range(1, len(ACTIVIDADES) + 1)})
    return act, tasa_act, tabla_act


def a_modelo(df, nombre):
    """Llaves del modelo común: cod_divipola (texto; Colombia = "00") e id_año (entero).
    Reemplazan a «Código Departamento (DIVIPOLA)» (que venía como número, 8,0 en vez
    de 08), DEPARTAMENTOS y Año. El departamento se resuelve por nombre y se cruza
    con el código que trae el anexo: si no coinciden, se detiene."""
    df = df.copy()
    df["cod_divipola"] = cod_territorio(df[COL_DEPTO], nivel="departamento")
    del_anexo = pd.to_numeric(df[COL_CODIGO], errors="coerce")
    esperado = pd.to_numeric(df["cod_divipola"], errors="coerce")
    distintos = df[del_anexo.notna() & (del_anexo != esperado)]
    if len(distintos):
        raise ValueError(f"{nombre}: el código del anexo no coincide con el departamento en {len(distintos)} filas:\n"
                         f"{distintos[[COL_CODIGO, COL_DEPTO, 'cod_divipola']].drop_duplicates().head()}")
    df["id_año"] = df["Año"].astype(int)
    columnas = ["cod_divipola", "id_año", "Valor"] + (["ID_Actividad"] if "ID_Actividad" in df.columns else [])
    df = df[columnas]
    validar_llaves(df, nombre=nombre)
    return df


def guardar(df, nombre):
    df.to_csv(RUTA_SALIDA / nombre, sep=";", decimal=",", index=False)
    print(f"  {nombre:24} {len(df):5} filas · años {df['id_año'].min()}-{df['id_año'].max()}" if "id_año" in df else f"  {nombre:24} {len(df):5} filas")


def main():
    ruta_total, ruta_act = ultimo_anexo("totaldep"), ultimo_anexo("activecono")
    print(f"Leyendo: {ruta_total.name} y {ruta_act.name}")

    pib, tasa, per_capita = construir_totaldep(ruta_total)
    act, tasa_act, tabla_act = construir_activecono(ruta_act)
    pib, tasa, per_capita = a_modelo(pib, "PIB · pib_bolivar"), a_modelo(tasa, "PIB · tasa_crecimiento"), a_modelo(per_capita, "PIB · per_capita")
    act, tasa_act = a_modelo(act, "PIB · act_economica"), a_modelo(tasa_act, "PIB · tasa_act_economica")

    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    guardar(pib, "pib_bolivar.csv")
    guardar(tasa, "tasa_crecimiento.csv")
    guardar(act, "act_economica.csv")
    guardar(tasa_act, "tasa_act_economica.csv")
    guardar(tabla_act, "tabla_actividades.csv")
    guardar(per_capita, "per_capita.csv")

    vacios = {n: int(d["Valor"].isna().sum()) for n, d in [("pib", pib), ("tasa", tasa), ("act", act), ("tasa_act", tasa_act), ("per_capita", per_capita)]}
    if any(vacios.values()):
        print(f"Atención: valores vacíos {vacios} — se dejan en blanco (regla 3), revisa si la fuente no los trae.")
    print(f"Guardado en: {RUTA_SALIDA}\nSiguiente paso: python validar_dominio.py PIB")


if __name__ == "__main__":
    main()
