"""
Inflación — arma los archivos que lee Power BI (CSV_Indicadores/Inflación/)
Cuatro bloques de fuentes distintas bajo un mismo nombre:
  · B. Área sembrada  -> fact_asem, tabla_año_asem, tabla_culti_asem, tabla_mun_asem, tabla_dpto_asem
       Fuente: EVA (UPRA), datos.gov.co conjunto uejq-wxrr (lo baja descargar_inflacion.py).
       Comprobado el 6-oct-2026: el original es la EVA fila por fila (un registro por periodo:
       semestre A, semestre B o año, según el cultivo), sin sumar semestres. 2019-2024: 22 010 de
       22 231 filas idénticas; el resto son revisiones de la UPRA (sobre todo algodón y 2024).
  · A′. Abastecimiento SIPSA -> fact_cent_abast
       Fuente: DANE, Series-historicas-abastecimiento-<años>.xlsx, hoja «2. Serie mensual»,
       columna «Cartagena, Bazurto» (toneladas). Comprobado: ene-2017 = 8 565,57452, igual al original.
  · D. IPC por ciudad y división -> fact_IPC_anual, fact_ipcgrupo, tabla_año/mes/ciudad/division_ipcgrupo
       Fuente: DANE, Consulta Dinámica del IPC. **DESCARGA MANUAL** (el sistema bloquea las descargas
       automáticas): ver las fichas en Data_original/_descargas_manuales/Inflación/. Al actualizar el
       tablero, alguien tiene que repetir esas dos descargas a mano antes de correr este script.
  · C. Inventario pecuario -> fact_pecuario, tabla_año_pecuar, tabla_especie, tabla_mun_pec, tabla_dpto_pec
       Fuente: ICA, Censo Pecuario Nacional (lo baja descargar_inflacion.py a _descargas_crudas/ica_censo/).
       Comprobado el 7-oct-2026: bovino, búfalo, caprino, equino y ovino son 100 % iguales al original
       2019-2024. Aves y porcinos: el notebook omitía parte de la suma por un error de escritura
       (celdas 332 y 350: el último sumando quedó en otra línea y Python lo ignora); aquí se usa el
       total completo que publica el ICA (aves: capacidad ocupada + traspatio; porcinos: total cerdos).
  · A. Precios SIPSA -> fact_pprom, tabla_año_pprom, tabla_mes_pprom, tabla_articulo_pprom
       Fuente: DANE, SIPSA, consulta de precios mayoristas (SIPSAV17). **DESCARGA MANUAL**, una por
       año (un periodo largo devuelve vacío): ver la ficha en Data_original/_descargas_manuales/Inflación/.
       Se juntan todos los archivos «…_dane-sipsa-consulta-precios_bazurto-mensual_<año>.xlsx»; si un
       mes aparece en dos, gana el archivo más reciente. Comprobado: aceite girasol ene-2021 =
       8 030 / 7 778 / 8 519, igual al original.

Llaves (modelo de datos común, 7-oct-2026): todos los hechos traen id_año (el año real) y, si son
mensuales, id_mes (1 a 12); los territoriales traen cod_divipola (texto): el municipio en área
sembrada y pecuario, la ciudad del IPC como municipio («Otras áreas urbanas» = 99999). El
abastecimiento y los precios SIPSA son de la plaza de Bazurto: solo llevan año y mes. Ya no se generan
las tablas de año, mes, municipio, departamento ni ciudad (tabla_año_*, tabla_mes_*, tabla_mun_*,
tabla_dpto_*, tabla_ciudad_*): las reemplazan dim_tiempo, dim_mes y dim_territorio.

Los IDs de las tablas auxiliares PROPIAS (cultivo, especie, artículo, división) vienen de
dimensiones_inflacion.py (los del tablero actual); un valor nuevo se agrega al final y se avisa.

Uso:     python inflacion.py       (después de python descargar_inflacion.py)
"""

import io
import re
import unicodedata

import pandas as pd

import dimensiones_inflacion as dim
from config import RUTA_CSV_INDICADORES, RUTA_DATA_ORIGINAL
from dimensiones import cod_territorio, id_mes, validar_llaves

