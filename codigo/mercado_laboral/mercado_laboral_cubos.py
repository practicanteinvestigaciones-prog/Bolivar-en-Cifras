"""
Mercado laboral — cubos para que la página sea dinámica (ENCARGO_7)
Dos tablas nuevas, desde los mismos microdatos de la GEIH que usa mercado_laboral_bloque2.py:

  A. fact_mercado_edu.csv  cod_divipola × id_año × sexo (H/M) × edu_id
     PET, FT, OCU, DES, FFT, ING_SUMA, OCU_ING_VALIDO
  B. fact_mercado_act.csv  cod_divipola × id_año × sexo × edu_id × ACT_id   (solo ocupados)
     OCU, ING_SUMA, OCU_ING_VALIDO      (el sector se toma de act_mercado.csv por ACT_id)
  C. fact_mercado_ces.csv  cod_divipola × id_año × sexo × edu_id × ACT_id   (fase 2, 16-oct-2026)
     DES_CES: desocupados cesantes (ya habían trabajado) según la actividad de su último empleo.
     Cesante = desocupado (DSI = 1) con RAMA2D_D_R4 (rama del último empleo) informada en No_ocupados;
     la GEIH solo pregunta esa rama a quien trabajó antes. Mismos ACT_id que la tabla B.

Todo expandido con FEX_DPTO (factor departamental anual del DANE: no se divide por 12).

De dónde sale cada cosa (verificado el 14-oct-2026 en los .dta de la carpeta Modulos GEIH):
  · Fuerza_de_trabajo_<año>.dta  → PET, FT, FFT (trae solo a la población en edad de trabajar)
  · Ocupados_<año>.dta           → OCI (ocupado), INGLABO, RAMA2D_R4
  · No_ocupados_<año>.dta        → DSI (desocupado) y RAMA2D_D_R4 (rama del último empleo, tabla C)
    (el encargo suponía OCI y DSI en Fuerza de trabajo; no están ahí)
  · Caracteristicas_generales_…  → P3271 (sexo: 1 hombre, 2 mujer) y P3042 (nivel educativo)
  · TOTAL_<año>.dta              → DPTO y FEX_DPTO (23 departamentos: sin Bogotá)
  Todos se unen por persona: DIRECTORIO, SECUENCIA_P, ORDEN.

Ingreso: ING_SUMA = Σ INGLABO × FEX de los ocupados (quien no reporta cuenta 0) y
OCU_ING_VALIDO = Σ FEX de los ocupados con INGLABO reportado. Así la página puede mostrar
ING_SUMA / OCU (como el tablero hoy) o ING_SUMA / OCU_ING_VALIDO (solo quienes reportan).

Se procesa UN AÑO POR CORRIDA y se guarda una caché por año en
Data_original/_descargas_crudas/mercado_laboral_cubos/. Cada corrida, al final, une todas las
cachés, escribe las dos tablas y corre las validaciones del encargo.

Uso:       python mercado_laboral_cubos.py 2024     (procesa 2024 y actualiza las tablas)
           python mercado_laboral_cubos.py          (solo une las cachés y valida)
Resultado: CSV_Indicadores/Desempleo/fact_mercado_edu.csv, fact_mercado_act.csv y fact_mercado_ces.csv
           Data_original/_descargas_crudas/mercado_laboral_cubos/validacion_cubos.txt
No borra fact_ocu_act, fact_ocu_edu ni fact_ocu_ing.
"""

import json
import sys

import pandas as pd

from bolivar_en_cifras.procesamiento.dimensiones import validar_llaves
from mercado_laboral_bloque2 import (DIVISIONES, EDU_ID, EDUCACION, LLAVE_PERSONA, LLAVE_UNION, RUTA_GEIH,
                                     _factor_de_zip, buscar_archivo, completar_meses, leer_modulo)

from bolivar_en_cifras.procesamiento.config import salida, intermedio

RUTA_SALIDA = salida("mercado_laboral")
RUTA_CACHE = intermedio("mercado_laboral", "cubos")
SEXO = {1: "H", 2: "M"}
EDU_SIN_DATO = EDU_ID["No sabe / No informa"]
CLAVES_A = ["cod_divipola", "id_año", "sexo", "edu_id"]
CLAVES_B = CLAVES_A + ["ACT_id"]


