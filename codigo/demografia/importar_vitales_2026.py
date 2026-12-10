"""Extrae el corte de enero a julio de 2026 de los anexos de residencia del DANE."""

import argparse
import csv
from pathlib import Path

from importar_mortalidad import CARPETA, COLUMNAS, REGISTROS, escribir, filas_anexo, grupo_edad, normalizar


CORTE_2026 = {
    "inicio": "2026-01-01", "fin": "2026-07-31", "publicacion": "2026-09-24",
}
GRUPOS_CORTE_2026 = [
    "Menor de 1", "1–4", "5–14", "15–44", "45–64", "65–84", "85–99",
    "100 y más", "Edad desconocida",
]


def extraer_corte(anexo, municipios, cuadro):
    defunciones = cuadro == "cuadro5"
    columna_total = 5 if defunciones else 4
    departamento = None
    totales = {}
    edades = {}
    grupos = {}
    encabezado = False
    periodo = False
    for fila in filas_anexo(anexo, cuadro):
        texto = normalizar(fila.get(2, ""))
        encabezado |= "residencia" in texto and texto.startswith(f"cuadro {cuadro[-1]} -")
        periodo |= "entre el 1 de enero y el 31 de julio de 2026" in texto
        if defunciones and texto.startswith("departamento y municipio de residencia"):
            grupos = {i: grupo_edad(v) for i, v in fila.items() if i >= 9}
            if list(grupos.values()) != GRUPOS_CORTE_2026:
                raise ValueError(f"{anexo}: grupos de edad inesperados")
        if departamento is not None and fila.get(0) == "15":
            break
        if fila.get(0) != "13" or (defunciones and normalizar(fila.get(4, "")) != "total"):
            continue
        if not (encabezado and periodo and (not defunciones or grupos)):
            raise ValueError(f"{anexo}: encabezado de residencia o corte inesperado")
        total, *partes = [int(fila.get(i, "0")) for i in range(columna_total, columna_total + 4)]
        if sum(partes) != total or any(n < 0 for n in partes):
            raise ValueError(f"{anexo}: total por sexo incorrecto")
        if texto == "13 bolivar":
            if departamento is not None:
                raise ValueError(f"{anexo}: total departamental repetido")
            departamento = partes
            continue
        codigo = fila.get(1, "")
        if codigo not in municipios and total == 0:
            continue
        if codigo not in municipios or codigo in totales:
            raise ValueError(f"{anexo}: municipio inesperado o repetido: {codigo}")
        totales[codigo] = partes
        if defunciones:
            por_edad = {grupo: [int(fila.get(i + s, "0")) for s in range(3)] for i, grupo in grupos.items()}
            if any(n < 0 for partes_edad in por_edad.values() for n in partes_edad) or [
                sum(columna) for columna in zip(*por_edad.values())
            ] != partes:
                raise ValueError(f"{anexo}: las edades no suman al total de {codigo}")
            edades[codigo] = por_edad
    if totales.keys() != municipios or [sum(columna) for columna in zip(*totales.values())] != departamento:
        raise ValueError(f"{anexo}: los municipios no reproducen el total departamental")
    return totales, edades


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nacimientos", type=Path)
    parser.add_argument("defunciones", type=Path)
    parser.add_argument("--datos", type=Path, default=CARPETA)
    args = parser.parse_args()
    with (args.datos.parent / "_dimensiones" / "dim_territorio.csv").open(encoding="utf-8-sig", newline="") as archivo:
        municipios = {fila["cod_divipola"] for fila in csv.DictReader(archivo, delimiter=";")
                      if fila["es_bolivar"] == "1" and fila["nivel"] == "Municipio"}
    if len(municipios) != 46:
        raise ValueError("Se esperaban los 46 municipios de Bolívar")
    nacimientos, _ = extraer_corte(args.nacimientos, municipios, "cuadro3")
    defunciones, edades = extraer_corte(args.defunciones, municipios, "cuadro5")
    for nombre, totales in (("nacimientos", nacimientos), ("defunciones", defunciones)):
        escribir(args.datos / f"{nombre}_2026.csv", REGISTROS,
                 ([codigo, 2026, sum(partes), *partes] for codigo, partes in sorted(totales.items())))
        print(f"{nombre}: {sum(map(sum, totales.values()))} registros en {len(totales)} municipios")
    escribir(args.datos / "mortalidad_edad_2026.csv", COLUMNAS,
             ([codigo, 2026, grupo, *por_edad[grupo]] for codigo, por_edad in sorted(edades.items())
              for grupo in GRUPOS_CORTE_2026))


if __name__ == "__main__":
    main()