RUTA_CRUDOS = RUTA_DATA_ORIGINAL / "_descargas_crudas"
RUTA_SALIDA = RUTA_CSV_INDICADORES / "Inflación"
MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto",
         "Septiembre", "Octubre", "Noviembre", "Diciembre"]


class Dimension:
    """Tabla auxiliar con IDs fijos: los del tablero y, al final, los valores nuevos."""

    def __init__(self, definicion, nombre):
        self.col_texto, self.col_id, pares = definicion
        self.ids = dict(pares)
        self.nombre = nombre

    def id_de(self, serie):
        for valor in pd.unique(serie):
            if valor not in self.ids and pd.notna(valor):
                self.ids[valor] = max(self.ids.values()) + 1
                print(f"  + {self.nombre}: valor nuevo «{valor}» -> ID {self.ids[valor]}")
        return serie.map(self.ids)

    def tabla(self):
        filas = sorted(self.ids.items(), key=lambda x: x[1])
        return pd.DataFrame({self.col_texto: [t for t, _ in filas], self.col_id: [i for _, i in filas]})


def ultimo_crudo(patron):
    archivos = sorted(RUTA_CRUDOS.glob(patron))
    if not archivos:
        raise FileNotFoundError(f"No hay «{patron}» en {RUTA_CRUDOS}. Corre primero: python descargar_inflacion.py")
    return archivos[-1]


def construir_area_sembrada():
    ruta = RUTA_CRUDOS / "eva_upra_caribe.csv"
    if not ruta.exists():
        raise FileNotFoundError(f"No está {ruta.name}. Corre primero: python descargar_inflacion.py")
    print(f"Leyendo {ruta.name} (EVA, UPRA)…")
    e = pd.read_csv(ruta, dtype=str, encoding="utf-8")

    cultivos = Dimension(dim.CULTIVOS_ASEM, "Cultivo")

    # Modelo común: la EVA ya trae el código DIVIPOLA del municipio (el departamento se deduce de él).
    # Antes el tablero unía por NOMBRE y mezclaba homónimos (Villanueva de Bolívar y de La Guajira).
    fact = pd.DataFrame({
        "id_año": e["a_o"].astype(int),
        "cod_divipola": e["c_digo_dane_municipio"].str.strip().str.zfill(5),
        "Id_Cultivo": cultivos.id_de(e["cultivo"]),
        "Área sembrada (ha)": pd.to_numeric(e["rea_sembrada"], errors="coerce"),
        "Área cosechada (ha)": pd.to_numeric(e["rea_cosechada"], errors="coerce"),
        "Producción (t)": pd.to_numeric(e["producci_n"], errors="coerce"),
        "Rendimiento (t/ha)": pd.to_numeric(e["rendimiento"], errors="coerce"),
        "Grupo cultivo": e["grupo_cultivo"],
    })
    print(f"  Área sembrada: {e['a_o'].min()}-{e['a_o'].max()}, {len(fact)} filas, {e['departamento'].nunique()} departamentos")
    validar_llaves(fact, nombre="Inflación · área sembrada")
    return {"fact_asem.csv": fact, "tabla_culti_asem.csv": cultivos.tabla()}


def construir_abastecimiento():
    ruta = ultimo_crudo("*_dane_sipsa-abastecimiento.xlsx")
    print(f"Leyendo {ruta.name} (hoja «2. Serie mensual»)…")
    a = pd.read_excel(ruta, sheet_name="2. Serie mensual", header=None)
    fila = next(i for i in range(len(a)) if str(a.iat[i, 0]).strip() == "Fecha")
    col = next(j for j in range(a.shape[1]) if str(a.iat[fila, j]).strip() == "Cartagena, Bazurto")
    datos = pd.DataFrame({"Fecha": pd.to_datetime(a.iloc[fila + 1:, 0], errors="coerce"),
                          "Cartagena, Bazurto": pd.to_numeric(a.iloc[fila + 1:, col], errors="coerce")})
    datos = datos.dropna(subset=["Fecha"])
    datos = datos[(datos["Fecha"].dt.year >= 2017) & datos["Cartagena, Bazurto"].notna()]  # el tablero empieza en 2017
    fact = pd.DataFrame({"id_año": datos["Fecha"].dt.year, "id_mes": datos["Fecha"].dt.month,
                         "Cartagena, Bazurto": datos["Cartagena, Bazurto"]})
    validar_llaves(fact, mes="id_mes", territorio=None, nombre="Inflación · abastecimiento")
    ultimo = datos["Fecha"].max()
    print(f"  Abastecimiento Bazurto: ene-2017 a {MESES[ultimo.month - 1].lower()}-{ultimo.year}")
    return {"fact_cent_abast.csv": fact}


