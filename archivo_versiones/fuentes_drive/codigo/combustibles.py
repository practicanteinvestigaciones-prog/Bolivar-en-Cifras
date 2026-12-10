"""
Transporte — precio de la gasolina corriente y del ACPM por ciudad (página «Transporte» del tablero)
La tabla «combustibles» del Power BI no tenía CSV ni archivo de entrada (Diccionario, fuente F35).

Fuente: CREG, «Precios de combustibles líquidos» (descargar_combustibles.py). Cada tabla de la página
es una vigencia: «Precios vigentes a partir del <fecha>» con la gasolina motor corriente y el ACPM en
$/galón (precio de venta al público de referencia) de 13 a 18 ciudades.

Salida: una fila por vigencia y ciudad, con la fecha en que empieza a regir el precio.
  · El tablero grafica el precio por año y compara ciudades; con la fecha de vigencia se puede
    mostrar el precio vigente en cualquier mes.
  · Bolívar = Cartagena (13001).
  · Cuando la página no da el día («Vigencia de julio de 2022») se usa el día 1.

Llaves (modelo común): cod_divipola (texto, 5 dígitos: el municipio de la ciudad), id_año, id_mes.

Uso:       python combustibles.py
Resultado: CSV_Indicadores/Transporte/fact_combustibles.csv
"""

import html
import re
import pandas as pd

from config import RUTA_CSV_INDICADORES, RUTA_DATA_ORIGINAL
from dimensiones import validar_llaves

ENTRADA = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "creg_precios_combustibles.html"
RUTA_SALIDA = RUTA_CSV_INDICADORES / "Transporte"

MESES = {m: i for i, m in enumerate(["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
                                      "septiembre", "octubre", "noviembre", "diciembre"], 1)}
# Ciudad de la CREG -> (nombre estándar, código DIVIPOLA del municipio). Se fija a mano porque hay
# nombres repetidos en el país (Armenia también es municipio de Antioquia).
CIUDADES = {
    "bogota": ("Bogotá D.C.", "11001"), "medellin": ("Medellín", "05001"), "cali": ("Cali", "76001"),
    "barranquilla": ("Barranquilla", "08001"), "cartagena": ("Cartagena", "13001"), "monteria": ("Montería", "23001"),
    "bucaramanga": ("Bucaramanga", "68001"), "villavicencio": ("Villavicencio", "50001"), "pereira": ("Pereira", "66001"),
    "manizales": ("Manizales", "17001"), "manizalez": ("Manizales", "17001"), "ibague": ("Ibagué", "73001"),
    "pasto": ("Pasto", "52001"), "cucuta": ("Cúcuta", "54001"), "santa marta": ("Santa Marta", "47001"),
    "sincelejo": ("Sincelejo", "70001"), "tunja": ("Tunja", "15001"), "armenia": ("Armenia", "63001"),
    "neiva": ("Neiva", "41001"), "valledupar": ("Valledupar", "20001"), "riohacha": ("Riohacha", "44001"),
    "popayan": ("Popayán", "19001"), "quibdo": ("Quibdó", "27001"), "yopal": ("Yopal", "85001"),
    "florencia": ("Florencia", "18001"),
}


def _clave(texto):
    import unicodedata
    t = unicodedata.normalize("NFKD", str(texto))
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    t = re.sub(r"\bd\.?\s*c\.?$", "", t).strip(" .,")
    return t


def _numero(valor):
    """«16.331», «15573» o «9.302» -> número (en la página el punto es separador de miles)."""
    if pd.isna(valor):
        return None
    texto = re.sub(r"[^\d]", "", str(valor))
    return float(texto) if texto else None


def _fecha(texto):
    texto = texto.lower()
    m = re.search(r"(\d{1,2})(?:º|°)?\s+(?:de\s+)?([a-záéíóú]+),?\s+(?:del?\s+)?(\d{4})", texto)
    if m and _clave(m.group(2)) in MESES:
        return pd.Timestamp(int(m.group(3)), MESES[_clave(m.group(2))], int(m.group(1)))
    m = re.search(r"(?:de\s+)?([a-záéíóú]+)\s+(?:del?\s+)?(\d{4})", texto)
    while m:
        if _clave(m.group(1)) in MESES:
            return pd.Timestamp(int(m.group(2)), MESES[_clave(m.group(1))], 1)
        m = re.search(r"(?:de\s+)?([a-záéíóú]+)\s+(?:del?\s+)?(\d{4})", texto[m.end():])
    return None


