"""
Industria — EMMET territorial (mensual) y EAM (anual) por departamento
Reemplaza las celdas del notebook que leían «Matriz_industria (version 1).xlsx».

Fuente: DANE (lo baja descargar_industria.py)
  - fact_ind1 / fact_ind2 / fact_ind3: EMMET con enfoque territorial, hoja «Var y Cont Anual Desagreg Dp»
    de cada anexo mensual: variación anual real (%) y contribución al departamento de la producción
    (ind1), las ventas (ind2) y el empleo (ind3), por departamento y clase industrial. El tablero original
    era exactamente esa hoja, mes a mes (comprobado con jun-2025 y mar-2023/mar-2024).
  - fact_ind5: EAM, cuadro 3.9 «Variables principales según departamentos y grupos industriales»
    (CIIU Rev. 4, 3 dígitos), para los departamentos del Caribe que publica el DANE.
  - fact_ind4: productividad media laboral = producción bruta ÷ total de personal ocupado (cuadro 3.9 de la
    EAM), a precios constantes de 2022 con el IPP de diciembre de la industria (producción nacional):
        productividad = PB / personal × IPP_industria(dic-2022) / IPP_industria(dic del año)
    Reproduce exacto el original (308 de 308 filas comparables, diferencia 0), comprobado el 16-oct-2026.

Llaves (modelo común, ENCARGO_6 §9): cod_divipola (texto), id_año (año real), id_mes (1 a 12).
Ya no se generan año_industria, mes_industria ni dep_industria. clases_industria (IDs fijos del original)
y descripcion_nacional se quedan.

Uso:       python descargar_industria.py   (primero)
           python industria.py
Resultado: CSV_Indicadores/Industria/  fact_ind1.csv, fact_ind2.csv, fact_ind3.csv, fact_ind4.csv, fact_ind5.csv,
           clases_industria.csv, descripcion_nacional.csv
"""

import re
import unicodedata

import pandas as pd

from config import RUTA_CSV_INDICADORES, RUTA_DATA_ORIGINAL
from dimensiones import cod_territorio, validar_llaves

RUTA_EMMET = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "industria_emmet"
RUTA_EAM = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "industria_eam"
RUTA_SALIDA = RUTA_CSV_INDICADORES / "Industria"

# IDs fijos del tablero original (clases_industria.csv)
CLASES = ["Alimentos y bebidas", "Textiles y confecciones", "Curtido de cuero y calzado", "Madera y muebles",
          "Papel e imprentas", "Sustancias y productos químicos, farmacéuticos, de caucho y plástico",
          "Minerales no metálicos", "Productos metálicos", "Resto de industria", "Textiles, confecciones y cuero",
          "Vehículos de transporte, carrocerías, autopartes y otro equipo de transporte",
          "Total industria del departamento"]
ID_TOTAL = 12   # solo para los departamentos que la EMMET publica sin clases (ver SOLO_TOTAL)

# Columnas de la hoja de la EMMET (posición) → nombre en el tablero
EMMET = {
    "fact_ind1.csv": {3: "Real(Var) - Producción", 4: "Contribución a la producción real Dpto."},
    "fact_ind2.csv": {6: "Real(Var) - Ventas", 7: "Contribución a las ventas reales Dpto."},
    "fact_ind3.csv": {8: "Total(Var) - empleo", 9: "Contribución al empleo Dpto."},
}
# «Otros departamentos» es un agregado de 16 departamentos: no entra.
SIN_CLASES = {"OTROS DEPARTAMENTOS"}
# Departamentos que la EMMET publica solo con el total (sin clases industriales), desde fines de 2019.
# Criterio del 16-oct-2026: entran con la clase 12 «Total industria del departamento».
SOLO_TOTAL = {"CORDOBA", "CAUCA", "TOLIMA", "BOYACA"}

CARIBE = ["08", "13", "20", "23", "44", "47", "70", "88"]
AÑO_BASE_PRECIOS = None   # None = último año de la EAM (decisión de Marcela, 16-oct-2026). El original usaba 2022.
                          # Para fijar un año, escríbalo aquí (por ejemplo 2022).
EAM_COLUMNAS = ["Número de establecimientos", "Total personal ocupado (b)", "Personal remunerado permanente (c )",
                "Personal remunerado temporal (d)", "Sueldos y salarios (e )", "Prestaciones sociales (f)",
                "Producción bruta (g)", "Consumo intermedio(g)", "Valor agregado", "Total activos (h)",
                "Energía eléctrica consumida (kwh)"]


def _clave(texto):
    t = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z0-9]+", " ", t).strip()


ID_CLASE = {_clave(c): i for i, c in enumerate(CLASES, 1)}


