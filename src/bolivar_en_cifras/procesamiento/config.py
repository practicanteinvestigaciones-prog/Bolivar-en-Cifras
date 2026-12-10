"""Rutas explícitas para leer fuentes y escribir resultados de trabajo."""

import os
from pathlib import Path

from bolivar_en_cifras.rutas import RAIZ_REPOSITORIO


TEMAS = {
    "pib", "demografia", "pobreza", "finanzas_publicas", "educacion",
    "seguridad", "mercado_laboral", "comercio_exterior", "inflacion", "dimensiones",
}
RUTA_DIMENSIONES = Path(os.environ.get(
    "BEC_DIMENSIONES", RAIZ_REPOSITORIO / "datos/datos_procesados/dimensiones"
)).resolve()


def _unir(base: Path, *partes: str) -> Path:
    destino = base.joinpath(*partes).resolve()
    if not destino.is_relative_to(base.resolve()):
        raise ValueError(f"La ruta sale de su carpeta: {destino}")
    return destino


def _tema(tema: str) -> str:
    if tema not in TEMAS:
        raise ValueError(f"Tema de procesamiento desconocido: {tema}")
    return tema


def trabajo() -> Path:
    base = Path(os.environ.get("BEC_TRABAJO_DATOS", RAIZ_REPOSITORIO / ".trabajo_datos")).resolve()
    # Dentro del repositorio, toda escritura queda en la carpeta generada.
    if base.is_relative_to(RAIZ_REPOSITORIO) and not base.is_relative_to(RAIZ_REPOSITORIO / ".trabajo_datos"):
        raise ValueError("BEC_TRABAJO_DATOS debe estar fuera del repositorio o dentro de .trabajo_datos/")
    if RAIZ_REPOSITORIO.is_relative_to(base):
        raise ValueError("La carpeta de trabajo no puede contener el repositorio")
    return base


def entrada(tema: str, *partes: str) -> Path:
    tema = _tema(tema)
    base = Path(os.environ.get(f"BEC_ENTRADA_{tema.upper()}",
                               RAIZ_REPOSITORIO / "datos/datos_crudos" / tema)).resolve()
    return _unir(base, *partes)


def salida(tema: str, *partes: str) -> Path:
    return _unir(trabajo(), "procesados", _tema(tema), *partes)


def descargas(tema: str, *partes: str) -> Path:
    return _unir(trabajo(), "descargas", _tema(tema), *partes)


def intermedio(tema: str, *partes: str) -> Path:
    return _unir(trabajo(), "intermedios", _tema(tema), *partes)


def archivo_entrada(tema: str, *partes: str) -> Path:
    """Prefiere la fuente preservada; usa trabajo si aún no existe esa fuente."""
    candidatos = (entrada(tema, *partes), intermedio(tema, *partes), descargas(tema, *partes))
    return next((ruta for ruta in candidatos if ruta.is_file()), candidatos[0])


def procesado_referencia(tema: str, *partes: str) -> Path:
    return _unir(RAIZ_REPOSITORIO / "datos/datos_procesados" / _tema(tema), *partes)
