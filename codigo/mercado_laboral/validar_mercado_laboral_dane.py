"""Valida los cubos de Mercado laboral (CSV_Indicadores/Desempleo) contra el anexo departamental del DANE
(GEIH, «Mercado laboral – Departamentos», Data_original/_descargas_crudas/2025_dane_geih-departamentos.xls):
  1) PET, fuerza de trabajo, ocupados, desocupados y fuera de la fuerza de trabajo: total, hombres y mujeres, 23 departamentos, 2022-2025.
  2) Ocupados por rama de actividad (13 ramas CIIU 4 A.C. + total): las 88 divisiones del cubo se agrupan en las ramas del DANE.
Uso:  python validar_mercado_laboral_dane.py <prefijo de salida>   (deja <prefijo>_totales_sexo.csv y <prefijo>_ramas.csv)
El anexo trae cifras en miles con 3 decimales: una diferencia de hasta 0,5 personas es redondeo.
No validable con este anexo: ocupados por rama × sexo, nivel educativo e ingreso (el DANE no los publica a nivel departamental).
"""
import pandas as pd, numpy as np, sys, io, unicodedata
import os
from pathlib import Path
from bolivar_en_cifras.procesamiento.config import archivo_entrada, procesado_referencia, RUTA_DIMENSIONES
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ANX = archivo_entrada("mercado_laboral", "2025_dane_geih-departamentos.xls")
CSV = Path(os.environ.get("BEC_VALIDAR_MERCADO_LABORAL", procesado_referencia("mercado_laboral")))
OUT = sys.argv[1] if len(sys.argv) > 1 else None
norm = lambda s: "".join(c for c in unicodedata.normalize("NFD", str(s).lower().strip()) if unicodedata.category(c) != "Mn")

def rd(f):
    ruta = RUTA_DIMENSIONES / f.split("/", 1)[1] if f.startswith("_dimensiones/") else CSV / f.split("/", 1)[1]
    return pd.read_csv(ruta, sep=";", decimal=",", dtype={"cod_divipola": str}, encoding="utf-8-sig")
CA, CB = rd("Desempleo/fact_mercado_edu.csv"), rd("Desempleo/fact_mercado_act.csv")
terr = rd("_dimensiones/dim_territorio.csv")
cod = {norm(r.nombre): r.cod_divipola for r in terr[terr.nivel == "Departamento"].itertuples()}

x = pd.ExcelFile(ANX)

def bloques(hoja):
    d = x.parse(hoja, header=None)
    idx = [i for i in range(len(d) - 1) if str(d.iat[i + 1, 0]).strip() == "Concepto"]
    out = {}
    for i in idx:
        dep = str(d.iat[i, 0]).strip()
        # fila de años: la primera con 2015/2007... en col 1
        j = i + 2
        años = [int(v) for v in d.iloc[j, 1:].dropna()]
        k = j + 1
        fin = next((m for m in range(k, len(d)) if str(d.iat[m, 0]).strip() == "Concepto"), len(d)) - 2
        for m in range(k, min(fin + 1, len(d))):
            nombre = d.iat[m, 0]
            if isinstance(nombre, str):
                vals = pd.to_numeric(d.iloc[m, 1:1 + len(años)], errors="coerce").tolist()
                out[(dep, nombre.strip())] = dict(zip(años, vals))
    return out

# ---- 1. Totales, hombres, mujeres
CONC = {"PET": "Población en edad de trabajar (PET)", "FT": "Fuerza de trabajo", "OCU": "Población ocupada",
        "DES": "Población desocupada", "FFT": "Población fuera de la fuerza de trabajo"}
filas = []
for hoja, sx in (("Departamentos anual", None), ("Departamentos anual hombres", "H"), ("Departamentos anual mujeres", "M")):
    bl = bloques(hoja)
    for (dep, conc), serie in bl.items():
        for k, nom in CONC.items():
            if conc == nom:
                for año, v in serie.items():
                    if 2022 <= año <= 2025 and norm(dep) in cod:
                        filas.append(dict(nivel="total" if sx is None else "sexo", sexo=sx or "T", cod_divipola=cod[norm(dep)], depto=dep, año=año, medida=k, dane=v * 1000))
D = pd.DataFrame(filas)
cols = {"PET": "PET", "FT": "FT", "OCU": "OCU", "DES": "DES", "FFT": "FFT"}
tabla = CA.melt(id_vars=["cod_divipola", "id_año", "sexo", "edu_id"], value_vars=list(cols), var_name="medida", value_name="v")
tab_sx = tabla.groupby(["cod_divipola", "id_año", "sexo", "medida"], as_index=False).v.sum().rename(columns={"id_año": "año"})
tab_t = tabla.groupby(["cod_divipola", "id_año", "medida"], as_index=False).v.sum().rename(columns={"id_año": "año"}); tab_t["sexo"] = "T"
tab = pd.concat([tab_sx, tab_t])
M = D.merge(tab, on=["cod_divipola", "año", "sexo", "medida"], how="left")
M["dif"] = M.v - M.dane; M["dif_pct"] = M["dif"] / M.dane * 100
print("1) comparaciones:", len(M), "| sin dato en el cubo:", int(M.v.isna().sum()))
print("   departamentos DANE comparados:", M.cod_divipola.nunique())
r = M.dropna(subset=["v"])
print("   |dif| máx personas:", round(r["dif"].abs().max(), 1), "| |dif| máx %:", round(r.dif_pct.abs().max(), 4))
for t in (0.001, 0.01, 0.1, 1):
    print(f"   celdas con |dif| ≤ {t} %:", int((r.dif_pct.abs() <= t).sum()), "de", len(r))
