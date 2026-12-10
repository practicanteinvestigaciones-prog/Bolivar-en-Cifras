"""Lee el catálogo y comprueba la integridad de las observaciones."""

import csv
import json
import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path


IDENTIFICADOR = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
ANIO = re.compile(r"[1-9][0-9]{3}")
NUMERO = re.compile(r"-?[0-9]{1,18}(?:\.[0-9]{1,6})?")
COLUMNAS = {"indicador", "territorio", "periodo", "valor", "estado", "fuente"}
NOMBRES_RESERVADOS = {"con", "prn", "aux", "nul", *(f"{prefijo}{n}" for prefijo in ("com", "lpt") for n in range(1, 10))}


class ErrorDatos(ValueError):
    """Un insumo incumple el contrato de datos."""


@dataclass(frozen=True)
class Indicador:
    nombre: str
    tema: str
    unidad: str
    definicion: str


@dataclass(frozen=True)
class Fuente:
    nombre: str
    fecha_corte: str
    metodologia: str


@dataclass(frozen=True)
class Observacion:
    periodo: int
    valor: Decimal | None
    fuente: Fuente


@dataclass
class Catalogo:
    indicadores: dict[str, Indicador]
    territorios: dict[str, str]
    fuentes: dict[str, Fuente]


@dataclass
class Datos:
    catalogo: Catalogo
    series: dict[tuple[str, str], list[Observacion]]


def _objeto_sin_duplicados(pares):
    objeto = {}
    for clave, valor in pares:
        if clave in objeto:
            raise ValueError(f"clave repetida en JSON: {clave!r}")
        objeto[clave] = valor
    return objeto


def _campos(registro, requeridos):
    if not isinstance(registro, dict) or registro.keys() != requeridos:
        raise ValueError(f"se esperaban exactamente estos campos: {', '.join(sorted(requeridos))}")
    if any(not isinstance(valor, str) or not valor.strip() for valor in registro.values()):
        raise ValueError("los campos deben ser textos no vacíos")


def _grupo(contenido, nombre, campos, convertir):
    grupo = contenido[nombre]
    if not isinstance(grupo, dict) or not grupo:
        raise ValueError(f"{nombre} debe ser un objeto con al menos un registro")
    resultado = {}
    for clave, registro in grupo.items():
        try:
            if not IDENTIFICADOR.fullmatch(clave) or clave in NOMBRES_RESERVADOS:
                raise ValueError("identificador inválido")
            _campos(registro, campos)
            resultado[clave] = convertir(**registro)
        except ValueError as error:
            raise ValueError(f"{nombre}/{clave}: {error}") from error
    return resultado


def _fuente(nombre, fecha_corte, metodologia):
    if date.fromisoformat(fecha_corte).isoformat() != fecha_corte:
        raise ValueError("fecha_corte debe tener formato AAAA-MM-DD")
    return Fuente(nombre, fecha_corte, metodologia)


def _leer_catalogo(ruta: Path) -> Catalogo:
    try:
        contenido = json.loads(ruta.read_text(encoding="utf-8-sig"), object_pairs_hook=_objeto_sin_duplicados)
        if not isinstance(contenido, dict) or contenido.keys() != {"indicadores", "territorios", "fuentes"}:
            raise ValueError("se requieren los grupos indicadores, territorios y fuentes")
        return Catalogo(
            indicadores=_grupo(contenido, "indicadores", {"nombre", "tema", "unidad", "definicion"}, Indicador),
            territorios=_grupo(contenido, "territorios", {"nombre"}, lambda nombre: nombre),
            fuentes=_grupo(contenido, "fuentes", {"nombre", "fecha_corte", "metodologia"}, _fuente),
        )
    except (OSError, ValueError) as error:
        raise ErrorDatos(f"{ruta}: {error}") from error


def _observacion(fila: dict, catalogo: Catalogo) -> tuple[tuple[str, str], Observacion]:
    if None in fila or any(valor is None for valor in fila.values()):
        raise ValueError("cantidad incorrecta de columnas")

    indicador, territorio = fila["indicador"], fila["territorio"]
    for campo, opciones in (
        ("indicador", catalogo.indicadores),
        ("territorio", catalogo.territorios),
        ("fuente", catalogo.fuentes),
    ):
        if fila[campo] not in opciones:
            raise ValueError(f"{campo} sin registrar: {fila[campo]!r}")

    if not ANIO.fullmatch(fila["periodo"]):
        raise ValueError("periodo debe ser un año de cuatro dígitos")

    estado = fila["estado"]
    texto = fila["valor"]
    if estado == "faltante" and texto == "":
        valor = None
    elif estado == "disponible" and NUMERO.fullmatch(texto):
        valor = Decimal(texto)
    else:
        raise ValueError("estado y valor incompatibles: usa disponible con número o faltante con valor vacío")

    return (indicador, territorio), Observacion(int(fila["periodo"]), valor, catalogo.fuentes[fila["fuente"]])


def _leer_series(ruta: Path, catalogo: Catalogo) -> dict[tuple[str, str], list[Observacion]]:
    series = {}
    vistos = set()
    linea = 1
    try:
        with ruta.open(encoding="utf-8-sig", newline="") as archivo:
            lector = csv.DictReader(archivo, strict=True)
            campos = lector.fieldnames or []
            if len(campos) != len(COLUMNAS) or set(campos) != COLUMNAS:
                raise ValueError(f"el encabezado debe contener: {', '.join(sorted(COLUMNAS))}")
            try:
                for fila in lector:
                    linea = lector.line_num
                    serie, observacion = _observacion(fila, catalogo)
                    clave = (*serie, observacion.periodo)
                    if clave in vistos:
                        raise ValueError(f"observación duplicada: {' / '.join(map(str, clave))}")
                    vistos.add(clave)
                    series.setdefault(serie, []).append(observacion)
            except csv.Error:
                linea = lector.line_num
                raise
        if not series:
            raise ValueError("el archivo debe contener al menos una observación")
    except (OSError, ValueError, csv.Error) as error:
        raise ErrorDatos(f"{ruta}:{linea}: {error}") from error

    return {clave: sorted(serie, key=lambda item: item.periodo) for clave, serie in sorted(series.items())}


def cargar_datos(directorio: Path) -> Datos:
    catalogo = _leer_catalogo(directorio / "catalogo.json")
    return Datos(catalogo, _leer_series(directorio / "observaciones.csv", catalogo))