RUTA_MANUALES = RUTA_DATA_ORIGINAL / "_descargas_manuales" / "Inflación"


def ultimo_manual(detalle):
    archivos = sorted(RUTA_MANUALES.glob(f"*_dane-ipc-consulta-dinamica_{detalle}.xls*"))
    if not archivos:
        raise FileNotFoundError(f"No está la descarga manual «…_{detalle}» en {RUTA_MANUALES}. "
                                "Hay que bajarla de la Consulta Dinámica del IPC: ver la ficha .md de esa carpeta.")
    return archivos[-1]


def leer_consulta(ruta, columnas):
    """Lee lo exportado por la Consulta Dinámica (es un .xls antiguo aunque diga .xlsx) y
    comprueba que traiga las columnas esperadas, por nombre."""
    d = pd.read_excel(ruta)
    d.columns = d.columns.str.strip()
    faltan = [c for c in columnas if c not in d.columns]
    if faltan:
        raise ValueError(f"{ruta.name} no trae las columnas {faltan}. Revisa los filtros de la descarga (ver la ficha).")
    return d


def construir_ipc():
    ruta_anual, ruta_div = ultimo_manual("ciudad-variacion-anual"), ultimo_manual("ciudad-division")
    print(f"Leyendo {ruta_anual.name} y {ruta_div.name} (descargas manuales)…")
    anual = leer_consulta(ruta_anual, ["Año", "Mes", "Ciudad", "Variación Anual"])[["Año", "Mes", "Ciudad", "Variación Anual"]]
    # Modelo común: id_año, id_mes y cod_divipola (la ciudad del IPC es un municipio; «Otras áreas urbanas» = 99999).
    anual = pd.DataFrame({
        "id_año": anual["Año"].astype(int), "id_mes": id_mes(anual["Mes"].str.strip()),
        "cod_divipola": cod_territorio(anual["Ciudad"].str.strip(), nivel="ciudad_ipc"),
        "Variación Anual": anual["Variación Anual"]})
    validar_llaves(anual, mes="id_mes", nombre="Inflación · IPC anual")

    g = leer_consulta(ruta_div, ["Año", "Mes", "Ciudad", "División", "Variación Anual", "Contribución Anual"])
    partes = g["División"].fillna(" , ").str.rsplit(" - ", n=1, expand=True)  # «04000000 - Alojamiento…»
    g["Código división"], g["División_name"] = partes[0].str.strip(), partes[1].str.strip()

    divisiones = Dimension(dim.DIVISIONES_IPC, "División (IPC)")
    fact = pd.DataFrame({
        "id_año": g["Año"].astype(int), "id_mes": id_mes(g["Mes"].str.strip()),
        "cod_divipola": cod_territorio(g["Ciudad"].str.strip(), nivel="ciudad_ipc"),
        "Id_division": divisiones.id_de(g["División_name"]),
        "Variación Anual": pd.to_numeric(g["Variación Anual"], errors="coerce"),
        "Contribución Anual": pd.to_numeric(g["Contribución Anual"], errors="coerce"),
        "Código división": g["Código división"],
    })
    print(f"  IPC: {g['Año'].min()}-{g['Año'].max()} (último mes: {g[g['Año'] == g['Año'].max()]['Mes'].iloc[-1]}), "
          f"{g['Ciudad'].nunique()} ciudades, {g['División_name'].nunique()} divisiones")
    validar_llaves(fact, mes="id_mes", nombre="Inflación · IPC por división")
    return {"fact_IPC_anual.csv": anual, "fact_ipcgrupo.csv": fact, "tabla_division_ipcgrupo.csv": divisiones.tabla()}


