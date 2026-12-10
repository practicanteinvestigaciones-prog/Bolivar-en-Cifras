"""Comandos para trabajar con la demostración local."""

import argparse
import sys
from pathlib import Path

from jinja2 import TemplateError

from .compilar import compilar
from .datos import ErrorDatos, cargar_datos


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida y genera la demostración de Bolívar en Cifras.")
    parser.add_argument("comando", choices=("validar", "compilar"))
    parser.add_argument("--datos", type=Path, default=Path("pruebas/ejemplos"), help="carpeta con JSON y CSV")
    args = parser.parse_args()
    try:
        if args.comando == "compilar":
            salida = compilar(Path.cwd(), args.datos)
            print(f"Sitio generado en {salida}")
        else:
            datos = cargar_datos(args.datos)
            total = sum(map(len, datos.series.values()))
            cantidad_series = len(datos.series)
            serie = "serie" if cantidad_series == 1 else "series"
            print(f"Datos válidos: {total} observaciones en {cantidad_series} {serie}.")
    except (ErrorDatos, OSError, TemplateError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0
