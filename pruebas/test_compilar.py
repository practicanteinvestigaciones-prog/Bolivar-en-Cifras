import json

import pytest

from bolivar_en_cifras.compilar import compilar
from bolivar_en_cifras.datos import ErrorDatos


def _archivos(carpeta):
    return {ruta.relative_to(carpeta).as_posix(): ruta.read_bytes() for ruta in carpeta.rglob("*") if ruta.is_file()}


def test_compilacion_repetible_y_con_solo_los_archivos_previstos(proyecto, datos_ejemplo):
    (proyecto / "recursos" / "archivo-de-trabajo.txt").write_text("insumo interno", encoding="utf-8")
    salida = compilar(proyecto, datos_ejemplo)
    primera = _archivos(salida)

    assert set(primera) == {
        "index.html",
        "indicadores/serie-demostracion/bolivar/index.html",
        "recursos/estilos.css",
        "recursos/marca.svg",
        "recursos/cartagena.webp",
    }
    assert _archivos(compilar(proyecto, datos_ejemplo)) == primera


def test_carga_invalida_conserva_salida_valida(proyecto, datos_ejemplo):
    salida = compilar(proyecto, datos_ejemplo)
    primera = _archivos(salida)
    (datos_ejemplo / "observaciones.csv").write_text("columnas,incorrectas", encoding="utf-8")

    with pytest.raises(ErrorDatos, match="el encabezado debe contener"):
        compilar(proyecto, datos_ejemplo)

    assert _archivos(salida) == primera


def test_escapa_texto_del_catalogo(proyecto, datos_ejemplo):
    archivo = datos_ejemplo / "catalogo.json"
    catalogo = json.loads(archivo.read_text(encoding="utf-8"))
    catalogo["indicadores"]["serie-demostracion"]["nombre"] = "<em>Indicador</em>"
    archivo.write_text(json.dumps(catalogo), encoding="utf-8")

    salida = compilar(proyecto, datos_ejemplo)
    portada = (salida / "index.html").read_text(encoding="utf-8")
    assert "&lt;em&gt;Indicador&lt;/em&gt;" in portada
    assert "<em>Indicador</em>" not in portada


def test_una_segunda_compilacion_no_modifica_la_salida_bloqueada(proyecto, datos_ejemplo):
    salida = compilar(proyecto, datos_ejemplo)
    primera = _archivos(salida)
    bloqueo = proyecto / ".compilacion.lock"
    bloqueo.touch()

    with pytest.raises(RuntimeError, match="una compilación en curso"):
        compilar(proyecto, datos_ejemplo)

    assert _archivos(salida) == primera
    assert bloqueo.exists()
