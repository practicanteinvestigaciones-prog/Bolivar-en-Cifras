"""Regenera los datos del tablero de Construcción desde datos/datos_procesados/construccion/ y los compara con los vigentes.

    uv run --locked python -X utf8 codigo/construccion/proceso_r/regenerar_datos.py --rscript "C:/Program Files/R/R-4.5.2/bin/Rscript.exe"

Trabaja en .trabajo_datos/construccion/ y no reemplaza nada. Requiere R con data.table y jsonlite.
"""
import argparse
import os
import pathlib
import shutil
import subprocess

RAIZ = pathlib.Path(__file__).resolve().parents[3]
p = argparse.ArgumentParser()
p.add_argument("--rscript", default=shutil.which("Rscript") or "Rscript")
a = p.parse_args()
base = RAIZ / ".trabajo_datos/construccion"
tablas = RAIZ / "datos/datos_procesados/construccion"
shutil.copytree(tablas, base / "data/final", dirs_exist_ok=True)
shutil.copytree(tablas / "geo", base / "data/aux/geo", dirs_exist_ok=True)
subprocess.run([a.rscript, str(RAIZ / "codigo/construccion/proceso_r/09_datos_tablero_v6.R")], check=True,
               env={**os.environ, "BEC_CONSTRUCCION": base.as_posix(), "BEC_GEIH": base.as_posix()})
nuevo = base / "outputs/tablero_construccion/datos_tablero_v6.json"
vigente = RAIZ / "codigo/tablero_global/temas/construccion/original/datos_tablero_v6.json"
leer = lambda r: r.read_text(encoding="utf-8").strip()
print("Iguales a los vigentes." if leer(nuevo) == leer(vigente) else f"Cambiaron. Revise {nuevo} antes de reemplazar {vigente}")