# ---------------------------------------------------------------- C. inventario pecuario (ICA)

DPTOS_PECUARIO = ["Atlántico", "Bolívar", "Cesar", "Córdoba", "La Guajira", "Magdalena", "Sucre",
                  "Archipiélago de San Andrés, Providencia y Santa Catalina"]
# Nombres del ICA que no coinciden con los del tablero (después de quitar tildes y mayúsculas)
ALIAS_MUNICIPIOS_ICA = {"MOMPOS": "SANTA CRUZ DE MOMPOX", "TOLU VIEJO": "SAN JOSE DE TOLUVIEJO"}
TOTAL_ESPECIE = {  # columna del total, ya normalizada (sin tildes, mayúsculas, sin el año al final)
    "Bovino": lambda c: c.startswith("TOTAL BOVINOS"),
    "Búfalo": lambda c: c.startswith("TOTAL BUFAL"),
    "Caprinos": lambda c: c == "TOTAL CAPRINOS",
    "Ovinos": lambda c: c == "TOTAL OVINOS",
    "Equinos": lambda c: c == "TOTAL EQUINOS",
    "Porcino": lambda c: c in ("TOTAL CERDOS", "TOTAL PORCINOS", "TOTAL CERDOS PRODUCCION TECNIFICADA TRASPATIO"),
}


def normalizar(texto):
    texto = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode().upper()
    return " ".join(re.sub(r"[^A-Z0-9 ]", " ", texto).split())


def abrir_excel_ica(ruta):
    """Los archivos de 2019 vienen protegidos con la clave estándar de Excel de solo lectura."""
    datos = ruta.read_bytes()
    if datos[:4] == bytes.fromhex("D0CF11E0"):
        try:
            import msoffcrypto
        except ImportError:
            raise ImportError("Para abrir los archivos de 2019 del ICA falta una herramienta. "
                              "En la terminal escribe una sola vez:  pip install msoffcrypto-tool")
        archivo = msoffcrypto.OfficeFile(io.BytesIO(datos))
        if archivo.is_encrypted():
            archivo.load_key(password="VelvetSweatshop")
            salida = io.BytesIO()
            archivo.decrypt(salida)
            salida.seek(0)
            return salida
    return io.BytesIO(datos)


def leer_tabla_ica(ruta, especies):
    """Devuelve (departamento, municipio, especie, total) de todas las hojas por municipio del archivo."""
    libro = pd.ExcelFile(abrir_excel_ica(ruta))
    partes = []
    for hoja in libro.sheet_names:
        d = pd.read_excel(libro, sheet_name=hoja, header=None)
        fila = next((i for i in range(min(15, len(d))) if "MUNICIPIO" in [normalizar(v) for v in d.iloc[i]]), None)
        if fila is None:
            continue
        columnas = [re.sub(r" ?-? ?20\d\d$", "", normalizar(v)) for v in d.iloc[fila]]
        if "DEPARTAMENTO" not in columnas:
            continue
        datos = d.iloc[fila + 1:].copy()
        datos.columns = columnas
        datos = datos.loc[:, ~datos.columns.duplicated()]
        base = pd.DataFrame({"dep": datos["DEPARTAMENTO"], "mun": datos["MUNICIPIO"]})
        for especie in especies:
            if especie == "Aves":
                # El total ya viene hecho. En 2019 la columna se llama «TOTAL DE AVES …» (con «DE»): antes no
                # se reconocía, se caía a la suma por tipo y esa suma contaba dos veces la capacidad ocupada.
                col_total = next((c for c in ("TOTAL AVES CAPACIDAD OCUPADA MAS AVES TRASPATIO",
                                              "TOTAL DE AVES CAPACIDAD OCUPADA MAS AVES TRASPATIO") if c in datos), None)
                if col_total:
                    total = pd.to_numeric(datos[col_total], errors="coerce")
                else:  # sin columna de total: se suma capacidad ocupada por tipo + traspatio
                    cols = [c for c in datos.columns if ("CAPACIDAD OCUPADA" in c and c != "TOTAL AVES CAPACIDAD OCUPADA")
                            or ("TRASPATIO" in c and "PREDIOS" not in c)]
                    total = sum(pd.to_numeric(datos[c], errors="coerce").fillna(0) for c in cols) if cols else None
            else:
                col = next((c for c in datos.columns if TOTAL_ESPECIE[especie](c)), None)
                total = pd.to_numeric(datos[col], errors="coerce") if col else None
            if total is not None:
                partes.append(base.assign(especie=especie, total=total))
        if partes:
            break  # la primera hoja por municipio basta (algunos archivos la repiten)
    return pd.concat(partes) if partes else pd.DataFrame()


