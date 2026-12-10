"""
Mercado laboral — Bloque 2: ocupados por nivel educativo, por actividad económica e ingreso laboral
promedio, por departamento y año. Reemplaza las celdas 598-621 del notebook y los 5 archivos que
estaban en el escritorio de Marcela (Ocupados_por_educacion.csv, OCU_por_actividad.csv,
Ingreso_promedio.csv, Divisiones.xlsx, sectores.xlsx). Visto bueno de Marcela: 9-oct-2026.

Fuente: DANE, GEIH — microdatos (módulos anuales), en la unidad compartida
  G:\\Unidades compartidas\\Modulos GEIH\\MODULOS GEIH_<año>\\
    · Ocupados_<año>[_01-12].dta                         (RAMA2D_R4, INGLABO)
    · Caracteristicas_generales_seguridad_social_en_salud_y_educacion_<año>[_01-12].dta   (P3042)
    · TOTAL_<año>.dta  = factor de expansión DEPARTAMENTAL del DANE (DPTO, FEX_DPTO)
  Las tres se unen por persona: DIRECTORIO, SECUENCIA_P y ORDEN (cada persona aparece una vez al año).

Método (comprobado el 9-oct-2026 contra el original de 2024: 1 921 filas de actividad, 198 de
educación e ingreso idénticos):
  · Ocupados expandidos = suma de FEX_DPTO (el factor departamental ya es anual: no se divide por 12).
  · Departamento = el DPTO del archivo TOTAL. El factor departamental del DANE trae 23 departamentos:
    no trae Bogotá ni los 9 departamentos nuevos, igual que el original.
  · Ingreso promedio = Σ(INGLABO × FEX_DPTO) ÷ Σ FEX_DPTO, contando como 0 a quien no reporta
    ingreso (así lo hacía el script original).
  · Nivel educativo: P3042 agrupado como en la celda 601 del notebook.
  · Actividad: RAMA2D_R4 (división CIIU Rev. 4 A.C.) con sus IDs fijos del tablero (ACT_id) y su
    sector (sect_id), reconstruidos del original. Como en Divisiones.xlsx: el código 0 (sin
    información) va a ACT_id 1, que no tiene nombre, y el 12 (tabaco) va junto con «Elaboración de
    productos alimenticios» (ACT_id 10). Ver preguntas en la bitácora.

Cada año necesita sus tres archivos completos (enero a diciembre). Si falta alguno, ese año se
salta con un aviso. El factor departamental de 2025 no está en «Modulos GEIH»: se toma del ZIP
bajado del DANE en _descargas_manuales/Mercado laboral/ (ver ficha).

Uso:       python mercado_laboral_bloque2.py
Resultado: CSV_Indicadores/Desempleo/  fact_ocu_act, fact_ocu_ing, fact_ocu_edu, act_mercado,
           sect_mercado, edu_mercado
Requiere:  pandas (viene con Anaconda). Tarda unos minutos: los .dta pesan cerca de 1 GB.
"""

import os
import re
import shutil
import tempfile
import unicodedata
from pathlib import Path

import pandas as pd

from bolivar_en_cifras.procesamiento.dimensiones import validar_llaves

from bolivar_en_cifras.procesamiento.config import entrada, salida, intermedio

RUTA_GEIH = Path(os.environ.get("RUTA_GEIH", entrada("mercado_laboral", "modulos_geih")))
RUTA_SALIDA = salida("mercado_laboral")
ANIO_INICIO = 2022
LLAVE_PERSONA = ["DIRECTORIO", "SECUENCIA_P", "ORDEN", "MES"]
# Para unir los módulos basta la persona (hogar + orden): cada persona aparece una sola vez en el año.
# No se usa el mes para unir porque en algunos archivos viene mal (ver leer_modulo).
LLAVE_UNION = ["DIRECTORIO", "SECUENCIA_P", "ORDEN"]

