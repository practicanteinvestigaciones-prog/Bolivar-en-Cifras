import json
from decimal import Decimal

import pytest

from bolivar_en_cifras.datos import ErrorDatos, cargar_datos


def test_distingue_cero_de_dato_faltante(datos_ejemplo):
    archivo = datos_ejemplo / "observaciones.csv"
    archivo.write_text(archivo.read_text(encoding="utf-8").replace("2021,10.8", "2021,0"), encoding="utf-8")

    datos = cargar_datos(datos_ejemplo)

    serie = datos.series["serie-demostracion", "bolivar"]
    assert [item.periodo for item in serie] == [2020, 2021, 2022, 2023, 2024]
    assert serie[1].valor == Decimal("0")
    assert serie[2].valor is None
    assert serie[0].fuente == datos.catalogo.fuentes["ejemplo-interno"]


@pytest.mark.parametrize(
    ("fila", "error"),
    [
        ("serie-demostracion,bolivar,2020,2,disponible,ejemplo-interno", "observación duplicada"),
        ("serie-demostracion,colombia,2025,2,disponible,ejemplo-interno", "territorio sin registrar"),
        ("serie-demostracion,bolivar,2025,2,disponible,otra", "fuente sin registrar"),
        ("otra,bolivar,2025,2,disponible,ejemplo-interno", "indicador sin registrar"),
        ("serie-demostracion,bolivar,25,2,disponible,ejemplo-interno", "año de cuatro dígitos"),
        ("serie-demostracion,bolivar,2025,2,faltante,ejemplo-interno", "estado y valor incompatibles"),
        ("serie-demostracion,bolivar,2025,,disponible,ejemplo-interno", "estado y valor incompatibles"),
        ("serie-demostracion,bolivar,2025,NaN,disponible,ejemplo-interno", "estado y valor incompatibles"),
    ],
)
def test_rechaza_observaciones_con_archivo_y_linea(datos_ejemplo, fila, error):
    with (datos_ejemplo / "observaciones.csv").open("a", encoding="utf-8") as archivo:
        archivo.write(f"{fila}\n")

    with pytest.raises(ErrorDatos, match=f"observaciones.csv:7:.*{error}"):
        cargar_datos(datos_ejemplo)


def test_exige_definicion_y_unidad_en_catalogo(datos_ejemplo):
    archivo = datos_ejemplo / "catalogo.json"
    catalogo = json.loads(archivo.read_text(encoding="utf-8"))
    del catalogo["indicadores"]["serie-demostracion"]["unidad"]
    archivo.write_text(json.dumps(catalogo), encoding="utf-8")

    with pytest.raises(ErrorDatos, match="catalogo.json:.*indicadores/serie-demostracion.*unidad"):
        cargar_datos(datos_ejemplo)
