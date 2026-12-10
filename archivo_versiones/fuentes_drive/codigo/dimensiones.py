"""
Tablas maestras del modelo de datos — tiempo, mes y territorio
Un solo juego de dimensiones para TODOS los temas del tablero (ver el artefacto
de arquitectura y `Asistente/ENCARGO_6_MODELO_Y_PROXIMOS_TEMAS.md`). Cada tabla
de hechos se conecta a estas tablas por tres llaves con el mismo nombre en todo
el proyecto:

    id_año        entero, ES el año (2024 = 2024, no un contador)
    id_mes        entero 1..12 (solo temas mensuales)
    cod_divipola  texto: "00" país, 2 dígitos departamento, 5 dígitos municipio

Salidas (CSV_Indicadores/_dimensiones/, sep=";", UTF-8):
    dim_tiempo.csv      id_año, año (texto, para que Power BI no lo sume)
    dim_mes.csv         id_mes, mes, mes_corto, trimestre
    dim_territorio.csv  cod_divipola, nombre, nivel, cod_dpto, departamento,
                        region, es_caribe, es_bolivar, es_ciudad_ipc

Decisiones de Marcela (7 oct 2026):
- Años 2005-2030 fijos. Para pasar de 2030, cambiar AÑO_FIN y volver a correr.
- Una sola tabla de territorio, con indicadores en vez de una tabla por grupo.
- Las ciudades del IPC son municipios (misma tabla) con es_ciudad_ipc = 1.
- Región Caribe = Atlántico, Bolívar, Cesar, Córdoba, La Guajira, Magdalena,
  Sucre y San Andrés (8 departamentos). es_caribe también vale 1 en sus municipios.
- es_bolivar vale 1 en el departamento de Bolívar y en sus 46 municipios.

Fuente del territorio: DIVIPOLA del DANE publicada en datos.gov.co (dataset
gdxc-w37w, 1.122 municipios + áreas no municipalizadas), guardada en
Data_original/_descargas_crudas/divipola/. Los nombres de los 46 municipios de
Bolívar vienen de dim_municipios.py (se verifica que los códigos coincidan).

Uso en los scripts de cada tema:
    from dimensiones import cod_territorio, id_mes, validar_llaves, CARIBE
    hechos["cod_divipola"] = cod_territorio(hechos["DEPARTAMENTO"], nivel="departamento")
    hechos["cod_divipola"] = cod_territorio(hechos["MUNICIPIO"], nivel="municipio", dpto="13")
    hechos["id_mes"] = id_mes(hechos["MES"])
    validar_llaves(hechos, nombre="Industria")

Regenerar las tablas:  python dimensiones.py   (agrega --refrescar para volver
a bajar la DIVIPOLA)
"""

import json
import re
import sys
import unicodedata
from functools import lru_cache

import pandas as pd

from config import RUTA_CSV_INDICADORES, RUTA_DATA_ORIGINAL
from dim_municipios import ALIAS_MUNICIPIOS, MUNICIPIOS_BOLIVAR

AÑO_INICIO, AÑO_FIN = 2005, 2030

RUTA_SALIDA = RUTA_CSV_INDICADORES / "_dimensiones"
RUTA_DIVIPOLA = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "divipola" / "divipola_socrata.json"
URL_DIVIPOLA = "https://www.datos.gov.co/resource/gdxc-w37w.json?$limit=2000"

COD_PAIS = "00"
COD_OTRAS_AREAS_URBANAS = "99999"
# Agregado del cemento gris (DANE, Anexo 6, nota 2): Amazonas, Arauca, Caquetá, Cauca, Chocó,
# Córdoba, Guainía, Guaviare, La Guajira, Putumayo, Risaralda, San Andrés, Vaupés y Vichada.
COD_RESTO_DEPARTAMENTOS = "99998"
CARIBE = ("08", "13", "20", "23", "44", "47", "70", "88")
COD_BOLIVAR = "13"