# ---------------------------------------------------------------- EMMET
def leer_emmet(archivo):
    año, mes = map(int, re.match(r"(\d{4})-(\d{2})_", archivo.name).groups())
    xl = pd.ExcelFile(archivo)
    hojas = [h for h in xl.sheet_names if "anual" in h.lower() and "desag" in h.lower()]
    if len(hojas) != 1:
        raise ValueError(f"{archivo.name}: no encontré una sola hoja «Anual Desagreg» ({xl.sheet_names})")
    x = pd.read_excel(xl, sheet_name=hojas[0], header=None)
    fila = next(i for i in range(30) if str(x.iat[i, 0]).strip().lower().startswith("departamento"))
    d = x.iloc[fila + 2:, :10].copy()
    d = d[d[0].notna() & d[1].notna()]
    d[0] = d[0].astype(str).str.strip()
    d[1] = d[1].astype(str).str.strip()
    d = d[~d[0].str.upper().str.startswith("TOTAL")]                 # totales nacional y de los 9 departamentos
    d = d[~d[0].map(_clave).str.rstrip().isin(SIN_CLASES)]
    total = d[1].str.upper() == "TOTAL"
    solo_total = d[0].map(_clave).isin(SOLO_TOTAL)
    d = d[~total | solo_total]
    d["Id_ClasesInd"] = d[1].map(_clave).map(ID_CLASE)
    d.loc[d[1].str.upper() == "TOTAL", "Id_ClasesInd"] = ID_TOTAL
    if d["Id_ClasesInd"].isna().any():
        raise ValueError(f"{archivo.name}: clases industriales nuevas que el script no conoce: "
                         f"{sorted(d.loc[d['Id_ClasesInd'].isna(), 1].unique())}. Agrégalas a CLASES.")
    d["cod_divipola"] = cod_territorio(d[0], nivel="departamento")
    d["id_año"], d["id_mes"] = año, mes
    return d


def emmet():
    archivos = sorted(RUTA_EMMET.glob("*_emmet_territorial.xlsx"))
    if not archivos:
        raise SystemExit(f"No hay anexos en {RUTA_EMMET}. Corre primero: python descargar_industria.py")
    d = pd.concat([leer_emmet(a) for a in archivos], ignore_index=True)
    d["Id_ClasesInd"] = d["Id_ClasesInd"].astype(int)
    tablas = {}
    for nombre, cols in EMMET.items():
        t = d[["cod_divipola", "id_año", "id_mes", "Id_ClasesInd"] + list(cols)].rename(columns=cols)
        for c in cols.values():
            t[c] = pd.to_numeric(t[c], errors="coerce")
        tablas[nombre] = t.sort_values(["id_año", "id_mes", "cod_divipola", "Id_ClasesInd"]).reset_index(drop=True)
    return tablas, len(archivos)


# ---------------------------------------------------------------- EAM
def leer_eam(archivo):
    año = int(archivo.name[:4])
    xl = pd.ExcelFile(archivo)
    hoja = next(h for h in xl.sheet_names if h.strip() == "3.9")
    x = pd.read_excel(xl, sheet_name=hoja, header=None)
    fila = next(i for i in range(30) if str(x.iat[i, 0]).strip().upper() == "DEPARTAMENTO")
    d = x.iloc[fila + 1:, :13].copy()
    d[0] = d[0].ffill()
    # Solo filas de datos: código de grupo CIIU de 3 dígitos (se descartan totales y notas al pie)
    d = d[d[1].astype(str).str.strip().str.fullmatch(r"\d{3}(\.0)?")]
    d["Codigo"] = d[1].astype(float).astype(int)
    d = d[~d[0].map(_clave).str.startswith("OTROS")]
    # Solo interesa el Caribe: los nombres que no se reconozcan (p. ej. «NORTE SANTANDER») quedan vacíos
    # y se descartan; luego se comprueba que estén los departamentos del Caribe que publica la EAM.
    d["cod_divipola"] = cod_territorio(d[0].astype(str).str.strip(), nivel="departamento", errores="nan")
    d = d[d["cod_divipola"].isin(CARIBE)]
    faltan = sorted({"08", "13", "20", "23", "47", "70"} - set(d["cod_divipola"]))
    if faltan:
        raise ValueError(f"{archivo.name}: en el cuadro 3.9 no encontré estos departamentos del Caribe: {faltan}")
    d["id_año"] = año
    d = d.rename(columns=dict(zip(range(2, 13), EAM_COLUMNAS)))
    for c in EAM_COLUMNAS:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    return d[["cod_divipola", "id_año", "Codigo"] + EAM_COLUMNAS]


def eam():
    archivos = sorted(RUTA_EAM.glob("*_eam.xls*"))
    if not archivos:
        raise SystemExit(f"No hay anexos en {RUTA_EAM}. Corre primero: python descargar_industria.py")
    d = pd.concat([leer_eam(a) for a in archivos], ignore_index=True)
    return d.sort_values(["id_año", "cod_divipola", "Codigo"]).reset_index(drop=True)


def ipp_industria_diciembre():
    """IPP de diciembre de cada año, producción nacional — industria (anexo histórico del DANE)."""
    ruta = RUTA_EAM / "ipp_historicos.xlsx"
    if not ruta.exists():
        raise SystemExit(f"No encuentro {ruta}. Corre primero: python descargar_industria.py")
    x = pd.read_excel(ruta, header=None)
    fila = next(i for i in range(15) if any(str(v).strip() == "Industria" for v in x.iloc[i]))
    col = next(j for j, v in enumerate(x.iloc[fila]) if str(v).strip() == "Industria")  # la primera: producción nacional
    x[0] = x[0].ffill()
    dic = x[x[1].astype(str).str.strip() == "Diciembre"]
    años = dic[0].astype(str).str[:4].astype(int)
    return dict(zip(años, pd.to_numeric(dic[col])))


