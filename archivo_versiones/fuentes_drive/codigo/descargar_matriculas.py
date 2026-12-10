"""
Transporte — descarga de los informes del sector automotor de la ANDI (matrículas de vehículos nuevos)
Fuente: ANDI, Cámara de la Industria Automotriz — informe mensual del sector automotor (datos del RUNT,
cálculos ANDI-FENALCO). Página: https://www.andi.com.co/home/camara/4-automotriz
  Se usan los informes de DICIEMBRE de cada año: traen la tabla «Matrículas por departamentos» con el
  acumulado enero-diciembre del año y del año anterior. Los informes de 2018 a 2020 no traen esa tabla
  (solo texto), así que la serie arranca en 2020 (desde el informe de diciembre de 2021).

Uso:       python descargar_matriculas.py
Resultado: Data_original/_descargas_crudas/andi_automotor/<año>_andi_sector_automotor_dic.pdf
Requiere:  requests (viene con Anaconda)
"""

import re
from urllib.parse import unquote, urljoin

import requests

from config import RUTA_DATA_ORIGINAL

PAGINA = "https://www.andi.com.co/home/camara/4-automotriz"
RUTA = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "andi_automotor"
ENCABEZADOS = {"User-Agent": "Mozilla/5.0 (Camara de Comercio de Cartagena - Bolivar en Cifras)"}
AÑO_INICIO = 2021  # primer informe de diciembre con la tabla por departamento


def main():
    print(f"Leyendo: {PAGINA}")
    r = requests.get(PAGINA, headers=ENCABEZADOS, timeout=60)
    r.raise_for_status()
    informes = {}
    for enlace in re.findall(r'href="([^"]+\.pdf)"', r.text, flags=re.IGNORECASE):
        nombre = unquote(enlace.rsplit("/", 1)[-1]).upper()
        if "SECTOR AUTOMOTOR" in nombre and "DIC" in nombre:
            años = [int(a) for a in re.findall(r"(?<!\d)(20\d{2})(?!\d)", nombre)]
            if años and max(años) >= AÑO_INICIO:
                informes[max(años)] = urljoin(PAGINA, enlace)
    if not informes:
        raise SystemExit("No encontré los informes de diciembre del sector automotor en la página de la ANDI.")
    RUTA.mkdir(parents=True, exist_ok=True)
    for año, url in sorted(informes.items()):
        destino = RUTA / f"{año}_andi_sector_automotor_dic.pdf"
        datos = requests.get(url.replace(" ", "%20"), headers=ENCABEZADOS, timeout=120)
        datos.raise_for_status()
        destino.write_bytes(datos.content)
        print(f"  {año}: {destino.name} ({len(datos.content) / 1e6:.1f} MB)")
    print("Siguiente paso: python matriculas.py")


if __name__ == "__main__":
    main()