# --- Dimensiones propias del tema: IDs FIJOS (los del tablero); un código nuevo detiene el script ---
EDUCACION = {  # P3042 -> nivel agrupado (celda 601 del notebook)
    1: "Ninguno", 2: "Preescolar", 3: "Básica primaria", 4: "Básica secundaria",
    5: "Educación Media", 6: "Educación Media", 7: "Educación Media",
    8: "Técnica profesional", 9: "Tecnológica", 10: "Universitario",
    11: "Posgrado", 12: "Posgrado", 13: "Posgrado", 99: "No sabe / No informa",
}
EDU_ID = {"Ninguno": 1, "Básica primaria": 2, "Básica secundaria": 3, "Educación Media": 4,
          "Técnica profesional": 5, "Tecnológica": 6, "Universitario": 7, "Posgrado": 8,
          "Preescolar": 9, "No sabe / No informa": 10}

SECTORES = {1: "", 2: "Agropecuario y minas", 3: "Industria", 4: "Servicios", 5: "Construcción",
            6: "Comercio", 7: "Turismo", 8: "Otros"}

# RAMA2D_R4 -> (ACT_id, nombre de la división, sect_id). IDs del tablero (act_mercado.csv original).
DIVISIONES = {
    0: (1, "", 1),
    1: (2, "Agricultura, ganadería, caza y actividades de servicios conexas", 2),
    2: (3, "Silvicultura y extracción de madera", 2),
    3: (4, "Pesca y acuicultura", 2),
    5: (5, "Extracción de carbón de piedra y lignito", 2),
    6: (6, "Extracción de petróleo crudo y gas natural", 2),
    7: (7, "Extracción de minerales metalíferos", 2),
    8: (8, "Extracción de otras minas y canteras", 2),
    9: (9, "Actividades de servicios de apoyo para la explotación de minas y canteras", 2),
    10: (10, "Elaboración de productos alimenticios", 3),
    11: (11, "Elaboración de bebidas", 3),
    12: (10, "Elaboración de productos alimenticios", 3),  # así lo agrupaba Divisiones.xlsx (tabaco con alimentos)
    13: (12, "Fabricación de productos textiles", 3),
    14: (13, "Confección de prendas de vestir", 3),
    15: (14, "Curtido y recurtido de cueros; fabricación de calzado; fabricación de artículos de viaje, maletas, bolsos de mano y artículos similares, y fabricación de artículos de talabartería y guarnicionería; adobo y teñido de pieles", 3),
    16: (15, "Transformación de la madera y fabricación de productos de madera y de corcho, excepto muebles; fabricación de artículos de cestería y espartería", 3),
    17: (16, "Fabricación de papel, cartón y productos de papel y cartón", 3),
    18: (17, "Actividades de impresión y de producción de copias a partir de grabaciones originales", 3),
    19: (18, "Coquización, fabricación de productos de la refinación del petróleo y actividad de mezcla de combustibles", 3),
    20: (19, "Fabricación de sustancias y productos químicos", 3),
    21: (20, "Fabricación de productos farmacéuticos, sustancias químicas medicinales y productos botánicos de uso farmacéutico", 3),
    22: (21, "Fabricación de productos de caucho y de plástico", 3),
    23: (22, "Fabricación de otros productos minerales no metálicos", 3),
    24: (23, "Fabricación de productos metalúrgicos básicos", 3),
    25: (24, "Fabricación de productos elaborados de metal, excepto maquinaria y equipo", 3),
    26: (25, "Fabricación de productos informáticos, electrónicos y ópticos", 3),
    27: (26, "Fabricación de aparatos y equipo eléctrico", 3),
    28: (27, "Fabricación de maquinaria y equipo n.c.p.", 3),
    29: (28, "Fabricación de vehículos automotores, remolques y semirremolques", 3),
    30: (29, "Fabricación de otros tipos de equipo de transporte", 3),
    31: (30, "Fabricación de muebles, colchones y somieres", 3),
    32: (31, "Otras industrias manufactureras", 3),
    33: (32, "Instalación, mantenimiento y reparación especializado de maquinaria y equipo", 3),
    35: (33, "Suministro de electricidad, gas, vapor y aire acondicionado", 4),
    36: (34, "Captación, tratamiento y distribución de agua", 4),
    37: (35, "Evacuación y tratamiento de aguas residuales", 4),
    38: (36, "Recolección, tratamiento y disposición de desechos, recuperación de materiales", 4),
    39: (87, "Actividades de saneamiento ambiental y otros servicios de gestión de desechos", 4),
    41: (37, "Construcción de edificios", 5),
    42: (38, "Obras de ingeniería civil", 5),
    43: (39, "Actividades especializadas para la construcción de edificios y obras de ingeniería civil", 5),
    45: (40, "Comercio, mantenimiento y reparación de vehículos automotores y motocicletas, sus partes, piezas y accesorios", 6),
    46: (41, "Comercio al por mayor y en comisión o por contrata, excepto el comercio de vehículos automotores y motocicletas", 6),
    47: (42, "Comercio al por menor (incluso el comercio al por menor de combustibles), excepto el de vehículos automotores y motocicletas", 6),
    49: (43, "Transporte terrestre; transporte por tuberías", 7),
    50: (44, "Transporte acuático", 7),
    51: (45, "Transporte aéreo", 7),
    52: (46, "Almacenamiento y actividades complementarias al transporte", 4),
    53: (47, "Correo y servicios de mensajería", 4),
    55: (48, "Alojamiento", 7),
    56: (49, "Actividades de servicios de comidas y bebidas", 7),
    58: (50, "Actividades de edición", 4),
    59: (51, "Actividades cinematográficas, de video y producción de programas de televisión, grabación de sonido y edición de música", 4),
    60: (52, "Actividades de programación, transmisión y/o difusión", 4),
    61: (53, "Telecomunicaciones", 4),
    62: (54, "Desarrollo de sistemas informáticos (planificación, análisis, diseño, programación, pruebas), consultoría informática y actividades relacionadas", 4),
    63: (55, "Actividades de servicios de información", 4),
    64: (56, "Actividades de servicios financieros, excepto las de seguros y de pensiones", 4),
    65: (57, "Seguros (incluso el reaseguro), seguros sociales y fondos de pensiones, excepto la seguridad social", 4),
    66: (58, "Actividades auxiliares de las actividades de servicios financieros", 4),
    68: (59, "Actividades inmobiliarias", 4),
    69: (60, "Actividades jurídicas y de contabilidad", 4),
    70: (61, "Actividades de administración empresarial; actividades de consultoría de gestión", 4),
    71: (62, "Actividades de arquitectura e ingeniería; ensayos y análisis técnicos", 4),
    72: (63, "Investigación científica y desarrollo", 4),
    73: (64, "Publicidad y estudios de mercado", 4),
    74: (65, "Otras actividades profesionales, científicas y técnicas", 4),
    75: (66, "Actividades veterinarias", 4),
    77: (67, "Actividades de alquiler y arrendamiento", 7),
    78: (68, "Actividades de empleo", 4),
    79: (69, "Actividades de las agencias de viajes, operadores turísticos, servicios de reserva y actividades relacionadas", 7),
    80: (70, "Actividades de seguridad e investigación privada", 4),
    81: (71, "Actividades de servicios a edificios y paisajismo (jardines, zonas verdes)", 4),
    82: (72, "Actividades administrativas y de apoyo de oficina y otras actividades de apoyo a las empresas", 4),
    84: (73, "Administración pública y defensa; planes de seguridad social de afiliación obligatoria", 8),
    85: (74, "Educación", 8),
    86: (75, "Actividades de atención de la salud humana", 8),
    87: (76, "Actividades de atención residencial medicalizada", 8),
    88: (77, "Actividades de asistencia social sin alojamiento", 8),
    90: (78, "Actividades creativas, artísticas y de entretenimiento", 4),
    91: (79, "Actividades de bibliotecas, archivos, museos y otras actividades culturales", 4),
    92: (80, "Actividades de juegos de azar y apuestas", 4),
    93: (81, "Actividades deportivas y actividades recreativas y de esparcimiento", 4),
    94: (82, "Actividades de asociaciones", 4),
    95: (83, "Mantenimiento y reparación de computadores, efectos personales y enseres domésticos", 4),
    96: (84, "Otras actividades de servicios personales", 4),
    97: (85, "Actividades de los hogares individuales como empleadores de personal doméstico", 8),
    98: (88, "Actividades no diferenciadas de los hogares individuales como productores de bienes y servicios para uso propio", 8),
    99: (86, "Actividades de organizaciones y entidades extraterritoriales", 8),
}


