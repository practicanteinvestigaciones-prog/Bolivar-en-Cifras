"""Compila el tablero estático de Seguridad de Bolívar desde los CSV validados.

Fuentes: Policía Nacional, Estadística Delictiva (policia.gov.co/estadistica-delictiva),
y DANE, proyecciones municipales de población y Marco Geoestadístico Nacional 2025.
Uso: python build_seguridad.py [--datos ../datos/datos_procesados] [--salida ../tableros/aprobados/sociales/seguridad/seguridad.html]
"""

import argparse
import csv
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
RAIZ_SITIO = CARPETA.parents[1]
sys.path.insert(0, str(RAIZ_SITIO / "codigo" / "demografia"))
from marco_tableros import cargar_geo, incrustar_marco


DELITOS = {"homicidios": "Homicidios", "hurtos": "Hurtos", "extorsiones": "Extorsiones"}
CONTROLES = {
    "homicidios": [417, 413, 632, 691, 699, 724, 390],
    "hurtos": [5035, 6456, 7561, 9176, 8558, 7046, 4366],
    "extorsiones": [217, 199, 448, 267, 330, 612, 354],
}
MARCADOR = "/*__DATA__*/null"


def leer_csv(ruta, columnas, separador=","):
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo, delimiter=separador)
        faltantes = set(columnas).difference(lector.fieldnames or ())
        if faltantes:
            raise ValueError(f"{ruta}: faltan columnas {', '.join(sorted(faltantes))}")
        for fila in lector:
            if None in fila or any(fila[c] is None for c in columnas):
                raise ValueError(f"{ruta}:{lector.line_num}: número de columnas inválido")
            yield lector.line_num, fila


def cargar_territorios(carpeta):
    ruta = carpeta / "dimensiones" / "dim_territorio.csv"
    municipios = {}
    for linea, fila in leer_csv(ruta, ("cod_divipola", "nombre", "cod_dpto"), ";"):
        codigo = fila["cod_divipola"]
        if fila["cod_dpto"] == "13" and len(codigo) == 5:
            if codigo in municipios or not codigo.isascii() or not codigo.isdecimal() or not fila["nombre"].strip():
                raise ValueError(f"{ruta}:{linea}: municipio sin código o nombre único")
            municipios[codigo] = fila["nombre"]
    if len(municipios) != 46:
        raise ValueError(f"{ruta}: se esperaban 46 municipios de Bolívar, se encontraron {len(municipios)}")
    return dict(sorted(municipios.items(), key=lambda item: item[1].casefold()))


def cargar_poblacion(carpeta, municipios):
    ruta = carpeta / "demografia" / "demografia.csv"
    columnas = "cod_divipola", "id_año", "Total Hombres", "Total Mujeres"
    poblacion = {}
    for linea, fila in leer_csv(ruta, columnas):
        codigo = fila["cod_divipola"]
        if codigo not in municipios:
            raise ValueError(f"{ruta}:{linea}: municipio fuera del universo ({codigo})")
        try:
            anio = int(fila["id_año"])
            hombres, mujeres = (int(fila[columna]) for columna in columnas[2:])
        except ValueError as error:
            raise ValueError(f"{ruta}:{linea}: año o población inválidos") from error
        proyecciones = poblacion.setdefault(anio, {})
        if codigo in proyecciones or min(hombres, mujeres) < 0 or hombres + mujeres == 0:
            raise ValueError(f"{ruta}:{linea}: población duplicada o inválida")
        proyecciones[codigo] = hombres + mujeres
    return poblacion


def categoria(texto):
    texto = " ".join(texto.split())
    if not texto:
        return "Sin dato"
    if texto.upper() == "NO REPORTADO":
        return "No reportado"
    return texto[0].upper() + texto[1:].lower()


