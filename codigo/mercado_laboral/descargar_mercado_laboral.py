"""
Mercado laboral — descarga automática de los anexos de la GEIH (DANE) que usa el Bloque 1
Fuentes: DANE, Gran Encuesta Integrada de Hogares
  1. «Mercado laboral por departamentos» (23 departamentos, sin Bogotá)
     https://www.dane.gov.co/index.php/estadisticas-por-tema/mercado-laboral/mercado-laboral-por-departamentos
     archivo: anex-GEIHDepartamentos-<año>.xls  (serie anual por departamento, total / hombres / mujeres)
     Sale una vez al año (en abril, con el año anterior).
  2. «Mercado laboral según sexo» (para Bogotá, que no está en el anexo departamental)
     https://www.dane.gov.co/index.php/estadisticas-por-tema/mercado-laboral/segun-sexo
     archivo: anex-GEIHMLS-<trimestre><año>.xlsx  (hojas «Hombres - 23 Ciud» y «Mujeres - 23 Ciud»,
     serie trimestre móvil por ciudad). Sale cada mes.

Como el período va en el nombre de los archivos, no se arma la URL a mano: se lee la página y se
toma el enlace más reciente.

Uso:       python descargar_mercado_laboral.py
Resultado: Data_original/_descargas_crudas/<año>_dane_geih-departamentos.xls
           Data_original/_descargas_crudas/dane_geih-sexo-ciudades.xlsx  (siempre la última versión)
Requiere:  requests (viene con Anaconda)
"""

import re
from urllib.parse import urljoin

import requests


from bolivar_en_cifras.procesamiento.config import descargas

RUTA_CRUDOS = descargas("mercado_laboral")
ENCABEZADOS = {"User-Agent": "Mozilla/5.0 (Camara de Comercio de Cartagena - Bolivar en Cifras)"}
PAGINAS = [
    "https://www.dane.gov.co/index.php/estadisticas-por-tema/mercado-laboral/mercado-laboral-por-departamentos",
    "https://www.dane.gov.co/index.php/estadisticas-por-tema/mercado-laboral/mercado-laboral-por-departamentos/mercado-laboral-por-departamento-historicos",
]
PATRON = re.compile(r'href="([^"]*anex-GEIHDepartamentos-(\d{4})\.(xlsx?))"', re.IGNORECASE)

PAGINA_SEXO = "https://www.dane.gov.co/index.php/estadisticas-por-tema/mercado-laboral/segun-sexo"
PATRON_SEXO = re.compile(r'href="([^"]*anex-GEIHMLS-[^"]*?(\d{4})\.xlsx)"', re.IGNORECASE)
ARCHIVO_SEXO = "dane_geih-sexo-ciudades.xlsx"


def leer(pagina):
    print(f"Leyendo: {pagina}")
    respuesta = requests.get(pagina, headers=ENCABEZADOS, timeout=60)
    respuesta.raise_for_status()
    return respuesta.text


def buscar_enlace():
    """Devuelve (url, año, extensión) del anexo departamental más reciente."""
    candidatos = []
    for pagina in PAGINAS:
        try:
            texto = leer(pagina)
        except requests.RequestException as e:
            print(f"  (no se pudo leer esta página: {e})")
            continue
        for enlace, anio, ext in PATRON.findall(texto):
            candidatos.append((int(anio), urljoin(pagina, enlace), ext.lower()))
        if candidatos:
            break
    if not candidatos:
        raise SystemExit("No encontré el enlace «anex-GEIHDepartamentos-<año>» en la página del DANE. "
                         "Revisa si el DANE cambió la página.")
    anio, url, ext = max(candidatos)
    return url, anio, ext


def buscar_enlace_sexo():
    """Devuelve la URL del anexo «según sexo» que está publicado hoy (el DANE deja uno solo)."""
    enlaces = PATRON_SEXO.findall(leer(PAGINA_SEXO))
    if not enlaces:
        raise SystemExit("No encontré el enlace «anex-GEIHMLS-…xlsx» en la página «según sexo» del DANE. "
                         "Revisa si el DANE cambió la página.")
    enlace, _ = max(enlaces, key=lambda e: int(e[1]))
    return urljoin(PAGINA_SEXO, enlace)


def bajar(url, destino):
    print(f"Descargando: {url}")
    respuesta = requests.get(url, headers=ENCABEZADOS, timeout=180)
    respuesta.raise_for_status()
    destino.write_bytes(respuesta.content)
    print(f"Guardado en: {destino}  ({len(respuesta.content) / 1e6:.1f} MB)")


def main():
    RUTA_CRUDOS.mkdir(parents=True, exist_ok=True)
    url, anio, ext = buscar_enlace()
    bajar(url, RUTA_CRUDOS / f"{anio}_dane_geih-departamentos.{ext}")
    print(f"  (anexo departamental: serie hasta {anio})")
    url_sexo = buscar_enlace_sexo()
    bajar(url_sexo, RUTA_CRUDOS / ARCHIVO_SEXO)
    print(f"  (anexo según sexo: {url_sexo.rsplit('/', 1)[-1]}; de aquí sale Bogotá)")
    print("Siguiente paso: python mercado_laboral.py")


if __name__ == "__main__":
    main()
