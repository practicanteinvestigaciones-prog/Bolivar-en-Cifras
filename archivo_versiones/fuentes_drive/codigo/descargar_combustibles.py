"""
Transporte — descarga de los precios de combustibles líquidos (gasolina corriente y ACPM)
Fuente: CREG, «Precios de combustibles líquidos»
  https://creg.gov.co/publicaciones/15565/precios-de-combustibles-liquidos/
  La página trae, en tablas HTML, los precios vigentes y el histórico de vigencias (desde enero de
  2022) para 13 a 18 ciudades. No hay Excel: se guarda la página tal cual y combustibles.py la lee.

Uso:       python descargar_combustibles.py
Resultado: Data_original/_descargas_crudas/creg_precios_combustibles.html
Requiere:  requests (viene con Anaconda)
"""

from datetime import date

import requests

from config import RUTA_DATA_ORIGINAL

URL = "https://creg.gov.co/publicaciones/15565/precios-de-combustibles-liquidos/"
DESTINO = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "creg_precios_combustibles.html"
ENCABEZADOS = {"User-Agent": "Mozilla/5.0 (Camara de Comercio de Cartagena - Bolivar en Cifras)"}


def main():
    print(f"Descargando: {URL}")
    r = requests.get(URL, headers=ENCABEZADOS, timeout=60)
    r.raise_for_status()
    if "Gasolina" not in r.text:
        raise SystemExit("La página de la CREG no trae las tablas de precios. Revisa si cambió.")
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DESTINO.write_text(r.text, encoding="utf-8")
    print(f"Guardado en: {DESTINO} ({len(r.content) / 1e3:.0f} KB, {date.today()})")
    print("Siguiente paso: python combustibles.py")


if __name__ == "__main__":
    main()
