"""Verificación del procesamiento aislado y de las llaves territoriales."""

import hashlib
import os
import subprocess
import sys

import pandas as pd
import pytest

from bolivar_en_cifras.procesamiento.config import archivo_entrada, salida
from bolivar_en_cifras.procesamiento.dimensiones import cod_territorio, id_mes, validar_llaves
from bolivar_en_cifras.rutas import RAIZ_REPOSITORIO


def test_salida_no_puede_sustituir_datos_originales(monkeypatch):
    monkeypatch.setenv("BEC_TRABAJO_DATOS", str(RAIZ_REPOSITORIO / "datos/datos_crudos"))
    with pytest.raises(ValueError, match="BEC_TRABAJO_DATOS"):
        salida("pib")


def test_entrada_conservada_prevalece_sobre_intermedio(tmp_path, monkeypatch):
    fuentes = tmp_path / "fuentes"
    fuentes.mkdir()
    (fuentes / "prueba.csv").write_text("original", encoding="utf-8")
    monkeypatch.setenv("BEC_ENTRADA_PIB", str(fuentes))
    monkeypatch.setenv("BEC_TRABAJO_DATOS", str(tmp_path / "trabajo"))
    assert archivo_entrada("pib", "prueba.csv") == fuentes / "prueba.csv"
    with pytest.raises(ValueError, match="sale de su carpeta"):
        salida("pib", "../../../fuentes/prueba.csv")


def test_alias_territoriales_y_meses():
    codigos = cod_territorio(pd.Series(["Total nacional", "Bolívar", "Bogotá D.C."]))
    assert codigos.tolist() == ["00", "13", "11"]
    municipios = cod_territorio(pd.Series(["Cartagena", "MOMPOX"]), nivel="municipio", dpto="13")
    assert municipios.tolist() == ["13001", "13468"]
    assert id_mes(pd.Series(["Ene.", "Setiembre", "12"])).tolist() == [1, 9, 12]
    with pytest.raises(ValueError, match="sin reconocer"):
        cod_territorio(pd.Series(["Lugar inexistente"]))


def test_llaves_desconocidas_se_rechazan():
    with pytest.raises(ValueError, match="no está en dim_territorio"):
        validar_llaves(pd.DataFrame({"cod_divipola": ["99997"], "id_año": [2025]}))


def test_pib_reproduce_las_seis_tablas_sin_modificar_fuentes(tmp_path):
    fuentes = sorted((RAIZ_REPOSITORIO / "datos/datos_crudos/pib").glob("2025_dane_*.xlsx"))
    huellas = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in fuentes}
    entorno = os.environ.copy()
    entorno["BEC_TRABAJO_DATOS"] = str(tmp_path)
    entorno["BEC_ENTRADA_PIB"] = str(RAIZ_REPOSITORIO / "datos/datos_crudos/pib")
    entorno["BEC_DIMENSIONES"] = str(RAIZ_REPOSITORIO / "datos/datos_procesados/dimensiones")
    resultado = subprocess.run(
        [sys.executable, "-X", "utf8", str(RAIZ_REPOSITORIO / "codigo/pib/pib.py")],
        cwd=tmp_path, env=entorno, capture_output=True, text=True, encoding="utf-8",
    )
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr
    generados = sorted((tmp_path / "procesados/pib").glob("*.csv"))
    assert {p.name for p in generados} == {
        "act_economica.csv", "per_capita.csv", "pib_bolivar.csv",
        "tabla_actividades.csv", "tasa_act_economica.csv", "tasa_crecimiento.csv",
    }
    for nuevo in generados:
        referencia = RAIZ_REPOSITORIO / "datos/datos_procesados/pib" / nuevo.name
        opciones = dict(sep=";", decimal=",", dtype={"cod_divipola": str})
        pd.testing.assert_frame_equal(
            pd.read_csv(nuevo, **opciones), pd.read_csv(referencia, **opciones),
            check_dtype=False, check_exact=False, rtol=1e-10, atol=1e-10,
        )
    assert {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in fuentes} == huellas
