"""
Inflación — descargas automáticas
Bloques automáticos:
  · B. Área sembrada: EVA (Evaluaciones Agropecuarias Municipales), UPRA, 2019 en adelante.
      datos.gov.co, conjunto uejq-wxrr (API Socrata, sin login). Se piden solo los 7 departamentos
      del Caribe que usa el tablero.
      https://www.datos.gov.co/Agricultura-y-Desarrollo-Rural/Evaluaciones-Agropecuarias-Municipales-EVA-2019-20/uejq-wxrr
  · A′. Abastecimiento SIPSA: DANE, «Series históricas de abastecimiento» (serie mensual por central).
      https://www.dane.gov.co/index.php/estadisticas-por-tema/agropecuario/sistema-de-informacion-de-precios-sipsa/componente-abastecimientos-1
      archivo: Series-historicas-abastecimiento-<año inicial>-<año final>.xlsx (el nombre cambia cada año)

  · C. Inventario pecuario: ICA, Censo Pecuario Nacional (una tabla por especie y año, por municipio).
      https://www.ica.gov.co/estadisticas-1/censo-pecuario-nacional  y
      https://www.ica.gov.co/areas/pecuaria/servicios/epidemiologia-veterinaria/censos-2016
      Se bajan todos los enlaces «Tabla de población … por municipio y departamento <año>» desde 2019
      a Data_original/_descargas_crudas/ica_censo/, con un índice (indice.csv) del año y la especie
      que dice cada enlace. Los de 2019 vienen protegidos con la clave estándar de Excel de solo
      lectura; para abrirlos hace falta, una sola vez:  pip install msoffcrypto-tool

Bloques que NO se bajan aquí (ver la bitácora):
  · D. IPC por ciudad y división: descarga MANUAL (Consulta Dinámica del DANE; ver la ficha en
    Data_original/_descargas_manuales/Inflación/).
  · A. Precios SIPSA (promedio, mínimo, máximo): descarga manual de la consulta del SIPSA (pendiente).

Uso:       python descargar_inflacion.py
Resultado: Data_original/_descargas_crudas/eva_upra_caribe.csv
           Data_original/_descargas_crudas/<año>_dane_sipsa-abastecimiento.xlsx
Requiere:  requests, pandas (vienen con Anaconda)
"""

import re
from urllib.parse import urljoin

import pandas as pd
import requests


from bolivar_en_cifras.procesamiento.config import descargas

RUTA_CRUDOS = descargas("inflacion")
ENCABEZADOS = {"User-Agent": "Mozilla/5.0 (Camara de Comercio de Cartagena - Bolivar en Cifras)"}

EVA_API = "https://www.datos.gov.co/resource/uejq-wxrr.json"
DEPARTAMENTOS_CARIBE = ["Atlántico", "Bolívar", "Cesar", "Córdoba", "La Guajira", "Magdalena", "Sucre"]

PAGINA_ABASTECIMIENTO = ("https://www.dane.gov.co/index.php/estadisticas-por-tema/agropecuario/"
                         "sistema-de-informacion-de-precios-sipsa/componente-abastecimientos-1")
PATRON_ABASTECIMIENTO = re.compile(r'href="([^"]*Series-historicas-abastecimiento-(\d{4})-(\d{4})\.xlsx)"', re.IGNORECASE)


def descargar_eva():
    """Baja la EVA (2019 en adelante) de los 7 departamentos, de a 50 000 filas por llamada."""
    lista = ", ".join(f"'{d}'" for d in DEPARTAMENTOS_CARIBE)
    filas, desde = [], 0
    while True:
        print(f"Pidiendo EVA a datos.gov.co (filas desde {desde})…")
        r = requests.get(EVA_API, params={"$where": f"departamento in ({lista})", "$limit": 50000,
                                          "$offset": desde, "$order": ":id"}, headers=ENCABEZADOS, timeout=180)
        r.raise_for_status()
        lote = r.json()
        filas += lote
        if len(lote) < 50000:
            break
        desde += 50000
    if not filas:
        raise RuntimeError("datos.gov.co no devolvió filas de la EVA. Revisa el conjunto uejq-wxrr a mano.")
    destino = RUTA_CRUDOS / "eva_upra_caribe.csv"
    pd.DataFrame(filas).to_csv(destino, index=False, encoding="utf-8")
    anios = sorted({f["a_o"] for f in filas})
    print(f"  Guardado en: {destino} ({len(filas)} filas, años {anios[0]}-{anios[-1]})")
    return f"EVA {anios[0]}-{anios[-1]}"