def construir_pecuario():
    carpeta = RUTA_CRUDOS / "ica_censo"
    if not (carpeta / "indice.csv").exists():
        raise FileNotFoundError(f"No está {carpeta / 'indice.csv'}. Corre primero: python descargar_inflacion.py")
    indice = pd.read_csv(carpeta / "indice.csv", encoding="utf-8")
    print(f"Leyendo {len(indice)} tablas del censo pecuario del ICA…")
    filas = []
    for _, r in indice.iterrows():
        t = leer_tabla_ica(carpeta / r["archivo"], str(r["especies"]).split("|"))
        if len(t) == 0:
            print(f"  ⚠ {r['archivo']}: no encontré la tabla por municipio o la columna del total. Revísalo.")
            continue
        filas.append(t.assign(anio=int(r["anio"])))
    t = pd.concat(filas)

    dptos = {normalizar(d): d for d in DPTOS_PECUARIO}
    t["dep_n"] = t["dep"].map(normalizar).map(lambda d: next((v for k, v in dptos.items()
                                                                if d == k or ("SAN ANDRES" in d and "SAN ANDRES" in k)), None))
    t = t[t["dep_n"].notna() & t["total"].notna()]

    def nombre_limpio(m):  # 2019 trae sufijos como «_Bl» o « At» pegados al nombre
        limpio = normalizar(re.sub(r"[ _](SAYP|At|Bl|Ce|Co|LG|Ma|Su)$", "", str(m).strip()).replace("_", " "))
        return ALIAS_MUNICIPIOS_ICA.get(limpio, limpio)

    # Modelo común: el departamento de cada fila decide a qué municipio se refiere el nombre, así los
    # homónimos (Villanueva de Bolívar y de La Guajira) quedan con su propio código DIVIPOLA.
    t["cod_dpto"] = cod_territorio(t["dep_n"], nivel="departamento")
    t["cod_divipola"] = cod_territorio(t["mun"].map(nombre_limpio), nivel="municipio", dpto=t["cod_dpto"])
    t = t.drop_duplicates(["cod_divipola", "especie", "anio"])

    especies = Dimension(dim.ESPECIES_PEC, "Especie")
    total = t["total"].round(6)
    fact = pd.DataFrame({
        "id_año": t["anio"].astype(int), "cod_divipola": t["cod_divipola"], "Id_especie": especies.id_de(t["especie"]),
        "TOTAL": total.astype("Int64") if (total.dropna() % 1 == 0).all() else total,
    })
    validar_llaves(fact, nombre="Inflación · pecuario")
    resumen = t.groupby("especie")["anio"].max().to_dict()
    print(f"  Pecuario: {t['anio'].min()}-{t['anio'].max()}, {len(fact)} filas. Último año por especie: {resumen}")
    return {"fact_pecuario.csv": fact, "tabla_especie.csv": especies.tabla()}