def cargar_casos(ruta, municipios):
    columnas = "cod_divipola", "FECHA HECHO", "id_año", "GENERO", "ARMAS MEDIOS", "*AGRUPA EDAD PERSONA", "CANTIDAD"
    casos = Counter()
    totales = Counter()
    vacios = Counter()
    fechas = []
    for linea, fila in leer_csv(ruta, columnas):
        try:
            fecha = date.fromisoformat(fila["FECHA HECHO"])
            cantidad = int(fila["CANTIDAD"])
            if fecha.year != int(fila["id_año"]) or cantidad < 0:
                raise ValueError
        except ValueError as error:
            raise ValueError(f"{ruta}:{linea}: fecha del hecho, año o cantidad inválidos") from error
        codigo = fila["cod_divipola"]
        if codigo not in municipios:
            raise ValueError(f"{ruta}:{linea}: municipio fuera del universo ({codigo})")
        detalles = [categoria(fila[columna]) for columna in columnas[3:6]]
        for columna, valor in zip(columnas[3:6], detalles):
            if valor in {"Sin dato", "No reportado"}:
                vacios[columna, valor] += cantidad
        dia = fecha.month * 100 + fecha.day
        casos[fecha.year, dia, codigo, *detalles] += cantidad
        totales[fecha.year] += cantidad
        fechas.append(fecha)
    if not fechas:
        raise ValueError(f"{ruta}: no contiene registros")
    totales_cubo = Counter()
    for (anio, *_), cantidad in casos.items():
        totales_cubo[anio] += cantidad
    if totales_cubo != totales:
        raise ValueError(f"{ruta}: las agrupaciones difieren de la suma de CANTIDAD")
    return casos, dict(sorted(totales.items())), min(fechas), max(fechas), vacios


def construir(carpeta):
    municipios = cargar_territorios(carpeta)
    poblacion = cargar_poblacion(carpeta, municipios)
    geo = cargar_geo(carpeta, municipios)
    resultados = {
        clave: cargar_casos(carpeta / "seguridad" / f"{clave}.csv", municipios)
        for clave in DELITOS
    }
    categorias = [set() for _ in range(3)]
    for casos, *_ in resultados.values():
        for (_, _, _, *detalles) in casos:
            for conjunto, etiqueta in zip(categorias, detalles):
                conjunto.add(etiqueta)
    generos, armas, edades = [sorted(conjunto, key=str.casefold) for conjunto in categorias]
    indices = [{valor: i for i, valor in enumerate(lista)} for lista in (municipios, generos, armas, edades)]
    datos = {}
    for clave, (casos, totales, inicio, fin, vacios) in resultados.items():
        por_anio = {}
        for (anio, dia, *dimensiones), cantidad in sorted(casos.items()):
            fila = [dia, *(indice[valor] for indice, valor in zip(indices, dimensiones)), cantidad]
            por_anio.setdefault(anio, []).append(fila)
        datos[clave] = {"label": DELITOS[clave], "inicio": inicio.isoformat(), "fin": fin.isoformat(), "casos": por_anio}
        comparables = [totales.get(anio) for anio in range(2020, 2027)]
        print(f"{DELITOS[clave]}: {sum(totales.values()):,} casos | {totales} | corte {fin:%d/%m/%Y}")
        print(f"  Controles Encargo 11 (2020–2026): {'coinciden' if comparables == CONTROLES[clave] else 'difieren'}")
        if vacios:
            print(f"  Casos por columna y dato faltante/no reportado: {dict(vacios)}")
    return {
        "municipios": list(municipios.items()), "generos": generos, "armas": armas, "edades": edades,
        "poblacion": poblacion, "geo": geo, "datos": datos,
        "anios": sorted({anio for fuente in datos.values() for anio in fuente["casos"]}),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--datos", type=Path, default=RAIZ_SITIO / "datos" / "datos_procesados", help="carpeta de los CSV validados")
    parser.add_argument("--salida", type=Path, default=RAIZ_SITIO / "tableros" / "aprobados" / "sociales" / "seguridad" / "seguridad.html", help="archivo HTML de destino")
    args = parser.parse_args()
    try:
        datos = construir(args.datos)
        plantilla = (RAIZ_SITIO / "plantillas" / "seguridad" / "plantilla_seguridad.html").read_text(encoding="utf-8")
        if plantilla.count(MARCADOR) != 1:
            raise ValueError("la plantilla necesita exactamente un marcador de datos")
        payload = json.dumps(datos, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c")
        html = incrustar_marco(plantilla, args.salida).replace(MARCADOR, payload)
        args.salida.parent.mkdir(parents=True, exist_ok=True)
        args.salida.write_text(html, encoding="utf-8")
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Error: {error}\n")
    print(f"Salida: {args.salida} ({args.salida.stat().st_size / 1024:.0f} KiB)")


if __name__ == "__main__":
    main()
