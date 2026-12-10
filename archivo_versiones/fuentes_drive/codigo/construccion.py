"""
Construcción — arma los archivos que lee Power BI
Cuatro bloques: ELIC (licencias), cemento gris, ICOCED y CEED (censo de edificaciones).

Fuente ELIC: DANE, «Series históricas por municipios» (anex-ELIC-SerieTipoBaseMun-<mes><año>.xlsx,
lo baja descargar_construccion.py). Hoja «elic»: una fila por combinación de año, mes,
municipio, destino, estrato, modalidad, VIS… con área, unidades y licencias ya sumadas por el DANE.
Los códigos (destino=1, estrato=3…) se traducen con la hoja «guía» del mismo anexo.

Comprobado el 5-oct-2026 (ver Asistente/entregas/Construccion_bitacora.md): con la publicación
jul2026, 2013-2024 dan exactamente las mismas filas, áreas, unidades y licencias que el original.

Fuente cemento: DANE, Estadística de Cemento Gris (anex-ECG-<mes><año>.xlsx), hoja «Anexo 6»
(serie tipo base de despachos por tipo de empaque y departamento). Comprobado el 5-oct-2026: con la
publicación ago2026, 2013-2024 dan los mismos valores del original (Antioquia ene-2013 granel =
23 477,14), salvo Bolívar mar-2024, que el DANE revisó (era cifra provisional).

Fuente ICOCED: DANE, anex-ICOCED-<mes><año>.xlsx. Comprobado el 6-oct-2026 con ago2026:
  · icoced.csv  <- «Anexo 1» (número índice del total y de los 19 dominios geográficos).
  · ICOCED_.xlsx <- «Anexo 7.2» (índice por dominio, grupo de costos e insumo). Es el que de
    verdad lee la página de ICOCED en Power BI. 2023-2025: los 63 612 valores de índice y
    variación anual son idénticos al original.

Fuente CEED: DANE, microdatos del Censo de Edificaciones, catálogo 873
  (https://microdatos.dane.gov.co/index.php/catalog/873/get-microdata). DESCARGA MANUAL (la página
  pide captcha): ver la ficha en Data_original/_descargas_manuales/Construcción/. Cada ZIP trae la
  serie completa desde 2007, así que solo se usa el más reciente. La primera vez se recorta Bolívar
  a Data_original/_descargas_crudas/ceed_bolivar.csv (≈ 15 s) y las siguientes se lee ese recorte.
  Como el original, se toma el IV trimestre de cada año (la foto de cierre del año).
  Comprobado el 6-oct-2026 con II-trim-2026: 2013-2024 coincide en el 94 % de las filas; la
  diferencia se concentra en el estrato de 2018 (ver bitácora).

Qué reemplaza del notebook original: celdas 503-546 (ELIC) y 551-555 (cemento), y los archivos
ELIC.xlsx y Despachos de Cemento Gris.xlsx armados a mano.

Llaves (modelo de datos común, 7-oct-2026): fact_elic y fact_ceed traen id_año (el año real) y
cod_divipola (texto, 5 dígitos); despacho_cemento trae id_año, id_mes y cod_divipola (departamento;
«Resto» = agregado 99998); icoced.csv e ICOCED_.xlsx traen id_año e id_mes y conservan su dominio
geográfico como texto (no son municipios). Ya no se generan tabla_año, aux_municipio,
tabla_año_ceed ni tabl_mun_ceed: las reemplazan dim_tiempo y dim_territorio.

Uso:     python construccion.py      (después de python descargar_construccion.py)
Salidas: CSV_Indicadores/Construcción/ fact_elic, tabla_destino, tabla_estrato, tabla_modalidad,
         tabla_visnovis, fact_ceed, … (.csv, sep=";", decimal=",")
"""

import pandas as pd

from config import RUTA_CSV_INDICADORES, RUTA_DATA_ORIGINAL
from dimensiones import cod_territorio, id_mes, validar_llaves

RUTA_CRUDOS = RUTA_DATA_ORIGINAL / "_descargas_crudas"
RUTA_SALIDA = RUTA_CSV_INDICADORES / "Construcción"