# Regiones naturales (convención geográfica de uso común; se puede ajustar aquí).
REGIONES = {
    **dict.fromkeys(CARIBE, "Caribe"),
    **dict.fromkeys(["05", "11", "15", "17", "25", "41", "54", "63", "66", "68", "73"], "Andina"),
    **dict.fromkeys(["19", "27", "52", "76"], "Pacífica"),
    **dict.fromkeys(["50", "81", "85", "99"], "Orinoquía"),
    **dict.fromkeys(["18", "86", "91", "94", "95", "97"], "Amazonía"),
}

# Ciudades de la serie de IPC que usa el tablero (tabla_ciudad_ipcgrupo.csv):
# 22 ciudades + "Otras áreas urbanas". Código DIVIPOLA del municipio.
CIUDADES_IPC = {
    "Barranquilla": "08001", "Medellín": "05001", "Cali": "76001", "Ibagué": "73001",
    "Sincelejo": "70001", "Bucaramanga": "68001", "Pereira": "66001", "Armenia": "63001",
    "Cúcuta": "54001", "Pasto": "52001", "Villavicencio": "50001", "Santa Marta": "47001",
    "Riohacha": "44001", "Neiva": "41001", "Montería": "23001", "Valledupar": "20001",
    "Popayán": "19001", "Florencia": "18001", "Manizales": "17001", "Tunja": "15001",
    "Cartagena de Indias": "13001", "Bogotá, D.C.": "11001",
}

MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto",
         "Septiembre", "Octubre", "Noviembre", "Diciembre"]


def _clave(texto):
    """Nombre -> clave comparable: sin tildes, mayúsculas, sin puntuación."""
    t = unicodedata.normalize("NFD", str(texto))
    t = "".join(c for c in t if unicodedata.category(c) != "Mn").upper()
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9]+", " ", t)).strip()


# Variantes de escritura vistas en las fuentes del tablero -> código.
_ALIAS_NACIONAL = ["COLOMBIA", "TOTAL NACIONAL", "NACIONAL", "TOTAL PAIS", "TOTAL"]
_ALIAS_DPTO = {
    "BOGOTA": "11", "BOGOTA D C": "11", "BOGOTA DC": "11", "BOGOTA DISTRITO CAPITAL": "11",
    "SAN ANDRES": "88", "SAN ANDRES Y PROVIDENCIA": "88",
    "SAN ANDRES PROVIDENCIA Y SANTA CATALINA": "88",
    "ARCH SAN ANDRES Y PROVIDENCIA": "88",
    "ARCHIPIELAGO DE SAN ANDRES PROVIDENCIA Y SANTA CATALINA": "88",
    "SAN ANDRES PROVIDENCIA Y SANTA CATALINA ARCHIPIELAGO": "88",
    "ARCHIPIELAGO DE SAN ANDRES Y PROVIDENCIA": "88",
    "ARCHIPIELAGO DE SAN ANDRES": "88",   # así lo escribe el Consejo Privado de Competitividad (IDC)
    "VALLE": "76", "GUAJIRA": "44",
    "RESTO": COD_RESTO_DEPARTAMENTOS, "RESTO2": COD_RESTO_DEPARTAMENTOS,  # cemento gris
}
_ALIAS_CIUDAD_IPC = {
    "OTRAS AREAS URBANAS": COD_OTRAS_AREAS_URBANAS,
    "BOGOTA": "11001", "BOGOTA D C": "11001", "BOGOTA DC": "11001",
    "CARTAGENA": "13001",
}
# Municipios fuera de Bolívar con otra escritura en las fuentes (se completa con
# lo que aparezca al migrar cada tema; cod_territorio avisa cuando algo no calza).
_ALIAS_MUNICIPIO = {
    "SANTA CRUZ MOMPOX": "13468",  # Mompós, como lo escribe Dinámica empresarial
}


# ---------------------------------------------------------------------------
# Construcción de las tablas
# ---------------------------------------------------------------------------

def _nombre_propio(texto):
    """CARTAGENA DE INDIAS -> Cartagena de Indias (minúsculas en las partículas)."""
    particulas = {"de", "del", "la", "las", "los", "y", "el", "e"}
    salida = []
    for i, palabra in enumerate(str(texto).strip().lower().split(" ")):
        if palabra in ("d.c.", "d.c"):
            salida.append("D.C.")
        elif i > 0 and palabra in particulas:
            salida.append(palabra)
        else:
            salida.append("-".join(p[:1].upper() + p[1:] for p in palabra.split("-")))
    return " ".join(salida)


