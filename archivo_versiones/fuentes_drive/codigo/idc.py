"""
IDC — Índice Departamental de Competitividad (página «IDC» del tablero)
Reemplaza los archivos que se cargaban a mano en Power BI (CSV_Indicadores_ORIGINAL/Industria/
«BASE IDC.xlsx», tabla «ranking idc» del modelo). El notebook no procesaba este tema.

Fuente: Consejo Privado de Competitividad y Universidad del Rosario, base de datos del IDC
(descargar_idc.py). Hojas usadas: puntaje 0-10 («Puntaje» o «Valor_normalizado», según la edición)
y ranking 1-33 («Ranking» o «Valor_ranking»).

Hallazgos (15-oct-2026):
  · «BASE IDC.xlsx» es copia EXACTA de la base de la edición 2025 (2019-2025, 33 departamentos).
  · «Indice departamental de competitividad .xlsx» es el puntaje de la edición 2024 (2019-2024); no
    lo usa ningún visual.
  · Cada edición recalcula toda la serie para que sea comparable. La edición 2026 (2019-2026) cambia
    los puntajes de años anteriores (hasta 0,2 puntos en el general) y algunos rankings. Por eso se
    usa SIEMPRE una sola edición completa, la más reciente, y no se mezclan años de ediciones distintas.

Llaves (modelo común): cod_divipola (texto, departamento) e id_año (año de la edición del IDC al que
corresponde el puntaje, como lo publica el CPC en «Año IDC»).

Uso:       python idc.py           (la edición más reciente bajada)
           python idc.py 2025      (otra edición, p. ej. para validar contra el tablero actual)
Resultado: CSV_Indicadores/IDC/
           fact_idc.csv          cod_divipola, id_año, puntaje de los 13 pilares, Puntaje general, Ranking
           fact_idc_pilares.csv  cod_divipola, id_año, id_pilar, puntaje, ranking (para el radar)
           pilares_idc.csv       id_pilar, código, pilar, factor (IDs fijos)
"""

import sys

import pandas as pd

from config import RUTA_CSV_INDICADORES, RUTA_DATA_ORIGINAL
from dimensiones import cod_territorio, validar_llaves

RUTA_CRUDOS = RUTA_DATA_ORIGINAL / "_descargas_crudas"
RUTA_SALIDA = RUTA_CSV_INDICADORES / "IDC"
# Nombre del CPC que dimensiones.py no reconoce (pedir a Marcela que lo agregue a los alias).
ALIAS_CPC = {}   # «Archipiélago de San Andrés» ya está en los alias de dimensiones.py (16-oct-2026)

# IDs FIJOS de los pilares (orden del CPC). Un pilar nuevo detiene el script.
PILARES = [
    (1, "INS", "Instituciones", "Condiciones habilitantes"),
    (2, "INF", "Infraestructura", "Condiciones habilitantes"),
    (3, "TIC", "Adopción de TIC", "Condiciones habilitantes"),
    (4, "AMB", "Sostenibilidad ambiental", "Condiciones habilitantes"),
    (5, "SAL", "Salud", "Capital humano"),
    (6, "EDU", "Educación básica y media", "Capital humano"),
    (7, "EDS", "Educación superior y formación para el trabajo", "Capital humano"),
    (8, "NEG", "Entorno para los negocios", "Eficiencia de los mercados"),
    (9, "LAB", "Mercado laboral", "Eficiencia de los mercados"),
    (10, "FIN", "Sistema financiero", "Eficiencia de los mercados"),
    (11, "TAM", "Tamaño del mercado", "Eficiencia de los mercados"),
    (12, "SOF", "Sofisticación y diversificación", "Ecosistema innovador"),
    (13, "INN", "Innovación", "Ecosistema innovador"),
]
CODIGOS = [p[1] for p in PILARES]
HOJAS_PUNTAJE = ("Puntaje", "Valor_normalizado")
HOJAS_RANKING = ("Ranking", "Valor_ranking")


def archivo_edicion(edicion=None):
    archivos = sorted(RUTA_CRUDOS.glob("*_cpc_idc.xlsx"))
    if edicion:
        archivos = [a for a in archivos if a.name.startswith(f"{edicion}_")]
    if not archivos:
        raise SystemExit("No encuentro la base del IDC. Corre primero: python descargar_idc.py"
                         + (f" {edicion}" if edicion else ""))
    return archivos[-1]


