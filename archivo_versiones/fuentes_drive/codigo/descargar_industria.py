"""
Industria — descarga de los anexos del DANE (EMMET territorial mensual y EAM anual)

Fuentes (DANE, sin cuenta):
  1. EMMET — Encuesta Mensual Manufacturera con Enfoque Territorial. Un anexo por mes
     («anex-EMMET-EnfoqueTerritorial-<mes><año>.xlsx»; hasta 2022 «anexos_territorial_emmet_<mes>_<año>.xlsx»).
     La hoja «2. Var y Cont Anual Desagreg Dp» trae la variación anual real y la contribución de
     producción, ventas y empleo por departamento y clase industrial. El tablero apilaba esa hoja mes a mes.
     Páginas: …/encuesta-mensual-manufacturera-con-enfoque-territorial-emmet  y  …/emmet-historicos
  3. IPP — Índice de Precios del Productor, anexo histórico («anex-IPP-historicos-<mes><año>.xlsx»), columna
     «Producción Nacional — Industria». Sirve para llevar la producción bruta a precios constantes y calcular
     la productividad media laboral (fact_ind4). Página: …/precios-y-costos/indice-de-precios-del-productor-ipp
  2. EAM — Encuesta Anual Manufacturera. Un anexo por año («anex-EAM-<año>.xlsx» desde 2021;
     «Anexos_EAM_principales_variables_<año>.xlsx» hasta 2020). Cuadro 3.9: variables principales por
     departamento y grupo industrial (CIIU Rev. 4, 3 dígitos).
     Páginas: …/encuesta-anual-manufacturera-enam  y  …/eam-historicos

El script lee las dos páginas de cada encuesta, encuentra los enlaces y baja solo lo que falta
(los archivos ya descargados no se vuelven a bajar: el DANE no cambia un anexo ya publicado).

Uso:       python descargar_industria.py
Resultado: Data_original/_descargas_crudas/industria_emmet/<año>-<mm>_emmet_territorial.xlsx
           Data_original/_descargas_crudas/industria_eam/<año>_eam.xlsx
           Data_original/_descargas_crudas/industria_eam/ipp_historicos.xlsx   (se reemplaza en cada corrida)
Requiere:  requests (viene con Anaconda)
"""

import re
import time

import requests

from config import RUTA_DATA_ORIGINAL

BASE = "https://www.dane.gov.co"
PAGINAS_EMMET = [
    f"{BASE}/index.php/estadisticas-por-tema/industria/encuesta-mensual-manufacturera-con-enfoque-territorial-emmet",
    f"{BASE}/index.php/estadisticas-por-tema/industria/encuesta-mensual-manufacturera-con-enfoque-territorial-emmet/emmet-historicos",
]
PAGINAS_EAM = [
    f"{BASE}/index.php/estadisticas-por-tema/industria/encuesta-anual-manufacturera-enam",
    f"{BASE}/index.php/estadisticas-por-tema/industria/encuesta-anual-manufacturera-enam/eam-historicos",
]
PAGINA_IPP = f"{BASE}/index.php/estadisticas-por-tema/precios-y-costos/indice-de-precios-del-productor-ipp"
RUTA_EMMET = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "industria_emmet"
RUTA_EAM = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "industria_eam"
AÑO_INICIAL = 2017

MESES = {"ene": 1, "enero": 1, "feb": 2, "febrero": 2, "mar": 3, "marzo": 3, "abr": 4, "abril": 4,
         "may": 5, "mayo": 5, "jun": 6, "junio": 6, "jul": 7, "julio": 7, "ago": 8, "agosto": 8,
         "sep": 9, "sept": 9, "septiembre": 9, "oct": 10, "octubre": 10, "nov": 11, "noviembre": 11,
         "dic": 12, "diciembre": 12}


def enlaces(paginas):
    vistos = set()
    for url in paginas:
        r = requests.get(url, timeout=60)
        r.raise_for_status()
        for href in re.findall(r'href="([^"]+\.xlsx?)"', r.text, flags=re.I):
            vistos.add(href if href.startswith("http") else BASE + href)
    return sorted(vistos)


def bajar(url, destino):
    if destino.exists() and destino.stat().st_size > 0:
        return False
    for intento in range(3):
        try:
            r = requests.get(url, timeout=180)
            r.raise_for_status()
            destino.write_bytes(r.content)
            return True
        except requests.RequestException as e:
            print(f"    intento {intento + 1} falló ({e}); reintento…")
            time.sleep(5)
    raise SystemExit(f"No pude bajar {url}")


def main():
    RUTA_EMMET.mkdir(parents=True, exist_ok=True)
    RUTA_EAM.mkdir(parents=True, exist_ok=True)

    print("EMMET territorial (mensual)…")
    nuevos = 0
    for url in enlaces(PAGINAS_EMMET):
        nombre = url.rsplit("/", 1)[-1].lower()
        if "territorial" not in nombre:
            continue
        m = re.search(r"(?:territorial-|emmet_)([a-z]+)[-_]?(\d{4})\.xlsx?$", nombre)
        if not m or m.group(1) not in MESES:
            print(f"  (no entendí el mes de {nombre}; lo salto)")
            continue
        año, mes = int(m.group(2)), MESES[m.group(1)]
        if año < AÑO_INICIAL:
            continue
        if bajar(url, RUTA_EMMET / f"{año}-{mes:02d}_emmet_territorial.xlsx"):
            nuevos += 1
            print(f"  {año}-{mes:02d} ← {nombre}")
    total = len(list(RUTA_EMMET.glob("*.xlsx")))
    print(f"  {nuevos} anexos nuevos · {total} en total")

    print("EAM (anual)…")
    for url in enlaces(PAGINAS_EAM):
        nombre = url.rsplit("/", 1)[-1]
        m = (re.fullmatch(r"anex-EAM-(\d{4})\.xlsx", nombre)
             or re.fullmatch(r"Anexos_EAM_principales_variables_(\d{4})\.xlsx?", nombre))
        if not m or int(m.group(1)) < AÑO_INICIAL:
            continue
        año = int(m.group(1))
        ext = nombre.rsplit(".", 1)[-1]
        if bajar(url, RUTA_EAM / f"{año}_eam.{ext}"):
            print(f"  {año} ← {nombre}")
    print(f"  {len(list(RUTA_EAM.glob('*_eam.xls*')))} anexos en total")

    print("IPP histórico (para la productividad)…")
    url = next((u for u in enlaces([PAGINA_IPP]) if re.search(r"anex-IPP-historicos-", u, flags=re.I)), None)
    if not url:
        raise SystemExit("No encontré el anexo histórico del IPP en la página del DANE.")
    destino = RUTA_EAM / "ipp_historicos.xlsx"
    destino.unlink(missing_ok=True)   # el DANE lo actualiza cada mes: siempre la versión más reciente
    bajar(url, destino)
    print(f"  ← {url.rsplit('/', 1)[-1]}")
    print("Siguiente paso: python industria.py")


if __name__ == "__main__":
    main()