def descargar_abastecimiento():
    print(f"Leyendo: {PAGINA_ABASTECIMIENTO}")
    r = requests.get(PAGINA_ABASTECIMIENTO, headers=ENCABEZADOS, timeout=60)
    r.raise_for_status()
    enlaces = [(int(fin), urljoin(PAGINA_ABASTECIMIENTO, e)) for e, _, fin in PATRON_ABASTECIMIENTO.findall(r.text)]
    if not enlaces:
        raise RuntimeError("No encontré «Series-historicas-abastecimiento-…xlsx» en la página del SIPSA. Revísala a mano.")
    anio, url = max(enlaces)
    print(f"Descargando: {url}")
    archivo = requests.get(url, headers=ENCABEZADOS, timeout=300)
    archivo.raise_for_status()
    if not archivo.content.startswith(b"PK"):
        raise RuntimeError(f"Lo descargado desde {url} no parece un Excel.")
    destino = RUTA_CRUDOS / f"{anio}_dane_sipsa-abastecimiento.xlsx"
    destino.write_bytes(archivo.content)
    print(f"  Guardado en: {destino} ({len(archivo.content) / 1e6:.2f} MB)")
    return f"abastecimiento hasta {anio}"


ICA_PAGINAS = ["https://www.ica.gov.co/estadisticas-1/censo-pecuario-nacional",
               "https://www.ica.gov.co/areas/pecuaria/servicios/epidemiologia-veterinaria/censos-2016"]
ICA_ANIO_INICIAL = 2019
ICA_ESPECIES = {"aviar": "Aves", "bovina": "Bovino", "bufalina": "Búfalo", "caprina": "Caprinos",
                "ovina": "Ovinos", "equina": "Equinos", "porcina": "Porcino"}


def descargar_ica():
    import html as html_mod
    enlaces = {}
    for pagina in ICA_PAGINAS:
        print(f"Leyendo: {pagina}")
        r = requests.get(pagina, headers=ENCABEZADOS, timeout=90)
        r.raise_for_status()
        for href, texto in re.findall(r'href="([^"]+\.aspx)"[^>]*>(.*?)</a>', r.text, re.I | re.S):
            texto = " ".join(html_mod.unescape(re.sub(r"<[^>]+>", "", texto)).replace("\xa0", " ").split())
            if re.search(r"poblaci[oó]n .* por municipio", texto, re.I):
                enlaces.setdefault(urljoin(pagina, href), []).append(texto)
    carpeta = RUTA_CRUDOS / "ica_censo"
    carpeta.mkdir(parents=True, exist_ok=True)
    indice = []
    for url, textos in enlaces.items():
        slug = url.rstrip("/").split("/")[-1].rsplit(".", 1)[0]
        anios = [int(a) for t in textos for a in re.findall(r"\b(20\d\d)\b", t)] or [int(a) for a in re.findall(r"(20\d\d)", slug)]
        if not anios or max(anios) < ICA_ANIO_INICIAL:
            continue
        especies = sorted({v for t in textos for k, v in ICA_ESPECIES.items() if re.search(rf"\b{k}", t.lower())})  # \b: que «bovina» no cuente como «ovina»
        archivo = requests.get(url, headers=ENCABEZADOS, timeout=180)
        archivo.raise_for_status()
        c = archivo.content
        ext = ".xlsx" if c[:2] == b"PK" else ".xls" if c[:4] == bytes.fromhex("D0CF11E0") else None
        if ext is None:
            print(f"  ⚠ {url} no devolvió un Excel; se omite. Revísalo a mano.")
            continue
        (carpeta / f"{slug}{ext}").write_bytes(c)
        indice.append({"archivo": f"{slug}{ext}", "anio": max(anios), "especies": "|".join(especies),
                       "texto_enlace": " / ".join(textos), "url": url})
    pd.DataFrame(indice).sort_values(["anio", "archivo"]).to_csv(carpeta / "indice.csv", index=False, encoding="utf-8")
    anios = sorted({f["anio"] for f in indice})
    print(f"  Guardados {len(indice)} archivos del ICA en {carpeta} (años {anios[0]}-{anios[-1]})")
    return f"ICA censo pecuario {anios[0]}-{anios[-1]}"


def main():
    RUTA_CRUDOS.mkdir(parents=True, exist_ok=True)
    resumen = [descargar_eva(), descargar_abastecimiento(), descargar_ica()]
    print("\nListo. " + " · ".join(resumen) + ".")
    print("Recuerda: el IPC se baja a mano (ver la ficha en _descargas_manuales/Inflación/).")


if __name__ == "__main__":
    main()