def _leer_divipola(refrescar=False):
    if refrescar or not RUTA_DIVIPOLA.exists():
        import requests
        RUTA_DIVIPOLA.parent.mkdir(parents=True, exist_ok=True)
        print(f"Descargando DIVIPOLA: {URL_DIVIPOLA}")
        r = requests.get(URL_DIVIPOLA, timeout=120)
        r.raise_for_status()
        RUTA_DIVIPOLA.write_bytes(r.content)
    return json.loads(RUTA_DIVIPOLA.read_text(encoding="utf-8"))


def construir_dim_tiempo():
    años = range(AÑO_INICIO, AÑO_FIN + 1)
    return pd.DataFrame({"id_año": list(años), "año": [str(a) for a in años]})


def construir_dim_mes():
    return pd.DataFrame({
        "id_mes": range(1, 13),
        "mes": MESES,
        "mes_corto": [m[:3] for m in MESES],
        "trimestre": [(i // 3) + 1 for i in range(12)],
    })


@lru_cache(maxsize=1)
def construir_dim_territorio():
    crudo = _leer_divipola()
    nombres_bolivar = {f"{c}": n for c, n in MUNICIPIOS_BOLIVAR}
    ciudades_ipc = set(CIUDADES_IPC.values()) | {COD_OTRAS_AREAS_URBANAS}

    filas = [dict(cod_divipola=COD_PAIS, nombre="Colombia", nivel="País", cod_dpto=COD_PAIS,
                  departamento="", region="")]
    dptos = {}
    for r in crudo:
        dptos.setdefault(r["cod_dpto"], _nombre_propio(r["dpto"]))
    for cod, nom in sorted(dptos.items()):
        filas.append(dict(cod_divipola=cod, nombre=nom, nivel="Departamento", cod_dpto=cod,
                          departamento=nom, region=REGIONES[cod]))
    for r in sorted(crudo, key=lambda x: x["cod_mpio"]):
        cod = r["cod_mpio"]
        nombre = nombres_bolivar.get(cod, _nombre_propio(r["nom_mpio"]))
        filas.append(dict(cod_divipola=cod, nombre=nombre, nivel="Municipio", cod_dpto=r["cod_dpto"],
                          departamento=dptos[r["cod_dpto"]], region=REGIONES[r["cod_dpto"]]))
    filas.append(dict(cod_divipola=COD_OTRAS_AREAS_URBANAS, nombre="Otras áreas urbanas", nivel="Agregado",
                      cod_dpto="", departamento="", region=""))
    filas.append(dict(cod_divipola=COD_RESTO_DEPARTAMENTOS, nombre="Resto de departamentos (cemento)", nivel="Agregado",
                      cod_dpto="", departamento="", region=""))

    df = pd.DataFrame(filas)
    df["es_caribe"] = df["cod_dpto"].isin(CARIBE).astype(int)
    df["es_bolivar"] = (df["cod_dpto"] == COD_BOLIVAR).astype(int)
    df["es_ciudad_ipc"] = df["cod_divipola"].isin(ciudades_ipc).astype(int)

    # Verificaciones: los 46 municipios de Bolívar de dim_municipios.py son los de la DIVIPOLA.
    bolivar = df[(df["nivel"] == "Municipio") & (df["es_bolivar"] == 1)]
    assert set(bolivar["cod_divipola"]) == {str(c) for c, _ in MUNICIPIOS_BOLIVAR}, \
        "Los municipios de Bolívar de la DIVIPOLA no coinciden con dim_municipios.py"
    assert df["cod_divipola"].is_unique, "cod_divipola duplicado en dim_territorio"
    faltan = ciudades_ipc - set(df["cod_divipola"])
    assert not faltan, f"Ciudades IPC sin fila en dim_territorio: {faltan}"
    return df[["cod_divipola", "nombre", "nivel", "cod_dpto", "departamento", "region",
               "es_caribe", "es_bolivar", "es_ciudad_ipc"]]


# ---------------------------------------------------------------------------
# Traducción de nombres a llaves
# ---------------------------------------------------------------------------

@lru_cache(maxsize=1)
def _indices():
    dim = construir_dim_territorio()
    dpto = {_clave(r.nombre): r.cod_divipola for r in dim[dim.nivel == "Departamento"].itertuples()}
    dpto.update(_ALIAS_DPTO)
    dpto.update({_clave(a): COD_PAIS for a in _ALIAS_NACIONAL})

    mun = {}  # clave -> {(cod_dpto, cod_divipola)}
    for r in dim[dim.nivel == "Municipio"].itertuples():
        mun.setdefault(_clave(r.nombre), set()).add((r.cod_dpto, r.cod_divipola))
    por_codigo = {c: str(c) for c, _ in MUNICIPIOS_BOLIVAR}
    nombre_a_cod = {n: str(c) for c, n in MUNICIPIOS_BOLIVAR}
    for variante, estandar in ALIAS_MUNICIPIOS.items():  # alias ya probados en Bolívar
        cod = nombre_a_cod[estandar]
        mun.setdefault(_clave(variante), set()).add((COD_BOLIVAR, cod))
    for variante, cod in _ALIAS_MUNICIPIO.items():
        mun.setdefault(_clave(variante), set()).add((cod[:2], cod))

    ciudad = {_clave(n): c for n, c in CIUDADES_IPC.items()}
    ciudad.update(_ALIAS_CIUDAD_IPC)
    return {"departamento": dpto, "municipio": mun, "ciudad_ipc": ciudad}


def _permitidos(dpto):
    if dpto is None:
        return None
    if isinstance(dpto, str):
        return {dpto}
    return set(dpto)


def cod_territorio(serie, nivel="departamento", dpto=None, permitir_nacional=True, errores="raise"):
    """Nombres de lugar -> cod_divipola (texto).

    nivel: "departamento" | "municipio" | "ciudad_ipc"
    dpto:  solo para municipios; código de departamento ("13"), lista de códigos
           (CARIBE) o None (se acepta si el nombre es único en todo el país).
    permitir_nacional: "Colombia", "Total nacional"... -> "00" (nivel departamento).
    errores: "raise" (por defecto) se detiene y lista los nombres sin resolver o
             ambiguos; "nan" deja NaN (solo para explorar, no para entregar).
    """
    if nivel not in ("departamento", "municipio", "ciudad_ipc"):
        raise ValueError(f"nivel desconocido: {nivel!r}")
    if isinstance(dpto, pd.Series):
        # Un departamento distinto por fila (ej. el hecho trae su departamento): se resuelve por grupos.
        sin_dpto = serie.notna() & dpto.reindex(serie.index).isna()
        if sin_dpto.any():
            raise ValueError(f"{int(sin_dpto.sum())} filas con municipio pero sin departamento: {sorted(serie[sin_dpto].astype(str).unique())[:10]}")
        resultado = pd.Series(index=serie.index, dtype="object")
        for cod_d in dpto.dropna().unique():
            filas = (dpto == cod_d).reindex(serie.index, fill_value=False)
            resultado[filas] = cod_territorio(serie[filas], nivel, dpto=str(cod_d),
                                              permitir_nacional=permitir_nacional, errores=errores)
        return resultado
    idx = _indices()[nivel]
    permitidos = _permitidos(dpto)
    sin_resolver, ambiguos = set(), {}

    def resolver(valor):
        if pd.isna(valor) or str(valor).strip() == "":
            return None
        clave = _clave(valor)
        if nivel == "municipio":
            candidatos = idx.get(clave, set())
            if permitidos is not None:
                candidatos = {c for c in candidatos if c[0] in permitidos}
            if len(candidatos) == 1:
                return next(iter(candidatos))[1]
            if len(candidatos) > 1:
                ambiguos[str(valor)] = sorted(c[1] for c in candidatos)
                return None
            sin_resolver.add(str(valor))
            return None
        cod = idx.get(clave)
        if cod is None or (cod == COD_PAIS and not permitir_nacional):
            sin_resolver.add(str(valor))
            return None
        return cod

    resultado = serie.map({v: resolver(v) for v in serie.dropna().unique()})
    if errores == "raise" and (sin_resolver or ambiguos):
        partes = []
        if sin_resolver:
            partes.append(f"sin reconocer ({nivel}): {sorted(sin_resolver)}")
        if ambiguos:
            partes.append(f"ambiguos (indica dpto=): {ambiguos}")
        raise ValueError(
            "cod_territorio no pudo resolver todos los nombres — " + " | ".join(partes)
            + ". Si el nombre es legítimo, pídele a Marcela que lo agregue a los alias de dimensiones.py."
        )
    return resultado


_ID_MES = {}
for _i, _m in enumerate(MESES, start=1):
    for _v in (_m, _m[:3]):
        _ID_MES[_clave(_v)] = _i
_ID_MES[_clave("Setiembre")] = 9


def id_mes(serie):
    """Mes escrito (Enero, ENE, Ene.…) o número 1..12 -> id_mes entero. Se detiene si algo no calza."""
    def uno(v):
        if pd.isna(v):
            return None
        try:
            n = int(float(str(v).replace(",", ".")))
            return n if 1 <= n <= 12 else None
        except ValueError:
            return _ID_MES.get(_clave(v))
    resultado = serie.map({v: uno(v) for v in serie.dropna().unique()})
    malos = sorted({str(v) for v, r in zip(serie, resultado) if pd.notna(v) and pd.isna(r)})
    if malos:
        raise ValueError(f"id_mes no reconoce estos meses: {malos}")
    return resultado.astype("Int64")


def validar_llaves(df, año="id_año", mes=None, territorio="cod_divipola", nombre=""):
    """Comprueba que las llaves de un hecho existen en las maestras. Se detiene si no."""
    problemas = []
    if año and año in df.columns:
        if not pd.api.types.is_integer_dtype(df[año]):
            problemas.append(f"{año} no es entero ({df[año].dtype})")
        fuera = sorted(set(df[año].dropna().astype(int)) - set(range(AÑO_INICIO, AÑO_FIN + 1)))
        if fuera:
            problemas.append(f"{año} fuera de {AÑO_INICIO}-{AÑO_FIN}: {fuera}")
    if mes and mes in df.columns:
        fuera = sorted(set(df[mes].dropna().astype(int)) - set(range(1, 13)))
        if fuera:
            problemas.append(f"{mes} fuera de 1-12: {fuera}")
    if territorio and territorio in df.columns:
        if not pd.api.types.is_string_dtype(df[territorio]):
            problemas.append(f"{territorio} debe ser texto, es {df[territorio].dtype}")
        conocidos = set(construir_dim_territorio()["cod_divipola"])
        desconocidos = sorted(set(df[territorio].dropna().astype(str)) - conocidos)
        if desconocidos:
            problemas.append(f"{territorio} no está en dim_territorio: {desconocidos[:15]}")
        if df[territorio].isna().any():
            problemas.append(f"{int(df[territorio].isna().sum())} filas sin {territorio}")
    if problemas:
        raise ValueError(f"[{nombre or 'hecho'}] llaves inválidas — " + " | ".join(problemas))
    print(f"[{nombre or 'hecho'}] llaves OK ({len(df)} filas)")


def main(refrescar=False):
    if refrescar:
        _leer_divipola(refrescar=True)
        construir_dim_territorio.cache_clear()
    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    tablas = {
        "dim_tiempo": construir_dim_tiempo(),
        "dim_mes": construir_dim_mes(),
        "dim_territorio": construir_dim_territorio(),
    }
    for nombre, tabla in tablas.items():
        tabla.to_csv(RUTA_SALIDA / f"{nombre}.csv", sep=";", index=False)
        print(f"{nombre}: {len(tabla)} filas -> {RUTA_SALIDA / (nombre + '.csv')}")
    t = tablas["dim_territorio"]
    print(f"  niveles: {t['nivel'].value_counts().to_dict()}")
    print(f"  es_caribe={int((t.es_caribe == 1).sum())}, es_bolivar={int((t.es_bolivar == 1).sum())}, "
          f"es_ciudad_ipc={int((t.es_ciudad_ipc == 1).sum())}")


if __name__ == "__main__":
    main(refrescar="--refrescar" in sys.argv)
