"""
Educación — matrícula, sedes, cobertura, deserción, trayectoria y Saber 11
Reemplaza las celdas 751-772 del notebook.

Fuentes del Ministerio de Educación Nacional (sin cuenta):
  - Matrícula por grado y sector, y sedes por sector y zona (departamento y municipios de Bolívar):
    «MEN_MATRICULA_EN_EDUCACION…» en datos.gov.co (ngw5-c5nw). Lo baja descargar_educacion.py.
  - Cobertura, deserción, aprobación, repitencia, extraedad, tránsito, Saber 11 y sedes 2018: SINEB
    (Excel públicos). Los baja descargar_educacion_sineb.py; los procesa educacion_sineb.py.

Cambios frente al tablero original:
  - 15-oct-2026: el Excel anterior (base_Educación.xlsx) traía la entidad territorial certificada (ETC), por
    ejemplo «Bolívar» sin Cartagena ni Magangué. Ahora cada fila es el DEPARTAMENTO COMPLETO.
  - 20-oct-2026: cobertura y deserción pasan al SINEB (cifras oficiales vigentes, con la población del DANE
    actualizada en julio de 2025; solo desde 2018) y se quitan las columnas «BÁSICA» (decisión de Marcela).
    Se agregan los municipios de Bolívar y las tablas de trayectoria y Saber 11.

Reglas:
  - Matrícula: grados de prejardín (-2) a once (11), sin ciclos de adultos, aceleración, normalista ni
    formación complementaria (igual que el original). Oficial = sector CONPES 1 · Contratada = CONPES 2 + 3 ·
    Privada = CONPES 4. Se comprobó contra el SINEB: la diferencia con su matrícula total (C1) es exactamente
    la de esos otros grados.
  - Sedes: sedes distintas con matrícula, por sector (oficial / no oficial) y zona.
  - Cobertura y deserción (cobertura_Edu.csv): SINEB D1, D2 y F3. La deserción es la de TODOS los sectores
    («Total»); la del tablero anterior era solo la del sector oficial. Colombia ya trae los niveles.
  - Colombia ("00"): matrícula y sedes = suma de los 33 departamentos.

Uso:       python descargar_educacion.py          (primero)
           python descargar_educacion_sineb.py
           python educacion.py
Resultado: CSV_Indicadores/Educación/  sedes_Edu.csv, cobertura_Edu.csv, matricula_Edu.csv (departamento)
           sedes_municipal_Edu.csv, matricula_municipal_Edu.csv (municipios de Bolívar)
           fact_educacion_sineb_departamento.csv, fact_educacion_sineb_municipio.csv
           fact_saber11_departamento.csv, fact_saber11_planteles_departamento.csv
"""

import pandas as pd

from config import RUTA_CSV_INDICADORES, RUTA_DATA_ORIGINAL
from dimensiones import validar_llaves
from educacion_sineb import hechos_sineb, saber11

RUTA_ENTRADA = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "educacion_men"
RUTA_SALIDA = RUTA_CSV_INDICADORES / "Educación"
CARIBE = ["08", "13", "20", "23", "44", "47", "70", "88"]

GRADOS = {-2: "Prejardín", -1: "Jardín", 0: "Transición", 1: "Primero", 2: "Segundo", 3: "Tercero",
          4: "Cuarto", 5: "Quinto", 6: "Sexto", 7: "Septimo", 8: "Octavo", 9: "Noveno", 10: "Decimo",
          11: "Once"}
# Hasta 2017 el MEN escribe el sector CONPES con texto; desde 2019, con números.
SECTOR_CONPES = {"1": "Oficial", "2": "Contratada", "3": "Contratada", "4": "Privada",
                 "OFICIAL": "Oficial", "OFICIAL CONTRADA": "Contratada", "OFICIAL CONTRATADA": "Contratada",
                 "CONTRATADA PRIVADA": "Contratada", "PRIVADA": "Privada"}
SECTOR_ZONA = {("OFICIAL", "URBANA"): "Oficial Urbana", ("OFICIAL", "RURAL"): "Oficial Rural",
               ("NO_OFICIAL", "URBANA"): "No oficial Urbana", ("NO_OFICIAL", "RURAL"): "No oficial Rural"}

