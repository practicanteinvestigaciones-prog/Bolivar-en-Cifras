"""
Transporte — parque automotor de Bolívar por municipio, clase de vehículo y servicio (página «Transporte»)
La tabla «parque_automotor» del Power BI no tenía CSV ni archivo de entrada (Diccionario, fuente F35).

Fuente: RUNT, datos abiertos (descargar_parque_automotor.py). Une todas las fotos mensuales guardadas.
  · Solo vehículos en estado ACTIVO (el RUNT también publica «inconsistentes», que son pocos).
  · id_año / id_mes = mes de publicación de la foto del RUNT.

Llaves (modelo común): cod_divipola (texto, municipio de Bolívar, 5 dígitos), id_año, id_mes.

Uso:       python parque_automotor.py
Resultado: CSV_Indicadores/Transporte/fact_parque_automotor.csv
           (cod_divipola, id_año, id_mes, clase, servicio, cantidad)
"""

import pandas as pd

from config import RUTA_CSV_INDICADORES, RUTA_DATA_ORIGINAL
from dimensiones import cod_territorio, validar_llaves

RUTA = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "parque_automotor"
RUTA_SALIDA = RUTA_CSV_INDICADORES / "Transporte"


def main():
    fotos = sorted(RUTA.glob("*_runt_parque_bolivar.csv"))
    if not fotos:
        raise SystemExit("No hay fotos del parque automotor. Corre primero: python descargar_parque_automotor.py")
    partes = []
    for f in fotos:
        d = pd.read_csv(f)
        año, mes = f.name[:4], f.name[5:7]
        d["id_año"], d["id_mes"] = int(año), int(mes)
        partes.append(d)
    df = pd.concat(partes, ignore_index=True)
    df = df[df["estado_del_vehiculo"].str.upper().str.strip() == "ACTIVO"].copy()
    df["cod_divipola"] = cod_territorio(df["nombre_municipio"].str.strip(), nivel="municipio", dpto="13")
    df["clase"] = df["nombre_de_la_clase"].str.strip().str.capitalize()
    df["servicio"] = df["nombre_servicio"].str.strip().str.capitalize()
    df = (df.groupby(["cod_divipola", "id_año", "id_mes", "clase", "servicio"], as_index=False)["cantidad"].sum()
            .sort_values(["id_año", "id_mes", "cod_divipola", "clase", "servicio"]).reset_index(drop=True))
    validar_llaves(df, mes="id_mes", nombre="Transporte · parque automotor")
    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    df.to_csv(RUTA_SALIDA / "fact_parque_automotor.csv", sep=";", decimal=",", index=False)
    ult = df[(df["id_año"] == df["id_año"].max())]
    ult = ult[ult["id_mes"] == ult["id_mes"].max()]
    print(f"  fact_parque_automotor.csv: {len(df)} filas · {len(fotos)} foto(s) · {df['cod_divipola'].nunique()} municipios")
    print(f"  Bolívar {ult['id_mes'].iloc[0]:02d}/{ult['id_año'].iloc[0]}: {int(ult['cantidad'].sum()):,} vehículos activos")
    for clase, v in ult.groupby("clase")["cantidad"].sum().sort_values(ascending=False).head(5).items():
        print(f"    {clase}: {int(v):,}")
    print(f"Guardado en: {RUTA_SALIDA}")


if __name__ == "__main__":
    main()
