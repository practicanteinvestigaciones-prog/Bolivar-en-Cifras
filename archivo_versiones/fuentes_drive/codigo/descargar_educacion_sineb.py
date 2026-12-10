"""
Educación — descarga de los indicadores del SINEB (Ministerio de Educación Nacional)

Fuente: Sistema Nacional de Indicadores de Educación (SINEB)
  http://bi.mineducacion.gov.co:8380/eportal/web/sineb/indicadores
Cada indicador tiene en su página un Excel público (estático, sin cuenta) en
  https://ote.mineducacion.gov.co/sites/default/files/sineb-bi/
El script lee la página de cada indicador y baja el Excel; así no depende del año que trae el nombre
del archivo («… 2025.xlsx»), que cambia cada vez que el Ministerio actualiza.

Indicadores que se bajan (decisión de Marcela, 20-oct-2026):
  Cobertura y acceso:  D1 cobertura bruta · D2 cobertura neta · D3 tasa de matriculación · D4 población fuera del sistema
  Trayectoria:         F1 aprobación · F2 reprobación · F3 deserción · F4 repitencia · F5 extraedad · F6 bachilleres ·
                       F7 tránsito entre niveles
  Calidad (Saber 11):  E1 puntaje global · E2 puntaje por prueba · E3 categorías de planteles
  Sedes:               B1 sedes por nivel y sector (trae 2018 por sector, que datos.gov.co no tiene)
  Matrícula:           C1 matrícula por sector y nivel, TODOS los grados y cursos (incluye ciclos de adultos,
                       aceleración, normalista y formación complementaria). Trae 2018, que datos.gov.co no tiene;
                       se usa con esa aclaración (decisión de Marcela, 20-oct-2026).
Quedan fuera: equidad (C3, G1, G2), gasto público (B4, B5), ruralidad y juventud (A1, A2), población en edad
escolar (A3, A4) y crecimiento de la matrícula (C2).

En D1 a D4 y A1 a A4 el Ministerio publica dos versiones: «OF» (oficial, con las proyecciones de población del
DANE publicadas en julio de 2025) y «NOF» (no oficial, con las proyecciones anteriores). Se baja la OF.

Nota: el portal bloquea los navegadores automatizados, pero sirve las páginas y los Excel a una descarga normal.

Uso:       python descargar_educacion_sineb.py            (todos)
           python descargar_educacion_sineb.py C1 D1      (solo esos)
Resultado: Data_original/_descargas_crudas/educacion_sineb/  D1.xlsx … F7.xlsx, E1.xlsx … E3.xlsx, B1.xlsx
Requiere:  requests
"""

import html
import re
import sys
import time
from urllib.parse import quote, unquote

import requests

from config import RUTA_DATA_ORIGINAL

RUTA = RUTA_DATA_ORIGINAL / "_descargas_crudas" / "educacion_sineb"
PORTAL = "http://bi.mineducacion.gov.co:8380/eportal/web/sineb/"
SECCIONES = ["b.-recursos", "c.-acceso", "d.-cobertura", "e.-aprendizaje", "f.-trayectoria"]
INDICADORES = ["B1", "C1", "D1", "D2", "D3", "D4", "E1", "E2", "E3", "F1", "F2", "F3", "F4", "F5", "F6", "F7"]
EXCEL = re.compile(r"https://ote\.mineducacion\.gov\.co/sites/default/files/sineb-bi/[^\"'<>]+?\.xlsx")


def pedir(url, **kw):
    for intento in range(3):
        try:
            r = requests.get(url, timeout=kw.pop("timeout", 60), **kw)
            r.raise_for_status()
            return r
        except requests.RequestException as e:
            print(f"    intento {intento + 1} falló ({e}); reintento…")
            time.sleep(5)
    raise SystemExit(f"No pude descargar {url}. Revisa la conexión y vuelve a correr.")


def codigo(nombre_archivo):
    """«D1. Tasa de cobertura bruta 2025 OF.xlsx» → «D1»."""
    return unquote(nombre_archivo).split(".")[0].strip().upper()


def paginas_de_indicadores():
    paginas = {}
    for seccion in SECCIONES:
        t = html.unescape(pedir(PORTAL + seccion).text)
        for slug in re.findall(r"/eportal/web/sineb/([a-z]\d\.-[a-z0-9.\-]+)", t):
            paginas[slug[:2].upper().rstrip(".")] = slug
    return paginas


def main():
    RUTA.mkdir(parents=True, exist_ok=True)
    paginas = paginas_de_indicadores()
    seleccion = [i.upper() for i in sys.argv[1:]] or INDICADORES
    desconocidos = [i for i in seleccion if i not in INDICADORES]
    if desconocidos:
        raise SystemExit(f"Indicadores desconocidos: {desconocidos}. Opciones: {INDICADORES}")
    faltan = [i for i in seleccion if i not in paginas]
    if faltan:
        raise SystemExit(f"No encontré en el portal las páginas de: {faltan}. ¿Cambió la estructura del SINEB?")

    for i, ind in enumerate(seleccion, 1):
        t = html.unescape(pedir(PORTAL + paginas[ind]).text)
        enlaces = [u for u in dict.fromkeys(EXCEL.findall(t)) if not re.search(r"NOF\.xlsx$", u)]
        if len(enlaces) != 1:
            raise SystemExit(f"{ind}: esperaba un Excel (oficial) y encontré {len(enlaces)}: {enlaces}")
        url = enlaces[0]
        print(f"{i}/{len(seleccion)} {ind}: {unquote(url.rsplit('/', 1)[1])}")
        r = pedir(quote(url, safe=":/%"), timeout=400)
        (RUTA / f"{ind}.xlsx").write_bytes(r.content)
        print(f"    {len(r.content) / 1e6:.1f} MB")
    print(f"Guardado en: {RUTA}")
    print("Siguiente paso: python educacion.py")


if __name__ == "__main__":
    main()
