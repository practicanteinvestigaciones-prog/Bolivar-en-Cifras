"""
Salud, parte 2 — indicadores de salud pública y capacidad instalada por municipio de Bolívar
Reemplaza las celdas 49-51, 257 y 261 (mortalidad) y 782-784 y 787 (capacidad instalada) del notebook.

Fuentes (archivos locales, Etapa A):
  - Data_original/salud/salud_1.xlsx: incidencia de dengue y letalidad de dengue grave, por municipio, 2015-2024
    (numerador, denominador y resultado). Origen: Secretaría de Salud de la Gobernación de Bolívar (el dengue no
    está publicado en datos abiertos). El archivo también trae mortalidad materna y por desnutrición, pero esos
    dos indicadores YA NO se publican desde aquí: la fuente oficial es EEVV-DANE (salud_eevv.py, 19-oct-2026).
    Por eso mortalidad_dpto.csv conserva su nombre pero solo contendría dengue, y desde el 20-oct-2026 el dengue
    también está fuera del tablero (PUBLICAR_DENGUE = False): el archivo no se genera. El Excel de entrada se conserva.
  - Data_original/salud/CapacidadInstalada.xlsx: exportación del REPS (Registro Especial de Prestadores de
    Servicios de Salud, MinSalud), «Capacidad instalada», municipios de Bolívar, corte 15-sep-2025.

  - Data_original/salud/estado_red_publica.xlsx: estado físico de las edificaciones de la red pública de salud
    de Bolívar (por sede y edificio: % en buen, regular y mal estado, sistema constructivo, causa de deterioro,
    intervenciones, licenciamiento). Es SOLO la hoja «estado red» del archivo «RED PUBLICA DE ATENCIÓN
    CLASIFICADOS POR ESTADO.xlsx», extraída el 16-oct-2026 en el computador de Liced sin abrir la hoja «centro de
    atención» (datos personales, alerta 1 del Diccionario). Este script no abre el archivo original.

Llaves (modelo común): cod_divipola (municipio, texto de 5 dígitos) e id_año (año real). Ya no se usa el
MUNICIPIO_ID secuencial de Seguridad/Homicidios/tabla_municipio.csv.

Uso:       python salud_municipal.py
Resultado: CSV_Indicadores/salud/  mortalidad_dpto.csv, fact_capinstalada.csv, fact_estado_red.csv
"""

import pandas as pd

from config import RUTA_CSV_INDICADORES, RUTA_DATA_ORIGINAL
from dimensiones import cod_territorio, validar_llaves

RUTA_ENTRADA = RUTA_DATA_ORIGINAL / "salud"
RUTA_SALIDA = RUTA_CSV_INDICADORES / "salud"
# Mortalidad: desde este año las cifras son PRELIMINARES (criterio del 16-oct-2026: se publican marcadas).
# Cuando la fuente publique las definitivas, se sube este número.
AÑO_PRELIMINAR = 2024


def _leer(nombre):
    ruta = RUTA_ENTRADA / nombre
    if not ruta.exists():
        raise SystemExit(f"No encuentro {ruta}. Cópialo desde el Drive (Data_original/salud/).")
    return pd.read_excel(ruta)


# Dengue (incidencia y letalidad de dengue grave, solo hasta 2024): FUERA del tablero por ahora (decisión de Marcela,
# 20-oct-2026), mientras la Secretaría de Salud de Bolívar entrega 2025. Para volver a publicarlo: True y correr de nuevo.
PUBLICAR_DENGUE = False

# Indicadores de mortalidad que ya NO salen de este archivo: la fuente oficial es el DANE (Estadísticas Vitales,
# microdatos; ver salud_eevv.py), decisión de Marcela del 19-oct-2026. De salud_1.xlsx queda solo el dengue.
INDICADORES_DEL_DANE = ("mortalidad materna", "desnutrición")


def sin_indicadores_del_dane(df, columna="Indicador"):
    """Quita de la tabla los indicadores que ahora vienen de EEVV-DANE."""
    es_dane = df[columna].astype(str).str.lower().str.contains("|".join(INDICADORES_DEL_DANE))
    return df[~es_dane]


def mortalidad():
    df = _leer("salud_1.xlsx")
    faltan = {"MUNICIPIO", "Numerador", "Denominador", "Resultado", "AÑO", "Indicador"} - set(df.columns)
    if faltan:
        raise SystemExit(f"salud_1.xlsx no trae las columnas {sorted(faltan)}. ¿Cambió el formato?")
    df = df.dropna(subset=["MUNICIPIO", "AÑO", "Indicador"])
    df["cod_divipola"] = cod_territorio(df["MUNICIPIO"].astype(str).str.strip(), nivel="municipio", dpto="13")
    df["id_año"] = df["AÑO"].astype(int)
    df["Indicador"] = df["Indicador"].astype(str).str.strip()
    # En el Excel algunos resultados vienen como texto con coma decimal («0,00»); todo pasa a número.
    for c in ("Numerador", "Denominador", "Resultado"):
        df[c] = pd.to_numeric(df[c].astype(str).str.strip().str.replace(",", ".", regex=False), errors="coerce")
    df = df[["cod_divipola", "id_año", "Indicador", "Numerador", "Denominador", "Resultado"]]
    df = sin_indicadores_del_dane(df)
    df["Estado_cifra"] = estado_cifra(df["id_año"])
    return df.sort_values(["Indicador", "id_año", "cod_divipola"]).reset_index(drop=True)


def estado_cifra(años):
    """«Preliminar» desde AÑO_PRELIMINAR; «Definitiva» antes."""
    return años.map(lambda a: "Preliminar" if a >= AÑO_PRELIMINAR else "Definitiva")