COD_BOLIVAR = "13"
ANIO_INICIAL_ELIC = 2013  # el tablero empieza en 2013 (el anexo trae desde 2005, con menos municipios)
ANIO_INICIAL_CEMENTO = 2013  # el tablero empieza en 2013 (el anexo trae desde abril de 2009)
ANIO_INICIAL_ICOCED_INSUMOS = 2023  # ICOCED_.xlsx original empieza en 2023 (en 2022 no hay variación anual)
ANIO_INICIAL_CEED = 2013
TRIMESTRE_CEED = "4"
RUTA_MANUALES = RUTA_DATA_ORIGINAL / "_descargas_manuales" / "Construcción"
COLUMNAS_CEED = ["NOFORMULAR", "DPTO_MPIO", "ANO_CENSO", "TRIMESTRE", "DESTINO2", "ESTADO_ACT",
                 "MOVIMIENTO", "ESTRATO", "NUMUNIDEST", "AREATOTCO2"]
# Código del microdato -> (texto del tablero, ID del tablero). Las tablas del CEED conservan TODAS
# las filas del original (aunque una categoría ya no aparezca), para no romper nada en Power BI.
CEED_DESTINOS = {"1": ("Apartamentos", 1), "5": ("Bodegas", 2), "4": ("Casas", 3), "3": ("Comercio", 4),
                 "-": ("No Comercializables", 5),  # así lo escribía el original solo en 2024; se conserva la fila
                 "6": ("No comercializables", 6), "2": ("Oficinas", 7)}
CEED_ESTRATOS = {**{str(n): (f"Estrato {n}", n) for n in range(1, 7)}, "": ("No registrado", 7)}
CEED_ESTADOS = {"3": ("Culminada completa", 1), "5": ("Culminada incompleta", 2), "2": ("Paralizada completa", 3),
                "4": ("Paralizada incompleta", 4), "1": ("Proceso", 5), "7": ("Suspendida", 6)}
CEED_MOVIMIENTOS = {"A": ("Ampliación cobertura", 1), "C": ("Continúa", 2), "T": ("Culmina", 3), "I": ("Inactiva", 4),
                    "N": ("Nueva", 5), "R": ("Reinicia", 6), "S": ("Suspende", 7)}
# «F» aparece en el microdato pero no está en la lista publicada; el original lo dejaba en blanco y aquí también.

MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto",
         "Septiembre", "Octubre", "Noviembre", "Diciembre"]
# Nombres del tablero para los dominios que el DANE escribe distinto en el Anexo 1
CIUDADES_TABLERO = {"Valle del Aburra*": "Valle del Aburrá*", "Bogotá_Cundinamarca AR*": "Bogotá Cundinamarca AR*"}

# ---- Dimensiones del tablero: texto e ID tal como están en CSV_Indicadores_ORIGINAL.
# Regla 5: los IDs no se reordenan. Una categoría nueva se agrega al final con el siguiente ID.
# Código del anexo (hoja «guía») -> (texto del tablero, ID del tablero)
DESTINOS = {"9": ("Administración pública", 1), "6": ("Alojamiento", 2), "4": ("Bodega", 3),
            "5": ("Comercio", 4), "7": ("Educación", 5), "2": ("Industria", 6), "3": ("Oficina", 7),
            "12": ("Otros", 8), "10": ("Religioso", 9), "8": ("Salud-asistencial", 10),
            "11": ("Social-recreacional", 11), "1": ("Vivienda", 12)}
ESTRATOS = {str(n): (f"Estrato {n}", n + 1) for n in range(7)}  # 0 = «No aplica» en la guía; el tablero lo llama «Estrato 0»
MODALIDADES = {"2": ("Ampliación", 1), "1": ("Nueva", 2)}
VIS = {"2": ("No VIS", 1), "0": ("No aplica", 2), "3": ("VIP", 3), "1": ("VIS (no incluye VIP)", 4)}


def ultimo_crudo(nombre):
    """El archivo más reciente que dejó descargar_construccion.py (empieza por año-mes)."""
    archivos = sorted(RUTA_CRUDOS.glob(f"*_dane_{nombre}.xlsx"))
    if not archivos:
        raise FileNotFoundError(f"No hay anexo «{nombre}» en {RUTA_CRUDOS}. Corre primero: python descargar_construccion.py")
    return archivos[-1]


