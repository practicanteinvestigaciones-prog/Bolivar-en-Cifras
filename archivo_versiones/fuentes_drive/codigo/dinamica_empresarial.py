"""
Dinámica empresarial — empresas activas, constituidas y liquidadas por municipio de Bolívar
Reemplaza las celdas 684-750 del notebook.

Fuente: los registros mercantiles que entregan las cámaras de comercio con jurisdicción en Bolívar
(Cartagena, Magangué, Aguachica y Barrancabermeja), reunidos por CEDEC en «Consolidado Cámaras_.xlsx»
(carpeta compartida de CEDEC, SOLO LECTURA; hojas Activas, Constituidas y Liquidadas). Cada fila es una empresa.

Datos personales: el archivo trae razón social, NIT, dirección y matrícula. El script los descarta al leer
(`usecols`) y no los guarda en ningún archivo ni los imprime. Los hechos que escribe no los incluyen.

Qué hace distinto del notebook:
  - Llaves del modelo común: cod_divipola (municipio, texto de 5 dígitos) e id_año (año real). Ya no se generan
    municipio_dinamica ni año_dinamica.
  - Los municipios de Sucre que atiende la Cámara de Magangué (Buenavista, Caimito, Guaranda, Majagual y Sucre)
    NO entran: el tablero es de Bolívar (decisión de Marcela, 20-oct-2026). Se informa cuántas filas son.
  - Las dimensiones (cámara, tamaño, sector, división, sección, organización) conservan los identificadores del
    original; una categoría nueva recibe el siguiente número. Se guardan en CSV_Indicadores/Dinamica.
  - No se descarta ninguna fila por tener datos vacíos (el notebook usaba dropna, que aquí no tenía efecto).

Verificación de la jurisdicción: Data_original/Dinámica Empresarial/municipios_por_camara_bolivar.csv (los 46
municipios con su cámara). El script avisa cuántas filas vienen de una cámara distinta a la del municipio.

Uso:       python dinamica_empresarial.py [ruta_al_consolidado.xlsx]
Resultado: CSV_Indicadores/Dinamica/  fact_activas.csv, fact_constituidas.csv, fact_liquidadas.csv y las dimensiones
           camara_dinamica.csv, tamaño_dinamica.csv, sector_dinamica.csv, división_dinamica.csv,
           sección_dinamica.csv, organizacion_dinamica.csv
"""

import sys
from pathlib import Path

import pandas as pd

from config import RUTA_CSV_INDICADORES, RUTA_DATA_ORIGINAL, RUTA_PROYECTO
from dimensiones import cod_territorio, validar_llaves

CONSOLIDADO = Path("G:/Unidades compartidas/CEDEC/David/Bolivar en cifras/Bolivar en cifras/Data_original/"
                   "Dinámica Empresarial/Consolidado Cámaras_.xlsx")
RUTA_SALIDA = RUTA_CSV_INDICADORES / "Dinamica"
RUTA_DIMS_ORIGINAL = RUTA_PROYECTO / "CSV_Indicadores_ORIGINAL" / "Dinamica"
RUTA_JURISDICCION = RUTA_DATA_ORIGINAL / "Dinámica Empresarial" / "municipios_por_camara_bolivar.csv"

# Datos identificables que NO se leen
IDENTIFICADORES = {"DIRECCION COMERCIANTE", "RAZÓN SOCIAL", "NIT", "MATRICULA", "CATEGORIA"}
# Municipios de Sucre que atiende la Cámara de Magangué (fuera del alcance del tablero)
SUCRE = {"BUENAVISTA", "CAIMITO", "GUARANDA", "MAJAGUAL", "SUCRE"}

# hoja → columnas del consolidado (por nombre de encabezado) en el orden y con los nombres del tablero
HOJAS = {
    "activas": ("Activas", {
        "Organización jurídica": "Organización Jurídica", "Naturaleza jurídica": "Naturaleza Jurídica",
        "FECHA RENOVACIÓN": "Fecha renovación", "FECHA INICIO": "Fecha inicio", "MUNICIPIO": "Municipio",
        "EMPLEADOS": "Empleados", "TOTAL ACTIVOS": "Activos", "Tamaño según activos": "Tamaño",
        "INGRESOS": "Ingresos", "CIIU": "CIIU", "DESCRIPCION CIIU": "Descripción CIIU", "División": "División",
        "Sección": "Sección", "Sector": "Sector", "Año": "Año", "Cámara de Comercio": "Cámara de Comercio"}),
    "constituidas": ("Constituidas", {
        "Naturaleza Jurídica": "Naturaleza jurídica", "Organización Jurídica": "Organización Jurídica",
        "FECHA DE INSCRIPCIÓN": "Fecha inscripción", "FECHA INICIO": "Fecha inicio", "AÑO INICIO": "Año inicio",
        "EMPLEADOS": "Empleados", "MUNICIPIO": "Municipio", "CIIU": "CIIU", "DESCRIPCION CIIU": "Descripción CIIU",
        "DIVISIÓN": "División", "ACTIVIDAD": "Sección", "SECTOR": "Sector", "TOTAL ACTIVOS": "Activos",
        "TAMAÑO SEGÚN ACTIVOS": "Tamaño", "CAPITAL": "Capital", "Año": "Año", "Cámara de Comercio": "Cámara de Comercio"}),
    "liquidadas": ("Liquidadas", {
        "Naturaleza Jurídica": "Naturaleza jurídica", "Organización Jurídica": "Organización Jurídica",
        "FECHA DE CANCELACIÓN": "Fecha cancelación", "AÑO CANCELACIÓN": "Año cancelación",
        "FECHA INICIO": "Fecha inicio", "EMPLEADOS": "Empleados", "NOMBRE MPIO": "Municipio", "CIIU": "CIIU",
        "DESCRIPCION CIIU": "Descripción CIIU", "DIVISIÓN": "División", "ACTIVIDAD": "Sección", "SECTOR": "Sector",
        "TOTAL ACTIVOS": "Activos", "TAMAÑO SEGÚN ACTIVOS": "Tamaño", "Año": "Año",
        "Cámara de Comercio": "Cámara de Comercio"}),
}
# ---- Cámaras cuyo registro completo llegó directo del sistema (2026) y reemplaza lo que traía el consolidado ----
# Aguachica.csv: una fila por matrícula, con la fecha de pago de la renovación de cada año (FEC-PAG-REN 20xx) y los
# activos reportados cada año (ACTI 20xx). Conserva el historial, a diferencia de los cortes por año.
AGUACHICA = Path("G:/Unidades compartidas/CEDEC/David/Bolivar en cifras/Bolivar en cifras/Data_original/"
                 "Dinámica Empresarial/Aguachica.csv")