def capacidad():
    df = _leer("CapacidadInstalada.xlsx")
    if "depa_nombre" in df.columns:
        # El REPS trata a Cartagena (distrito) como si fuera un departamento aparte.
        otros = df.loc[~df["depa_nombre"].astype(str).str.strip().isin(["Bolívar", "Cartagena"]), "depa_nombre"].unique()
        if len(otros):
            raise SystemExit(f"CapacidadInstalada.xlsx trae otros departamentos: {list(otros)}")
    df["cod_divipola"] = cod_territorio(df["muni_nombre"].astype(str).str.strip(), nivel="municipio", dpto="13")
    corte = df["fecha_corte_REPS"].dropna().astype(str).iloc[0] if "fecha_corte_REPS" in df.columns else "?"
    df = df.rename(columns={"muni_nombre": "Municipio"})
    cols = ["cod_divipola", "Municipio", "nombre_prestador", "sede_nombre", "naju_nombre", "grupo_capacidad",
            "coca_nombre", "cantidad"]
    return df[cols].reset_index(drop=True), corte


ESTADO_NUM = ["numero_pisos", "area_construida", "ano_construccion", "ano_remodelacion", "buen_estado",
              "regular_estado", "mal_estado", "area_intervenida"]
ESTADO_COLS = {"codigo_habilitacion": "codigo_habilitacion", "undeNombre": "sede", "codigo_edificio": "codigo_edificio",
               "nombre": "edificio", "numero_pisos": "numero_pisos", "area_construida": "area_construida_m2",
               "ano_construccion": "año_construccion", "ano_remodelacion": "año_remodelacion",
               "sicoNombre": "sistema_constructivo", "cadeNombre": "causa_deterioro", "buen_estado": "pct_buen_estado",
               "regular_estado": "pct_regular_estado", "mal_estado": "pct_mal_estado",
               "estudio_vulnerabilidad": "estudio_vulnerabilidad", "refuerzo_estructural": "refuerzo_estructural",
               "area_intervenida": "area_intervenida_m2", "tipo_intervencion": "tipo_intervencion",
               "terminacion": "terminacion", "uso": "uso", "licenciamiento": "licenciamiento"}


def estado_red():
    """Una fila por edificio de la red pública. Los números vienen como texto con coma decimal («142,00»)."""
    ruta = RUTA_ENTRADA / "estado_red_publica.xlsx"
    if not ruta.exists():
        print("  (no está estado_red_publica.xlsx: se omite fact_estado_red.csv)")
        return None
    df = pd.read_excel(ruta, dtype=str)
    df = df.dropna(subset=["undemuniNombre"])
    df["cod_divipola"] = cod_territorio(df["undemuniNombre"].str.strip(), nivel="municipio", dpto="13")
    for c in ESTADO_NUM:
        df[c] = pd.to_numeric(df[c].str.strip().str.replace(".", "", regex=False).str.replace(",", ".", regex=False),
                              errors="coerce")
    df = df.rename(columns={"undemuniNombre": "Municipio"} | ESTADO_COLS)
    return df[["cod_divipola", "Municipio"] + list(ESTADO_COLS.values())].reset_index(drop=True)


def main():
    cap, corte = capacidad()
    validar_llaves(cap.assign(id_año=2025), nombre="Salud · fact_capinstalada.csv")  # foto única, sin año

    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    mort = None
    if PUBLICAR_DENGUE:
        mort = mortalidad()
        if mort.duplicated(["cod_divipola", "id_año", "Indicador"]).any():
            raise ValueError("salud_1.xlsx trae municipios repetidos en un mismo indicador y año")
        validar_llaves(mort, nombre="Salud · mortalidad_dpto.csv")
        mort.to_csv(RUTA_SALIDA / "mortalidad_dpto.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")
    else:
        # Dengue fuera del tablero por ahora: se quita el archivo para que nadie lea una copia vieja
        (RUTA_SALIDA / "mortalidad_dpto.csv").unlink(missing_ok=True)
    cap.to_csv(RUTA_SALIDA / "fact_capinstalada.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")
    est = estado_red()
    if est is not None:
        validar_llaves(est.assign(id_año=2025), nombre="Salud · fact_estado_red.csv")  # foto única, sin año
        est.to_csv(RUTA_SALIDA / "fact_estado_red.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")
        suma = (est["pct_buen_estado"] + est["pct_regular_estado"] + est["pct_mal_estado"]).round(1)
        print(f"  fact_estado_red.csv: {len(est)} edificios · {est['cod_divipola'].nunique()} municipios · "
              f"% buen+regular+mal = 100 en {int((suma == 100).sum())} de {len(est)}")

    if mort is not None:
        print(f"  mortalidad_dpto.csv (dengue): {len(mort)} filas · {mort['cod_divipola'].nunique()} municipios · "
              f"años {mort['id_año'].min()}-{mort['id_año'].max()} · {mort['Indicador'].nunique()} indicadores")
    else:
        print("  (dengue fuera del tablero por ahora: no se genera mortalidad_dpto.csv; ver PUBLICAR_DENGUE)")
    print(f"  fact_capinstalada.csv: {len(cap)} filas · {cap['cod_divipola'].nunique()} municipios · {corte}")
    print(cap.groupby("grupo_capacidad")["cantidad"].sum().to_string())
    print(f"Guardado en: {RUTA_SALIDA}")
    print("Siguiente paso: python validar_dominio.py salud --traducido")


if __name__ == "__main__":
    main()
