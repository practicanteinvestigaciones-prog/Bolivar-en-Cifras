"""Genera una reconstruccion historica del PIB sin reemplazar el vigente.ónomo."""

import argparse
import json
import sys
from pathlib import Path


CARPETA = Path(__file__).resolve().parent
RAIZ_SITIO = CARPETA.parents[1]
INSUMOS = RAIZ_SITIO / "datos" / "datos_procesados" / "pib" / "tablero_pib"
SALIDA_HISTORICA = RAIZ_SITIO / "archivo_versiones" / "pib" / "reconstruccion-anterior-al-kit.html"
sys.path.insert(0, str(RAIZ_SITIO / "codigo" / "demografia"))
from marco_tableros import incrustar_marco


def cargar_datos():
    datos = json.loads((INSUMOS / "datos-tablero.json").read_text(encoding="utf-8"))
    geo = json.loads((INSUMOS / "municipios-bolivar.geojson").read_text(encoding="utf-8"))
    if geo["type"] != "FeatureCollection":
        raise ValueError("Se esperaba una colección de polígonos municipales")
    codigos = [feature["properties"]["cod_divipola"] for feature in geo["features"]]
    municipios = dict(datos["municipios"])
    if len(codigos) != len(municipios) or set(codigos) != municipios.keys():
        raise ValueError("Los polígonos deben corresponder a los municipios del tablero")
    return {**datos, "geo": geo}


def compilar(salida: Path = SALIDA_HISTORICA):
    plantilla = (RAIZ_SITIO / "plantillas" / "pib" / "plantilla_pib.html").read_text(encoding="utf-8")
    datos = json.dumps(cargar_datos(), ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    biblioteca = RAIZ_SITIO / "recursos" / "tableros" / "echarts-5.5.0.min.js"
    html = (
        incrustar_marco(plantilla, salida)
        .replace("__DATOS_PIB__", datos.replace("<", "\\u003c"))
        .replace("__MAPA_PIB__", (CARPETA / "mapa_pib.js").read_text(encoding="utf-8"))
        .replace("__LOGICA_PIB__", (CARPETA / "pib.js").read_text(encoding="utf-8"))
        .replace("__ECHARTS__", biblioteca.read_text(encoding="utf-8").replace("</script", "<\\/script"))
    )
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(html, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=SALIDA_HISTORICA)
    compilar(parser.parse_args().salida)