# Columnas de cobertura_Edu.csv (mismos nombres que el tablero) ← indicador y nivel del SINEB
NIVELES = {"TRANSICION": "Transición", "PRIMARIA": "Primaria", "SECUNDARIA": "Secundaria", "MEDIA": "Media"}
COLUMNAS_COBERTURA = {}
for _etiqueta, _indicador in (("COBERTURA BRUTA", "cobertura_bruta"), ("COBERTURA NETA", "cobertura_neta"),
                              ("DESERCIÓN", "desercion")):
    for _n, _nivel in NIVELES.items():
        COLUMNAS_COBERTURA[f"{_etiqueta} {_n}"] = (_indicador, _nivel)
    COLUMNAS_COBERTURA["DESERCIÓN total" if _etiqueta == "DESERCIÓN" else _etiqueta] = (_indicador, "Total")
# orden del archivo original: bruta (4 niveles + total), neta (4 + total), deserción (4 + total)
ORDEN_COBERTURA = [c for c in COLUMNAS_COBERTURA]


def _cod(serie, ancho=2):
    return serie.astype(int).astype(str).str.zfill(ancho)


def leer(nombre):
    ruta = RUTA_ENTRADA / nombre
    if not ruta.exists():
        raise SystemExit(f"No encuentro {ruta}. Corre primero: python descargar_educacion.py")
    return pd.read_csv(ruta)


def cobertura(hechos_depto):
    """cobertura_Edu.csv en el formato ancho del tablero, desde el SINEB (departamentos + Colombia)."""
    h = hechos_depto[(hechos_depto["sector"] == "Total")
                     & hechos_depto["indicador"].isin(["cobertura_bruta", "cobertura_neta", "desercion"])]
    ancho = h.pivot_table(index=["cod_divipola", "id_año"], columns=["indicador", "desglose"], values="valor")
    salida = pd.DataFrame(index=ancho.index)
    for columna, clave in COLUMNAS_COBERTURA.items():
        salida[columna] = ancho[clave] if clave in ancho.columns else float("nan")
    return salida.reset_index().sort_values(["id_año", "cod_divipola"]).reset_index(drop=True)


def matricula(municipal=False):
    m = leer("men_matricula_municipal.csv" if municipal else "men_matricula_agregada.csv")
    m["cod_divipola"] = _cod(m["cod_dane_municipio"], 5) if municipal else _cod(m["cod_dane_departamento"])
    m["id_año"] = m["anno_inf"].astype(int)
    m["GRADO"] = m["codigo_grado"].astype(int).map(GRADOS)
    m["sector"] = (m["sector_conpes_2"].astype(str).str.strip().str.upper()
                   .str.replace(r"\.0$", "", regex=True).map(SECTOR_CONPES))
    if m["GRADO"].isna().any() or m["sector"].isna().any():
        raise ValueError("Apareció un grado o un sector CONPES que el script no conoce:\n"
                         f"{m[m['GRADO'].isna() | m['sector'].isna()].head()}")
    if not municipal:
        nac = m.assign(cod_divipola="00")
        m = pd.concat([m[m["cod_divipola"].isin(CARIBE)], nac], ignore_index=True)
    p = (m.pivot_table(index=["cod_divipola", "id_año", "GRADO"], columns="sector", values="matricula",
                       aggfunc="sum", fill_value=0)
           .reindex(columns=["Oficial", "Contratada", "Privada"], fill_value=0).astype(int).reset_index())
    p["_orden"] = p["GRADO"].map({v: k for k, v in GRADOS.items()})
    return p.sort_values(["id_año", "cod_divipola", "_orden"]).drop(columns="_orden").reset_index(drop=True)


def sedes(municipal=False):
    s = leer("men_sedes_municipal.csv" if municipal else "men_sedes_agregadas.csv")
    s["cod_divipola"] = _cod(s["cod_dane_municipio"], 5) if municipal else _cod(s["cod_dane_departamento"])
    s["id_año"] = s["anno_inf"].astype(int)
    s["Sector Zona"] = [SECTOR_ZONA.get((a.upper(), b.upper())) for a, b in zip(s["sector"], s["zona"])]
    if s["Sector Zona"].isna().any():
        raise ValueError(f"Sector o zona desconocidos:\n{s[s['Sector Zona'].isna()].head()}")
    if not municipal:
        nac = s.assign(cod_divipola="00")
        s = pd.concat([s[s["cod_divipola"].isin(CARIBE)], nac], ignore_index=True)
    s = s.groupby(["cod_divipola", "id_año", "Sector Zona"], as_index=False)["sedes"].sum()
    s = s.rename(columns={"sedes": "SEDES"})
    s["_orden"] = s["Sector Zona"].map({v: i for i, v in enumerate(SECTOR_ZONA.values())})
    return s.sort_values(["id_año", "cod_divipola", "_orden"]).drop(columns="_orden").reset_index(drop=True)