AÑOS_CRUDOS = range(2022, 2026)
# Municipios de Bolívar de la Cámara de Aguachica (código DIVIPOLA → nombre)
MUNICIPIOS_AGUACHICA = {"13688": "Santa Rosa del Sur", "13744": "Simití", "13473": "Morales", "13042": "Arenal",
                        "13600": "Río Viejo", "13490": "Norosí", "13580": "Regidor"}
# Persona natural y sociedades (código ORGANIZACION → nombre de la dimensión). Quedan fuera: 02 establecimientos de
# comercio, 08 sociedades extranjeras, 12 sin ánimo de lucro, 14 economía solidaria, 15 empresas industriales y
# comerciales del Estado y 99 otras (decisión de Marcela, 20-oct-2026).
ORGANIZACIONES_CRUDAS = {"01": "Persona Natural", "03": "Limitada", "04": "Anónima", "05": "Colectiva",
                         "06": "Comandita Simple", "07": "Comandita por acciones", "09": "Empresa Asociativa de Trabajo",
                         "10": "Sociedad Civil", "11": "Unipersonal", "16": "Por Acciones Simplificadas",
                         "17": "Sociedad agraria de transformación"}
# Magangué: archivos de 2026 (solo sirven para 2025); sus 18 municipios de Bolívar (los 5 de Sucre no entran)
MAGANGUE_GENERAL = Path("G:/Unidades compartidas/CEDEC/David/Bolivar en cifras/Bolivar en cifras/Data_original/"
                        "Dinámica Empresarial/GENERAL_magangue.csv")
MAGANGUE_CANCELADAS = Path("G:/Unidades compartidas/CEDEC/David/Bolivar en cifras/Bolivar en cifras/Data_original/"
                           "Dinámica Empresarial/canceladas general_magangue.csv")
MUNICIPIOS_MAGANGUE = {"13430": "Magangué", "13006": "Achí", "13030": "Altos del Rosario", "13074": "Barranco de Loba",
                       "13188": "Cicuco", "13212": "Córdoba", "13268": "El Peñón", "13300": "Hatillo de Loba",
                       "13440": "Margarita", "13468": "Mompós", "13458": "Montecristo", "13549": "Pinillos",
                       "13650": "San Fernando", "13655": "San Jacinto del Cauca", "13667": "San Martín de Loba",
                       "13780": "Talaigua Nuevo", "13810": "Tiquisio", "13894": "Zambrano"}
# Barrancabermeja: hojas Stock, Nuevas y Cancelaciones de 2025, solo de sus 2 municipios de Bolívar (entregado en 2026)
BARRANCA = Path("G:/Unidades compartidas/CEDEC/David/Bolivar en cifras/Bolivar en cifras/Data_original/"
                "Dinámica Empresarial/Datos Bolívar_barrancas.xlsx")
MUNICIPIOS_BARRANCA = {"13670": "San Pablo", "13160": "Cantagallo"}
AÑO_BARRANCA = 2025
# Cartagena 2025: los dos libros que usó el Informe de la jurisdicción CCC 2025 (hoja DEPURADO = stock y creadas;
# hoja «2025» de canceladas = salidas). Se cargan con las MISMAS definiciones del informe para que cuadre exacto:
#   activas = todas las de DEPURADO (EST_DATOS = 6, renovadas en 2025) · constituidas = las de DEPURADO matriculadas en 2025
#   liquidadas = la hoja «2025» de canceladas. Sirven solo para 2025; 2022-2024 siguen del consolidado.
CARTAGENA_2025 = Path("G:/Unidades compartidas/CEDEC/David/Bolivar en cifras/Bolivar en cifras/Data_original/"
                      "Dinámica Empresarial/2025 completo_cccartagena.xlsx")
CARTAGENA_CANCELADAS = Path("G:/Unidades compartidas/CEDEC/David/Bolivar en cifras/Bolivar en cifras/Data_original/"
                            "Dinámica Empresarial/Canceladas 2025_cccartagena.xlsx")
AÑO_CARTAGENA = 2025
# Cifras del informe (control): (activas, personas naturales, constituidas, liquidadas, liquidadas personas naturales)
INFORME_CARTAGENA_2025 = {"activas": 40563, "activas_pn": 21962, "constituidas": 9251, "liquidadas": 5108, "liquidadas_pn": 4670}
COLUMNAS_CARTAGENA = ["ORGANIZACION", "CATEGORIA", "EST_DATOS", "EST-MATRICULA", "FEC-MATRICULA", "FEC-RENOVACION",
                      "FEC-CANCELACION", "MUN-COMERCIAL", "CIIU-1", "PERSONAL", "ACTIVO-TOTAL", "ING-OPERACIONES",
                      "ANIO-DATOS", "CAPITAL-SOCIAL", "ACTI 2025", "TAMAÑO ACTIVOS"]
# Salario mínimo mensual: el tamaño por activos es micro ≤ 500, pequeña ≤ 5.000, mediana ≤ 30.000, grande > 30.000 SMMLV
SMMLV = {2022: 1_000_000, 2023: 1_160_000, 2024: 1_300_000, 2025: 1_423_500}
# Datos identificables o que no se usan: no se leen
COLUMNAS_CRUDAS = (["ORGANIZACION", "CATEGORIA", "EST-MATRICULA", "FEC-MATRICULA", "FEC-CANCELACION", "MUN-COMERCIAL", "CIIU-1",
                    "PERSONAL", "ACTIVO-TOTAL", "ING-OPERACIONES", "ANIO-DATOS", "CAPITAL-SOCIAL"]
                   + [f"FEC-PAG-REN {a}" for a in AÑOS_CRUDOS] + [f"ACTI {a}" for a in AÑOS_CRUDOS])