def construir_precios():
    archivos = sorted(RUTA_MANUALES.glob("*_dane-sipsa-consulta-precios_bazurto-mensual*.xls*"))
    partes = []
    for orden_archivo, ruta in enumerate(archivos):
        d = pd.read_excel(ruta)
        if d.empty:
            print(f"  (se omite {ruta.name}: está vacío)")
            continue
        d.columns = d.columns.str.strip().str.upper()
        faltan = [c for c in ["FECHA", "FUENTE", "ARTICULO", "PROMEDIO", "MINIMO", "MAXIMO"] if c not in d.columns]
        if faltan:
            raise ValueError(f"{ruta.name} no trae {faltan}. Revisa la descarga (ver la ficha).")
        partes.append(d.assign(_orden=orden_archivo))
    if not partes:
        raise FileNotFoundError(f"No hay descargas de precios SIPSA en {RUTA_MANUALES}. Ver la ficha .md de esa carpeta.")
    p = pd.concat(partes)
    p = p[p["FUENTE"].str.strip() == "Cartagena, Bazurto"]
    p = p.sort_values("_orden").drop_duplicates(["FECHA", "ARTICULO"], keep="last")   # gana la descarga más reciente
    fecha = pd.to_datetime(p["FECHA"].astype(str).str[:7], format="%Y-%m")
    p = p.assign(_fecha=fecha).sort_values(["_fecha", "ARTICULO"])
    print(f"Leyendo {len(partes)} descargas de precios SIPSA: {p['_fecha'].min():%Y-%m} a {p['_fecha'].max():%Y-%m}, {p['ARTICULO'].nunique()} artículos")

    articulos = Dimension(dim.ARTICULOS_PPROM, "Artículo")
    fact = pd.DataFrame({
        "id_mes": p["_fecha"].dt.month,
        "id_año": p["_fecha"].dt.year,
        "Id_Articulo": articulos.id_de(p["ARTICULO"].str.strip()),
        "PROMEDIO": pd.to_numeric(p["PROMEDIO"]), "MINIMO": pd.to_numeric(p["MINIMO"]), "MAXIMO": pd.to_numeric(p["MAXIMO"]),
    })
    validar_llaves(fact, mes="id_mes", territorio=None, nombre="Inflación · precios SIPSA")
    return {"fact_pprom.csv": fact, "tabla_articulo_pprom.csv": articulos.tabla()}


def guardar(tablas):
    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    # Ya no se generan: las reemplazan dim_tiempo, dim_mes y dim_territorio.
    for obsoleto in ("tabla_año_asem.csv", "tabla_mun_asem.csv", "tabla_dpto_asem.csv",
                     "tabla_año_pecuar.csv", "tabla_mun_pec.csv", "tabla_dpto_pec.csv",
                     "tabla_año_pprom.csv", "tabla_mes_pprom.csv",
                     "tabla_año_ipcgrupo.csv", "tabla_mes_ipcgrupo.csv", "tabla_ciudad_ipcgrupo.csv"):
        (RUTA_SALIDA / obsoleto).unlink(missing_ok=True)
    for nombre, df in tablas.items():
        df.to_csv(RUTA_SALIDA / nombre, sep=";", decimal=",", index=False)
        print(f"  {nombre:28} {len(df):6} filas")


def revisar_herramientas():
    """Los archivos del IPC, del SIPSA y algunos del ICA son Excel antiguos (.xls): hacen falta dos
    herramientas que Anaconda no siempre trae. Se instalan una sola vez."""
    faltan = []
    for modulo, paquete in [("xlrd", "xlrd"), ("msoffcrypto", "msoffcrypto-tool")]:
        try:
            __import__(modulo)
        except ImportError:
            faltan.append(paquete)
    if faltan:
        raise SystemExit("Faltan herramientas para leer los Excel antiguos. En la terminal escribe una sola vez:\n"
                         f"    & \"$env:USERPROFILE\\anaconda3\\python.exe\" -m pip install {' '.join(faltan)}\n"
                         "y vuelve a correr este programa.")


def main():
    revisar_herramientas()
    guardar(construir_area_sembrada())
    guardar(construir_precios())
    guardar(construir_abastecimiento())
    guardar(construir_ipc())
    guardar(construir_pecuario())
    print(f"Guardado en: {RUTA_SALIDA}\nSiguiente paso: python validar_dominio.py Inflación")


if __name__ == "__main__":
    main()
