"""
Validador de dominios — compara las salidas nuevas contra las originales
Toma cada CSV de `CSV_Indicadores_ORIGINAL/<dominio>/` y lo compara con el CSV
del mismo nombre en `CSV_Indicadores/<dominio>/` (el que generó tu script).
Compara: existencia, columnas, número de filas y valores (sin importar el orden
de las filas; los números con tolerancia de 1e-6). Ignora la columna basura
"Unnamed: 0" del original (era un bug de exportación sin index=False).

Uso:   python validar_dominio.py <Dominio>
       python validar_dominio.py PIB
       python validar_dominio.py "Construcción"
       python validar_dominio.py Pobreza --traducido
El nombre del dominio es el de la carpeta dentro de CSV_Indicadores.

`--traducido` es para los dominios ya migrados al modelo común (llaves cod_divipola
e id_año): reescribe el original con las llaves nuevas (módulo traducciones/<dominio>.py)
y compara por valores en los años que existen en los dos lados. Sin esa opción,
un dominio migrado sale DIFERENTE en las columnas de llave, y es lo esperado.

Resultado por archivo: OK / DIFERENTE (con el motivo) / FALTA (tu script no lo
generó). Una diferencia NO siempre es un error: si la fuente publicó datos
nuevos o revisó años anteriores, los valores cambian a propósito. Lo que no
puede cambiar sin explicación son las columnas, los nombres de archivo y los
años/filas que ya existían. Toda diferencia se explica en la bitácora.
"""

import sys

import numpy as np
import pandas as pd

from config import RUTA_CSV_INDICADORES, RUTA_PROYECTO

RUTA_ORIGINAL = RUTA_PROYECTO / "CSV_Indicadores_ORIGINAL"


def leer_csv(ruta):
    with open(ruta, encoding="utf-8-sig") as f:
        primera = f.readline()
    if ";" in primera:
        df = pd.read_csv(ruta, sep=";", decimal=",", encoding="utf-8-sig", dtype=str)
    else:
        df = pd.read_csv(ruta, encoding="utf-8-sig", dtype=str)
    return df.drop(columns=[c for c in df.columns if c.startswith("Unnamed")])


def a_numerico(serie):
    """Convierte a número si TODA la columna (menos vacíos) lo es; si no, la deja como texto."""
    limpia = serie.str.replace(",", ".", regex=False)
    num = pd.to_numeric(limpia, errors="coerce")
    if num.notna().sum() == limpia.notna().sum():
        return num
    return serie


def normalizar(df):
    df = df.copy()
    for c in df.columns:
        df[c] = a_numerico(df[c].astype("string"))
    claves = df.apply(lambda col: col.map(lambda v: "" if pd.isna(v) else (f"{v:.6f}" if isinstance(v, (float, np.floating)) else str(v))))
    orden = claves.apply(lambda fila: "|".join(fila), axis=1).sort_values().index
    return df.loc[orden].reset_index(drop=True)


def buscar_nuevo(carpeta_nueva, relativa):
    """Misma ruta relativa que el original; si no existe, el único archivo con ese
    nombre en cualquier subcarpeta (la salida nueva puede estar aplanada)."""
    directa = carpeta_nueva / relativa
    if directa.exists():
        return directa
    coincidencias = list(carpeta_nueva.rglob(relativa.name)) if carpeta_nueva.exists() else []
    return coincidencias[0] if len(coincidencias) == 1 else directa


def comparar(nombre, ruta_orig, ruta_nueva):
    if not ruta_nueva.exists():
        return "FALTA", "tu script no generó este archivo"
    a, b = leer_csv(ruta_orig), leer_csv(ruta_nueva)
    if list(a.columns) != list(b.columns):
        sobran = [c for c in b.columns if c not in a.columns]
        faltan = [c for c in a.columns if c not in b.columns]
        if not sobran and not faltan:
            return "DIFERENTE", "mismas columnas pero en otro orden"
        return "DIFERENTE", f"columnas — solo en el nuevo: {sobran or '-'} | solo en el original: {faltan or '-'}"
    if len(a) != len(b):
        return "DIFERENTE", f"filas: original {len(a)} vs nuevo {len(b)}"
    na, nb = normalizar(a), normalizar(b)
    malas = []
    for c in a.columns:
        x, y = na[c], nb[c]
        if pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y):
            iguales = (x.isna() & y.isna()) | (np.isclose(x.astype(float), y.astype(float), rtol=1e-6, atol=1e-9, equal_nan=False))
        else:
            iguales = (x.astype("string").fillna("") == y.astype("string").fillna(""))
        if not iguales.all():
            malas.append(f"{c} ({int((~iguales).sum())} valores)")
    if malas:
        return "DIFERENTE", "valores distintos en: " + ", ".join(malas)
    return "OK", f"{len(a)} filas, {len(a.columns)} columnas idénticas"


def leer_nuevo_tipado(ruta):
    """Como leer_csv, pero con números y con cod_divipola siempre como texto."""
    if ruta.suffix == ".xlsx":
        return pd.read_excel(ruta, dtype={"cod_divipola": str})
    df = leer_csv(ruta)
    for c in df.columns:
        if c != "cod_divipola":
            df[c] = a_numerico(df[c].astype("string"))
    return df


