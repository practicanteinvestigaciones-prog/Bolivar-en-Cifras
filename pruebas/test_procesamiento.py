"""Verificación del procesamiento aislado y de las llaves territoriales."""

import hashlib
import json
import os
from runpy import run_path
import subprocess
import sys

import pandas as pd
import pytest

from bolivar_en_cifras.procesamiento.config import archivo_entrada, salida
from bolivar_en_cifras.procesamiento.dimensiones import cod_territorio, id_mes, validar_llaves
from bolivar_en_cifras.rutas import RAIZ_REPOSITORIO


FUENTES_RECUPERADAS = json.loads(
    (RAIZ_REPOSITORIO / "docs/datos/recuperacion_fuentes_2026-12-10.json").read_text(encoding="utf-8")
)["archivos"]


def huellas_archivo(ruta, *, incluir_md5=False):
    """Calcula tamaño y huellas leyendo bloques de 1 MiB, sin cargar el archivo completo."""
    sha256 = hashlib.sha256()
    # MD5 solo permite cotejar los metadatos de Drive; SHA-256 sigue siendo obligatorio.
    md5 = hashlib.md5(usedforsecurity=False) if incluir_md5 else None
    tamano = 0
    with ruta.open("rb") as archivo:
        while bloque := archivo.read(1024 * 1024):
            tamano += len(bloque)
            sha256.update(bloque)
            if md5 is not None:
                md5.update(bloque)
    return {"bytes": tamano, "sha256": sha256.hexdigest(),
            "md5": md5.hexdigest() if md5 is not None else None}


def test_fuentes_recuperadas_conservan_bytes_de_drive():
    for fuente in FUENTES_RECUPERADAS:
        ruta = RAIZ_REPOSITORIO / fuente["ruta_local"]
        huellas = huellas_archivo(ruta, incluir_md5=True)
        assert huellas["bytes"] == fuente["bytes"], ruta
        assert huellas["md5"] == fuente["md5_drive"], ruta
        assert huellas["sha256"] == fuente["sha256_local"], ruta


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


@pytest.mark.parametrize(("tema", "insumos", "numero_tablas"), [
    ("pib", ["2025_dane_pib-departamental-totaldep.xlsx", "2025_dane_pib-departamental-activecono.xlsx"], 6),
    ("finanzas_publicas", ["cuipo_ingresos_bolivar.csv", "cuipo_gastos_bolivar.csv", "historico_2021-2022_chip.csv"], 1),
    ("pobreza", ["Matriz_Pobreza.xlsx"], 2),
    ("mercado_laboral", ["2025_dane_geih-departamentos.xls", "dane_geih-sexo-ciudades.xlsx"], 3),
    ("demografia", ["Poblacion.xlsx", "Nacimientos_defunciones.xlsx"], 4),
    ("educacion", ["men_departamento.csv", "men_etc.csv", "men_matricula_agregada.csv", "men_matricula_municipal.csv", "men_sedes_agregadas.csv", "men_sedes_municipal.csv"] + ["sineb/" + f["nombre_drive"] for f in FUENTES_RECUPERADAS if f["grupo"] == "sineb"], 9),
    ("inflacion", [f["ruta_local"].split("datos/datos_crudos/inflacion/", 1)[1] for f in FUENTES_RECUPERADAS if f["grupo"] in {"ica", "agro", "manual_inflacion"}], 10),
])
def test_procesos_reproducen_tablas_sin_modificar_fuentes(tmp_path, tema, insumos, numero_tablas):
    carpeta_fuentes = RAIZ_REPOSITORIO / "datos/datos_crudos" / tema
    fuentes = [carpeta_fuentes / nombre for nombre in insumos]
    huellas = {p: huellas_archivo(p)["sha256"] for p in fuentes}
    entorno = os.environ.copy()
    entorno["BEC_TRABAJO_DATOS"] = str(tmp_path)
    entorno[f"BEC_ENTRADA_{tema.upper()}"] = str(carpeta_fuentes)
    entorno["BEC_DIMENSIONES"] = str(RAIZ_REPOSITORIO / "datos/datos_procesados/dimensiones")
    script = "codigo/costo_de_vida/inflacion.py" if tema == "inflacion" else f"codigo/{tema}/{tema}.py"
    resultado = subprocess.run(
        [sys.executable, "-X", "utf8", str(RAIZ_REPOSITORIO / script)],
        cwd=tmp_path, env=entorno, capture_output=True, text=True, encoding="utf-8",
    )
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr
    generados = sorted((tmp_path / "procesados" / tema).glob("*.csv"))
    assert len(generados) == numero_tablas
    for nuevo in generados:
        referencia = RAIZ_REPOSITORIO / "datos/datos_procesados" / ("costo_de_vida" if tema == "inflacion" else tema) / nuevo.name
        separador = ";" if ";" in nuevo.read_text(encoding="utf-8-sig").splitlines()[0] else ","
        opciones = dict(sep=separador, decimal="," if separador == ";" else ".", dtype={"cod_divipola": str})
        pd.testing.assert_frame_equal(
            pd.read_csv(nuevo, **opciones), pd.read_csv(referencia, **opciones),
            check_dtype=False, check_exact=False, rtol=1e-10, atol=1e-10,
        )
    assert {p: huellas_archivo(p)["sha256"] for p in fuentes} == huellas


