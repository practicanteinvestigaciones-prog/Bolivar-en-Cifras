"""Recursos compartidos por los tableros HTML autónomos."""

import json
import re
from html import escape, unescape
from os.path import relpath
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit, urlunsplit

from bolivar_en_cifras.rutas import PORTADA


CARPETA = Path(__file__).resolve().parent
RAIZ_SITIO = CARPETA.parents[1]


def cargar_geo(carpeta, municipios):
    carpeta = Path(carpeta)
    candidatos = (
        carpeta / "geografia" / "bolivar_municipios.geojson",
        carpeta / "_geo" / "bolivar_municipios.geojson",
        carpeta / "bolivar_municipios.geojson",
    )
    ruta = next((candidato for candidato in candidatos if candidato.is_file()), candidatos[0])
    geo = json.loads(ruta.read_text(encoding="utf-8-sig"))
    codigos = [f["properties"]["cod_divipola"] for f in geo["features"]]
    if geo["type"] != "FeatureCollection" or len(codigos) != len(municipios) or set(codigos) != set(municipios):
        raise ValueError(f"{ruta}: los polígonos deben corresponder a los 46 códigos de la dimensión")
    return geo


def extraer_componente(portada, etiqueta, identificador):
    coincidencia = re.search(
        rf'<{etiqueta} id="{identificador}">(.*?)</{etiqueta}>', portada, re.DOTALL
    )
    if coincidencia is None:
        raise ValueError(f"La portada debe incluir el componente {identificador}")
    return coincidencia


def enlace_desde_tablero(enlace, carpeta_salida):
    url = urlsplit(enlace)
    if url.scheme or url.netloc:
        return enlace

    ruta_origen = unquote(url.path).replace("\\", "/")
    marcador = "datos/tableros_aprobados/"
    if marcador in ruta_origen:
        relativo = ruta_origen.split(marcador, 1)[1]
        destino = RAIZ_SITIO / "tableros" / "aprobados" / Path(relativo)
    else:
        destino = PORTADA.parent / ruta_origen if url.path else PORTADA
    try:
        ruta = quote(Path(relpath(destino, start=carpeta_salida)).as_posix(), safe="/")
    except ValueError:
        uri = urlsplit(destino.as_uri())
        return urlunsplit(uri._replace(query=url.query, fragment=url.fragment))
    return urlunsplit(("", "", ruta, url.query, url.fragment))


def cabecera_desde_portada(carpeta_salida: Path) -> str:
    """Adapta la navegación vigente a la ubicación del HTML que la recibe."""
    portada = PORTADA.read_text(encoding="utf-8")
    cabecera = extraer_componente(portada, "header", "cabecera-sitio")[0]
    return re.sub(
        r'href="([^"]+)"',
        lambda enlace: 'href="' + escape(
            enlace_desde_tablero(unescape(enlace[1]), carpeta_salida), quote=True
        ) + '"',
        cabecera,
    )


def incrustar_marco(plantilla: str, salida: Path) -> str:
    """Incorpora la cabecera de la portada y adapta sus enlaces al HTML generado."""
    portada = PORTADA.read_text(encoding="utf-8")
    cabecera = extraer_componente(portada, "header", "cabecera-sitio")[0]
    estilo_cabecera = extraer_componente(portada, "style", "estilos-cabecera")[1]
    controles_cabecera = extraer_componente(portada, "script", "controles-cabecera")[0]
    carpeta_salida = salida.resolve().parent
    cabecera = re.sub(
        r'href="([^"]+)"',
        lambda enlace: f'href="{escape(enlace_desde_tablero(unescape(enlace[1]), carpeta_salida), quote=True)}"',
        cabecera,
    )
    salto = '<a class="salto-sitio" href="#principal">Saltar al contenido</a>'
    estilo = (RAIZ_SITIO / "recursos" / "tableros" / "estilo_tableros.css").read_text(encoding="utf-8")
    controles = (RAIZ_SITIO / "recursos" / "tableros" / "controles_tableros.js").read_text(encoding="utf-8")
    return (
        plantilla.replace("__ESTILO_TABLEROS__", estilo + estilo_cabecera)
        .replace("__CONTROLES_TABLEROS__", controles)
        .replace("__CABECERA_SITIO__", "\n".join((salto, cabecera, controles_cabecera)))
    )