def _clave(texto):
    texto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in texto if not unicodedata.combining(c)).lower()


def buscar_archivo(carpeta, prefijo, año):
    """El archivo del año completo: «<prefijo>_<año>.dta» o «<prefijo>_<año>_01-12.dta» (sin importar
    tildes ni mayúsculas). Prefiere el de enero a diciembre. Los parciales (01-06, Ene_Abr…) se ignoran."""
    if not carpeta.exists():
        return None
    patron = re.compile(rf"^{_clave(prefijo)}_{año}(_01-12)?\.(dta|csv)$")
    candidatos = [p for p in carpeta.iterdir() if patron.match(_clave(p.name))]
    # orden: _01-12.dta, .dta, _01-12.csv, .csv
    candidatos.sort(key=lambda p: (p.suffix.lower() != ".dta", "_01-12" not in p.name))
    return candidatos[0] if candidatos else None


def _filas_por_pedazo(ruta):
    """Cuántas filas leer por vez para que cada lectura sea de unos 4 MB. Google Drive para escritorio
    falla («Invalid argument») si se le pide un bloque muy grande de un archivo que no tiene en caché."""
    with pd.read_stata(ruta, iterator=True, convert_categoricals=False) as lector:
        lector.variable_labels()  # obliga a leer el encabezado
        filas = getattr(lector, "nobs", None) or getattr(lector, "_nobs", None)
    if not filas:
        return 2_000
    bytes_por_fila = max(1, ruta.stat().st_size // filas)
    return int(min(20_000, max(200, 4_000_000 // bytes_por_fila)))


def _iterar_dta(ruta, columnas):
    with pd.read_stata(ruta, columns=columnas, chunksize=_filas_por_pedazo(ruta),
                       convert_categoricals=False) as lector:
        for parte in lector:
            yield parte


def _leer_dta_directo(ruta, columnas):
    return pd.concat(list(_iterar_dta(ruta, columnas)), ignore_index=True)


def _leer_dta(ruta, columnas):
    """Lee el .dta desde G:. Si Google Drive para escritorio falla al leerlo (OSError), lo copia a la
    carpeta temporal del computador, lo lee desde ahí y borra la copia."""
    try:
        return _leer_dta_directo(ruta, columnas)
    except OSError as e:
        print(f"    (Drive no dejó leer {ruta.name} directo: {e}. Se copia al computador y se reintenta…)")
    with tempfile.TemporaryDirectory() as carpeta:
        copia = Path(carpeta) / ruta.name
        shutil.copyfile(ruta, copia)
        return _leer_dta_directo(copia, columnas)


def leer_modulo(ruta, columnas):
    """Lee solo las columnas pedidas (sin importar mayúsculas), en pedazos pequeños: los .dta pesan
    cerca de 1 GB y Google Drive para escritorio falla si se le pide leer un bloque muy grande.
    El mes se toma de PERIODO (AAAAMMDD) cuando el archivo lo trae: en Ocupados_2022.dta la columna
    MES viene mal (marzo a junio y agosto aparecen como «1»); el script en R de la carpeta también
    sacaba el mes de PERIODO."""
    if ruta.suffix.lower() == ".dta":
        with pd.read_stata(ruta, iterator=True, convert_categoricals=False) as lector:
            reales = {c.upper(): c for c in lector.variable_labels()}
    else:
        reales = {c.upper(): c for c in pd.read_csv(ruta, encoding="latin-1", nrows=0).columns}
    pedir = list(columnas) + (["PERIODO"] if "PERIODO" in reales else [])
    faltan = [c for c in pedir if c not in reales]
    if faltan:
        raise SystemExit(f"{ruta.name} no trae las columnas {faltan}")
    if ruta.suffix.lower() == ".dta":
        df = _leer_dta(ruta, [reales[c] for c in pedir])
    else:
        df = pd.read_csv(ruta, encoding="latin-1", low_memory=False, usecols=[reales[c] for c in pedir])
    df.columns = [c.upper() for c in df.columns]
    if "PERIODO" in df.columns:
        df["MES"] = df["PERIODO"].astype(str).str.strip().str[4:6].astype(int)
        df = df.drop(columns="PERIODO")
    for c in LLAVE_PERSONA:
        df[c] = pd.to_numeric(df[c]).astype("int64")
    return df


MESES_NOMBRE = {1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril", 5: "Mayo", 6: "Junio", 7: "Julio",
                8: "Agosto", 9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"}
RUTA_MANUAL = entrada("mercado_laboral", "fuentes_drive", "manuales")


def _caracteristicas_de_zip_mensual(año, mes, columnas):
    """Módulo «Características generales…» de UN mes, desde el ZIP mensual que se baja a mano del
    catálogo de microdatos del DANE (p. ej. «Noviembre_2022_Marco_2018.act.zip»), guardado en
    Data_original/_descargas_manuales/Mercado laboral/. Devuelve None si no está."""
    import zipfile
    zips = sorted(RUTA_MANUAL.glob(f"*{MESES_NOMBRE[mes]}_{año}*.zip")) if RUTA_MANUAL.exists() else []
    if not zips:
        return None
    with zipfile.ZipFile(zips[-1]) as z:
        miembros = [n for n in z.namelist() if "aracter" in _clave(n) and n.lower().endswith((".csv", ".dta"))]
        miembros.sort(key=lambda n: not n.lower().endswith(".csv"))  # prefiere CSV
        if not miembros:
            raise SystemExit(f"{zips[-1].name} no trae el módulo de características generales")
        with z.open(miembros[0]) as f:
            if miembros[0].lower().endswith(".csv"):
                primera = f.readline().decode("latin-1")
                f.seek(0)
                sep = ";" if primera.count(";") > primera.count(",") else ","
                df = pd.read_csv(f, sep=sep, encoding="latin-1", low_memory=False)
            else:
                df = pd.read_stata(f, convert_categoricals=False)
    df.columns = [c.upper() for c in df.columns]
    faltan = [c for c in columnas if c not in df.columns and c != "MES"]
    if faltan:
        raise SystemExit(f"{miembros[0]} (en {zips[-1].name}) no trae las columnas {faltan}")
    df["MES"] = mes
    for c in LLAVE_PERSONA:
        df[c] = pd.to_numeric(df[c]).astype("int64")
    print(f"[{año}]   mes {mes}: {len(df):,} personas desde {zips[-1].name} "
          f"({int(df['P3042'].notna().sum()):,} con nivel educativo)")
    return df[columnas]


def completar_meses(car, año, columnas):
    """Si al archivo de características le faltan meses, los completa. Orden de búsqueda:
      1. el ZIP mensual del DANE bajado a mano (ver _caracteristicas_de_zip_mensual);
      2. una copia ya extraída antes (_descargas_crudas/geih_<año>_caracteristicas_mes_<m>.csv), si trae datos;
      3. el archivo anual completo «GEIH_<año>.dta» de la carpeta de microdatos.
    Caso conocido: Caracteristicas_..._2022.dta no trae noviembre, y en GEIH_2022.dta noviembre viene
    sin P3042; por eso noviembre de 2022 se toma del ZIP mensual del DANE."""
    faltan = sorted(set(range(1, 13)) - set(car["MES"].unique()))
    if not faltan:
        return car
    print(f"[{año}] al archivo de características le faltan los meses {faltan}")
    partes, pendientes, vacios = [car], [], []
    crudas = intermedio("mercado_laboral", "caracteristicas")
    crudas.mkdir(parents=True, exist_ok=True)
    for mes in faltan:
        extra = _caracteristicas_de_zip_mensual(año, mes, columnas)
        copias = [crudas / f"geih_{año}_caracteristicas_mes_{mes}.csv", crudas / f"geih_{año}_caracteristicas_meses_{mes}.csv"]
        copia = next((c for c in copias if c.exists()), None)
        if extra is None and copia is not None:
            extra = pd.read_csv(copia)
            if extra["P3042"].notna().any():
                print(f"[{año}]   mes {mes}: {len(extra):,} personas desde {copia.name}")
            else:  # ya se buscó en GEIH_<año>.dta y ahí el mes viene sin P3042: no se vuelve a recorrer
                extra = None
                vacios.append(mes)
                continue
        if extra is None:
            pendientes.append(mes)
        else:
            partes.append(extra[car.columns])
    completo = RUTA_GEIH / f"GEIH_{año}.dta"
    if pendientes and completo.exists():
        print(f"[{año}]   meses {pendientes}: se buscan en {completo.name} (es grande, puede tardar)")
        with pd.read_stata(completo, iterator=True, convert_categoricals=False) as lector:
            reales = {c.upper(): c for c in lector.variable_labels()}
        if "P3042" in reales and "PERIODO" in reales:
            pedir = [reales[c] for c in columnas + ["PERIODO"] if c in reales]
            trozos = []
            for parte in _iterar_dta(completo, pedir):
                parte.columns = [c.upper() for c in parte.columns]
                parte["MES"] = parte["PERIODO"].astype(str).str.strip().str[4:6].astype(int)
                trozos.append(parte[parte["MES"].isin(pendientes)].drop(columns="PERIODO"))
            extra = pd.concat(trozos, ignore_index=True)
            for c in LLAVE_PERSONA:
                extra[c] = pd.to_numeric(extra[c]).astype("int64")
            for mes in list(pendientes):
                de_mes = extra[extra["MES"] == mes]
                de_mes[car.columns].to_csv(crudas / f"geih_{año}_caracteristicas_mes_{mes}.csv", index=False)
                if de_mes["P3042"].notna().any():
                    partes.append(de_mes[car.columns])
                    pendientes.remove(mes)
                    print(f"[{año}]   mes {mes}: {len(de_mes):,} personas desde {completo.name}")
    pendientes = sorted(pendientes + vacios)
    if pendientes:
        print(f"[{año}] ⚠ sin nivel educativo para los meses {pendientes}. Baja del DANE el ZIP de cada mes "
              f"(«<Mes>_{año}_Marco_2018.act.zip», catálogo de microdatos de la GEIH {año}) y guárdalo en {RUTA_MANUAL}")
    return pd.concat(partes, ignore_index=True)


def _factor_de_zip(año):
    """Factor de expansión departamental bajado a mano del DANE (catálogo de microdatos 789,
    «Factor expansion departamental <año>.zip»), guardado sin descomprimir en
    Data_original/_descargas_manuales/Mercado laboral/. Trae DTA/TOTAL_<aa>.DTA con las mismas
    columnas que TOTAL_<año>.dta de «Modulos GEIH». Se extrae a la carpeta temporal y se lee de ahí."""
    import zipfile
    zips = sorted(RUTA_MANUAL.glob(f"*actor*departamental*{año}*.zip")) if RUTA_MANUAL.exists() else []
    if not zips:
        return None
    with zipfile.ZipFile(zips[-1]) as z:
        miembros = [n for n in z.namelist() if n.lower().endswith(".dta")]
        if not miembros:
            return None
        destino = Path(tempfile.gettempdir()) / f"bolivar_en_cifras_TOTAL_{año}.dta"
        with z.open(miembros[0]) as origen, open(destino, "wb") as salida:
            shutil.copyfileobj(origen, salida)
    print(f"[{año}] factor departamental tomado de {zips[-1].name} ({miembros[0]})")
    return destino


def procesar_año(año):
    carpeta = RUTA_GEIH / f"MODULOS GEIH_{año}"
    rutas = {
        "ocupados": buscar_archivo(carpeta, "Ocupados", año),
        "características": buscar_archivo(carpeta, "Caracteristicas_generales_seguridad_social_en_salud_y_educacion", año),
        "factor departamental": buscar_archivo(carpeta, "TOTAL", año) or _factor_de_zip(año),
    }
    faltan = [k for k, v in rutas.items() if v is None]
    if faltan:
        print(f"[{año}] se salta: falta {', '.join(faltan)} en {carpeta}")
        return None
    print(f"[{año}] leyendo {', '.join(p.name for p in rutas.values())}")
    ocu = leer_modulo(rutas["ocupados"], LLAVE_PERSONA + ["RAMA2D_R4", "INGLABO"])
    car = leer_modulo(rutas["características"], LLAVE_PERSONA + ["P3042"])
    car = completar_meses(car, año, LLAVE_PERSONA + ["P3042"])
    fac = leer_modulo(rutas["factor departamental"], LLAVE_PERSONA + ["DPTO", "FEX_DPTO"])
    meses = sorted(ocu["MES"].unique())
    if meses != list(range(1, 13)):
        print(f"[{año}] se salta: el archivo de ocupados no trae los 12 meses ({meses})")
        return None
    for nombre, d in (("factor", fac), ("características", car)):
        if d.duplicated(LLAVE_UNION).any():
            raise SystemExit(f"[{año}] el archivo de {nombre} tiene personas repetidas")

    m = (ocu.merge(fac.drop(columns="MES"), on=LLAVE_UNION, how="inner")
           .merge(car.drop(columns="MES"), on=LLAVE_UNION, how="left"))
    print(f"[{año}] ocupados con factor departamental: {len(m):,} de {len(ocu):,} "
          f"(los demás son de Bogotá y los departamentos sin factor)")
    m["cod_divipola"] = m["DPTO"].astype(str).str.strip().str.zfill(2)
    m["id_año"] = año

    # Actividad e ingreso
    codigos = pd.to_numeric(m["RAMA2D_R4"], errors="coerce")
    nuevos = sorted(set(codigos.dropna().astype(int)) - set(DIVISIONES))
    if nuevos:
        raise SystemExit(f"[{año}] códigos de actividad sin ID en DIVISIONES: {nuevos}. Agrégalos al final con un ID nuevo.")
    act = m[codigos.notna()].copy()
    act["ACT_id"] = codigos.dropna().astype(int).map(lambda c: DIVISIONES[c][0])
    act["sect_id"] = codigos.dropna().astype(int).map(lambda c: DIVISIONES[c][2])
    act["ing_x_fex"] = pd.to_numeric(act["INGLABO"], errors="coerce").fillna(0) * act["FEX_DPTO"]
    g = act.groupby(["cod_divipola", "id_año", "ACT_id", "sect_id"], as_index=False)[["FEX_DPTO", "ing_x_fex"]].sum()
    fact_act = g.rename(columns={"FEX_DPTO": "OCU_Expandida"})[["cod_divipola", "id_año", "ACT_id", "sect_id", "OCU_Expandida"]]
    g["INGRESO_PROMEDIO"] = g["ing_x_fex"] / g["FEX_DPTO"]
    fact_ing = g[g["FEX_DPTO"] > 0][["cod_divipola", "id_año", "ACT_id", "sect_id", "INGRESO_PROMEDIO"]]

    # Educación
    niveles = pd.to_numeric(m["P3042"], errors="coerce")
    nuevos = sorted(set(niveles.dropna().astype(int)) - set(EDUCACION))
    if nuevos:
        raise SystemExit(f"[{año}] códigos de P3042 sin grupo: {nuevos}")
    sin_nivel = int(niveles.isna().sum())
    if sin_nivel:
        print(f"[{año}] ⚠ {sin_nivel:,} ocupados sin nivel educativo; por mes: "
              f"{m.loc[niveles.isna(), 'MES'].value_counts().sort_index().to_dict()}")
    edu = m[niveles.notna()].copy()
    edu["edu_id"] = niveles.dropna().astype(int).map(EDUCACION).map(EDU_ID)
    fact_edu = (edu.groupby(["cod_divipola", "id_año", "edu_id"], as_index=False)["FEX_DPTO"].sum()
                .rename(columns={"FEX_DPTO": "OCU_Expandida"}))
    return fact_act, fact_ing, fact_edu


def main():
    if not RUTA_GEIH.exists():
        raise SystemExit(f"No encuentro la carpeta de microdatos: {RUTA_GEIH}\n"
                         "Defina RUTA_GEIH con la carpeta local que contiene los módulos anuales.")
    años = sorted(int(p.name[-4:]) for p in RUTA_GEIH.glob("MODULOS GEIH_*") if p.name[-4:].isdigit())
    resultados = [r for año in años if año >= ANIO_INICIO and (r := procesar_año(año)) is not None]
    if not resultados:
        raise SystemExit("Ningún año tiene sus tres archivos completos.")
    fact_act, fact_ing, fact_edu = (pd.concat(partes, ignore_index=True) for partes in zip(*resultados))

    for nombre, df in (("Bloque 2 · actividad", fact_act), ("Bloque 2 · ingreso", fact_ing),
                       ("Bloque 2 · educación", fact_edu)):
        validar_llaves(df, nombre=nombre)

    act_dim = pd.DataFrame(sorted(set((i, n) for i, n, _ in DIVISIONES.values())), columns=["ACT_id", "Nombre división"])
    act_dim = act_dim[["Nombre división", "ACT_id"]]
    sect_dim = pd.DataFrame({"Sector": list(SECTORES.values()), "sect_id": list(SECTORES)})
    edu_dim = pd.DataFrame({"Nivel_Educativo_Agrupado": list(EDU_ID), "edu_id": list(EDU_ID.values())})

    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    for nombre, df in (("fact_ocu_act.csv", fact_act), ("fact_ocu_ing.csv", fact_ing), ("fact_ocu_edu.csv", fact_edu),
                       ("act_mercado.csv", act_dim), ("sect_mercado.csv", sect_dim), ("edu_mercado.csv", edu_dim)):
        df.to_csv(RUTA_SALIDA / nombre, sep=";", decimal=",", index=False)
        print(f"  {nombre}: {len(df)} filas")

    b = fact_edu[fact_edu["cod_divipola"] == "13"].groupby("id_año")["OCU_Expandida"].sum()
    for año, v in b.items():
        print(f"  Bolívar {año}: {v:,.0f} ocupados")
    print(f"Años: {', '.join(map(str, sorted(fact_act['id_año'].unique())))} · Departamentos: {fact_act['cod_divipola'].nunique()}")
    print(f"Guardado en: {RUTA_SALIDA}")
    print("Siguiente paso: python validar_dominio.py Desempleo --traducido")


if __name__ == "__main__":
    main()