def traducir(serie, diccionario, nombre_dimension):
    """Convierte códigos del DANE en (texto, ID) del tablero. Un código nuevo se agrega al final."""
    for codigo in sorted(set(serie) - set(diccionario)):
        nuevo_id = max(i for _, i in diccionario.values()) + 1
        diccionario[codigo] = (f"{nombre_dimension} código {codigo}", nuevo_id)
        print(f"  ⚠ {nombre_dimension}: código nuevo «{codigo}» -> ID {nuevo_id}. Pon el nombre correcto (hoja «guía») y avísale a Marcela.")
    return serie.map(lambda c: diccionario[c][1]), diccionario


def tabla_dimension(diccionario, usados, columna_texto, columna_id):
    """Tabla auxiliar con las categorías que sí aparecen, ordenada por ID (como el original)."""
    filas = sorted((i, t) for t, i in diccionario.values() if i in set(usados))
    return pd.DataFrame({columna_texto: [t for _, t in filas], columna_id: [i for i, _ in filas]})


def construir_elic(ruta):
    print(f"Leyendo {ruta.name} (hoja «elic», ~340 mil filas: tarda cerca de un minuto)…")
    e = pd.read_excel(ruta, sheet_name="elic", dtype=str)
    e = e[(e["cod_depto"] == COD_BOLIVAR) & (e["año"].astype(int) >= ANIO_INICIAL_ELIC)].copy()

    # Llaves del modelo común: el municipio ya viene como código DIVIPOLA (cod_depto + cod_muni) y
    # el año es el año real. Ya no hay IDs de municipio ni de año propios del tema.
    fact = pd.DataFrame({
        "id_año": e["año"].astype(int),
        "cod_divipola": e["cod_depto"] + e["cod_muni"],
    })
    fact["ID_Destino"], destinos = traducir(e["destino"], dict(DESTINOS), "Destino")
    fact["ID_Estrato"], estratos = traducir(e["estrato"], dict(ESTRATOS), "Estrato")
    fact["ID_Modalidad"], modalidades = traducir(e["modalidad"], dict(MODALIDADES), "Modalidad")
    fact["ID_VisNoVis"], vis = traducir(e["VIS_NVIS"], dict(VIS), "VIS")
    fact["Área en m2"] = pd.to_numeric(e["area"])
    fact["Unidades aprobadas para vivienda"] = pd.to_numeric(e["unidades"])
    fact["Licencias aprobadas"] = pd.to_numeric(e["licencias"])

    tablas = {
        "fact_elic.csv": fact,
        "tabla_destino.csv": tabla_dimension(destinos, fact["ID_Destino"], "Destino", "ID_Destino"),
        "tabla_estrato.csv": tabla_dimension(estratos, fact["ID_Estrato"], "Estrato", "ID_Estrato"),
        "tabla_modalidad.csv": tabla_dimension(modalidades, fact["ID_Modalidad"], "Modalidad de Construcción", "ID_Modalidad"),
        "tabla_visnovis.csv": tabla_dimension(vis, fact["ID_VisNoVis"], "Vis o No Vis", "ID_VisNoVis"),
    }
    validar_llaves(fact, nombre="Construcción · ELIC")
    ultimo = e[e["año"] == e["año"].max()]["mes"].max()
    print(f"  ELIC: Bolívar {e['año'].min()}-{e['año'].max()} (último mes con datos: {ultimo}/{e['año'].max()})")
    return tablas