def _celdas(tabla):
    """Las filas de la tabla como TEXTO (pd.read_html convierte «9.350» en 9,35)."""
    filas = []
    for tr in re.findall(r"<tr.*?</tr>", tabla, flags=re.S):
        celdas = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip()
                  for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, flags=re.S)]
        if celdas:
            filas.append(celdas)
    i = next(k for k, f in enumerate(filas) if any("Gasolina" in c for c in f))
    encabezado = filas[i]
    datos = [f for f in filas[i + 1:] if len(f) == len(encabezado)]
    return pd.DataFrame(datos, columns=encabezado)


def leer_vigencias(pagina):
    filas = []
    for tabla in re.findall(r"<table.*?</table>", pagina, flags=re.S):
        texto = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", tabla)))
        if "Gasolina" not in texto:
            continue
        titulo = texto.split(" No. ")[0]
        fecha = _fecha(titulo)
        if fecha is None:
            raise SystemExit(f"No reconocí la fecha de vigencia en: «{titulo[:120]}»")
        df = _celdas(tabla)
        col_ciudad = next(c for c in df.columns if "iudad" in c)
        col_gas = next(c for c in df.columns if "asolina" in c)
        col_acpm = next(c for c in df.columns if "ACPM" in c.upper())
        for _, r in df.iterrows():
            ciudad = _clave(r[col_ciudad])
            if not ciudad or ciudad.startswith("promedio") or ciudad == "nan":
                continue
            if ciudad not in CIUDADES:
                raise SystemExit(f"Ciudad nueva en la CREG: «{r[col_ciudad]}» ({fecha:%Y-%m-%d}). Agrégala a CIUDADES.")
            nombre, cod = CIUDADES[ciudad]
            filas.append({"fecha_vigencia": fecha, "ciudad": nombre, "cod_divipola": cod,
                          "gasolina_mc_cop_gal": _numero(r[col_gas]), "acpm_cop_gal": _numero(r[col_acpm])})
    return pd.DataFrame(filas)


def main():
    if not ENTRADA.exists():
        raise SystemExit("No encuentro la página de la CREG. Corre primero: python descargar_combustibles.py")
    df = leer_vigencias(ENTRADA.read_text(encoding="utf-8"))
    # La misma vigencia puede aparecer dos veces (en «vigentes» y en el histórico): se deja una.
    df = df.drop_duplicates(["fecha_vigencia", "cod_divipola"]).sort_values(["fecha_vigencia", "cod_divipola"])
    df["id_año"] = df["fecha_vigencia"].dt.year.astype(int)
    df["id_mes"] = df["fecha_vigencia"].dt.month.astype(int)
    df["fecha_vigencia"] = df["fecha_vigencia"].dt.strftime("%Y-%m-%d")
    df = df[["cod_divipola", "id_año", "id_mes", "fecha_vigencia", "ciudad", "gasolina_mc_cop_gal", "acpm_cop_gal"]]

    # Revisión de valores: precios en un rango razonable ($5.000 a $30.000 por galón)
    raros = df[~df["gasolina_mc_cop_gal"].between(5_000, 30_000) | ~df["acpm_cop_gal"].between(5_000, 30_000)]
    if len(raros):
        raise SystemExit(f"Precios fuera de rango (¿cambió el formato de los números?):\n{raros.head(10)}")
    validar_llaves(df, mes="id_mes", nombre="Transporte · combustibles")

    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    df.to_csv(RUTA_SALIDA / "fact_combustibles.csv", sep=";", decimal=",", index=False)
    print(f"  fact_combustibles.csv: {len(df)} filas · {df['fecha_vigencia'].nunique()} vigencias "
          f"({df['fecha_vigencia'].min()} a {df['fecha_vigencia'].max()}) · {df['ciudad'].nunique()} ciudades")
    ctg = df[df["cod_divipola"] == "13001"].groupby("id_año")[["gasolina_mc_cop_gal", "acpm_cop_gal"]].last()
    for año, r in ctg.iterrows():
        print(f"  Cartagena {año} (última vigencia): gasolina ${r['gasolina_mc_cop_gal']:,.0f} · ACPM ${r['acpm_cop_gal']:,.0f} por galón")
    print(f"Guardado en: {RUTA_SALIDA}")


if __name__ == "__main__":
    main()