def comparar_traducido(dominio):
    """Compara por VALORES cuando las llaves cambiaron (cod_divipola, id_año real).
    Cada dominio migrado tiene un módulo en traducciones/ que reescribe el original
    con las llaves nuevas (ver traducciones/pobreza.py). Solo se comparan los años
    que están en los dos lados; los años que solo existen en uno se listan aparte."""
    import importlib
    import unicodedata
    slug = "".join(c for c in unicodedata.normalize("NFD", dominio.lower()) if unicodedata.category(c) != "Mn").replace(" ", "_")
    try:
        modulo = importlib.import_module(f"traducciones.{slug}")
    except ModuleNotFoundError:
        print(f"No hay traducciones/{slug}.py. Se escribe uno por dominio migrado (modelo: traducciones/pobreza.py).")
        sys.exit(1)

    for nombre, spec in modulo.ARCHIVOS.items():
        ruta_nueva = RUTA_CSV_INDICADORES / dominio / nombre
        if not ruta_nueva.exists():
            print(f"[FALTA    ] {nombre:30} tu script no generó este archivo")
            continue
        claves, agregar = spec["claves"], spec.get("agregar", lambda d: d)
        orig, nuevo = agregar(spec["original"]()), agregar(leer_nuevo_tipado(ruta_nueva))
        for etiqueta, d in (("original", orig), ("nuevo", nuevo)):
            if d.duplicated(claves).any():
                dup = int(d.duplicated(claves, keep=False).sum())
                print(f"⚠ {nombre}: {dup} filas con llave repetida en el {etiqueta}; se compara la primera de cada una.")
                d.drop_duplicates(claves, inplace=True)
        medidas = [c for c in nuevo.columns if c not in claves]
        años_o, años_n = {int(a) for a in orig["id_año"]}, {int(a) for a in nuevo["id_año"]}
        comunes = años_o & años_n
        o, n = orig[orig["id_año"].isin(comunes)], nuevo[nuevo["id_año"].isin(comunes)]
        m = o.merge(n, on=claves, how="outer", suffixes=("_o", "_n"), indicator=True)
        solo_o, solo_n = int((m["_merge"] == "left_only").sum()), int((m["_merge"] == "right_only").sum())
        ambos = m[m["_merge"] == "both"]
        distintos = {}
        for c in medidas:
            try:
                x, y = ambos[f"{c}_o"].astype(float), ambos[f"{c}_n"].astype(float)
                malos = ~((x.isna() & y.isna()) | np.isclose(x, y, rtol=1e-6, atol=1e-9))
            except (ValueError, TypeError):  # columna de texto: igualdad exacta
                x, y = ambos[f"{c}_o"].astype("string").fillna(""), ambos[f"{c}_n"].astype("string").fillna("")
                malos = x != y
            if malos.any():
                distintos[c] = int(malos.sum())
        estado = "OK" if not (solo_o or solo_n or distintos) else "DIFERENTE"
        print(f"[{estado:9}] {nombre:30} años comunes {min(comunes)}-{max(comunes)}: {len(ambos)} llaves en ambos, "
              f"solo original {solo_o}, solo nuevo {solo_n}, valores distintos {distintos or 0}")
        if años_o - años_n or años_n - años_o:
            print(f"            años solo en el original: {sorted(años_o - años_n) or '-'} | solo en el nuevo: {sorted(años_n - años_o) or '-'}")
    print("\nRecuerda: explica cada diferencia en la bitácora (dato nuevo / revisión de la fuente / error tuyo).")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    dominio = sys.argv[1]
    if "--traducido" in sys.argv[2:]:
        comparar_traducido(dominio)
        return
    carpeta_orig, carpeta_nueva = RUTA_ORIGINAL / dominio, RUTA_CSV_INDICADORES / dominio
    if not carpeta_orig.exists():
        print(f"No existe {carpeta_orig}. Carpetas disponibles: {[p.name for p in RUTA_ORIGINAL.iterdir() if p.is_dir()]}")
        sys.exit(1)
    archivos_orig = sorted(carpeta_orig.rglob("*.csv"))  # incluye subcarpetas (ej. Seguridad/Homicidios/)
    if not archivos_orig:
        print(f"⚠ No hay ningún .csv en {carpeta_orig}: no se comparó nada.")
        sys.exit(1)
    resumen = {"OK": 0, "DIFERENTE": 0, "FALTA": 0}
    for ruta_orig in archivos_orig:
        relativa = ruta_orig.relative_to(carpeta_orig)
        ruta_nueva = buscar_nuevo(carpeta_nueva, relativa)
        estado, detalle = comparar(ruta_orig.name, ruta_orig, ruta_nueva)
        resumen[estado] += 1
        print(f"[{estado:9}] {str(relativa):45} {detalle}")
    print(f"\n{dominio}: {resumen['OK']} OK, {resumen['DIFERENTE']} diferentes, {resumen['FALTA']} faltantes")
    if resumen["FALTA"] or resumen["DIFERENTE"]:
        print("Recuerda: explica cada diferencia en la bitácora (dato nuevo / revisión de la fuente / error tuyo).")


if __name__ == "__main__":
    main()
