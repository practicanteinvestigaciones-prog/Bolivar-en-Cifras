"""
Educación — descarga de las estadísticas del Ministerio de Educación (datos abiertos, datos.gov.co)

Fuente (MEN, sin cuenta):
  «MEN_MATRICULA_EN_EDUCACION_EN_PREESCOLAR, BÁSICA Y MEDIA» (ngw5-c5nw): matrícula por sede, grado y
  sector. Se baja ya agregada: matrícula por año × departamento (y × municipio, solo Bolívar) × grado × sector
  CONPES, y número de sedes (con matrícula) por año × departamento (y municipio) × sector × zona.
  Desde el 20-oct-2026 la cobertura y la deserción ya no salen de datos.gov.co (dataset ji8i-4anb, que usa la
  población anterior al ajuste del DANE) sino del SINEB: ver descargar_educacion_sineb.py.

Por qué el departamento completo: el Excel anterior (base_Educación.xlsx) traía la entidad territorial
certificada (ETC) — «Bolívar» sin Cartagena ni Magangué. Decisión de Marcela/Liced, 15-oct-2026: mostrar
el departamento completo.

Uso:       python descargar_educacion.py
Resultado: Data_original/_descargas_crudas/educacion_men/
             men_matricula_agregada.csv · men_sedes_agregadas.csv
             men_matricula_municipal.csv · men_sedes_municipal.csv   (solo los municipios de Bolívar)
Los indicadores del SINEB (cobertura, trayectoria, Saber 11) los baja descargar_educacion_sineb.py.
Requiere:  requests y pandas (vienen con Anaconda)
"""

import io
import time
from datetime import date

import pandas as pd
import requests

from config import RUTA_DATA_ORIGINAL

RUTA = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "educacion_men"
URL_MATRICULA = "https://www.datos.gov.co/resource/ngw5-c5nw.csv"
AÑO_INICIAL = 2014  # igual que el tablero original


def consultar(url, **params):
    params.setdefault("$limit", 500000)
    for intento in range(3):
        try:
            r = requests.get(url, params=params, timeout=170)
            r.raise_for_status()
            return pd.read_csv(io.StringIO(r.text))
        except requests.RequestException as e:
            print(f"    intento {intento + 1} falló ({e}); reintento…")
            time.sleep(5)
    raise SystemExit(f"No pude descargar {url}. Revisa la conexión y vuelve a correr.")


def main():
    RUTA.mkdir(parents=True, exist_ok=True)

    # Se recorre año por año, desde 2014 hasta el año actual; los años que el MEN aún no publica salen vacíos.
    matricula, sedes, años = [], [], []
    mat_mun, sedes_mun = [], []   # Bolívar por municipio (20-oct-2026)
    for año in range(AÑO_INICIAL, date.today().year + 1):
        print(f"Matrícula y sedes {año} (ngw5-c5nw)…")
        m = consultar(URL_MATRICULA, **{
            "$select": "anno_inf,cod_dane_departamento,codigo_grado,grado,sector_conpes_2,"
                       "sum(total_matricula) as matricula",
            "$where": f"anno_inf='{año}' AND codigo_grado between -2 and 11",
            "$group": "anno_inf,cod_dane_departamento,codigo_grado,grado,sector_conpes_2"})
        if m.empty:
            print("    (el dataset no trae este año: en 2018 es un vacío del MEN; el año en curso aún no se publica)")
            continue
        años.append(año)
        matricula.append(m)
        sedes.append(consultar(URL_MATRICULA, **{
            "$select": "anno_inf,cod_dane_departamento,sector,zona,count(distinct codigo_dane_sede) as sedes",
            "$where": f"anno_inf='{año}'",
            "$group": "anno_inf,cod_dane_departamento,sector,zona"}))
        mat_mun.append(consultar(URL_MATRICULA, **{
            "$select": "anno_inf,cod_dane_municipio,codigo_grado,grado,sector_conpes_2,"
                       "sum(total_matricula) as matricula",
            "$where": f"anno_inf='{año}' AND cod_dane_departamento='13' AND codigo_grado between -2 and 11",
            "$group": "anno_inf,cod_dane_municipio,codigo_grado,grado,sector_conpes_2"}))
        sedes_mun.append(consultar(URL_MATRICULA, **{
            "$select": "anno_inf,cod_dane_municipio,sector,zona,count(distinct codigo_dane_sede) as sedes",
            "$where": f"anno_inf='{año}' AND cod_dane_departamento='13'",
            "$group": "anno_inf,cod_dane_municipio,sector,zona"}))

    pd.concat(mat_mun, ignore_index=True).to_csv(RUTA / "men_matricula_municipal.csv", index=False, encoding="utf-8-sig")
    pd.concat(sedes_mun, ignore_index=True).to_csv(RUTA / "men_sedes_municipal.csv", index=False, encoding="utf-8-sig")
    matricula = pd.concat(matricula, ignore_index=True)
    sedes = pd.concat(sedes, ignore_index=True)
    matricula.to_csv(RUTA / "men_matricula_agregada.csv", index=False, encoding="utf-8-sig")
    sedes.to_csv(RUTA / "men_sedes_agregadas.csv", index=False, encoding="utf-8-sig")
    print(f"    matrícula: {len(matricula)} filas · sedes: {len(sedes)} filas · años {años[0]}-{años[-1]}")
    print(f"Guardado en: {RUTA}")
    print("Siguiente paso: python descargar_educacion_sineb.py y luego python educacion.py")


if __name__ == "__main__":
    main()
