"""
Transporte — descarga del parque automotor de Bolívar (RUNT)
Fuente: RUNT, «Crecimiento del parque automotor RUNT 2.0», datos abiertos (datos.gov.co, u3vn-bdcy),
  enlazado desde https://www.runt.gov.co/runt-en-cifras
  Trae todo el parque del país por departamento, municipio, servicio, estado y clase de vehículo, con
  el mes y año de publicación. El RUNT REEMPLAZA el dataset cada mes (solo queda la foto más reciente),
  así que cada corrida guarda la foto de ese mes en un archivo aparte: con las corridas se arma la serie.

Uso:       python descargar_parque_automotor.py
Resultado: Data_original/_descargas_crudas/parque_automotor/<año>-<mes>_runt_parque_bolivar.csv
Requiere:  requests (viene con Anaconda)
"""

import io

import pandas as pd
import requests

from config import RUTA_DATA_ORIGINAL

URL = "https://www.datos.gov.co/resource/u3vn-bdcy.csv"
RUTA = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "parque_automotor"
MESES = {m: i for i, m in enumerate(["ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO", "JULIO", "AGOSTO",
                                      "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE", "DICIEMBRE"], 1)}


def main():
    consulta = {
        "$select": "nombre_departamento,nombre_municipio,nombre_servicio,estado_del_vehiculo,nombre_de_la_clase,"
                   "mes_de_publicacion,a_o_de_publicacion,sum(cantidad) as cantidad",
        "$where": "nombre_departamento='BOLIVAR'",
        "$group": "nombre_departamento,nombre_municipio,nombre_servicio,estado_del_vehiculo,nombre_de_la_clase,"
                  "mes_de_publicacion,a_o_de_publicacion",
        "$limit": 50000,
    }
    print(f"Descargando el parque automotor de Bolívar: {URL}")
    r = requests.get(URL, params=consulta, timeout=180)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text))
    if df.empty:
        raise SystemExit("El RUNT no devolvió datos de Bolívar. Revisa el dataset u3vn-bdcy en datos.gov.co.")
    año = int(df["a_o_de_publicacion"].iloc[0])
    mes = MESES[str(df["mes_de_publicacion"].iloc[0]).strip().upper()]
    RUTA.mkdir(parents=True, exist_ok=True)
    destino = RUTA / f"{año}-{mes:02d}_runt_parque_bolivar.csv"
    df.to_csv(destino, index=False)
    print(f"Foto de {mes:02d}/{año}: {len(df)} filas, {int(df['cantidad'].sum()):,} vehículos -> {destino.name}")
    print("Siguiente paso: python parque_automotor.py")


if __name__ == "__main__":
    main()
