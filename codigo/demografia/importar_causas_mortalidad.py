"""Extrae causas básicas por edad y sexo del Cuadro 5 del DANE."""

import argparse
import re
from collections import defaultdict
from pathlib import Path

from importar_mortalidad import CARPETA, COLUMNAS, escribir, filas_anexo, normalizar


GRUPOS = ("0–14", "15–44", "45–64", "65–84", "85–99", "100+", "Edad desconocida")
EDADES_ANEXO = (
    "menor 1 ano", "de 1-4 anos", "de 5-14 anos", "de 15-44 anos",
    "de 45-64 anos", "de 65-84 anos", "de 85-99 anos", "de 100 y mas", "edad desconocida",
)
GRUPOS_ANEXO = (0, 0, 0, 1, 2, 3, 4, 5, 6)
ARCHIVO = "mortalidad_causas.csv"
CAMPOS = [*COLUMNAS[:2], "cod_causa", "causa", *COLUMNAS[2:]]


def filas_2018(anexo):
    import xlrd

    with xlrd.open_workbook(anexo, on_demand=True) as libro:
        hoja = libro.sheet_by_name("13")
        codigo = ""
        for fila in hoja.get_rows():
            valores = [celda.value for celda in fila]
            encabezado = str(valores[0]).strip()
            if re.match(r"^13\d{3}\b", encabezado):
                codigo = encabezado[:5]
            celdas = {
                i + 3: str(int(valor)) if isinstance(valor, float) and valor.is_integer() else str(valor)
                for i, valor in enumerate(valores[1:], start=1) if valor != ""
            }
            yield {**celdas, 1: codigo, 2: encabezado}


def extraer(anexo, anio, referencia):
    filas = filas_2018(anexo) if anio == 2018 and anexo.suffix.lower() == ".xls" else filas_anexo(anexo, "cuadro5")
    totales = {}
    causas = {}
    nombres = {}
    sumas = defaultdict(lambda: [[0, 0, 0] for _ in EDADES_ANEXO])
    periodo = False
    encabezado = None
    for celdas in filas:
        if totales and re.fullmatch(r"\d{2}", celdas.get(0, "")) and celdas[0] != "13":
            break
        if encabezado != EDADES_ANEXO or not periodo:
            textos = [normalizar(valor) for valor in celdas.values()]
            periodo |= any(f"ano corrido {anio}" in valor or f"ano {anio}" in valor for valor in textos)
            if any("municipio de residencia" in valor and "6/67" in valor for valor in textos):
                encabezado = tuple(normalizar(celdas.get(i, "")) for i in range(9, 36, 3))
        codigo = celdas.get(1, "")
        if codigo not in referencia:
            continue
        etiqueta = " ".join(celdas.get(4, "").split())
        if not etiqueta:
            continue
        if not periodo or encabezado != EDADES_ANEXO:
            raise ValueError(f"{anexo}: encabezado o periodo inesperado antes de {codigo}")
        conteos = [int(celdas[i]) for i in range(5, 36)]
        if min(conteos) < 0:
            raise ValueError(f"{anexo}: conteo negativo en {codigo}, {etiqueta}")
        edades = [conteos[i:i + 3] for i in range(4, 31, 3)]
        if sum(conteos[1:4]) != conteos[0] or list(map(sum, zip(*edades))) != conteos[1:4]:
            raise ValueError(f"{anexo}: edades o sexos no suman para {codigo}, {etiqueta}")
        if normalizar(etiqueta) in {"total", "total mun"}:
            if codigo in totales or conteos[1:4] != referencia[codigo]:
                raise ValueError(f"{anexo}: total repetido o distinto de defunciones para {codigo}")
            totales[codigo] = edades
            continue
        causa = re.fullmatch(r"(\d{3})\s+(.+)", etiqueta)
        if not causa:
            raise ValueError(f"{anexo}: causa inesperada: {etiqueta}")
        clave, nombre = causa.groups()
        if clave == "700" and normalizar(nombre) == "signos, sintomas y afecciones mal definidas":
            clave = "000"  # Los primeros anexos usan 700 para el mismo grupo.
        if (codigo, clave) in causas or nombres.setdefault(clave, nombre) != nombre:
            raise ValueError(f"{anexo}: causa duplicada o con rótulos distintos: {etiqueta}")
        causas[codigo, clave] = edades
        for acumulado, fila in zip(sumas[codigo], edades):
            for sexo, cantidad in enumerate(fila):
                acumulado[sexo] += cantidad
    if totales.keys() != referencia.keys() or any(sumas[codigo] != edades for codigo, edades in totales.items()):
        raise ValueError(f"{anexo}: cobertura incompleta o causas que no suman al total por edad y sexo")

    for (codigo, causa), edades in sorted(causas.items()):
        grupos = [[0, 0, 0] for _ in GRUPOS]
        for grupo, fila in zip(GRUPOS_ANEXO, edades):
            for sexo, cantidad in enumerate(fila):
                grupos[grupo][sexo] += cantidad
        for grupo, valores in zip(GRUPOS, grupos):
            if any(valores):
                yield (codigo, anio, causa, nombres[causa], grupo, *valores)


def main():
    from build_poblacion import cargar_datos

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--anexo", nargs=2, action="append", required=True, metavar=("AÑO", "ARCHIVO"))
    parser.add_argument("--datos", type=Path, default=CARPETA.parent)
    parser.add_argument("--salida", type=Path)
    args = parser.parse_args()
    anexos = {int(anio): Path(ruta) for anio, ruta in args.anexo}
    if len(anexos) != len(args.anexo):
        parser.error("Cada año debe aparecer una sola vez")
    series = cargar_datos(args.datos, incluir_causas=False)["series"]
    filas = []
    for anio, anexo in sorted(anexos.items()):
        referencia = {codigo: datos[anio][2] for codigo, datos in series.items()}
        filas.extend(extraer(anexo, anio, referencia))
    escribir(args.salida or args.datos / "Demografia" / ARCHIVO, CAMPOS, filas)
    print(f"{len(filas)} filas de causas: {', '.join(map(str, sorted(anexos)))}")


if __name__ == "__main__":
    main()
