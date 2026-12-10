"""Regenera Mercado laboral y Comercio exterior con los datos de la entrega de Drive."""

import re
import sys
from pathlib import Path

RAIZ_SITIO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ_SITIO / "codigo" / "demografia"))
from marco_tableros import CARPETA, incrustar_marco


TABLEROS = {
    "mercado_laboral_v3": "sociales/mercado_laboral",
    "comercio_exterior": "comercio_exterior/comercio_exterior",
}
ENTREGA = RAIZ_SITIO / "archivo_versiones" / "fuentes_drive"
APROBADOS = RAIZ_SITIO / "tableros" / "aprobados"
PLANTILLAS = RAIZ_SITIO / "plantillas"
RECURSOS = RAIZ_SITIO / "recursos" / "tableros"
DATOS = re.compile(r"(?m)^const D = (\{[^\r\n]+\});\r?$")


def generar(nombre: str, carpeta: str) -> None:
    if nombre == "comercio_exterior":
        # Kit y valoración FOB aprobados el 8-dic-2026; conservar la versión vigente.
        from runpy import run_path
        kit = run_path(str(RAIZ_SITIO / "codigo/comercio_exterior/kit/build_comercio_exterior_kit.py"))
        kit["main"](APROBADOS / carpeta / f"{nombre}.html")
        return
    if nombre == "mercado_laboral_v3":
        # La versión del kit fue aprobada el 8-dic-2026; no restaurar la v3 antigua.
        from runpy import run_path
        kit = run_path(str(RAIZ_SITIO / "codigo/mercado_laboral/kit/build_mercado_laboral_kit.py"))
        kit["main"](APROBADOS / carpeta / f"{nombre}.html")
        return
    original = (ENTREGA / f"{nombre}.html").read_text(encoding="utf-8")
    coincidencias = DATOS.findall(original)
    if len(coincidencias) != 1:
        raise ValueError(f"{nombre}: se esperaba un único bloque de datos incrustados")
    tema = "mercado_laboral" if nombre == "mercado_laboral_v3" else "comercio_exterior"
    plantilla = (PLANTILLAS / tema / f"plantilla_{nombre}.html").read_text(encoding="utf-8")
    estilos = (RECURSOS / "estilo_tableros_aprobados.css").read_text(encoding="utf-8")
    controles = (RECURSOS / "definiciones_tableros.js").read_text(encoding="utf-8")
    plantilla = plantilla.replace("__ESTILO_APROBADOS__", estilos)
    plantilla = plantilla.replace("__DEFINICIONES_TABLEROS__", controles)
    salida = APROBADOS / carpeta / f"{nombre}.html"
    pagina = incrustar_marco(plantilla, salida).replace("/*__DATA__*/null", coincidencias[0])
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(pagina, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    for nombre, carpeta in TABLEROS.items():
        generar(nombre, carpeta)