def _uno(serie):
    """True donde la variable vale 1 (en los .dta vienen como texto: '1' o vacío)."""
    return pd.to_numeric(serie, errors="coerce").eq(1)


def procesar_año(año):
    carpeta = RUTA_GEIH / f"MODULOS GEIH_{año}"
    rutas = {
        "fuerza de trabajo": buscar_archivo(carpeta, "Fuerza_de_trabajo", año),
        "ocupados": buscar_archivo(carpeta, "Ocupados", año),
        "no ocupados": buscar_archivo(carpeta, "No_ocupados", año),
        "características": buscar_archivo(carpeta, "Caracteristicas_generales_seguridad_social_en_salud_y_educacion", año),
        "factor departamental": buscar_archivo(carpeta, "TOTAL", año) or _factor_de_zip(año),
    }
    faltan = [k for k, v in rutas.items() if v is None]
    if faltan:
        raise SystemExit(f"[{año}] falta {', '.join(faltan)} en {carpeta}")
    for k, v in rutas.items():
        print(f"[{año}] {k}: {v.name}")

    fac = leer_modulo(rutas["factor departamental"], LLAVE_PERSONA + ["DPTO", "FEX_DPTO"])
    print(f"[{año}] factor leído ({len(fac):,} personas)")
    car = leer_modulo(rutas["características"], LLAVE_PERSONA + ["P3271", "P3042"])
    car = completar_meses(car, año, LLAVE_PERSONA + ["P3271", "P3042"])
    print(f"[{año}] características leídas ({len(car):,} personas)")
    ft = leer_modulo(rutas["fuerza de trabajo"], LLAVE_PERSONA + ["PET", "FT", "FFT"])
    print(f"[{año}] fuerza de trabajo leída ({len(ft):,} personas)")
    ocu = leer_modulo(rutas["ocupados"], LLAVE_PERSONA + ["OCI", "INGLABO", "RAMA2D_R4"])
    print(f"[{año}] ocupados leídos ({len(ocu):,} personas)")
    des = leer_modulo(rutas["no ocupados"], LLAVE_PERSONA + ["DSI", "RAMA2D_D_R4"])
    print(f"[{año}] no ocupados leídos ({len(des):,} personas)")

    meses = sorted(ft["MES"].unique())
    if meses != list(range(1, 13)):
        raise SystemExit(f"[{año}] el módulo de fuerza de trabajo no trae los 12 meses ({meses})")
    for nombre, d in (("factor", fac), ("características", car), ("fuerza de trabajo", ft),
                      ("ocupados", ocu), ("no ocupados", des)):
        if d.duplicated(LLAVE_UNION).any():
            raise SystemExit(f"[{año}] el archivo de {nombre} tiene personas repetidas")

    # Base: la población en edad de trabajar, con su factor departamental (sin Bogotá).
    p = ft[_uno(ft["PET"])].drop(columns="MES")
    p = p.merge(fac.drop(columns="MES"), on=LLAVE_UNION, how="inner")
    p = p.merge(car.drop(columns="MES"), on=LLAVE_UNION, how="left")
    ocu["es_ocu"] = _uno(ocu["OCI"])
    p = p.merge(ocu.drop(columns=["MES", "OCI"]), on=LLAVE_UNION, how="left")
    des["es_des"] = _uno(des["DSI"])
    p = p.merge(des.drop(columns=["MES", "DSI"]), on=LLAVE_UNION, how="left")   # trae RAMA2D_D_R4
    p["es_ocu"] = p["es_ocu"].astype("boolean").fillna(False).astype(bool)
    p["es_des"] = p["es_des"].astype("boolean").fillna(False).astype(bool)
    p["es_ft"] = _uno(p["FT"])
    p["es_fft"] = _uno(p["FFT"])

    resumen = {"año": año, "personas_pet_muestra": int(len(p))}
    # Ocupados que no están en Fuerza de trabajo (no debería pasar)
    ocu_fuera = ocu[ocu["es_ocu"]].merge(fac[LLAVE_UNION], on=LLAVE_UNION).merge(p[LLAVE_UNION], on=LLAVE_UNION, how="left", indicator=True)
    resumen["ocupados_fuera_de_pet"] = int((ocu_fuera["_merge"] == "left_only").sum())
    resumen["ft_distinto_de_ocu_mas_des"] = int((p["es_ft"] != (p["es_ocu"] | p["es_des"])).sum())
    resumen["ocu_y_des_a_la_vez"] = int((p["es_ocu"] & p["es_des"]).sum())

    p["cod_divipola"] = p["DPTO"].astype(str).str.strip().str.zfill(2)
    p["id_año"] = año
    sexo = pd.to_numeric(p["P3271"], errors="coerce")
    resumen["sin_sexo_muestra"] = int(sexo.isna().sum())
    p["sexo"] = sexo.map(SEXO)
    nivel = pd.to_numeric(p["P3042"], errors="coerce")
    nuevos = sorted(set(nivel.dropna().astype(int)) - set(EDUCACION))
    if nuevos:
        raise SystemExit(f"[{año}] códigos de P3042 sin grupo: {nuevos}")
    resumen["sin_nivel_educativo_muestra"] = int(nivel.isna().sum())
    p["edu_id"] = nivel.map(lambda v: EDU_ID[EDUCACION[int(v)]] if pd.notna(v) else EDU_SIN_DATO).astype(int)
    if p["sexo"].isna().any():
        raise SystemExit(f"[{año}] {int(p['sexo'].isna().sum())} personas sin sexo (P3271). Revisa el archivo.")

    fex = p["FEX_DPTO"]
    ing = pd.to_numeric(p["INGLABO"], errors="coerce")
    p["PET"] = fex
    p["FT"] = fex * p["es_ft"]
    p["OCU"] = fex * p["es_ocu"]
    p["DES"] = fex * p["es_des"]
    p["FFT"] = fex * p["es_fft"]
    p["ING_SUMA"] = (ing.fillna(0) * fex).where(p["es_ocu"], 0.0)
    p["OCU_ING_VALIDO"] = fex.where(p["es_ocu"] & ing.notna(), 0.0)

    medidas_a = ["PET", "FT", "OCU", "DES", "FFT", "ING_SUMA", "OCU_ING_VALIDO"]
    cubo_a = p.groupby(CLAVES_A, as_index=False)[medidas_a].sum()

    o = p[p["es_ocu"]].copy()
    rama = pd.to_numeric(o["RAMA2D_R4"], errors="coerce")
    nuevos = sorted(set(rama.dropna().astype(int)) - set(DIVISIONES))
    if nuevos:
        raise SystemExit(f"[{año}] códigos de actividad sin ID en DIVISIONES: {nuevos}")
    resumen["ocupados_sin_rama_muestra"] = int(rama.isna().sum())
    o["ACT_id"] = rama.fillna(0).astype(int).map(lambda c: DIVISIONES[c][0])  # sin dato -> ACT 1, como el código 0
    cubo_b = o.groupby(CLAVES_B, as_index=False)[["OCU", "ING_SUMA", "OCU_ING_VALIDO"]].sum()

    # Tabla C (fase 2): cesantes por actividad del último empleo
    d = p[p["es_des"]].copy()
    rama_d = pd.to_numeric(d["RAMA2D_D_R4"], errors="coerce")
    d = d[rama_d.notna()]
    rama_d = rama_d.dropna().astype(int)
    nuevos = sorted(set(rama_d) - set(DIVISIONES))
    if nuevos:
        raise SystemExit(f"[{año}] códigos de actividad (último empleo) sin ID en DIVISIONES: {nuevos}")
    d["ACT_id"] = rama_d.map(lambda c: DIVISIONES[c][0])
    d["DES_CES"] = d["DES"]
    cubo_c = d.groupby(CLAVES_B, as_index=False)[["DES_CES"]].sum()
    resumen["desocupados_expandido"] = float(p["DES"].sum())
    resumen["cesantes_expandido"] = float(d["DES"].sum())

    o_ = p[p["es_ocu"]]
    resumen["ocupados_sin_ingreso_expandido"] = float(o_["FEX_DPTO"][ing[p["es_ocu"]].isna()].sum())
    resumen["ocupados_expandido"] = float(o_["FEX_DPTO"].sum())
    resumen["pet_no_sabe_expandido"] = float(fex[p["edu_id"] == EDU_SIN_DATO].sum())
    resumen["pet_sin_p3042_expandido"] = float(fex[nivel.isna()].sum())

    RUTA_CACHE.mkdir(parents=True, exist_ok=True)
    cubo_a.to_csv(RUTA_CACHE / f"cubo_edu_{año}.csv", index=False)
    cubo_b.to_csv(RUTA_CACHE / f"cubo_act_{año}.csv", index=False)
    cubo_c.to_csv(RUTA_CACHE / f"cubo_ces_{año}.csv", index=False)
    (RUTA_CACHE / f"resumen_{año}.json").write_text(json.dumps(resumen, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"[{año}] caché guardada: {len(cubo_a)} filas (A), {len(cubo_b)} filas (B) y {len(cubo_c)} filas (C)")


def _leer(nombre):
    return pd.read_csv(RUTA_SALIDA / nombre, sep=";", decimal=",", dtype={"cod_divipola": str})


def _comparar(a, b, col_a, col_b, claves, etiqueta, rtol=1e-6):
    m = a.merge(b, on=claves, how="outer", indicator=True)
    solo = m["_merge"].value_counts().to_dict()
    ambos = m[m["_merge"] == "both"].copy()
    ambos["dif"] = ambos[col_a] - ambos[col_b]
    ambos["dif_rel"] = ambos["dif"].abs() / ambos[col_b].abs().clip(lower=1e-9)
    malos = ambos[ambos["dif_rel"] > rtol]
    linea = (f"{etiqueta}: {len(ambos)} filas en ambos, {solo.get('left_only', 0)} solo en el cubo, "
             f"{solo.get('right_only', 0)} solo en la tabla actual; {len(malos)} con diferencia > {rtol:g} "
             f"(máx. {ambos['dif_rel'].max():.2e} relativa)")
    return linea, malos


def unir_y_validar():
    cache_a = sorted(RUTA_CACHE.glob("cubo_edu_*.csv"))
    if not cache_a:
        raise SystemExit("No hay cachés todavía. Corre primero: python mercado_laboral_cubos.py 2024")
    a = pd.concat([pd.read_csv(f, dtype={"cod_divipola": str}) for f in cache_a], ignore_index=True)
    b = pd.concat([pd.read_csv(f, dtype={"cod_divipola": str}) for f in sorted(RUTA_CACHE.glob("cubo_act_*.csv"))], ignore_index=True)
    a = a.sort_values(CLAVES_A).reset_index(drop=True)
    b = b.sort_values(CLAVES_B).reset_index(drop=True)
    validar_llaves(a, nombre="Cubo A · educación")
    validar_llaves(b, nombre="Cubo B · actividad")
    a.to_csv(RUTA_SALIDA / "fact_mercado_edu.csv", sep=";", decimal=",", index=False)
    b.to_csv(RUTA_SALIDA / "fact_mercado_act.csv", sep=";", decimal=",", index=False)
    cache_c = sorted(RUTA_CACHE.glob("cubo_ces_*.csv"))
    c = pd.DataFrame(columns=CLAVES_B + ["DES_CES"])
    if cache_c:
        c = pd.concat([pd.read_csv(f, dtype={"cod_divipola": str}) for f in cache_c], ignore_index=True)
        c = c.sort_values(CLAVES_B).reset_index(drop=True)
        validar_llaves(c, nombre="Cubo C · cesantes por actividad")
        c.to_csv(RUTA_SALIDA / "fact_mercado_ces.csv", sep=";", decimal=",", index=False)

    años = sorted(a["id_año"].unique())
    out = [f"Cubos de Mercado laboral — años {', '.join(map(str, años))}",
           f"fact_mercado_edu.csv: {len(a)} filas · fact_mercado_act.csv: {len(b)} filas · "
           f"fact_mercado_ces.csv: {len(c)} filas (años {sorted(c['id_año'].unique().tolist()) if len(c) else '—'})", ""]
    k = ["cod_divipola", "id_año"]

    # 1. OCU de B = OCU de A = Total_OCU de fact_to
    sa = a.groupby(k, as_index=False)[["PET", "FT", "OCU", "DES", "FFT"]].sum()
    sb = b.groupby(k, as_index=False)["OCU"].sum().rename(columns={"OCU": "OCU_B"})
    to, td, tgp = _leer("fact_to.csv"), _leer("fact_td.csv"), _leer("fact_tgp.csv")
    to, td, tgp = (t[t["id_año"].isin(años)] for t in (to, td, tgp))
    out.append("1. Ocupados: tabla B contra tabla A, y contra fact_to")
    l, _ = _comparar(sb, sa[k + ["OCU"]], "OCU_B", "OCU", k, "   Σ OCU (B) vs Σ OCU (A)")
    out.append(l)
    # 2. Niveles de A contra los anexos del DANE (vienen redondeados a la persona: se acepta 0,05 %)
    out.append("2. Niveles de la tabla A contra fact_to / fact_td / fact_tgp (los anexos vienen redondeados)")
    for col_a, tabla, col_b in (("OCU", to, "Total_OCU"), ("PET", tgp, "Total_PET"), ("FT", tgp, "Total_FT"),
                                ("DES", td, "Total_Desocupados"), ("FFT", td, "Total_FFT")):
        l, malos = _comparar(sa[k + [col_a]], tabla[k + [col_b]], col_a, col_b, k, f"   {col_a} vs {col_b}", rtol=5e-4)
        out.append(l)
        for _, r in malos.head(8).iterrows():
            out.append(f"      {r['cod_divipola']} {r['id_año']}: cubo {r[col_a]:,.0f} · anexo {r[col_b]:,.0f} ({r['dif_rel']:.3%})")
    # 3. Tasas recalculadas
    out.append("3. Tasas recalculadas desde los niveles del cubo contra las publicadas")
    sa["TD"] = sa["DES"] / sa["FT"] * 100
    sa["TGP"] = sa["FT"] / sa["PET"] * 100
    sa["TO"] = sa["OCU"] / sa["PET"] * 100
    for tasa, tabla, col in (("TD", td, "Tasa_Desocupacion_total"), ("TGP", tgp, "TGP_total"), ("TO", to, "TO_Total")):
        m = sa[k + [tasa]].merge(tabla[k + [col]], on=k)
        d = (m[tasa] - m[col]).abs()
        out.append(f"   {tasa}: {len(m)} departamentos-año · diferencia máxima {d.max():.4f} puntos · promedio {d.mean():.4f}")
    # sexo
    sx = a.groupby(k + ["sexo"], as_index=False)["OCU"].sum().pivot_table(index=k, columns="sexo", values="OCU").reset_index()
    m = sx.merge(to[k + ["Hombres_OCU", "Mujeres_OCU"]], on=k)
    out.append(f"   Ocupados por sexo: diferencia relativa máxima H {((m['H'] - m['Hombres_OCU']).abs() / m['Hombres_OCU']).max():.3%}, "
               f"M {((m['M'] - m['Mujeres_OCU']).abs() / m['Mujeres_OCU']).max():.3%}")
    # 4. Reproducir el Bloque 2
    out.append("4. Reproducir el Bloque 2 (fact_ocu_act, fact_ocu_edu, fact_ocu_ing)")
    act = _leer("fact_ocu_act.csv")
    act = act[act["id_año"].isin(años)]
    ba = b.groupby(k + ["ACT_id"], as_index=False)[["OCU", "ING_SUMA"]].sum()
    l, malos = _comparar(ba[k + ["ACT_id", "OCU"]], act[k + ["ACT_id", "OCU_Expandida"]], "OCU", "OCU_Expandida", k + ["ACT_id"], "   actividad")
    out.append(l)
    edu = _leer("fact_ocu_edu.csv")
    edu = edu[edu["id_año"].isin(años)]
    ae = a[a["OCU"] > 0].groupby(k + ["edu_id"], as_index=False)["OCU"].sum()
    l, malos_e = _comparar(ae, edu[k + ["edu_id", "OCU_Expandida"]], "OCU", "OCU_Expandida", k + ["edu_id"], "   educación")
    out.append(l)
    ing = _leer("fact_ocu_ing.csv")
    ing = ing[ing["id_año"].isin(años)]
    ba["ING_PROM"] = ba["ING_SUMA"] / ba["OCU"]
    l, _ = _comparar(ba[ba["OCU"] > 0][k + ["ACT_id", "ING_PROM"]], ing[k + ["ACT_id", "INGRESO_PROMEDIO"]],
                     "ING_PROM", "INGRESO_PROMEDIO", k + ["ACT_id"], "   ingreso (ING_SUMA / OCU)")
    out.append(l)
    for año in años:
        out.append(f"   filas {año}: actividad {len(ba[ba['id_año'] == año])} (tabla actual {len(act[act['id_año'] == año])}) · "
                   f"educación {len(ae[ae['id_año'] == año])} (tabla actual {len(edu[edu['id_año'] == año])})")
    # 5. Sin dato
    out.append("5. Personas sin dato")
    for f in sorted(RUTA_CACHE.glob("resumen_*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        out.append(f"   {r['año']}: «No sabe / No informa» en la PET {r['pet_no_sabe_expandido']:,.0f} personas "
                   f"(de ellas {r['pet_sin_p3042_expandido']:,.0f} sin P3042 en el archivo) · ocupados sin ingreso "
                   f"{r['ocupados_sin_ingreso_expandido']:,.0f} de {r['ocupados_expandido']:,.0f} "
                   f"({r['ocupados_sin_ingreso_expandido'] / r['ocupados_expandido']:.1%})")
        out.append(f"      revisión de consistencia (muestra): FT≠OCU+DES {r['ft_distinto_de_ocu_mas_des']}, "
                   f"ocupado y desocupado a la vez {r['ocu_y_des_a_la_vez']}, ocupados fuera de la PET {r['ocupados_fuera_de_pet']}, "
                   f"ocupados sin rama {r['ocupados_sin_rama_muestra']}")
    # 6. Tabla C: los cesantes no pueden superar a los desocupados de la tabla A
    if len(c):
        out.append("6. Tabla C (cesantes por actividad del último empleo)")
        sc = c.groupby(k, as_index=False)["DES_CES"].sum().merge(sa[k + ["DES"]], on=k)
        out.append(f"   {len(sc)} departamentos-año · cesantes > desocupados en {int((sc['DES_CES'] > sc['DES'] + 0.5).sum())} "
                   f"· cesantes / desocupados: {(sc['DES_CES'] / sc['DES']).min():.1%} a {(sc['DES_CES'] / sc['DES']).max():.1%}")
        bc = sc[sc["cod_divipola"] == "13"]
        for _, r in bc.iterrows():
            out.append(f"   Bolívar {r['id_año']}: {r['DES_CES']:,.0f} cesantes de {r['DES']:,.0f} desocupados")
    # Bolívar
    bol = a[a["cod_divipola"] == "13"].groupby("id_año")[["OCU", "ING_SUMA", "OCU_ING_VALIDO"]].sum()
    out.append("")
    for año, r in bol.iterrows():
        out.append(f"Bolívar {año}: {r['OCU']:,.0f} ocupados · ingreso promedio {r['ING_SUMA'] / r['OCU']:,.0f} "
                   f"(contando 0 a quien no reporta) · {r['ING_SUMA'] / r['OCU_ING_VALIDO']:,.0f} (solo quienes reportan)")
    texto = "\n".join(out)
    (RUTA_CACHE / "validacion_cubos.txt").write_text(texto, encoding="utf-8")
    print(texto)
    print(f"\nGuardado en: {RUTA_SALIDA} y {RUTA_CACHE / 'validacion_cubos.txt'}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        procesar_año(int(sys.argv[1]))
    unir_y_validar()