def test_descarga_pobreza_conserva_hoja_servicios(tmp_path, monkeypatch):
    fuentes = tmp_path / "fuentes"
    fuentes.mkdir()
    original = fuentes / "Matriz_Pobreza.xlsx"
    servicios = pd.DataFrame({"servicio": ["prueba"], "valor": [7]})
    with pd.ExcelWriter(original, engine="openpyxl") as writer:
        pd.DataFrame({"anterior": [1]}).to_excel(writer, sheet_name="Pobreza_departamentos", index=False)
        servicios.to_excel(writer, sheet_name="Servicios_públicos", index=False)
    huella = huellas_archivo(original)["sha256"]
    monkeypatch.setenv("BEC_ENTRADA_POBREZA", str(fuentes))
    monkeypatch.setenv("BEC_TRABAJO_DATOS", str(tmp_path / "trabajo"))
    funcion = run_path(str(RAIZ_REPOSITORIO / "codigo/pobreza/descargar_pobreza.py"))["main"]
    contexto = funcion.__globals__
    nuevos = pd.DataFrame({"Departamentos": ["Bolívar"], "Año": [2025],
                           contexto["COL_VARIABLE"]: ["Prueba"], "Valor": [9]})
    contexto["descargar_anexo"] = lambda: original
    contexto["construir_pobreza_departamentos"] = lambda ruta: nuevos
    funcion()
    destino = tmp_path / "trabajo/intermedios/pobreza/Matriz_Pobreza.xlsx"
    pd.testing.assert_frame_equal(pd.read_excel(destino, sheet_name="Servicios_públicos"), servicios)
    assert huellas_archivo(original)["sha256"] == huella


def test_descarga_vitales_acumula_historico_original(tmp_path, monkeypatch):
    fuentes = tmp_path / "fuentes"
    fuentes.mkdir()
    original = fuentes / "Nacimientos_defunciones.xlsx"
    with pd.ExcelWriter(original, engine="openpyxl") as writer:
        pd.DataFrame({"AÑO": [2020, 2025], "CÓDIGO": [13001, 13001], "TOTAL": [4, 5]}).to_excel(
            writer, sheet_name="Nacimientos", index=False
        )
    huella = huellas_archivo(original)["sha256"]
    monkeypatch.setenv("BEC_ENTRADA_DEMOGRAFIA", str(fuentes))
    monkeypatch.setenv("BEC_TRABAJO_DATOS", str(tmp_path / "trabajo"))
    funcion = run_path(str(RAIZ_REPOSITORIO / "codigo/demografia/descargar_nacimientos_defunciones.py"))["acumular_historico"]
    funcion.__globals__["ANO"] = 2025
    nuevos = pd.DataFrame({"AÑO": [2025], "CÓDIGO": [13001], "TOTAL": [8]})
    acumulado = funcion("Nacimientos", nuevos)
    assert acumulado["TOTAL"].tolist() == [4, 8]
    assert huellas_archivo(original)["sha256"] == huella