NUMERICAS = ["Empleados", "Activos", "Ingresos", "Capital"]
FECHAS = ["Fecha renovación", "Fecha inicio", "Fecha inscripción", "Fecha cancelación"]

# dimensión → (columna de texto, nombre del identificador, archivo)
DIMENSIONES = {
    "camara": ("Cámara de Comercio", "Id_Camara", "camara_dinamica.csv"),
    "tamano": ("Tamaño", "Id_Tamaño", "tamaño_dinamica.csv"),
    "sector": ("Sector", "Id_Sector", "sector_dinamica.csv"),
    "division": ("División", "Id_división", "división_dinamica.csv"),
    "seccion": ("Sección", "Id_seccion", "sección_dinamica.csv"),
    "organizacion": ("Organización Jurídica", "Id_Organizacion", "organizacion_dinamica.csv"),
}


def leer_hoja(ruta, hoja, columnas):
    d = pd.read_excel(ruta, sheet_name=hoja, dtype=str, engine="calamine",
                      usecols=lambda c: c in columnas)
    faltan = [c for c in columnas if c not in d.columns]
    if faltan:
        raise SystemExit(f"En la hoja «{hoja}» no están las columnas {faltan}. ¿Cambió el formato del consolidado?")
    d = d[list(columnas)].rename(columns=columnas)
    for c in NUMERICAS:
        if c in d:
            d[c] = pd.to_numeric(d[c], errors="coerce")
    for c in ("Año", "Año inicio", "Año cancelación"):
        if c in d:
            d[c] = pd.to_numeric(d[c], errors="coerce")
    for c in FECHAS:
        if c in d:
            texto = d[c].astype(str).str.strip()
            compacta = texto.str.fullmatch(r"\d{8}")   # Aguachica escribe 20040206
            fecha = pd.to_datetime(texto.where(~compacta), errors="coerce")
            fecha[compacta] = pd.to_datetime(texto[compacta], format="%Y%m%d", errors="coerce")
            d[c] = fecha.dt.strftime("%Y-%m-%d")
    for c in d.columns:
        if d[c].dtype == object:
            d[c] = d[c].str.strip()
    return d


def _fecha(serie):
    """Fechas del sistema (20240315) → 2024-03-15; lo que no sea una fecha válida queda vacío."""
    t = serie.astype("string").str.strip()
    return pd.to_datetime(t.where(t.str.fullmatch(r"\d{8}")), format="%Y%m%d", errors="coerce")


def _moda(s):
    s = s.dropna()
    return s.mode().iat[0] if len(s) else pd.NA


def _tamaño(activos, año):
    """Tamaño según activos en salarios mínimos del año; sin activos reportados → Microempresa (se informa)."""
    smmlv = activos / año.map(SMMLV)
    return pd.Series(pd.cut(smmlv, [-1, 500, 5000, 30000, float("inf")],
                            labels=["Microempresa", "Pequeña", "Mediana", "Grande"]).astype(object), index=activos.index)


def leer_registro_aguachica(ruta):
    """Aguachica.csv completo, solo con las columnas no identificables que se usan."""
    return pd.read_csv(ruta, sep=";", encoding="utf-8-sig", dtype=str, usecols=lambda c: c in COLUMNAS_CRUDAS)


def leer_registro_magangue(general, canceladas):
    """Registro de Magangué (2026) = GENERAL (vigentes con renovación en 2025) sin sus canceladas de 2025 + `canceladas general`
    (canceladas en 2025). Las 326 canceladas de 2025 que trae GENERAL ya están en el otro archivo; GENERAL conserva 4 cancelaciones
    antiguas. Solo sirve para 2025: del historial anterior solo quedan las empresas que sobreviven hoy."""
    def leer(ruta):
        return pd.read_csv(ruta, sep=";", encoding="latin-1", dtype=str, skiprows=1, usecols=lambda c: c in COLUMNAS_CRUDAS)
    g, c = leer(general), leer(canceladas)
    g = g[pd.to_numeric(g["FEC-CANCELACION"].str[:4], errors="coerce") != 2025]
    return pd.concat([g, c], ignore_index=True)


