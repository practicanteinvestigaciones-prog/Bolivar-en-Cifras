"""Extrae tres series de los anexos del PIB departamental del DANE (2025pr).

Uso: python importar_anexos_pib.py CARPETA_CON_LOS_TRES_XLSX
"""

import argparse
import csv
import json
import re
from decimal import Decimal
from itertools import product
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile


RAIZ_SITIO = Path(__file__).resolve().parents[2]
INSUMOS = RAIZ_SITIO / "datos" / "datos_procesados"
CARIBE_Y_PAIS = {"00", "08", "13", "20", "23", "44", "47", "70", "88"}
CAMPOS = ("cod_divipola", "id_año", "Valor")


def filas_hoja(archivo, nombre):
    """Lee el valor guardado en cada celda y resuelve los textos compartidos."""
    with ZipFile(archivo) as libro:
        hojas = ET.fromstring(libro.read("xl/workbook.xml"))
        relaciones = ET.fromstring(libro.read("xl/_rels/workbook.xml.rels"))
        destinos = {r.get("Id"): r.get("Target") for r in relaciones}
        hoja = next(h for h in hojas.findall(".//{*}sheet") if h.get("name") == nombre)
        destino = destinos[hoja.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")]
        textos = [
            "".join(t.text or "" for t in entrada.findall(".//{*}t"))
            for entrada in ET.fromstring(libro.read("xl/sharedStrings.xml"))
        ]
        ruta = destino.lstrip("/") if destino.startswith("/") else "xl/" + destino
        contenido = ET.fromstring(libro.read(ruta))
    for fila in contenido.findall(".//{*}row"):
        valores = {}
        for celda in fila.findall("{*}c"):
            valor = celda.findtext("{*}v")
            if valor is not None:
                columna = celda.attrib["r"].rstrip("0123456789")
                valores[columna] = textos[int(valor)] if celda.get("t") == "s" else valor
        yield valores


def columnas_anuales(fila, columnas, inicial, final):
    anios = {}
    for columna in columnas:
        etiqueta = fila.get(columna, "").strip()
        if not re.fullmatch(r"\d{4}(?:pr|p)?", etiqueta):
            raise ValueError(f"Encabezado anual inesperado en {columna}: {etiqueta!r}")
        anios[columna] = int(etiqueta[:4])
    if list(anios.values()) != list(range(inicial, final + 1)):
        raise ValueError(f"Serie anual incompleta: {anios}")
    return anios


def registrar(serie, fila, anios, codigo, actividad=None):
    for columna, anio in anios.items():
        clave = (codigo, anio) if actividad is None else (codigo, anio, actividad)
        if clave in serie:
            raise ValueError(f"Observación duplicada: {clave}")
        valor = fila.get(columna)
        if valor is None or not Decimal(valor).is_finite():
            raise ValueError(f"Valor ausente o inválido para {clave}: {valor}")
        serie[clave] = valor


def pib_corriente(archivo):
    serie = {}
    columnas = [chr(c) for c in range(ord("C"), ord("W") + 1)]
    for fila in filas_hoja(archivo, "Cuadro 1"):
        if fila.get("B") == "DEPARTAMENTOS":
            anios = columnas_anuales(fila, columnas, 2005, 2025)
        codigo = "00" if fila.get("B") == "COLOMBIA" else fila.get("A")
        if codigo in CARIBE_Y_PAIS:
            registrar(serie, fila, anios, codigo)
    verificar_cobertura(serie, CARIBE_Y_PAIS, range(2005, 2026))
    return serie


def tasas_actividad(archivo):
    with (INSUMOS / "pib/tablero_pib/tabla_actividades.csv").open(encoding="utf-8-sig", newline="") as origen:
        nombres = {
            fila["ACTIVIDADES ECONÓMICAS"].strip().casefold(): int(fila["ID_Actividad"])
            for fila in csv.DictReader(origen, delimiter=";") if int(fila["ID_Actividad"]) <= 12
        }
    serie = {}
    actividad = None
    columnas = ["A" + chr(c) for c in range(ord("A"), ord("T") + 1)]
    for fila in filas_hoja(archivo, "Cuadro 2"):
        titulo = fila.get("Y", "")
        if "Tasas de crecimiento en volumen" in titulo:
            actividad = nombres.get(titulo.splitlines()[0].strip().casefold())
        if actividad is None:
            continue
        if fila.get("Z") == "DEPARTAMENTOS":
            anios = columnas_anuales(fila, columnas, 2006, 2025)
        codigo = "00" if fila.get("Z") == "COLOMBIA" else fila.get("Y")
        if codigo in CARIBE_Y_PAIS:
            registrar(serie, fila, anios, codigo, actividad)
    verificar_cobertura(serie, CARIBE_Y_PAIS, range(2006, 2026), range(1, 13))
    return serie


def valor_municipal(archivo):
    with (INSUMOS / "dimensiones/dim_territorio.csv").open(encoding="utf-8-sig", newline="") as origen:
        codigos = {
            fila["cod_divipola"] for fila in csv.DictReader(origen, delimiter=";")
            if fila["nivel"] == "Municipio" and fila["cod_dpto"] == "13"
        }
    mapa = json.loads((INSUMOS / "geografia/bolivar_municipios.geojson").read_text(encoding="utf-8-sig"))
    if len(codigos) != 46 or codigos != {m["properties"]["cod_divipola"] for m in mapa["features"]}:
        raise ValueError("La dimensión y el mapa deben coincidir en los 46 municipios de Bolívar")
    serie = {}
    columnas = [chr(c) for c in range(ord("E"), ord("R") + 1)]
    for fila in filas_hoja(archivo, "Cuadro 1"):
        if fila.get("A") == "Código Municipio":
            anios = columnas_anuales(fila, columnas, 2011, 2024)
        if fila.get("C") == "13":
            registrar(serie, fila, anios, fila["A"])
    verificar_cobertura(serie, codigos, range(2011, 2025))
    return serie


def verificar_cobertura(serie, *dimensiones):
    esperadas = set(product(*dimensiones))
    if serie.keys() != esperadas:
        raise ValueError(f"Cobertura distinta de la esperada: {sorted(serie.keys() ^ esperadas)[:10]}")


def escribir_csv(nombre, serie, campos):
    destino = INSUMOS / "pib" / "tablero_pib" / nombre
    with destino.open("w", encoding="utf-8", newline="") as salida:
        escritor = csv.writer(salida, delimiter=";", lineterminator="\n")
        escritor.writerow(campos)
        for (codigo, anio, *actividad), valor in sorted(serie.items()):
            escritor.writerow([codigo, anio, valor, *actividad])
    print(f"{nombre}: {len(serie)} observaciones")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("carpeta", type=Path, help="Directorio con los anexos XLSX originales del DANE")
    carpeta = parser.parse_args().carpeta
    pib = pib_corriente(carpeta / "anex-PIBDep-TotalDep-2025pr.xlsx")
    tasas = tasas_actividad(carpeta / "anex-PIBDep-Activecono-2025pr.xlsx")
    municipales = valor_municipal(carpeta / "anex-PIBDep-ValorAgreMuni-2011-2024p.xlsx")
    escribir_csv("pib_corriente.csv", pib, CAMPOS)
    escribir_csv("tasa_sector_dane.csv", tasas, (*CAMPOS, "ID_Actividad"))
    escribir_csv("valor_agregado_municipal.csv", municipales, CAMPOS)


if __name__ == "__main__":
    main()
