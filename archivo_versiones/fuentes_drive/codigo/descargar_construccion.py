"""
Construcción — descarga automática de los anexos del DANE
Fuentes (las tres publican cada mes, con el período en el nombre del archivo):
  · ELIC, licencias de construcción · «Series históricas por municipios»
      https://www.dane.gov.co/estadisticas-por-tema/construccion/licencias-de-construccion
      archivo: anex-ELIC-SerieTipoBaseMun-<mes><año>.xlsx  (≈ 20 MB)
  · Cemento gris (ECG)
      https://www.dane.gov.co/estadisticas-por-tema/construccion/estadisticas-de-cemento-gris
      archivo: anex-ECG-<mes><año>.xlsx
  · ICOCED, índice de costos de la construcción de edificaciones
      https://www.dane.gov.co/estadisticas-por-tema/precios-y-costos/indice-de-costos-de-la-construccion-de-edificaciones-icoced
      archivo: anex-ICOCED-<mes><año>.xlsx

Como el nombre cambia cada mes (jul2026, ago2026…), no se arma la URL a mano: se lee la
página, se buscan los enlaces y se toma el período más reciente. Si el DANE cambia la página
y no aparece el enlace, el programa se detiene con un mensaje claro.

El CEED NO está aquí: se baja a mano del catálogo de microdatos (ver 05_DESCARGAS_MANUALES.md).

Uso:       python descargar_construccion.py
Resultado: Data_original/_descargas_crudas/<año>-<mes>_dane_<elic|cemento|icoced>.xlsx
Requiere:  requests (viene con Anaconda)
"""

import re
from urllib.parse import urljoin

import requests

from config import RUTA_DATA_ORIGINAL

RUTA_CRUDOS = RUTA_DATA_ORIGINAL / "_descargas_crudas"
ENCABEZADOS = {"User-Agent": "Mozilla/5.0 (Camara de Comercio de Cartagena - Bolivar en Cifras)"}
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]

# nombre corto -> (páginas donde buscar, en orden; inicio del nombre del archivo)
FUENTES = {
    "elic": (["https://www.dane.gov.co/estadisticas-por-tema/construccion/licencias-de-construccion",
              "https://www.dane.gov.co/estadisticas-por-tema/construccion/licencias-de-construccion/historicos-elic"],
             "anex-ELIC-SerieTipoBaseMun-"),
    "cemento": (["https://www.dane.gov.co/estadisticas-por-tema/construccion/estadisticas-de-cemento-gris"],
                "anex-ECG-"),
    "icoced": (["https://www.dane.gov.co/estadisticas-por-tema/precios-y-costos/indice-de-costos-de-la-construccion-de-edificaciones-icoced"],
               "anex-ICOCED-"),
}


def buscar_enlace(paginas, prefijo):
    """Lee las páginas y devuelve (url, año, número de mes) del anexo más reciente."""
    patron = re.compile(r'href="([^"]*' + re.escape(prefijo) + r'([a-z]{3})(\d{4})\.xlsx)"', re.IGNORECASE)
    for pagina in paginas:
        print(f"Leyendo: {pagina}")
        respuesta = requests.get(pagina, headers=ENCABEZADOS, timeout=60)
        respuesta.raise_for_status()
        candidatos = []
        for enlace, mes, anio in patron.findall(respuesta.text):
            if mes.lower() in MESES:
                candidatos.append((int(anio), MESES.index(mes.lower()) + 1, urljoin(pagina, enlace)))
        if candidatos:
            anio, mes, url = max(candidatos)  # el más reciente: mayor año y luego mayor mes
            return url, anio, mes
    raise RuntimeError(f"No encontré el enlace «{prefijo}…xlsx» en {paginas}. "
                       "Puede que el DANE haya cambiado la página: revísala a mano y avísale a Marcela.")


def descargar(url, destino):
    print(f"Descargando: {url}")
    respuesta = requests.get(url, headers=ENCABEZADOS, timeout=300)
    respuesta.raise_for_status()
    if not respuesta.content.startswith(b"PK"):  # todo .xlsx es un ZIP y empieza por "PK"
        raise RuntimeError(f"Lo descargado desde {url} no parece un Excel. Revisa el enlace a mano.")
    destino.write_bytes(respuesta.content)
    print(f"  Guardado en: {destino} ({len(respuesta.content) / 1e6:.2f} MB)")


def main():
    RUTA_CRUDOS.mkdir(parents=True, exist_ok=True)
    resumen = []
    for nombre, (paginas, prefijo) in FUENTES.items():
        url, anio, mes = buscar_enlace(paginas, prefijo)
        destino = RUTA_CRUDOS / f"{anio}-{mes:02d}_dane_{nombre}.xlsx"
        descargar(url, destino)
        resumen.append(f"{nombre} {MESES[mes - 1]}{anio}")
    print("\nListo. Publicaciones descargadas: " + ", ".join(resumen) + ".")
    print("Anótalas en la bitácora. El CEED se baja aparte, a mano (catálogo de microdatos).")


if __name__ == "__main__":
    main()