def leer_camara_cruda(d, referencia, camara="CC_Aguachica", municipios=MUNICIPIOS_AGUACHICA, años=AÑOS_CRUDOS):
    """Arma activas, constituidas y liquidadas desde el registro completo de una cámara (una fila por matrícula).

    activas       empresa que pagó la renovación dentro del año (FEC-PAG-REN del año, con fecha de ese año) y no estaba
                  cancelada al cierre de ese año. En 2025 equivale al estado de matrícula MA.
    constituidas  matriculadas en el año (FEC-MATRICULA).
    liquidadas    canceladas en el año (FEC-CANCELACION: estados MC y MF), todos los motivos.
    Solo persona natural y sociedades, en los municipios de Bolívar de la cámara. `referencia` trae las equivalencias
    CIIU → descripción, división, sección y sector que usa Cartagena en el consolidado. No se leen ni guardan razón
    social, nombres, identificación, NIT, direcciones ni contactos.
    """
    d = d.copy()
    d["cod_divipola"] = d["MUN-COMERCIAL"].str.extract(r"^(\d{5})")[0]
    d = d[d["cod_divipola"].isin(municipios)]
    org = d["ORGANIZACION"].fillna("").str.strip()
    excluidas = d[~org.isin(ORGANIZACIONES_CRUDAS)]
    print(f"  {camara}: {len(d)} matrículas de los municipios de Bolívar; fuera por tipo de organización: "
          f"{org[~org.isin(ORGANIZACIONES_CRUDAS)].replace('', '(vacío)').value_counts().to_dict()}")
    d = d[org.isin(ORGANIZACIONES_CRUDAS)].copy()
    # Las agencias (CATEGORIA 3) no cuentan como empresa: así se acerca a Confecámaras (decisión de Marcela, 21-oct-2026)
    agencias = d["CATEGORIA"].fillna("").str.strip() == "3"
    print(f"  {camara}: agencias (CATEGORIA 3) fuera: {int(agencias.sum())}")
    d = d[~agencias].copy()
    d["Organización Jurídica"] = d["ORGANIZACION"].str.strip().map(ORGANIZACIONES_CRUDAS)
    d["Naturaleza Jurídica"] = d["ORGANIZACION"].str.strip().map(lambda c: "PN" if c == "01" else "PJ")
    d["Municipio"] = d["cod_divipola"].map(municipios)
    d["Cámara de Comercio"] = camara
    mat, can = _fecha(d["FEC-MATRICULA"]), _fecha(d["FEC-CANCELACION"])
    d["Empleados"] = pd.to_numeric(d["PERSONAL"], errors="coerce")
    d["Capital"] = pd.to_numeric(d["CAPITAL-SOCIAL"], errors="coerce")
    d["Activos_total"] = pd.to_numeric(d["ACTIVO-TOTAL"], errors="coerce")
    d["Ingresos_total"] = pd.to_numeric(d["ING-OPERACIONES"], errors="coerce")
    d["Año_datos"] = pd.to_numeric(d["ANIO-DATOS"], errors="coerce")

    _actividad(d, referencia, camara)

    salida = {"activas": [], "constituidas": [], "liquidadas": []}
    for a in años:
        ren = _fecha(d[f"FEC-PAG-REN {a}"])
        # activas: la renovación del año se pagó dentro de ese año (FEC-PAG-REN {a} también trae pagos tardíos de años
        # posteriores) y la matrícula no estaba cancelada al cierre del año. Validado contra Confecámaras (jul-oct 2026).
        m = (ren.dt.year == a) & ~(can.dt.year <= a)
        t = d[m].copy()
        t["Activos"] = pd.to_numeric(t[f"ACTI {a}"], errors="coerce").fillna(t["Activos_total"])
        t["Ingresos"] = t["Ingresos_total"].where(t["Año_datos"] == a)   # el ingreso es del último año reportado
        t["Fecha renovación"], t["Fecha inicio"] = ren[m].dt.strftime("%Y-%m-%d"), mat[m].dt.strftime("%Y-%m-%d")
        t["Año"] = a
        salida["activas"].append(t)
        # constituidas
        m = mat.dt.year == a
        t = d[m].copy()
        t["Activos"] = pd.to_numeric(t[f"ACTI {a}"], errors="coerce").fillna(t["Activos_total"])
        t["Fecha inscripción"] = t["Fecha inicio"] = mat[m].dt.strftime("%Y-%m-%d")
        t["Año inicio"] = t["Año"] = a
        salida["constituidas"].append(t)
        # liquidadas
        # Se cuentan todas las cancelaciones, incluso «cambio de domicilio» (decisión de Marcela, 20-oct-2026): Cartagena usa el
        # mismo sistema que las demás cámaras solo desde agosto de 2025, así que sus datos anteriores no traen el motivo y no
        # serían comparables si Aguachica lo excluyera.
        m = can.dt.year == a
        t = d[m].copy()
        t["Activos"] = t["Activos_total"]
        t["Fecha cancelación"], t["Fecha inicio"] = can[m].dt.strftime("%Y-%m-%d"), mat[m].dt.strftime("%Y-%m-%d")
        t["Año cancelación"] = t["Año"] = a
        salida["liquidadas"].append(t)

    return _terminar(salida, camara, años)