def construir_cemento(ruta):
    """Anexo 6: Año | Mes | Departamento | Granel | Empacado | Total. El tablero usa Año, Departamento y Granel.
    El encabezado y el final de la tabla se encuentran por contenido (no se cortan N filas fijas)."""
    print(f"Leyendo {ruta.name} (hoja «Anexo 6»)…")
    c = pd.read_excel(ruta, sheet_name="Anexo 6", header=None)
    fila = next(i for i in range(len(c)) if str(c.iat[i, 0]).strip() == "Año")
    col_granel = next(j for j in range(c.shape[1]) if str(c.iat[fila + 1, j]).strip() == "Granel")
    datos = c.iloc[fila + 2:, [0, 1, 2, col_granel]]
    datos.columns = ["Año", "Mes", "Departamento", "Granel"]
    datos = datos[pd.to_numeric(datos["Año"], errors="coerce").notna()].copy()  # fuera las notas del pie
    datos["Año"] = datos["Año"].astype(int)
    datos["Departamento"] = datos["Departamento"].astype(str).str.strip()
    datos["Granel"] = pd.to_numeric(datos["Granel"])
    datos = datos[datos["Año"] >= ANIO_INICIAL_CEMENTO]
    ultimo_mes = c.iat[datos.index[-1], 1]
    print(f"  Cemento: {datos['Año'].min()}-{datos['Año'].max()} (último mes: {ultimo_mes} {datos['Año'].max()}), {datos['Departamento'].nunique()} departamentos")
    # Modelo común: cod_divipola (departamento; «Resto» = agregado 99998), id_año e id_mes.
    # El archivo original no traía el mes; se agrega porque cada fila es un mes.
    datos = pd.DataFrame({
        "id_año": datos["Año"],
        "id_mes": id_mes(datos["Mes"].astype(str).str.strip()),
        "cod_divipola": cod_territorio(datos["Departamento"], nivel="departamento"),
        "Granel": datos["Granel"],
    })
    validar_llaves(datos, mes="id_mes", nombre="Construcción · cemento")
    return {"despacho_cemento.csv": datos}


def construir_icoced(ruta):
    print(f"Leyendo {ruta.name} (hojas «Anexo 1» y «Anexo 7.2»)…")
    tablas = {}

    # --- Anexo 1 -> icoced.csv. Columnas: Año | Mes | Total (índice, var…) | dominio 1 (índice, var…) | …
    a = pd.read_excel(ruta, sheet_name="Anexo 1", header=None)
    fila = next(i for i in range(len(a)) if str(a.iat[i, 0]).strip() == "Año")
    columnas = {next(j for j in range(a.shape[1]) if str(a.iat[fila, j]).strip() == "Total"): "Total"}
    for j in range(a.shape[1]):
        nombre = a.iat[fila + 1, j]
        if isinstance(nombre, str) and nombre.strip():
            columnas[j] = CIUDADES_TABLERO.get(nombre.strip(), nombre.strip())
    periodos, anio = [], None
    for i in range(fila + 2, len(a)):
        if str(a.iat[i, 0]).strip()[:4].isdigit():
            anio = int(str(a.iat[i, 0]).strip()[:4])
        if str(a.iat[i, 1]).strip() in MESES and anio:
            periodos.append((i, anio, str(a.iat[i, 1]).strip()))
    filas = [{"Año": an, "Mes": mes, "Ciudad": ciudad, "Número índice": pd.to_numeric(a.iat[i, j], errors="coerce"),
              "mes_numero": MESES.index(mes) + 1, "fecha": f"{an}-{MESES.index(mes) + 1:02d}"}
             for j, ciudad in sorted(columnas.items(), key=lambda x: (x[1] == "Total", x[0]))  # dominios y al final Total, como el original
             for i, an, mes in periodos]
    # Modelo común: id_año e id_mes reemplazan a Año, Mes y mes_numero. «Ciudad» se queda como texto:
    # son dominios del DANE (áreas metropolitanas y urbanas, «AM»/«AU»/«AR»), no municipios con DIVIPOLA.
    icoced = pd.DataFrame(filas)
    icoced = icoced.rename(columns={"Año": "id_año", "mes_numero": "id_mes"})[["id_año", "id_mes", "Ciudad", "Número índice", "fecha"]]
    validar_llaves(icoced, mes="id_mes", territorio=None, nombre="Construcción · ICOCED")
    tablas["icoced.csv"] = icoced

    # --- Anexo 7.2 -> ICOCED_.xlsx. Los meses van a lo ancho: una fila de años, una de meses y,
    # por cada mes, 4 columnas (índice, var. mensual, año corrido, anual).
    b = pd.read_excel(ruta, sheet_name="Anexo 7.2", header=None, dtype=object)
    fila = next(i for i in range(len(b)) if str(b.iat[i, 0]).strip().startswith("Código Dominio"))
    bloques, anio = [], None
    for j in range(b.shape[1]):
        if str(b.iat[fila - 2, j]).strip()[:4].isdigit():
            anio = int(str(b.iat[fila - 2, j]).strip()[:4])
        if str(b.iat[fila - 1, j]).strip() in MESES:
            bloques.append((j, str(b.iat[fila - 1, j]).strip(), anio))
    registros = []
    f = fila + 2
    while f < len(b) and pd.notna(b.iat[f, 1]) and str(b.iat[f, 1]).strip():
        base = [b.iat[f, c] for c in range(5)]
        registros += [base + [b.iat[f, j], b.iat[f, j + 3], mes, an] for j, mes, an in bloques if an >= ANIO_INICIAL_ICOCED_INSUMOS]
        f += 1
    ins = pd.DataFrame(registros, columns=["Código Dominio Geográfico", "Nombre Dominio Geográfico", "Grupos de costos",
                                           "Grupos de insumos", "Peso del insumo por dominio geográfico %", "Número índice",
                                           "Anual", "MES", "AÑO"])
    ins["Código Dominio Geográfico"] = ins["Código Dominio Geográfico"].astype(int)
    for c in ["Peso del insumo por dominio geográfico %", "Número índice", "Anual"]:
        ins[c] = pd.to_numeric(ins[c], errors="coerce")
    ins = ins.sort_values(["AÑO"], kind="stable")  # el original va año por año (todas las filas de 2023, luego 2024…)
    ins = pd.concat([g for _, g in ins.groupby(["AÑO", ins["MES"].map(MESES.index)], sort=True)])
    ins["id_mes"] = id_mes(ins["MES"])
    ins = ins.rename(columns={"AÑO": "id_año"}).drop(columns="MES")
    ins = ins[["Código Dominio Geográfico", "Nombre Dominio Geográfico", "Grupos de costos", "Grupos de insumos",
               "Peso del insumo por dominio geográfico %", "Número índice", "Anual", "id_mes", "id_año"]]
    validar_llaves(ins, mes="id_mes", territorio=None, nombre="Construcción · ICOCED por insumo")
    tablas["ICOCED_.xlsx"] = ins

    ultimo = periodos[-1]
    print(f"  ICOCED: índice por dominio {periodos[0][1]}-{ultimo[1]} (hasta {ultimo[2]}); por insumo desde {ANIO_INICIAL_ICOCED_INSUMOS}")
    return tablas


