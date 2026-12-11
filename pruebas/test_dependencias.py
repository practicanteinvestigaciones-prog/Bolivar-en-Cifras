"""El inventario debe cubrir los aprobados y detectar rutas inválidas."""

import json
from runpy import run_path

from bolivar_en_cifras.rutas import RAIZ_REPOSITORIO


auditar = run_path(str(RAIZ_REPOSITORIO / "codigo/general/verificar_dependencias.py"))["auditar"]


def test_inventario_cubre_aprobados_y_archivos_locales():
    catalogo = json.loads((RAIZ_REPOSITORIO / "docs/dependencias_tableros.json").read_text(encoding="utf-8"))
    informe = auditar(RAIZ_REPOSITORIO, catalogo)
    assert not informe["errores"], informe["errores"]
    assert informe["tableros_aprobados"] == 11
    assert informe["tableros_revision"] == 3
    assert {t["id"] for t in informe["reconstruccion_por_adaptar"]} == {"salud", "competitividad"}
    procesamiento = informe["procesamiento_heredado"]
    assert not any(procesamiento["scripts_que_importan_modulos_compartidos"].values())
    assert not procesamiento["rutas_personales_en_literales"]


def test_detecta_insumo_ausente(tmp_path):
    informe = auditar(tmp_path, {"compartidas": ["fuente-ausente.csv"], "tableros": []})
    assert "Falta: fuente-ausente.csv" in informe["errores"]


def test_rechaza_dependencia_fuera_del_repositorio(tmp_path):
    informe = auditar(tmp_path, {"compartidas": ["../fuente-externa.csv"], "tableros": []})
    assert "Ruta fuera del repositorio: ../fuente-externa.csv" in informe["errores"]


def test_detecta_tablero_revision_sin_registrar(tmp_path):
    carpeta = tmp_path / "tableros/para_revision/nuevo"
    carpeta.mkdir(parents=True)
    (carpeta / "nuevo.html").write_text("<html></html>", encoding="utf-8")
    informe = auditar(tmp_path, {"tableros": []})
    assert any("tableros/para_revision/nuevo/nuevo.html" in error for error in informe["errores"])