def _actividad(d, referencia, camara):
    """Actividad económica: `CIIU-1` viene como «G4711 ** DESCRIPCIÓN»; las equivalencias salen del consolidado (Cartagena)."""
    ciiu = pd.to_numeric(d["CIIU-1"].str.extract(r"^[A-Za-z]?(\d{4})")[0], errors="coerce")
    d["CIIU"] = ciiu
    por_ciiu, por_div = referencia
    campos = ["Descripción CIIU", "División", "Sección", "Sector"]
    for c in campos:
        d[c] = ciiu.map(por_ciiu[c])
        d[c] = d[c].fillna((ciiu // 100).map(por_div[c]) if c != "Descripción CIIU" else
                           d["CIIU-1"].str.extract(r"\*\*\s*(.+)$")[0].str.strip().str.capitalize())
    sin_ciiu = d["CIIU"].isna() | d["Sector"].isna()
    print(f"  {camara}: matrículas sin CIIU utilizable: {int(sin_ciiu.sum())} de {len(d)} "
          f"(se conservan; actividad «Sin clasificar» en el tablero)")
    for c in campos:
        d[c] = d[c].fillna("Sin clasificar")
    d["CIIU"] = d["CIIU"].fillna(0).astype(int)


def _terminar(salida, camara, años):
    """Une las partes de cada tabla, calcula el tamaño por activos y deja las columnas del consolidado."""
    resultado = {}
    for nombre, partes in salida.items():
        t = pd.concat(partes, ignore_index=True)
        t["Naturaleza jurídica"] = t["Naturaleza Jurídica"]   # constituidas y liquidadas la escriben con «j» minúscula
        calculado = _tamaño(t["Activos"], t["Año"])
        t["Tamaño"] = t["Tamaño"].fillna(calculado) if "Tamaño" in t else calculado   # si ya viene del libro, se respeta
        sin_activos = int(t["Activos"].isna().sum())
        t["Tamaño"] = t["Tamaño"].fillna("Microempresa")
        t["id_año"] = t["Año"]
        cols = [c for c in HOJAS[nombre][1].values() if c in t.columns] + ["cod_divipola", "id_año"]
        resultado[nombre] = t[cols].copy()
        print(f"  {camara} · {nombre}: {len(t)} filas (" + ", ".join(f"{a}: {int((t['Año'] == a).sum())}" for a in años)
              + f") · sin activos reportados: {sin_activos}")
    return resultado


def _fecha_flexible(serie):
    """Fechas en cualquiera de los formatos de los archivos de Barrancabermeja: 20250109, 2025-01-09 00:00:00 o número de Excel."""
    t = serie.astype("string").str.strip()
    salida = pd.Series(pd.NaT, index=t.index, dtype="datetime64[ns]")
    compacta, serial, iso = t.str.fullmatch(r"\d{8}"), t.str.fullmatch(r"\d{5}"), t.str.match(r"\d{4}-\d{2}-\d{2}")
    salida[compacta.fillna(False)] = pd.to_datetime(t[compacta.fillna(False)], format="%Y%m%d", errors="coerce")
    salida[serial.fillna(False)] = pd.Timestamp("1899-12-30") + pd.to_timedelta(t[serial.fillna(False)].astype(int), unit="D")
    salida[iso.fillna(False)] = pd.to_datetime(t[iso.fillna(False)].str[:10], format="%Y-%m-%d", errors="coerce")
    return salida


def _hoja_barranca(ruta, hoja):
    """Una hoja de Datos Bolívar_barrancas.xlsx con las columnas útiles y sin datos identificables. El CIIU-1 viene partido en
    tres columnas (letra, número y descripción) en Stock y Cancelaciones; se rearma como «G4711 ** DESCRIPCIÓN»."""
    nombres = {"ORGANIZACION", "CATEGORIA", "MUN", "PERSONAL", "ACTIVO-TOTAL", "ING-OPERACIONES", "ANIO-DATOS", "CAPITAL-SOCIAL", "CIIU-1",
               "FECHA-MAT", "FEC-MATRICULA", "FechaMat", "FechaRen", "FEC-RENOVACION", "FechaCan", "FEC-CANCELACION", "ACTI 2025"}
    cols = [str(c) for c in pd.read_excel(ruta, sheet_name=hoja, nrows=0, engine="calamine").columns]
    pos = {i for i, c in enumerate(cols) if c in nombres}
    partido = "IIU-" in cols
    if partido:
        i = cols.index("IIU-")
        pos |= {i - 1, i, i + 1}
    d = pd.read_excel(ruta, sheet_name=hoja, dtype=str, engine="calamine", usecols=sorted(pos))
    d.columns = [str(c) for c in d.columns]
    if partido:
        i = list(d.columns).index("IIU-")
        d["CIIU-1"] = d.iloc[:, i - 1].fillna("") + d.iloc[:, i].fillna("") + " " + d.iloc[:, i + 1].fillna("")
    return d.dropna(how="all")


def leer_barranca_2025(ruta, referencia, camara="CC_Barrancabermeja", municipios=MUNICIPIOS_BARRANCA, año=AÑO_BARRANCA):
    """Barrancabermeja 2025 (San Pablo y Cantagallo) desde el archivo que entregó la cámara en 2026.

    activas       hoja Stock: matrículas en estado MA con renovación en 2025 (886 = lo que publica Confecámaras).
    constituidas  hoja Nuevas: matrículas del año.
    liquidadas    hoja Cancelaciones: canceladas en el año, todos los motivos (mismo criterio que Aguachica).
    Mismas reglas de organización que Aguachica. 2022-2024 siguen saliendo del consolidado.
    """
    salida = {"activas": [], "constituidas": [], "liquidadas": []}
    for hoja, tabla in (("Stock", "activas"), ("Nuevas", "constituidas"), ("Cancelaciones", "liquidadas")):
        d = _hoja_barranca(ruta, hoja)
        d["cod_divipola"] = d["MUN"].str.strip()
        d = d[d["cod_divipola"].isin(municipios)].copy()
        org = d["ORGANIZACION"].fillna("").str.strip().str.zfill(2)
        fuera = org[~org.isin(ORGANIZACIONES_CRUDAS)]
        print(f"  {camara} · hoja {hoja}: {len(d)} filas de {len(municipios)} municipios; fuera por tipo de organización: {fuera.value_counts().to_dict()}")
        d = d[org.isin(ORGANIZACIONES_CRUDAS)].copy()
        agencias = d["CATEGORIA"].fillna("").str.strip() == "3"      # las agencias no cuentan como empresa
        print(f"  {camara} · hoja {hoja}: agencias (CATEGORIA 3) fuera: {int(agencias.sum())}")
        d = d[~agencias].copy()
        org = org[d.index]
        d["Organización Jurídica"] = org.map(ORGANIZACIONES_CRUDAS)
        d["Naturaleza Jurídica"] = org.map(lambda c: "PN" if c == "01" else "PJ")
        d["Municipio"] = d["cod_divipola"].map(municipios)
        d["Cámara de Comercio"] = camara
        d["Empleados"] = pd.to_numeric(d["PERSONAL"], errors="coerce")
        d["Capital"] = pd.to_numeric(d["CAPITAL-SOCIAL"], errors="coerce")
        activos_año = pd.to_numeric(d["ACTI 2025"], errors="coerce") if "ACTI 2025" in d else pd.Series(float("nan"), index=d.index)
        d["Activos"] = activos_año.fillna(pd.to_numeric(d["ACTIVO-TOTAL"], errors="coerce"))
        d["Ingresos"] = pd.to_numeric(d["ING-OPERACIONES"], errors="coerce").where(pd.to_numeric(d["ANIO-DATOS"], errors="coerce") == año)
        _actividad(d, referencia, f"{camara} · {hoja}")
        mat = _fecha_flexible(d[next(c for c in ("FechaMat", "FECHA-MAT", "FEC-MATRICULA") if c in d)])
        d["Año"] = año
        d["Fecha inicio"] = mat.dt.strftime("%Y-%m-%d")
        if tabla == "activas":
            d["Fecha renovación"] = _fecha_flexible(d["FechaRen"]).dt.strftime("%Y-%m-%d")
        elif tabla == "constituidas":
            d["Fecha inscripción"] = d["Fecha inicio"]
            d["Año inicio"] = año
        else:
            d["Fecha cancelación"] = _fecha_flexible(d["FechaCan"]).dt.strftime("%Y-%m-%d")
            d["Año cancelación"] = año
        salida[tabla].append(d)
    return _terminar(salida, camara, [año])


def _leer_hoja_cartagena(ruta, hoja):
    """Una hoja del libro de Cartagena, solo con las columnas no identificables que se usan."""
    d = pd.read_excel(ruta, sheet_name=hoja, dtype=str, engine="calamine", usecols=lambda c: c in COLUMNAS_CARTAGENA)
    for c in d.columns:
        d[c] = d[c].str.strip().str.replace(r"\.0$", "", regex=True)
    return d


def _preparar_cartagena(d, nombre, camara, municipios):
    """Código de municipio, organización y filtros comunes (solo Bolívar; persona natural y sociedades; sin agencias)."""
    d = d.copy()
    d["cod_divipola"] = d["MUN-COMERCIAL"].str.extract(r"^(\d{5})")[0]
    fuera = ~d["cod_divipola"].fillna("").str.startswith("13")
    print(f"  {camara} · {nombre}: {len(d)} filas; fuera de Bolívar o sin municipio: {int(fuera.sum())} "
          f"({d.loc[fuera, 'MUN-COMERCIAL'].fillna('(vacío)').value_counts().to_dict()})")
    d = d[~fuera].copy()
    org = d["ORGANIZACION"].fillna("").str.zfill(2)
    print(f"  {camara} · {nombre}: fuera por tipo de organización: {org[~org.isin(ORGANIZACIONES_CRUDAS)].value_counts().to_dict()}")
    d = d[org.isin(ORGANIZACIONES_CRUDAS)].copy()
    agencias = d["CATEGORIA"].fillna("") == "3"
    print(f"  {camara} · {nombre}: agencias (CATEGORIA 3) fuera: {int(agencias.sum())}")
    d = d[~agencias].copy()
    org = d["ORGANIZACION"].str.zfill(2)
    d["Organización Jurídica"] = org.map(ORGANIZACIONES_CRUDAS)
    d["Naturaleza Jurídica"] = org.map(lambda c: "PN" if c == "01" else "PJ")
    d["Municipio"] = d["cod_divipola"].map(municipios)
    d["Cámara de Comercio"] = camara
    d["Empleados"] = pd.to_numeric(d["PERSONAL"], errors="coerce")
    d["Capital"] = pd.to_numeric(d["CAPITAL-SOCIAL"], errors="coerce")
    d["Activos"] = pd.to_numeric(d["ACTI 2025"], errors="coerce").fillna(pd.to_numeric(d["ACTIVO-TOTAL"], errors="coerce"))
    d["Ingresos"] = pd.to_numeric(d["ING-OPERACIONES"], errors="coerce").where(pd.to_numeric(d["ANIO-DATOS"], errors="coerce") == AÑO_CARTAGENA)
    d["Año"] = AÑO_CARTAGENA
    # el tamaño por activos que trae el libro es el que usa el informe (reproduce sus porcentajes exactos)
    d["Tamaño"] = d["TAMAÑO ACTIVOS"].where(d["TAMAÑO ACTIVOS"].isin(["Microempresa", "Pequeña", "Mediana", "Grande"]))
    return d


def leer_cartagena_2025(depurado, canceladas, referencia, municipios, camara="CC_Cartagena"):
    """Cartagena 2025 como la cuenta el Informe de la jurisdicción CCC 2025.

    activas       las 40.563 de la hoja DEPURADO (EST_DATOS = 6, renovadas en 2025).
    constituidas  las de DEPURADO matriculadas en 2025 (9.251).
    liquidadas    la hoja «2025» del libro de canceladas (5.108; ya sin las 70 que solo están en la hoja 2021-2025).
    Solo entran municipios de Bolívar con persona natural o sociedad: lo que queda fuera (otro departamento o sin municipio) se
    informa, y la comparación con el informe se imprime al final. No se leen ni guardan razón social, nombres, NIT ni direcciones.
    """
    act = _preparar_cartagena(_leer_hoja_cartagena(depurado, "DEPURADO"), "activas", camara, municipios)
    mal = act["EST_DATOS"].fillna("") != "6"
    if mal.any():
        raise SystemExit(f"La hoja DEPURADO trae {int(mal.sum())} filas con EST_DATOS distinto de 6; no es la base del informe.")
    can = _preparar_cartagena(_leer_hoja_cartagena(canceladas, "2025"), "liquidadas", camara, municipios)
    _actividad(act, referencia, f"{camara} · activas")
    _actividad(can, referencia, f"{camara} · liquidadas")
    ren, mat = _fecha_flexible(act["FEC-RENOVACION"]), _fecha_flexible(act["FEC-MATRICULA"])
    sal = {"activas": act.copy(), "constituidas": act[mat.dt.year == AÑO_CARTAGENA].copy(), "liquidadas": can.copy()}
    sal["activas"]["Fecha renovación"] = ren.dt.strftime("%Y-%m-%d")
    sal["activas"]["Fecha inicio"] = mat.dt.strftime("%Y-%m-%d")
    t = sal["constituidas"]
    t["Fecha inscripción"] = t["Fecha inicio"] = mat[t.index].dt.strftime("%Y-%m-%d")
    t["Año inicio"] = AÑO_CARTAGENA
    t = sal["liquidadas"]
    cancelacion = _fecha_flexible(t["FEC-CANCELACION"])
    t["Fecha cancelación"], t["Fecha inicio"] = cancelacion.dt.strftime("%Y-%m-%d"), _fecha_flexible(t["FEC-MATRICULA"]).dt.strftime("%Y-%m-%d")
    t["Año cancelación"] = AÑO_CARTAGENA
    t["Activos"] = pd.to_numeric(t["ACTIVO-TOTAL"], errors="coerce")
    if (cancelacion.dt.year != AÑO_CARTAGENA).any():
        raise SystemExit("La hoja «2025» de canceladas trae fechas de cancelación de otro año.")
    # Comparación con el informe (antes de filtrar por Bolívar, con los totales de las hojas)
    p = INFORME_CARTAGENA_2025
    esperado = {"activas": (p["activas"], p["activas_pn"]), "constituidas": (p["constituidas"], None),
                "liquidadas": (p["liquidadas"], p["liquidadas_pn"])}
    print(f"  {camara}: comparación con el Informe de la jurisdicción CCC 2025 (cargado / informe):")
    for nombre, (total, pn) in esperado.items():
        s = sal[nombre]
        linea = f"    {nombre}: {len(s)} / {total}"
        if pn is not None:
            linea += f" · personas naturales {int((s['Naturaleza Jurídica'] == 'PN').sum())} / {pn}"
        print(linea)
    return _terminar({k: [v] for k, v in sal.items()}, camara, [AÑO_CARTAGENA])


def referencia_ciiu(hechos, camara="CC_Cartagena"):
    """Equivalencias CIIU → (descripción, división, sección, sector) según lo que ya trae el consolidado para Cartagena."""
    base = pd.concat([d[d["Cámara de Comercio"] == camara] for d in hechos.values()], ignore_index=True)
    base["CIIU"] = pd.to_numeric(base["CIIU"], errors="coerce")
    base = base.dropna(subset=["CIIU"])
    campos = ["Descripción CIIU", "División", "Sección", "Sector"]
    por_ciiu = base.groupby("CIIU")[campos].agg(_moda)
    por_div = base.assign(DIV=(base["CIIU"] // 100).astype(int)).groupby("DIV")[campos[1:]].agg(_moda)
    return por_ciiu, por_div


# Categorías que son la misma (alerta 25, decidido por Marcela el 23-oct-2026): «servicios» era solo mayúscula; «Agropecuario» y «Minas» se funden en «Agropecuario y minas».
# La dimensión conserva el Id de la primera; el Id de la duplicada desaparece y sus filas pasan a la primera.
EQUIVALENCIAS = {"Sector": {"servicios": "Servicios", "Agropecuario": "Agropecuario y minas", "Minas": "Agropecuario y minas"}}


def _unificar(serie, columna):
    return serie.astype(str).str.strip().replace(EQUIVALENCIAS.get(columna, {}))


def dimension(hechos, columna, id_col, archivo):
    """Identificadores del original; una categoría nueva recibe el siguiente número."""
    previa = RUTA_SALIDA / archivo
    base = previa if previa.exists() else RUTA_DIMS_ORIGINAL / archivo
    dim = pd.read_csv(base, sep=";", decimal=",", encoding="utf-8-sig", dtype={id_col: int})
    dim[columna] = _unificar(dim[columna], columna)
    dim = dim.sort_values(id_col).drop_duplicates(columna, keep="first").reset_index(drop=True)
    vistas = pd.concat([_unificar(h[columna].dropna(), columna) for h in hechos.values()]).unique()
    nuevas = [v for v in vistas if v not in set(dim[columna])]
    if nuevas:
        siguiente = int(dim[id_col].max()) + 1
        dim = pd.concat([dim, pd.DataFrame({columna: nuevas, id_col: range(siguiente, siguiente + len(nuevas))})],
                        ignore_index=True)
        print(f"  {archivo}: categorías nuevas {nuevas}")
    return dim


def main(ruta=CONSOLIDADO):
    ruta = Path(ruta)
    if not ruta.exists():
        raise SystemExit(f"No encuentro {ruta}. Pásala como argumento: python dinamica_empresarial.py <ruta>")
    print(f"Leyendo {ruta.name} (solo lectura; se descartan razón social, NIT, dirección y matrícula)…")
    hechos = {n: leer_hoja(ruta, hoja, cols) for n, (hoja, cols) in HOJAS.items()}

    # Municipio → cod_divipola (Bolívar). Sucre sale; el resto debe resolver.
    for nombre, d in hechos.items():
        sucre = d["Municipio"].fillna("").str.upper().str.strip().isin(SUCRE)
        sin = d["Municipio"].isna() | (d["Municipio"].fillna("").str.strip() == "")
        hechos[nombre] = d[~sucre & ~sin].copy()
        print(f"  {nombre}: {len(d)} filas · fuera de alcance: {int(sucre.sum())} de Sucre y {int(sin.sum())} sin municipio")
        hechos[nombre]["cod_divipola"] = cod_territorio(hechos[nombre]["Municipio"], nivel="municipio", dpto="13")
        hechos[nombre]["id_año"] = hechos[nombre]["Año"].astype(int)

    # Aguachica: el registro completo de la cámara (2026) reemplaza las filas que traía el consolidado
    if AGUACHICA.exists():
        print(f"Leyendo {AGUACHICA.name} (solo lectura; sin razón social, nombres, identificación, NIT ni direcciones)…")
        crudas = leer_camara_cruda(leer_registro_aguachica(AGUACHICA), referencia_ciiu(hechos))
        for nombre, nuevas in crudas.items():
            previa = hechos[nombre]
            reemplazadas = previa["Cámara de Comercio"] == "CC_Aguachica"
            print(f"  {nombre}: {int(reemplazadas.sum())} filas de Aguachica del consolidado → {len(nuevas)} del registro 2026")
            hechos[nombre] = pd.concat([previa[~reemplazadas], nuevas], ignore_index=True)
            hechos[nombre]["CIIU"] = pd.to_numeric(hechos[nombre]["CIIU"], errors="coerce").astype("Int64")
    else:
        print(f"AVISO: no encuentro {AGUACHICA}; Aguachica queda con lo del consolidado (incompleto en 2022-2024).")

    # Barrancabermeja: 2025 desde el archivo de la cámara; 2022-2024 siguen del consolidado
    if BARRANCA.exists():
        print(f"Leyendo {BARRANCA.name} (solo lectura; sin razón social, nombres, identificación, NIT ni direcciones)…")
        referencia = referencia_ciiu(hechos)
        for nombre, nuevas in leer_barranca_2025(BARRANCA, referencia).items():
            previa = hechos[nombre]
            repetidas = (previa["Cámara de Comercio"] == "CC_Barrancabermeja") & (previa["id_año"] == AÑO_BARRANCA)
            print(f"  {nombre}: {int(repetidas.sum())} filas 2025 de Barrancabermeja del consolidado → {len(nuevas)} del archivo 2026")
            hechos[nombre] = pd.concat([previa[~repetidas], nuevas], ignore_index=True)
            hechos[nombre]["CIIU"] = pd.to_numeric(hechos[nombre]["CIIU"], errors="coerce").astype("Int64")
    else:
        print(f"AVISO: no encuentro {BARRANCA}; Barrancabermeja queda sin 2025.")

    # Magangué: 2025 desde los archivos de la cámara; 2022-2024 siguen del consolidado (los archivos solo traen sobrevivientes)
    if MAGANGUE_GENERAL.exists() and MAGANGUE_CANCELADAS.exists():
        print(f"Leyendo {MAGANGUE_GENERAL.name} y {MAGANGUE_CANCELADAS.name} (solo lectura; sin datos identificables)…")
        crudas = leer_camara_cruda(leer_registro_magangue(MAGANGUE_GENERAL, MAGANGUE_CANCELADAS), referencia_ciiu(hechos),
                                   camara="CC_Magangué", municipios=MUNICIPIOS_MAGANGUE, años=[2025])
        for nombre, nuevas in crudas.items():
            previa = hechos[nombre]
            repetidas = (previa["Cámara de Comercio"] == "CC_Magangué") & (previa["id_año"] == 2025)
            print(f"  {nombre}: {int(repetidas.sum())} filas 2025 de Magangué del consolidado → {len(nuevas)} de los archivos 2026")
            hechos[nombre] = pd.concat([previa[~repetidas], nuevas], ignore_index=True)
            hechos[nombre]["CIIU"] = pd.to_numeric(hechos[nombre]["CIIU"], errors="coerce").astype("Int64")
    else:
        print("AVISO: no encuentro los archivos de Magangué 2026; Magangué queda sin 2025.")

    # Cartagena: 2025 desde los libros del Informe de la jurisdicción; 2022-2024 siguen del consolidado
    if CARTAGENA_2025.exists() and CARTAGENA_CANCELADAS.exists() and RUTA_JURISDICCION.exists():
        print(f"Leyendo {CARTAGENA_2025.name} y {CARTAGENA_CANCELADAS.name} (solo lectura; sin datos identificables)…")
        jur = pd.read_csv(RUTA_JURISDICCION, sep=";", dtype=str, encoding="utf-8-sig")
        municipios = dict(zip(jur.loc[jur["camara_de_comercio"] == "Cartagena", "cod_divipola"],
                              jur.loc[jur["camara_de_comercio"] == "Cartagena", "municipio"]))
        crudas = leer_cartagena_2025(CARTAGENA_2025, CARTAGENA_CANCELADAS, referencia_ciiu(hechos), municipios)
        for nombre, nuevas in crudas.items():
            previa = hechos[nombre]
            repetidas = (previa["Cámara de Comercio"] == "CC_Cartagena") & (previa["id_año"] == AÑO_CARTAGENA)
            print(f"  {nombre}: {int(repetidas.sum())} filas 2025 de Cartagena del consolidado → {len(nuevas)} de los libros del informe")
            hechos[nombre] = pd.concat([previa[~repetidas], nuevas], ignore_index=True)
            hechos[nombre]["CIIU"] = pd.to_numeric(hechos[nombre]["CIIU"], errors="coerce").astype("Int64")
    else:
        print("AVISO: no encuentro los libros de Cartagena 2025; Cartagena queda sin 2025.")

    dims = {k: dimension(hechos, *v) for k, v in DIMENSIONES.items()}
    salidas = {}
    for nombre, d in hechos.items():
        for k, (columna, id_col, _) in DIMENSIONES.items():
            d[id_col] = _unificar(d[columna], columna).map(dict(zip(dims[k][columna], dims[k][id_col])))
        d = d.drop(columns=["Municipio", "Año"] + [c for c, _, _ in DIMENSIONES.values()])
        d = d[["cod_divipola", "id_año"] + [c for c in d.columns if c not in ("cod_divipola", "id_año")]]
        validar_llaves(d, nombre=f"Dinámica empresarial · fact_{nombre}")
        salidas[nombre] = d

    # Control de jurisdicción: ¿la cámara que reporta es la del municipio?
    if RUTA_JURISDICCION.exists():
        jur = pd.read_csv(RUTA_JURISDICCION, sep=";", dtype=str, encoding="utf-8-sig")
        camara_de = dict(zip(jur["cod_divipola"], jur["camara_de_comercio"]))
        nombre_camara = dict(zip(dims["camara"]["Id_Camara"], dims["camara"]["Cámara de Comercio"]))
        for nombre, d in salidas.items():
            rep = d["Id_Camara"].map(nombre_camara).str.replace("CC_", "").str.replace("é", "e")
            esp = d["cod_divipola"].map(camara_de).str.replace("é", "e")
            raras = int((rep != esp).sum())
            print(f"  {nombre}: {raras} filas ({raras / len(d) * 100:.2f} %) vienen de una cámara distinta a la de su municipio")

    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    for obsoleto in ("municipio_dinamica.csv", "año_dinamica.csv"):
        (RUTA_SALIDA / obsoleto).unlink(missing_ok=True)
    for nombre, d in salidas.items():
        d.to_csv(RUTA_SALIDA / f"fact_{nombre}.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")
        años = f"{d['id_año'].min()}-{d['id_año'].max()}"
        print(f"  fact_{nombre}.csv: {len(d)} filas · años {años} · {d['cod_divipola'].nunique()} municipios")
    for k, (_, id_col, archivo) in DIMENSIONES.items():
        dims[k].sort_values(id_col).to_csv(RUTA_SALIDA / archivo, sep=";", decimal=",", index=False, encoding="utf-8-sig")
    print(f"Guardado en: {RUTA_SALIDA}")


if __name__ == "__main__":
    main(*sys.argv[1:2])