def leer_hoja(ruta, opciones):
    hojas = pd.ExcelFile(ruta).sheet_names
    hoja = next((h for h in opciones if h in hojas), None)
    if hoja is None:
        raise SystemExit(f"{ruta.name} no trae ninguna de las hojas {opciones} (trae {hojas}). ¿Cambió el formato?")
    d = pd.read_excel(ruta, sheet_name=hoja, header=1)
    d = d.rename(columns={"Año IDC": "id_año", "IDC": "Puntaje general"})
    faltan = [c for c in ["Departamento", "id_año", "Puntaje general"] + CODIGOS if c not in d.columns]
    if faltan:
        raise SystemExit(f"La hoja «{hoja}» no trae las columnas {faltan}. ¿El CPC cambió los pilares?")
    d = d.dropna(subset=["Departamento", "id_año"])
    d["id_año"] = d["id_año"].astype(int)
    return d[["Departamento", "id_año"] + CODIGOS + ["Puntaje general"]]


def main():
    edicion = int(sys.argv[1]) if len(sys.argv) > 1 else None
    ruta = archivo_edicion(edicion)
    print(f"Leyendo: {ruta.name}")
    puntaje = leer_hoja(ruta, HOJAS_PUNTAJE)
    ranking = leer_hoja(ruta, HOJAS_RANKING)

    for d in (puntaje, ranking):
        d.insert(0, "cod_divipola", cod_territorio(d["Departamento"].replace(ALIAS_CPC), nivel="departamento", permitir_nacional=False))
    llaves = ["cod_divipola", "id_año"]
    for nombre, d in (("puntaje", puntaje), ("ranking", ranking)):
        if d.duplicated(llaves).any():
            raise ValueError(f"Departamento-año repetido en la hoja de {nombre}")

    fact = puntaje.drop(columns="Departamento").merge(
        ranking[llaves + ["Puntaje general"]].rename(columns={"Puntaje general": "Ranking"}), on=llaves, how="left")
    fact["Ranking"] = fact["Ranking"].astype("Int64")
    fact = fact.sort_values(llaves).reset_index(drop=True)

    largo_p = puntaje.melt(id_vars=llaves, value_vars=CODIGOS, var_name="código", value_name="puntaje")
    largo_r = ranking.melt(id_vars=llaves, value_vars=CODIGOS, var_name="código", value_name="ranking")
    pilares = pd.DataFrame(PILARES, columns=["id_pilar", "código", "pilar", "factor"])
    largo = (largo_p.merge(largo_r, on=llaves + ["código"], how="left")
                    .merge(pilares[["id_pilar", "código"]], on="código"))
    largo["ranking"] = largo["ranking"].astype("Int64")
    largo = largo[llaves + ["id_pilar", "puntaje", "ranking"]].sort_values(llaves + ["id_pilar"]).reset_index(drop=True)

    validar_llaves(fact, nombre="IDC · fact_idc")
    validar_llaves(largo, nombre="IDC · fact_idc_pilares")

    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    fact.to_csv(RUTA_SALIDA / "fact_idc.csv", sep=";", decimal=",", index=False)
    largo.to_csv(RUTA_SALIDA / "fact_idc_pilares.csv", sep=";", decimal=",", index=False)
    pilares.to_csv(RUTA_SALIDA / "pilares_idc.csv", sep=";", index=False)
    print(f"  fact_idc.csv: {len(fact)} filas · fact_idc_pilares.csv: {len(largo)} filas · pilares_idc.csv: {len(pilares)}")
    print(f"Edición: {ruta.name[:4]} · años {fact['id_año'].min()}-{fact['id_año'].max()} · "
          f"{fact['cod_divipola'].nunique()} departamentos")
    for _, r in fact[fact["cod_divipola"] == "13"].iterrows():
        print(f"  Bolívar {r['id_año']}: puntaje {r['Puntaje general']:.2f} · puesto {r['Ranking']} de 33")
    print(f"Guardado en: {RUTA_SALIDA}")
    print("Siguiente paso: python validar_dominio.py IDC --traducido   (para comparar exacto: python idc.py 2025)")


if __name__ == "__main__":
    main()
