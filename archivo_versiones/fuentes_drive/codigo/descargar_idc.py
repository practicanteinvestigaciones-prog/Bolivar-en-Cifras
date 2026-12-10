"""
IDC — descarga de la base del Índice Departamental de Competitividad
Fuente: Consejo Privado de Competitividad (CPC) y Universidad del Rosario.
  Página: https://compite.com.co/indice-departamental-de-competitividad-idc/
  Cada edición publica una base en Excel con la serie COMPLETA recalculada (la edición 2026 trae
  2019-2026). Como el nombre del archivo cambia en cada edición («Base_IDC_web_2025-1.xlsx»,
  «Base-de-datos-IDC-Web-2019-2026.xlsx»…), no se arma la URL a mano: se lee la página y se toma
  el enlace de la edición más reciente.

Uso:       python descargar_idc.py            (la edición más reciente)
           python descargar_idc.py 2025       (una edición en particular, p. ej. para validar)
Resultado: Data_original/_descargas_crudas/<edición>_cpc_idc.xlsx
Requiere:  requests (viene con Anaconda)
"""

import re
import sys
from urllib.parse import urljoin

import requests

from config import RUTA_DATA_ORIGINAL

PAGINA = "https://compite.com.co/indice-departamental-de-competitividad-idc/"
RUTA_CRUDOS = RUTA_DATA_ORIGINAL / "_descargas_crudas"
ENCABEZADOS = {"User-Agent": "Mozilla/5.0 (Camara de Comercio de Cartagena - Bolivar en Cifras)"}
# Bases de datos (no los PDF ni «Notas y fuentes»): llevan «Base» e «IDC» en el nombre.
PATRON = re.compile(r'href="([^"]*Base[^"]*IDC[^"]*\.xlsx)"', re.IGNORECASE)


def edicion(url):
    """Año de la edición: el último año de 4 cifras del nombre («…2019-2026.xlsx» -> 2026)."""
    años = [int(a) for a in re.findall(r"(20\d{2})", url.rsplit("/", 1)[-1])]
    return max(años) if años else 0


def main():
    print(f"Leyendo: {PAGINA}")
    r = requests.get(PAGINA, headers=ENCABEZADOS, timeout=60)
    r.raise_for_status()
    enlaces = sorted({urljoin(PAGINA, e) for e in PATRON.findall(r.text)}, key=edicion)
    if not enlaces:
        raise SystemExit("No encontré la base del IDC en la página del CPC. Revisa si cambió la página.")
    print("Ediciones publicadas: " + ", ".join(f"{edicion(e)}" for e in enlaces))
    pedida = int(sys.argv[1]) if len(sys.argv) > 1 else max(edicion(e) for e in enlaces)
    candidatos = [e for e in enlaces if edicion(e) == pedida]
    if not candidatos:
        raise SystemExit(f"No hay base de la edición {pedida} en la página.")
    url = candidatos[-1]
    print(f"Descargando: {url}")
    datos = requests.get(url, headers=ENCABEZADOS, timeout=180)
    datos.raise_for_status()
    RUTA_CRUDOS.mkdir(parents=True, exist_ok=True)
    destino = RUTA_CRUDOS / f"{pedida}_cpc_idc.xlsx"
    destino.write_bytes(datos.content)
    print(f"Guardado en: {destino} ({len(datos.content) / 1e6:.1f} MB)")
    print("Siguiente paso: python idc.py")


if __name__ == "__main__":
    main()