def recorte_ceed():
    """Devuelve el recorte de Bolívar; si hay un ZIP más nuevo que el recorte, lo vuelve a hacer."""
    import zipfile
    zips = sorted(RUTA_MANUALES.glob("*ceed*.zip"))
    if not zips:
        raise FileNotFoundError(f"No hay ZIP del CEED en {RUTA_MANUALES}. Es descarga manual: ver 05_DESCARGAS_MANUALES.md")
    zip_ceed, recorte = zips[-1], RUTA_CRUDOS / "ceed_bolivar.csv"
    if not recorte.exists() or recorte.stat().st_mtime < zip_ceed.stat().st_mtime:
        print(f"Recortando Bolívar de {zip_ceed.name} (≈ 3 millones de filas, unos segundos)…")
        with zipfile.ZipFile(zip_ceed) as z:
            nombre = next(n for n in z.namelist() if n.lower().endswith(".csv"))
            with z.open(nombre) as f:
                partes = [p[p["DPTO_MPIO"].str.startswith("13")]
                          for p in pd.read_csv(f, usecols=COLUMNAS_CEED, dtype=str, chunksize=500_000)]
        pd.concat(partes).to_csv(recorte, index=False)
    return pd.read_csv(recorte, dtype=str, keep_default_na=False), zip_ceed.name


