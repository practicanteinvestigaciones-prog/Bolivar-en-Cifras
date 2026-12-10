"""
PIB departamental — descarga automática de los anexos del DANE
Fuente: DANE, Cuentas Nacionales Departamentales, base 2015.
        Página: https://www.dane.gov.co/estadisticas-por-tema/cuentas-nacionales/cuentas-nacionales-departamentales
        Archivos: anex-PIBDep-TotalDep-{año}{p|pr}.xlsx   (PIB total y por habitante)
                  anex-PIBDep-Activecono-{año}{p|pr}.xlsx (valor agregado por actividad)
Qué reemplaza del notebook original: el paso manual de bajar los anexos y armar
"Data_original/PIB/datos limpios PIB.xlsx" (celdas 389-421 lo leían).

El nombre del archivo trae el año de la publicación (2025pr, 2026pr…), así que
no se arma la URL a mano: se lee la página del DANE y se toma el enlace más
reciente de cada anexo. Si el DANE cambia la página y no aparece el enlace, el
programa se detiene con un mensaje claro en vez de bajar algo equivocado.

Ojo: el DANE revisa toda la serie en cada publicación (regla 4, excepción): se
usa siempre la última versión completa, no se acumula sobre la anterior.

Uso:      python descargar_pib.py
Resultado: Data_original/_descargas_crudas/{año}_dane_pib-departamental-totaldep.xlsx
           Data_original/_descargas_crudas/{año}_dane_pib-departamental-activecono.xlsx
Requiere: pandas, requests (vienen con Anaconda)
"""

import re
from urllib.parse import urljoin

import requests


from bolivar_en_cifras.procesamiento.config import descargas

PAGINA_DANE = "https://www.dane.gov.co/estadisticas-por-tema/cuentas-nacionales/cuentas-nacionales-departamentales"
ANEXOS = {"TotalDep": "totaldep", "Activecono": "activecono"}   # nombre en el DANE -> nombre corto del archivo guardado
RUTA_CRUDOS = descargas("pib")
ENCABEZADOS = {"User-Agent": "Mozilla/5.0 (Camara de Comercio de Cartagena - Bolivar en Cifras)"}

# Ejemplo de enlace: /files/operaciones/PIB/anex-PIBDep-TotalDep-2025pr.xlsx
PATRON = re.compile(r'href="([^"]*anex-PIBDep-(TotalDep|Activecono)-(\d{4})(p|pr)?\.xlsx)"', re.IGNORECASE)


def buscar_enlaces():
    """Lee la página del DANE y devuelve, por anexo, (url, año, sufijo) del más reciente."""
    print(f"Leyendo la página del DANE: {PAGINA_DANE}")
    respuesta = requests.get(PAGINA_DANE, headers=ENCABEZADOS, timeout=60)
    respuesta.raise_for_status()

    encontrados = {}
    for enlace, anexo, anio, sufijo in PATRON.findall(respuesta.text):
        anexo = next(a for a in ANEXOS if a.lower() == anexo.lower())  # respeta mayúsculas del diccionario
        anio = int(anio)
        if anexo not in encontrados or anio > encontrados[anexo][1]:
            encontrados[anexo] = (urljoin(PAGINA_DANE, enlace), anio, sufijo or "")

    faltan = [a for a in ANEXOS if a not in encontrados]
    if faltan:
        raise RuntimeError(
            f"No encontré el enlace de {faltan} en la página del DANE. "
            "Puede que el DANE haya cambiado la página o el nombre del archivo: revísala a mano y avísale a Marcela."
        )
    return encontrados


def descargar(url, destino):
    print(f"Descargando: {url}")
    respuesta = requests.get(url, headers=ENCABEZADOS, timeout=180)
    respuesta.raise_for_status()
    if not respuesta.content.startswith(b"PK"):  # todo .xlsx es un ZIP y empieza por "PK"
        raise RuntimeError(f"Lo descargado desde {url} no parece un Excel. Revisa el enlace a mano.")
    destino.write_bytes(respuesta.content)
    print(f"  Guardado en: {destino} ({len(respuesta.content) / 1e6:.2f} MB)")


def main():
    RUTA_CRUDOS.mkdir(parents=True, exist_ok=True)
    enlaces = buscar_enlaces()
    for anexo, (url, anio, sufijo) in enlaces.items():
        destino = RUTA_CRUDOS / f"{anio}_dane_pib-departamental-{ANEXOS[anexo]}.xlsx"
        descargar(url, destino)

    anios = sorted({f"{a}{s}" for _, a, s in enlaces.values()})
    print(f"\nListo. Publicación descargada: {', '.join(anios)}.")
    print("Recuerda anotar en la bitácora qué publicación usaste (el DANE revisa los años viejos en cada una).")


if __name__ == "__main__":
    main()
