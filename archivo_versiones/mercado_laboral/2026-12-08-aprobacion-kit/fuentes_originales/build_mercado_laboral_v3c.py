# build_mercado_laboral_v3b.py — (v3c: portada «paisaje de Bolívar por capas») (v3, 4-dic-2026: rediseño — mapa, ranking con IC, vistas alternativas del Sankey; v2: CV de las ramas) arma el tablero HTML de mercado laboral de Bolívar en Cifras (un solo archivo autónomo)
# Método de los tableros de Bolívar en Cifras: lee los CSV finales, compacta los datos e inyecta el JSON en la plantilla.
# Área de Investigaciones Económicas, Cámara de Comercio de Cartagena — 3-dic-2026
# Entradas (data/final/bolivar_en_cifras_23dptos/):
#   tablero/indicadores_v2.csv (scripts 52 y 53), sankey_100personas_v2.csv (46 v2), retrato_informal_<año>.csv (51),
#   tablero/ramas.csv (52), tablero/turismo_grupos.csv (54), tablero/ingreso_grupos.csv (52), calculadora_ingreso_2024_2025_v2.csv (45 v2)
# Salida: outputs/tablero_mercado_laboral/mercado_laboral_v3.html
# Uso: python build_mercado_laboral_v3.py   (solo biblioteca estándar)
import csv, json, pathlib, datetime, sys
sys.stdout.reconfigure(encoding="utf-8")
SIS = pathlib.Path(__file__).resolve().parents[2]
F = SIS / "data/final/bolivar_en_cifras_23dptos"
T = F / "tablero"
OUT = SIS / "outputs/tablero_mercado_laboral"; OUT.mkdir(parents=True, exist_ok=True)

def leer(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
def num(x, d=None):
    if x in ("", "NA", None): return None
    v = float(x); return round(v, d) if d is not None else v
def b(x): return {"TRUE": True, "FALSE": False}.get(x)

ind = leer(T / "indicadores_v2.csv")
indicadores = [{"d": r["cod_divipola"], "a": int(r["id_año"]), "s": r["sexo"], "i": r["ind"], "est": num(r["est"], 4), "li": num(r["li"], 4),
                "ls": num(r["ls"], 4), "cv": num(r["cv"], 2), "calidad": r["calidad"] or None, "cambio": num(r["cambio"], 4), "sig": b(r["significativo"])}
               for r in ind]
dptos = sorted({(r["cod_divipola"], r["departamento"]) for r in ind}, key=lambda x: x[1])
anios = sorted({int(r["id_año"]) for r in ind})

sankey = [{"d": r["cod_divipola"], "a": int(r["id_año"]), "s": r["sexo"], "o": r["origen"], "t": r["destino"], "v": num(r["por_100"], 2),
           "p": num(r["personas"], 0), "calidad": r["calidad"]} for r in leer(F / "sankey_100personas_v2.csv")]

retrato, retrato_anios = [], []
for y in anios:
    p = F / f"retrato_informal_v2_{y}.csv"            # v3: script 51 v2 (agrega el corte «rama»); si falta, la versión anterior
    if not p.exists(): p = F / f"retrato_informal_{y}.csv"
    if not p.exists(): continue
    retrato_anios.append(y)
    retrato += [{"d": r["cod_divipola"], "a": y, "c": r["corte"], "g": r["grupo"], "v": num(r["pct_informal"], 2), "li": num(r["li"], 2), "ls": num(r["ls"], 2),
                 "cal": r["calidad"], "part": num(r["part_en_informales"], 2)} for r in leer(p)
                if r["corte"] not in ("rama", "tamano")]   # v3c: cortes nuevos del 51 v2 que el tablero no muestra (no viajan en el HTML)

ramas = [{"d": r["cod_divipola"], "a": int(r["id_año"]), "r": r["rama"], "pct": num(r["pct"], 3), "ocu": num(r["ocupados"], 0), "cv": num(r["cv_pct"], 3), "cal": r["calidad"]}
         for r in leer(T / "ramas.csv")]
CORTO = {"Agricultura, ganadería, caza, silvicultura y pesca": "Agro y pesca", "Explotación de minas y canteras": "Minería",
         "Industrias manufactureras": "Industria", "Suministro de electricidad, gas, agua y gestión de desechos": "Electricidad, gas y agua",
         "Construcción": "Construcción", "Comercio y reparación de vehículos": "Comercio", "Alojamiento y servicios de comida": "Alojamiento y comida",
         "Transporte y almacenamiento": "Transporte", "Información y comunicaciones": "Información y comunicaciones",
         "Actividades financieras y de seguros": "Financieras", "Actividades inmobiliarias": "Inmobiliarias",
         "Actividades profesionales, científicas, técnicas y de servicios administrativos": "Profesionales y administrativas",
         "Administración pública y defensa, educación y atención de la salud humana": "Adm. pública, educación y salud",
         "Actividades artísticas, entretenimiento, recreación y otras actividades de servicios": "Arte, recreación y otros servicios"}
# v3c: redondeo controlado (mayor residuo) de los ocupados por rama: los enteros suman exactamente el total de ocupados redondeado
OCU_TOT = {(r["d"], r["a"]): r["est"] for r in indicadores if r["i"] == "OCU" and r["s"] == "total"}
_cruda = {(r["cod_divipola"], int(r["id_año"]), r["rama"]): float(r["ocupados"]) for r in leer(T / "ramas.csv") if r["ocupados"] not in ("", "NA")}
for k in OCU_TOT:
    grp = [r for r in ramas if (r["d"], r["a"]) == k and not r["r"].startswith("Actividades características") and (r["d"], r["a"], r["r"]) in _cruda]
    if not grp: continue
    x = {id(r): _cruda[(r["d"], r["a"], r["r"])] for r in grp}
    assert abs(sum(x.values()) - OCU_TOT[k]) < 1, (k, sum(x.values()), OCU_TOT[k])   # en la fuente la suma cuadra
    base = {i: int(v) for i, v in x.items()}; falta = round(OCU_TOT[k]) - sum(base.values())
    for i in sorted(x, key=lambda i: x[i] - base[i], reverse=True)[:falta]: base[i] += 1
    for r in grp: r["ocu"] = base[id(r)]
faltan = {r["r"] for r in ramas} - set(CORTO) - {"No informa", "Actividades características del turismo (CST)"}
assert not faltan, faltan

turismo_grupos = [{"d": r["cod_divipola"], "a": int(r["id_año"]), "g": r["grupo"], "pct": num(r["pct"], 2), "cal": r["calidad"]}
                  for r in leer(T / "turismo_grupos.csv")]
ingreso = [{"d": r["cod_divipola"], "a": int(r["id_año"]), "c": r["corte"], "g": r["grupo"], "v": num(r["mediana_real"], 0), "cv": num(r["cv"], 2),
            "n": int(r["n"]), "cal": r["calidad"]} for r in leer(T / "ingreso_grupos.csv")]
calc = [{"d": r["cod_divipola"], "s": r["sexo"], "e": r["edad_g"], "u": r["edu4"], "f": r["formalidad"], "v": num(r["mediana_real"], 0),
         "li": num(r["li"], 0), "ls": num(r["ls"], 0), "n": int(r["n"]), "ok": r["publicable"] == "TRUE"} for r in leer(F / "calculadora_ingreso_2024_2025_v2.csv")]
calc_edu = ["Hasta primaria", "Secundaria y media", "Técnica o tecnológica", "Universitaria o posgrado"]
assert {c["u"] for c in calc} <= set(calc_edu), {c["u"] for c in calc}

for r in retrato:
    if r["c"] == "rama": r["g"] = CORTO.get(r["g"], r["g"])
# ---- mapa (v3): límites oficiales del DANE, MGN 2024 (capa MGN_ADM_DPTO_POLITICO), simplificados por geo_mgn_a_geojson.py ----
g = json.loads((SIS / "data/aux/geo/mgn2024_departamentos_simplificado.geo.json").read_text(encoding="utf-8"))
geo = {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"name": f["properties"]["DPTO"]}, "geometry": f["geometry"]} for f in g["features"]]}
assert len(geo["features"]) == 33
def centroide(geom):                       # centroide del anillo exterior más grande (para el pulso del mapa)
    def cen(r):
        A = cx = cy = 0.0
        for (x1, y1), (x2, y2) in zip(r[:-1], r[1:]):
            c = x1 * y2 - x2 * y1; A += c; cx += (x1 + x2) * c; cy += (y1 + y2) * c
        return abs(A) / 2, (cx / (3 * A), cy / (3 * A)) if A else r[0]
    return max((cen(poly[0]) for poly in geom["coordinates"]), key=lambda t: t[0])[1]
