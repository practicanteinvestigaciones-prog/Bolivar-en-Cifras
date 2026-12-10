"""Extrae el Cuadro 4 de los anexos del DANE y coteja sus totales."""

import argparse
import csv
import posixpath
import re
import unicodedata
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile


CARPETA = Path(__file__).resolve().parent / "insumos" / "Demografia"
GRUPOS_MORTALIDAD = [
    "Menor de 1", "1–4", *(f"{edad}–{edad + 4}" for edad in range(5, 100, 5)),
    "100 y más", "Edad desconocida",
]
COLUMNAS = ["cod_divipola", "id_año", "grupo_edad", "Hombres", "Mujeres", "Indeterminado"]
REGISTROS = ["cod_divipola", "id_año", "TOTAL", *COLUMNAS[3:]]


def normalizar(texto):
    return "".join(
        letra for letra in unicodedata.normalize("NFD", texto.lower()) if not unicodedata.combining(letra)
    ).strip()


def grupo_edad(etiqueta):
    etiqueta = normalizar(etiqueta)
    if "desconocida" in etiqueta:
        return "Edad desconocida"
    if re.search(r"\b(horas?|dias?|mes(?:es)?)\b", etiqueta) or etiqueta.startswith("menor"):
        return "Menor de 1"
    edades = re.findall(r"[0-9]+", etiqueta)
    if edades == ["100"]:
        return "100 y más"
    if edades in (["1"], ["2", "4"], ["1", "4"]):
        return "1–4"
    if len(edades) == 2:
        return "–".join(edades)
    raise ValueError(f"Grupo de edad inesperado: {etiqueta}")


def indice_columna(referencia):
    indice = 0
    for letra in referencia.rstrip("0123456789"):
        indice = indice * 26 + ord(letra) - ord("A") + 1
    return indice - 1


def filas_anexo(anexo, cuadro):
    if anexo.suffix.lower() == ".tsv":
        if cuadro != "cuadro4":
            raise ValueError("El formato TSV solo se admite para el cuadro 4")
        with anexo.open(encoding="utf-8-sig", newline="") as entrada:
            for fila in csv.reader(entrada, delimiter="\t", quoting=csv.QUOTE_NONE):
                yield {i: valor for i, valor in enumerate(fila) if valor}
        return
    with ZipFile(anexo) as libro:
        cadenas = [
            "".join(nodo.text or "" for nodo in grupo.findall(".//{*}t"))
            for grupo in ElementTree.fromstring(libro.read("xl/sharedStrings.xml"))
        ]
        hoja = next(hoja for hoja in ElementTree.fromstring(libro.read("xl/workbook.xml")).findall(".//{*}sheet")
                    if hoja.attrib["name"].replace(" ", "").lower() == cuadro)
        referencia = next(valor for clave, valor in hoja.attrib.items() if clave.endswith("}id"))
        destino = next(r.attrib["Target"] for r in ElementTree.fromstring(libro.read("xl/_rels/workbook.xml.rels"))
                       if r.attrib["Id"] == referencia)
        ruta = posixpath.join("xl", destino) if not destino.startswith("/") else destino.lstrip("/")
        with libro.open(ruta) as entrada:
            for _, fila in ElementTree.iterparse(entrada, events=("end",)):
                if not fila.tag.endswith("}row"):
                    continue
                celdas = {}
                for celda in fila:
                    valor = celda.find("{*}v")
                    if valor is not None and valor.text is not None:
                        celdas[indice_columna(celda.attrib["r"])] = (
                            cadenas[int(valor.text)] if celda.get("t") == "s" else valor.text
                        )
                yield celdas
                fila.clear()


def extraer(anexo, anio, controles):
    grupos = None
    resultados = {}
    titulo = False
    periodo = False
    for celdas in filas_anexo(anexo, "cuadro4"):
        textos = [normalizar(valor) for valor in celdas.values()]
        titulo |= any("cuadro 4" in valor and "residencia" in valor for valor in textos)
        periodo |= f"ano {anio}" in textos
        if grupos is None and any(valor.startswith("menor") for valor in textos):
            grupos = {columna: grupo_edad(valor) for columna, valor in celdas.items() if columna >= 9}
            if set(grupos.values()) != set(GRUPOS_MORTALIDAD):
                raise ValueError(f"{anexo}: grupos de edad incompletos")
        codigo = celdas.get(1, "").zfill(5)
        if codigo not in controles or normalizar(celdas.get(4, "")) != "total":
            continue
        if codigo in resultados or not titulo or not periodo or not grupos:
            raise ValueError(f"{anexo}: estructura inesperada para {codigo}")
        conteos = {grupo: [0, 0, 0] for grupo in GRUPOS_MORTALIDAD}
        for columna, grupo in grupos.items():
            for i in range(3):
                conteos[grupo][i] += int(celdas[columna + i])
        por_sexo = tuple(sum(c[i] for c in conteos.values()) for i in range(3))
        if por_sexo != tuple(int(celdas[i]) for i in (6, 7, 8)) or sum(por_sexo) != int(celdas[5]):
            raise ValueError(f"{anexo}: los grupos de edad no suman al total publicado de {codigo}")
        if por_sexo != controles[codigo]:
            raise ValueError(f"{anexo}: {codigo} difiere de defunciones.csv ({por_sexo} frente a {controles[codigo]})")
        resultados[codigo] = conteos
        if resultados.keys() == controles.keys():
            break
    if resultados.keys() != controles.keys():
        raise ValueError(f"{anexo}: faltan municipios {', '.join(sorted(controles.keys() - resultados.keys()))}")
    return resultados