def main():
    hechos_dep, hechos_mun = hechos_sineb()
    puntajes, planteles = saber11()
    # tabla: (datos, columnas que, junto con cod_divipola e id_año, forman la llave, lugares que deben estar)
    tablas = {
        "sedes_Edu.csv": (sedes(), ["Sector Zona"], CARIBE + ["00"]),
        "cobertura_Edu.csv": (cobertura(hechos_dep), [], CARIBE + ["00"]),
        "matricula_Edu.csv": (matricula(), ["GRADO"], CARIBE + ["00"]),
        "sedes_municipal_Edu.csv": (sedes(municipal=True), ["Sector Zona"], None),
        "matricula_municipal_Edu.csv": (matricula(municipal=True), ["GRADO"], None),
        "fact_educacion_sineb_departamento.csv": (hechos_dep, ["indicador", "sector", "desglose"], CARIBE + ["00"]),
        "fact_educacion_sineb_municipio.csv": (hechos_mun, ["indicador", "sector", "desglose"], None),
        "fact_saber11_departamento.csv": (puntajes, ["semestre", "sector", "prueba"], CARIBE + ["00"]),
        "fact_saber11_planteles_departamento.csv": (planteles, ["sector", "categoria"], CARIBE + ["00"]),
    }
    for nombre, (df, extra, lugares) in tablas.items():
        repetidas = df.duplicated(["cod_divipola", "id_año"] + extra, keep=False)
        if repetidas.any():
            raise ValueError(f"Filas repetidas en {nombre}:\n{df[repetidas].head(10)}")
        if lugares:
            faltan = sorted(set(lugares) - set(df["cod_divipola"]))
            if faltan:
                raise SystemExit(f"En {nombre} faltan estos lugares: {faltan}")
        validar_llaves(df, nombre=f"Educación · {nombre}")

    # Control: la suma de los municipios de Bolívar debe ser el departamento
    for nombre, col in (("matricula", ["Oficial", "Contratada", "Privada"]),):
        dep = tablas["matricula_Edu.csv"][0].query("cod_divipola == '13'").groupby("id_año")[col].sum()
        mun = tablas["matricula_municipal_Edu.csv"][0].groupby("id_año")[col].sum()
        dif = (dep - mun.reindex(dep.index)).abs().sum(axis=1)
        if dif.any():
            raise ValueError(f"La matrícula de los municipios de Bolívar no suma el departamento:\n{dif[dif > 0]}")
    dep = tablas["sedes_Edu.csv"][0].query("cod_divipola == '13'").groupby("id_año")["SEDES"].sum()
    mun = tablas["sedes_municipal_Edu.csv"][0].groupby("id_año")["SEDES"].sum()
    if (dep - mun.reindex(dep.index)).abs().max() > 0:
        raise ValueError("Las sedes de los municipios de Bolívar no suman el departamento")

    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    for obsoleto in ("dpto_educacion.csv", "año_edu.csv"):
        (RUTA_SALIDA / obsoleto).unlink(missing_ok=True)
    for nombre, (df, _, _) in tablas.items():
        df.to_csv(RUTA_SALIDA / nombre, sep=";", decimal=",", index=False, encoding="utf-8-sig")
        print(f"  {nombre}: {len(df)} filas · años {df['id_año'].min()}-{df['id_año'].max()} · "
              f"{df['cod_divipola'].nunique()} lugares")

    cob, mat = tablas["cobertura_Edu.csv"][0], tablas["matricula_Edu.csv"][0]
    for año in sorted(cob["id_año"].unique())[-3:]:
        r = cob[(cob["cod_divipola"] == "13") & (cob["id_año"] == año)].iloc[0]
        print(f"  Bolívar {año}: cobertura neta {r['COBERTURA NETA'] * 100:.1f} %, deserción {r['DESERCIÓN total'] * 100:.2f} %")
    tot = mat[mat["cod_divipola"] == "13"].groupby("id_año")[["Oficial", "Contratada", "Privada"]].sum().sum(axis=1)
    print(f"  Bolívar, matrícula prejardín a once {tot.index[-1]}: " + f"{tot.iloc[-1]:,}".replace(",", "."))
    print(f"Guardado en: {RUTA_SALIDA}")


if __name__ == "__main__":
    main()