centros = {f["properties"]["name"]: [round(c, 3) for c in centroide(f["geometry"])] for f in geo["features"]}

# ---- salario mínimo (v3) en pesos de 2025, con el mismo IPC que deflacta el ingreso (code/44: base = promedio IPC ene-dic 2025) ----
# Decretos: 1724 de 2021 (2022: $1.000.000), 2613 de 2022 (2023: $1.160.000), 2292 de 2023 (2024: $1.300.000), 1572 de 2024 (2025: $1.423.500)
SMMLV = {2022: (1000000, "Decreto 1724 de 2021"), 2023: (1160000, "Decreto 2613 de 2022"), 2024: (1300000, "Decreto 2292 de 2023"), 2025: (1423500, "Decreto 1572 de 2024")}
ipc = leer(SIS / "data/raw/IPC_total_nacional_indice_base2018_ago2026.csv")
prom = lambda y: sum(float(r["ipc"]) for r in ipc if int(r["anio"]) == y) / 12
assert all(sum(1 for r in ipc if int(r["anio"]) == y) == 12 for y in SMMLV)
smmlv = {y: {"nominal": v, "real2025": round(v * prom(2025) / prom(y)), "norma": n} for y, (v, n) in SMMLV.items()}
print("SMMLV en pesos de 2025:", {y: x["real2025"] for y, x in smmlv.items()})

D = {"geo": geo, "centros": centros, "smmlv": smmlv, "version": f"Versión de revisión, generada el {datetime.date.today():%d-%m-%Y}.", "dptos": dptos, "anios": anios,
     "indicadores": indicadores, "sankey": sankey, "retrato": retrato, "retrato_anios": retrato_anios, "ramas": ramas, "ramas_corto": CORTO,
     "turismo_grupos": turismo_grupos, "ingreso": ingreso, "calc": calc, "calc_edu": calc_edu}
html = (pathlib.Path(__file__).parent / "plantilla_mercado_laboral_v3c.html").read_text(encoding="utf-8")
assert "/*__DATA__*/null" in html
salida = OUT / "mercado_laboral_v3c.html"
salida.write_text(html.replace("/*__DATA__*/null", json.dumps(D, ensure_ascii=False, separators=(",", ":"))), encoding="utf-8")
print(salida, f"{salida.stat().st_size/1024:.0f} KB", "| indicadores:", len(indicadores), "| sankey:", len(sankey), "| retrato:", len(retrato),
      "años", retrato_anios, "| ramas:", len(ramas), "| ingreso:", len(ingreso), "| calculadora:", len(calc))