print(r.groupby(["sexo", "medida"]).dif_pct.apply(lambda s: s.abs().max()).unstack().round(4).to_string())
print("   mayores diferencias:")
print(r.reindex(r.dif_pct.abs().sort_values(ascending=False).index).head(8)[["depto", "año", "sexo", "medida", "dane", "v", "dif", "dif_pct"]].to_string())

# tasas
piv = r[r.sexo == "T"].pivot_table(index=["cod_divipola", "depto", "año"], columns="medida", values=["dane", "v"])
td_d, td_c = piv[("dane", "DES")] / piv[("dane", "FT")] * 100, piv[("v", "DES")] / piv[("v", "FT")] * 100
print("   tasa de desempleo: dif máx (pp):", round((td_d - td_c).abs().max(), 4))

# ---- 2. Ocupados por rama
RAMAS = {
 "Agricultura, ganadería, caza, silvicultura y pesca": [2, 3, 4],
 "Explotación de minas y canteras": [5, 6, 7, 8, 9],
 "Industrias manufactureras": list(range(10, 33)),
 "Suministro de electricidad, gas, agua y gestión de desechos": [33, 34, 35, 36, 87],
 "Construcción": [37, 38, 39],
 "Comercio y reparación de vehículos": [40, 41, 42],
 "Alojamiento y servicios de comida": [48, 49],
 "Transporte y almacenamiento": [43, 44, 45, 46, 47],
 "Información y comunicaciones": [50, 51, 52, 53, 54, 55],
 "Actividades financieras y de seguros": [56, 57, 58],
 "Actividades inmobiliarias": [59],
 "Actividades profesionales, científicas, técnicas y de servicios administrativos": list(range(60, 73)),
 "Administración pública y defensa, educación y atención de la salud humana": [73, 74, 75, 76, 77],
 "Actividades artísticas, entretenimiento, recreación y otras actividades de servicios": [78, 79, 80, 81, 82, 83, 84, 85, 86, 88],
}
m = {a: r_ for r_, ids in RAMAS.items() for a in ids}
CB["rama"] = CB.ACT_id.map(m).fillna("No informa")
nuestro = CB.groupby(["cod_divipola", "id_año", "rama"], as_index=False).OCU.sum().rename(columns={"id_año": "año", "OCU": "v"})
bl = bloques("Ocu ramas anual  Dptos CIIU 4")
f2 = []
for (dep, conc), serie in bl.items():
    if norm(dep) not in cod: continue
    for año, v in serie.items():
        if 2022 <= año <= 2025:
            f2.append(dict(cod_divipola=cod[norm(dep)], depto=dep, año=año, rama=conc if conc in RAMAS else ("No informa" if conc == "No informa" else ("TOTAL" if conc == "Total ocupados" else conc)), dane=v * 1000))
D2 = pd.DataFrame(f2)
print("\n2) ramas DANE:", sorted(D2.rama.unique())[:20])
M2 = D2.merge(nuestro, on=["cod_divipola", "año", "rama"], how="left")
tot = nuestro.groupby(["cod_divipola", "año"], as_index=False).v.sum().assign(rama="TOTAL")
M2 = M2.merge(tot, on=["cod_divipola", "año", "rama"], how="left", suffixes=("", "_t"))
M2["v"] = M2.v.fillna(M2.v_t)
M2["v"] = M2.v.fillna(0)
M2["dif"] = M2.v - M2.dane; M2["dif_pct"] = np.where(M2.dane > 0, M2["dif"] / M2.dane * 100, np.nan)
rr = M2[M2.rama != "No informa"]
print("   comparaciones:", len(rr), "| rama TOTAL |dif| máx personas:", round(rr[rr.rama == "TOTAL"]["dif"].abs().max(), 1))
rr2 = rr[rr.rama != "TOTAL"]
print("   por rama, |dif| máx personas:", round(rr2["dif"].abs().max(), 1), "| |dif| máx % (ramas ≥ 1.000 personas):", round(rr2[rr2.dane >= 1000].dif_pct.abs().max(), 4))
for t in (0.001, 0.01, 0.1, 1):
    print(f"   celdas rama con |dif| ≤ {t} %:", int((rr2[rr2.dane >= 1000].dif_pct.abs() <= t).sum()), "de", int((rr2.dane >= 1000).sum()))
print(rr2.reindex(rr2.dif.abs().sort_values(ascending=False).index).head(10)[["depto", "año", "rama", "dane", "v", "dif", "dif_pct"]].to_string(max_colwidth=40))
print("   Bolívar 2025:")
print(rr[(rr.cod_divipola == "13") & (rr.año == 2025)][["rama", "dane", "v", "dif"]].round(1).to_string(max_colwidth=60))
if OUT:
    M.to_csv(OUT + "_totales_sexo.csv", index=False, encoding="utf-8-sig", sep=";", decimal=",")
    M2.to_csv(OUT + "_ramas.csv", index=False, encoding="utf-8-sig", sep=";", decimal=",")