def construir_ceed():
    c, origen = recorte_ceed()
    print(f"Leyendo CEED ({origen}), IV trimestre de cada año desde {ANIO_INICIAL_CEED}…")
    c = c[(c["TRIMESTRE"] == TRIMESTRE_CEED) & (c["ANO_CENSO"].astype(int) >= ANIO_INICIAL_CEED)].copy()

    anios = sorted(c["ANO_CENSO"].astype(int).unique())

    def ids(columna, diccionario, nombre, en_blanco_si_falta=False):
        nuevos = sorted(set(c[columna]) - set(diccionario))
        for codigo in nuevos:
            if en_blanco_si_falta:
                print(f"  ⚠ {nombre}: código «{codigo}» sin nombre publicado -> se deja en blanco ({(c[columna] == codigo).sum()} filas).")
            else:
                nuevo_id = max(i for _, i in diccionario.values()) + 1
                diccionario[codigo] = (f"{nombre} código {codigo}", nuevo_id)
                print(f"  ⚠ {nombre}: código nuevo «{codigo}» -> ID {nuevo_id}. Pon el nombre correcto y avísale a Marcela.")
        return c[columna].map(lambda x: diccionario[x][1] if x in diccionario else None), diccionario

    # Llaves del modelo común: el microdato ya trae el código DIVIPOLA del municipio (DPTO_MPIO).
    fact = pd.DataFrame({"id_año": c["ANO_CENSO"].astype(int), "cod_divipola": c["DPTO_MPIO"].str.zfill(5)})
    fact["ID_Destino"], destinos = ids("DESTINO2", dict(CEED_DESTINOS), "Destino")
    fact["ID_ESTRATO"], estratos = ids("ESTRATO", dict(CEED_ESTRATOS), "Estrato")
    fact["ID_Estado"], estados = ids("ESTADO_ACT", dict(CEED_ESTADOS), "Estado de la obra")
    fact["ID_Movimiento"], movimientos = ids("MOVIMIENTO", dict(CEED_MOVIMIENTOS), "Cambio de estado", en_blanco_si_falta=True)
    fact["ID_Movimiento"] = fact["ID_Movimiento"].astype(float)  # el original lo trae decimal (2,0) por los vacíos
    fact["No FORMULARIO"] = c["NOFORMULAR"].astype(int)
    fact["NÚMERO DE UNIDADES DEL DESTINO"] = pd.to_numeric(c["NUMUNIDEST"])
    fact["ÁREA TOTAL CONSTRUÍDA DEL DESTINO"] = pd.to_numeric(c["AREATOTCO2"]).astype(float)

    def tabla(diccionario, col_texto, col_id):
        filas = sorted({(i, t) for t, i in diccionario.values()})
        return pd.DataFrame({col_texto: [t for _, t in filas], col_id: [i for i, _ in filas]})

    validar_llaves(fact, nombre="Construcción · CEED")
    print(f"  CEED: {min(anios)}-{max(anios)}, {len(fact)} filas")
    return {
        "fact_ceed.csv": fact,
        "tabla_destino_ceed.csv": tabla(destinos, "DESTINO", "ID_Destino"),
        "tabla_estrato_ceed.csv": tabla(estratos, "ESTRATO", "ID_ESTRATO"),
        "tabla_estado_ceed.csv": tabla(estados, "ESTADO DE LA OBRA", "ID_Estado"),
        "tabla_cambioest_ceed.csv": tabla(movimientos, "CAMBIO DE ESTADO", "ID_Movimiento"),
    }


def guardar(tablas):
    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    # Ya no se generan: las reemplazan dim_tiempo y dim_territorio.
    for obsoleto in ("tabla_año.csv", "aux_municipio.csv", "tabla_año_ceed.csv", "tabl_mun_ceed.csv"):
        (RUTA_SALIDA / obsoleto).unlink(missing_ok=True)
    for nombre, df in tablas.items():
        if nombre.endswith(".xlsx"):
            df.to_excel(RUTA_SALIDA / nombre, index=False)  # el tablero lo lee como Excel
        else:
            df.to_csv(RUTA_SALIDA / nombre, sep=";", decimal=",", index=False)
        print(f"  {nombre:24} {len(df):6} filas")


def main():
    guardar(construir_elic(ultimo_crudo("elic")))
    guardar(construir_cemento(ultimo_crudo("cemento")))
    guardar(construir_icoced(ultimo_crudo("icoced")))
    guardar(construir_ceed())
    print(f"Guardado en: {RUTA_SALIDA}\nSiguiente paso: python validar_dominio.py Construcción")


if __name__ == "__main__":
    main()