def año_base(ind5):
    return AÑO_BASE_PRECIOS or int(ind5["id_año"].max())


def productividad(ind5):
    """Producción bruta por trabajador, en pesos constantes de diciembre del año base (IPP industria)."""
    ipp = ipp_industria_diciembre()
    base = año_base(ind5)
    faltan = sorted(set(ind5["id_año"]) - set(ipp))
    if faltan or base not in ipp:
        raise SystemExit(f"El IPP no trae diciembre de: {faltan or [base]}")
    d = ind5[["cod_divipola", "id_año", "Codigo"]].copy()
    d["Productividad media laboral"] = (ind5["Producción bruta (g)"] / ind5["Total personal ocupado (b)"]
                                        * ipp[base] / ind5["id_año"].map(ipp))
    return d[["cod_divipola", "id_año", "Codigo", "Productividad media laboral"]]


def descripcion_nacional(codigos):
    """Nombre de cada grupo CIIU (3 dígitos), del cuadro 3.1 de la EAM (el año más reciente que lo traiga)."""
    partes = []
    for archivo in sorted(RUTA_EAM.glob("*_eam.xls*"), reverse=True):
        x = pd.read_excel(archivo, sheet_name="3.1", header=None)
        d = x[x[0].astype(str).str.strip().str.fullmatch(r"\d{3}(\.0)?")][[0, 1]].dropna()
        partes.append(pd.DataFrame({"Codigo": d[0].astype(float).astype(int),
                                    "Descripción": d[1].astype(str).str.strip()}))
    d = pd.concat(partes, ignore_index=True).drop_duplicates("Codigo")
    faltan = sorted(set(codigos) - set(d["Codigo"]))
    if faltan:
        print(f"  OJO: grupos sin descripción en el cuadro 3.1: {faltan}")
    return d[d["Codigo"].isin(codigos)].sort_values("Codigo").reset_index(drop=True)


def main():
    tablas, n = emmet()
    ind5 = eam()

    for nombre, t in tablas.items():
        if t.duplicated(["cod_divipola", "id_año", "id_mes", "Id_ClasesInd"]).any():
            raise ValueError(f"Filas repetidas en {nombre}")
        validar_llaves(t, mes="id_mes", nombre=f"Industria · {nombre}")
    if ind5.duplicated(["cod_divipola", "id_año", "Codigo"]).any():
        raise ValueError("Filas repetidas en fact_ind5")
    validar_llaves(ind5, nombre="Industria · fact_ind5.csv")

    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    for obsoleto in ("año_industria.csv", "mes_industria.csv", "dep_industria.csv"):
        (RUTA_SALIDA / obsoleto).unlink(missing_ok=True)
    salidas = dict(tablas)
    salidas["fact_ind4.csv"] = productividad(ind5)
    salidas["fact_ind5.csv"] = ind5
    salidas["clases_industria.csv"] = pd.DataFrame({"Descripción Clases industriales": CLASES,
                                                    "Id_ClasesInd": range(1, len(CLASES) + 1)})
    salidas["descripcion_nacional.csv"] = descripcion_nacional(sorted(ind5["Codigo"].unique()))
    for nombre, df in salidas.items():
        df.to_csv(RUTA_SALIDA / nombre, sep=";", decimal=",", index=False, encoding="utf-8-sig")

    t = tablas["fact_ind1.csv"]
    ini, fin = t[["id_año", "id_mes"]].min(), t[["id_año", "id_mes"]].max()
    print(f"  EMMET: {n} anexos mensuales · {t[['id_año', 'id_mes']].drop_duplicates().shape[0]} meses · "
          f"{t['cod_divipola'].nunique()} departamentos · {len(t)} filas por tabla")
    print(f"  EAM: fact_ind5.csv {len(ind5)} filas · años {ind5['id_año'].min()}-{ind5['id_año'].max()} · "
          f"{ind5['cod_divipola'].nunique()} departamentos del Caribe")
    b = t[(t["cod_divipola"] == "13")]
    ult = b[(b["id_año"] == b["id_año"].max())]
    ult = ult[ult["id_mes"] == ult["id_mes"].max()]
    for _, r in ult.iterrows():
        print(f"  Bolívar {r['id_año']}-{r['id_mes']:02d} · {CLASES[r['Id_ClasesInd'] - 1][:40]}: "
              f"producción real {r['Real(Var) - Producción']:+.1f} %")
    p = salidas["fact_ind4.csv"]
    print(f"  fact_ind4.csv: {len(p)} filas · productividad a precios de dic-{año_base(ind5)} (IPP industria)")
    print(f"Guardado en: {RUTA_SALIDA}")
    print("Siguiente paso: python validar_dominio.py Industria --traducido")


if __name__ == "__main__":
    main()
