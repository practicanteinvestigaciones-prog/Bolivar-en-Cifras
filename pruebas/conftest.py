from pathlib import Path
from shutil import copytree

import pytest


RAIZ = Path(__file__).resolve().parents[1]


@pytest.fixture
def datos_ejemplo(tmp_path):
    return copytree(RAIZ / "pruebas" / "ejemplos", tmp_path / "ejemplos")


@pytest.fixture
def proyecto(tmp_path):
    raiz = tmp_path / "sitio"
    for carpeta in ("plantillas", "recursos"):
        copytree(RAIZ / carpeta, raiz / carpeta)
    return raiz
