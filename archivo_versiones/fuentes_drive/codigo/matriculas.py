"""
Transporte — matrículas de vehículos nuevos por departamento (página «Transporte» del tablero)
La tabla «matriculas autos» del Power BI no tenía CSV ni archivo de entrada (Diccionario, fuente F35).

Fuente: ANDI, informe del sector automotor de diciembre de cada año (descargar_matriculas.py), tabla
«Matrículas por departamentos»: acumulado enero-diciembre del año y del año anterior (datos del RUNT).

Reglas:
  · Cada año se toma del informe de ese mismo año. El año anterior de un informe solo se usa cuando no
    hay informe propio (2020, que sale del informe de 2021).
  · La tabla trae unos 20 departamentos con nombre y el resto agrupado en «Otros» (que cambia de año a
    año): «Otros» no se guarda; el total nacional sí (cod_divipola «00»).
  · Necesita el programa pdftotext (viene con Poppler; en Anaconda: conda install poppler).

Uso:       python matriculas.py
Resultado: CSV_Indicadores/Transporte/fact_matriculas.csv  (cod_divipola, id_año, matriculas)
"""

import re
import shutil
import subprocess

import pandas as pd

from config import RUTA_CSV_INDICADORES, RUTA_DATA_ORIGINAL
from dimensiones import cod_territorio, validar_llaves

RUTA_PDF = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "andi_automotor"
RUTA_SALIDA = RUTA_CSV_INDICADORES / "Transporte"
NUMERO = r"-?[\d.]+(?:,\d+)?%?"


def texto_pdf(ruta):
    if shutil.which("pdftotext"):
        return subprocess.run(["pdftotext", "-layout", str(ruta), "-"], capture_output=True, check=True).stdout.decode("utf-8", "ignore")
    try:
        import pdfplumber
    except ImportError:
        raise SystemExit("Hace falta pdftotext (conda install poppler) o pdfplumber (pip install pdfplumber).")
    with pdfplumber.open(ruta) as pdf:
        return "\n".join(p.extract_text(layout=True) or "" for p in pdf.pages)


def _entero(t):
    return int(t.replace(".", ""))


def leer_informe(ruta):
    lineas = texto_pdf(ruta).splitlines()
    i = next((k for k, l in enumerate(lineas) if re.search(r"matr[ií]culas por departamentos", l, re.I)), None)
    if i is None:
        raise SystemExit(f"{ruta.name}: no encontré la tabla «Matrículas por departamentos».")
    años = None
    filas = []
    for l in lineas[i + 1:i + 40]:
        if años is None:
            encontrados = [int(a) for a in re.findall(r"(?<!\d)(20\d{2})(?!\d)", l)]
            if len(encontrados) >= 2 and re.search(r"Departamentos", l, re.I):
                años = (max(encontrados), max(encontrados) - 1)
            continue
        m = re.match(rf"^\s*(.+?)\s+({NUMERO})\s+({NUMERO})\s+({NUMERO})\s+({NUMERO})\s+({NUMERO})\s+({NUMERO})\s*$", l)
        if not m:
            continue
        nombre = m.group(1).strip()
        filas.append((nombre, años[0], _entero(m.group(5))))
        filas.append((nombre, años[1], _entero(m.group(6))))
        if re.match(r"total", nombre, re.I):
            break
    if años is None or not filas:
        raise SystemExit(f"{ruta.name}: no pude leer la tabla por departamento. ¿Cambió el formato?")
    df = pd.DataFrame(filas, columns=["departamento", "id_año", "matriculas"])
    df["informe"] = años[0]
    return df


def main():
    pdfs = sorted(RUTA_PDF.glob("*_andi_sector_automotor_dic.pdf"))
    if not pdfs:
        raise SystemExit("No encuentro los informes de la ANDI. Corre primero: python descargar_matriculas.py")
    todo = pd.concat([leer_informe(p) for p in pdfs], ignore_index=True)
    todo = todo[~todo["departamento"].str.match(r"otros", case=False)]
    todo["departamento"] = todo["departamento"].str.replace(r"^total.*", "Colombia", case=False, regex=True)
    todo["cod_divipola"] = cod_territorio(todo["departamento"], nivel="departamento")
    # Cada año del informe de ese año; si no hay, del informe siguiente (año anterior).
    todo["propio"] = todo["id_año"] == todo["informe"]
    todo = todo.sort_values(["cod_divipola", "id_año", "propio"]).drop_duplicates(["cod_divipola", "id_año"], keep="last")
    df = todo[["cod_divipola", "id_año", "matriculas"]].sort_values(["id_año", "cod_divipola"]).reset_index(drop=True)
    validar_llaves(df, nombre="Transporte · matrículas")
    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    df.to_csv(RUTA_SALIDA / "fact_matriculas.csv", sep=";", decimal=",", index=False)
    print(f"  fact_matriculas.csv: {len(df)} filas · años {df['id_año'].min()}-{df['id_año'].max()} · "
          f"{df['cod_divipola'].nunique() - 1} departamentos + total nacional")
    for _, r in df[df["cod_divipola"].isin(["13", "00"])].iterrows():
        print(f"  {'Bolívar' if r['cod_divipola'] == '13' else 'Colombia'} {r['id_año']}: {r['matriculas']:,} vehículos nuevos")
    print(f"Guardado en: {RUTA_SALIDA}")


if __name__ == "__main__":
    main()