def extraer_2018(anexo, municipios, cuadro):
    # Los anexos de 2018 tienen una hoja por departamento.
    import xlrd

    libro = xlrd.open_workbook(anexo, on_demand=True)
    try:
        hoja = libro.sheet_by_name("13")
        filas = list(hoja.get_rows())
        textos = {normalizar(celda.value) for fila in filas[:15] for celda in fila if isinstance(celda.value, str)}
        if f"cuadro {cuadro}" not in textos or "ano 2018" not in textos or not any("residencia" in t for t in textos):
            raise ValueError(f"{anexo}: se esperaba el cuadro {cuadro} de residencia de 2018")

        edad_por_columna = {}
        if cuadro == 4:
            cabecera = next(fila for fila in filas if any(
                isinstance(celda.value, str) and normalizar(celda.value) == "edad desconocida" for celda in fila
            ))
            edad_por_columna = {
                i: grupo_edad(celda.value) for i, celda in enumerate(cabecera[6:], start=6) if celda.value
            }
            if set(edad_por_columna.values()) != set(GRUPOS_MORTALIDAD):
                raise ValueError(f"{anexo}: grupos de edad incompletos")

        def conteo(celda):
            numero = celda.value
            if not isinstance(numero, (int, float)) or numero < 0 or int(numero) != numero:
                raise ValueError(f"{anexo}: conteo inválido {numero!r}")
            return int(numero)

        totales = {}
        edades = {}
        total_departamento = None
        columna_total = 2 if cuadro == 4 else 1
        for fila in filas:
            encabezado = str(fila[0].value).strip()
            es_total = normalizar(str(fila[1].value)) == "total" if cuadro == 4 else True
            if not es_total:
                continue
            if normalizar(encabezado) == "total":
                total_departamento = tuple(conteo(celda) for celda in fila[columna_total:columna_total + 4])
                continue
            codigo = encabezado[:5]
            if codigo not in municipios:
                continue
            total, *sexos = [conteo(celda) for celda in fila[columna_total:columna_total + 4]]
            if codigo in totales or sum(sexos) != total:
                raise ValueError(f"{anexo}: total incorrecto o repetido para {codigo}")
            totales[codigo] = tuple(sexos)
            if edad_por_columna:
                grupos = {grupo: [0, 0, 0] for grupo in GRUPOS_MORTALIDAD}
                for columna, grupo in edad_por_columna.items():
                    for i in range(3):
                        grupos[grupo][i] += conteo(fila[columna + i])
                if [sum(col) for col in zip(*grupos.values())] != sexos:
                    raise ValueError(f"{anexo}: las edades no suman al total para {codigo}")
                edades[codigo] = grupos
        if totales.keys() != municipios or total_departamento is None:
            raise ValueError(f"{anexo}: cobertura territorial incompleta")
        por_sexo = tuple(map(sum, zip(*totales.values())))
        if (sum(por_sexo), *por_sexo) != total_departamento:
            raise ValueError(f"{anexo}: los municipios suman {por_sexo} frente al total departamental {total_departamento}")
        return totales, edades
    finally:
        libro.release_resources()


def escribir(archivo, columnas, resultados):
    with archivo.open("w", encoding="utf-8", newline="") as salida:
        escritor = csv.writer(salida)
        escritor.writerow(columnas)
        escritor.writerows(resultados)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--anexo", nargs=2, action="append", required=True, metavar=("AÑO", "ARCHIVO"))
    parser.add_argument("--nacimientos-2018", type=Path, help="Cuadro 3 del DANE para agregar los nacimientos de 2018")
    parser.add_argument("--datos", type=Path, default=CARPETA)
    args = parser.parse_args()
    with (args.datos / "defunciones.csv").open(encoding="utf-8-sig", newline="") as archivo:
        controles = list(csv.DictReader(archivo))
    resultados = []
    complemento = {}
    for anio, anexo in sorted(args.anexo):
        if anio == "2018":
            municipios = {fila["cod_divipola"] for fila in controles}
            por_municipio, conteos = extraer_2018(Path(anexo), municipios, 4)
            complemento["defunciones"] = por_municipio
            if args.nacimientos_2018:
                complemento["nacimientos"], _ = extraer_2018(args.nacimientos_2018, municipios, 3)
        else:
            por_municipio = {
                fila["cod_divipola"]: tuple(int(fila[sexo]) for sexo in COLUMNAS[3:])
                for fila in controles if fila["id_año"] == anio
            }
            if len(por_municipio) != 46:
                raise ValueError(f"{anio}: se esperaban 46 municipios en defunciones.csv")
            conteos = extraer(Path(anexo), anio, por_municipio)
        resultados.extend([codigo, anio, grupo, *valores] for codigo, grupos in sorted(conteos.items())
                          for grupo, valores in grupos.items())
        print(f"{anio}: {len(conteos)} municipios cotejados, {sum(map(sum, por_municipio.values()))} defunciones")
    for nombre, totales in complemento.items():
        escribir(args.datos / f"{nombre}_2018.csv", REGISTROS,
                 ([codigo, 2018, sum(partes), *partes] for codigo, partes in sorted(totales.items())))
        print(f"{nombre} 2018: {sum(map(sum, totales.values()))} registros cotejados")
    escribir(args.datos / "mortalidad_edad.csv", COLUMNAS, resultados)


if __name__ == "__main__":
    main()
