"""
Finanzas Públicas — descarga automática
Fuente: Contaduría General de la Nación, CUIPO (Categoría Única de Información del Presupuesto
Ordinario), publicado en datos.gov.co como «OVCF - CUIPO» (API Socrata, sin login):
  · Ejecución de Ingresos:  https://www.datos.gov.co/resource/9axr-9gnb   (recaudo por cuenta)
  · Ejecución de Gastos:    https://www.datos.gov.co/resource/4f7r-epif   (compromisos, obligaciones, pagos)
Se pide solo la entidad «DEPARTAMENTO DE BOLIVAR» (código CHIP 111313000), todos los trimestres.
Comprobado el 7-oct-2026: con estos datos, 2023-T4 da exactamente los montos del tablero
(ingresos = total_recaudo; gastos = compromisos de la vigencia actual, por sección presupuestal).

Ojo: en datos.gov.co la serie empieza en el I trimestre de 2023. Los trimestres 2021-2022 del
tablero vienen de un archivo armado a mano desde el CHIP y se conservan aparte (ver finanzas_publicas.py).

Uso:       python descargar_finanzas_publicas.py
Resultado: Data_original/_descargas_crudas/cuipo_ingresos_bolivar.csv y cuipo_gastos_bolivar.csv
"""

import pandas as pd
import requests


from bolivar_en_cifras.procesamiento.config import descargas

RUTA_CRUDOS = descargas("finanzas_publicas")
ENCABEZADOS = {"User-Agent": "Mozilla/5.0 (Camara de Comercio de Cartagena - Bolivar en Cifras)"}
CODIGO_ENTIDAD = "111313000"  # DEPARTAMENTO DE BOLIVAR en el CHIP
CONJUNTOS = {"ingresos": "9axr-9gnb", "gastos": "4f7r-epif"}


def descargar(nombre, conjunto):
    url = f"https://www.datos.gov.co/resource/{conjunto}.json"
    filas, desde = [], 0
    while True:
        print(f"Pidiendo CUIPO {nombre} a datos.gov.co (filas desde {desde})…")
        r = requests.get(url, params={"$where": f"codigo_entidad='{CODIGO_ENTIDAD}'", "$limit": 50000,
                                      "$offset": desde, "$order": ":id"}, headers=ENCABEZADOS, timeout=300)
        r.raise_for_status()
        lote = r.json()
        filas += lote
        if len(lote) < 50000:
            break
        desde += 50000
    if not filas:
        raise RuntimeError(f"datos.gov.co no devolvió filas del CUIPO {nombre} para la entidad {CODIGO_ENTIDAD}. Revisa a mano.")
    destino = RUTA_CRUDOS / f"cuipo_{nombre}_bolivar.csv"
    df = pd.DataFrame(filas)
    df.to_csv(destino, index=False, encoding="utf-8")
    print(f"  Guardado en: {destino} ({len(df)} filas, periodos {df['periodo'].min()} a {df['periodo'].max()})")
    return df["periodo"].max()


def main():
    RUTA_CRUDOS.mkdir(parents=True, exist_ok=True)
    ultimos = {n: descargar(n, c) for n, c in CONJUNTOS.items()}
    print(f"\nListo. Último periodo: ingresos {ultimos['ingresos']}, gastos {ultimos['gastos']}.")


if __name__ == "__main__":
    main()
