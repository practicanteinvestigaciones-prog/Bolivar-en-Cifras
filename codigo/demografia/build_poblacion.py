#!/usr/bin/env python3
"""Compila el tablero demográfico local a partir de los CSV aprobados del DANE."""

import argparse
import csv
import json
from pathlib import Path

from importar_causas_mortalidad import ARCHIVO as ARCHIVO_CAUSAS, GRUPOS as GRUPOS_CAUSAS
from importar_mortalidad import GRUPOS_MORTALIDAD
from importar_vitales_2026 import CORTE_2026, GRUPOS_CORTE_2026
from marco_tableros import cargar_geo, incrustar_marco


DIRECTORIO = Path(__file__).resolve().parent
RAIZ_SITIO = DIRECTORIO.parents[1]
GRUPOS = [f"{edad}-{edad + 4}" for edad in range(0, 100, 5)] + ["100 y más"]
SEXOS = ("Hombres", "Mujeres")
CORTE = 2026


def leer_csv(archivo, separador=","):
    with archivo.open(encoding="utf-8-sig", newline="") as entrada:
        return list(csv.DictReader(entrada, delimiter=separador))


def entero(texto):
    # La pirámide aprobada serializa los conteos enteros con terminación .0.
    if texto.endswith(".0"):
        texto = texto[:-2]
    valor = int(texto)
    if valor < 0:
        raise ValueError(f"Conteo negativo: {valor}")
    return valor


def clave(fila):
    return fila["cod_divipola"], int(fila["id_año"])


def guardar_unico(tabla, identificador, dato):
    if identificador in tabla:
        raise ValueError(f"Clave duplicada: {identificador}")
    tabla[identificador] = dato


def agrupar_edades(fila, sexo):
    edades = [entero(fila[f"{sexo} {edad} {'año' if edad == 1 else 'años'}"]) for edad in range(100)]
    edades.append(entero(fila[f"{sexo} 100 años y más"]))
    grupos = [sum(edades[inicio:inicio + 5]) for inicio in range(0, 100, 5)] + [edades[100]]
    if sum(grupos) != entero(fila[f"Total {sexo}"]):
        raise ValueError(f"Las edades simples no suman al total de {sexo}: {clave(fila)}")
    return grupos


def cargar_proyecciones(carpeta):
    piramide = {}
    for fila in leer_csv(carpeta / "piramide_poblacional.csv"):
        if int(fila["id_año"]) <= CORTE:
            guardar_unico(piramide, (*clave(fila), fila["GRUPO_EDAD"]), [entero(fila[sexo]) for sexo in SEXOS])

    proyecciones = {}
    grupos_comprobados = set()
    for fila in leer_csv(carpeta / "demografia.csv"):
        identificador = clave(fila)
        if identificador[1] > CORTE:
            continue
        por_sexo = [agrupar_edades(fila, sexo) for sexo in SEXOS]
        for indice, grupo in enumerate(GRUPOS[:-1]):
            id_grupo = (*identificador, grupo)
            if piramide.get(id_grupo) != [serie[indice] for serie in por_sexo]:
                raise ValueError(f"La pirámide difiere de las edades simples: {id_grupo}")
            grupos_comprobados.add(id_grupo)
        guardar_unico(proyecciones, identificador, por_sexo)
    if grupos_comprobados != piramide.keys():
        raise ValueError("La pirámide tiene observaciones fuera de las proyecciones utilizadas")
    return proyecciones


def cargar_registros(archivo):
    registros = {}
    for fila in leer_csv(archivo):
        identificador = clave(fila)
        partes = [entero(fila[columna]) for columna in (*SEXOS, "Indeterminado")]
        if sum(partes) != entero(fila["TOTAL"]):
            raise ValueError(f"El total por sexo no coincide en {archivo.name}: {identificador}")
        if identificador[1] <= CORTE:
            guardar_unico(registros, identificador, partes)
    return registros


def cargar_mortalidad(archivo, municipios, defunciones, grupos_esperados):
    if not archivo.is_file():
        return {}
    anios = {}
    for fila in leer_csv(archivo):
        codigo, anio = clave(fila)
        if codigo not in municipios or (codigo, anio) not in defunciones:
            raise ValueError(f"Desglose de mortalidad sin registro vital: {(codigo, anio)}")
        grupos = anios.setdefault(anio, {}).setdefault(codigo, {})
        guardar_unico(grupos, fila["grupo_edad"], [entero(fila[sexo]) for sexo in (*SEXOS, "Indeterminado")])
    for anio, territorio in anios.items():
        if territorio.keys() != municipios.keys():
            raise ValueError(f"El desglose de mortalidad no cubre los 46 municipios en {anio}")
        for codigo, grupos in territorio.items():
            if grupos.keys() != set(grupos_esperados):
                raise ValueError(f"Grupos de mortalidad inesperados para {(codigo, anio)}")
            ordenados = [grupos[grupo] for grupo in grupos_esperados]
            if [sum(columna) for columna in zip(*ordenados)] != defunciones[codigo, anio]:
                raise ValueError(f"El desglose de mortalidad difiere del total para {(codigo, anio)}")
            territorio[codigo] = ordenados
    return anios


def cargar_causas(archivo, mortalidad, municipios):
    if not archivo.is_file():
        return {"grupos": GRUPOS_CAUSAS, "anios": {}}

    anios = {}
    for fila in leer_csv(archivo):
        codigo, anio = clave(fila)
        causa, nombre = fila["cod_causa"], fila["causa"]
        grupo = GRUPOS_CAUSAS.index(fila["grupo_edad"])
        if codigo not in municipios or anio not in mortalidad or not (causa.isascii() and causa.isdigit() and len(causa) == 3) or not nombre:
            raise ValueError(f"Causa sin territorio, año o clasificación válidos: {(codigo, anio, causa)}")
        datos_anio = anios.setdefault(anio, {"nombres": {}, "municipios": {c: {} for c in municipios}})
        if datos_anio["nombres"].setdefault(causa, nombre) != nombre:
            raise ValueError(f"Rótulos distintos para la causa {causa} en {anio}")
        por_causa = datos_anio["municipios"][codigo].setdefault(causa, {})
        guardar_unico(por_causa, grupo, [entero(fila[sexo]) for sexo in (*SEXOS, "Indeterminado")])

    for anio, datos_anio in anios.items():
        grupos_origen = GRUPOS_CORTE_2026 if anio == 2026 else GRUPOS_MORTALIDAD
        grupos_referencia = [indice_grupo_causa(grupo) for grupo in grupos_origen]
        for codigo, causas in datos_anio["municipios"].items():
            esperados = [[0, 0, 0] for _ in GRUPOS_CAUSAS]
            reales = [[0, 0, 0] for _ in GRUPOS_CAUSAS]
            for grupo, fila in zip(grupos_referencia, mortalidad[anio][codigo]):
                for sexo, cantidad in enumerate(fila):
                    esperados[grupo][sexo] += cantidad
            for edades in causas.values():
                for grupo, fila in edades.items():
                    for sexo, cantidad in enumerate(fila):
                        reales[grupo][sexo] += cantidad
            if reales != esperados:
                raise ValueError(f"Las causas no coinciden con la pirámide de mortalidad en {(codigo, anio)}")
    return {"grupos": GRUPOS_CAUSAS, "anios": anios}


def indice_grupo_causa(grupo):
    if grupo == "Edad desconocida":
        return len(GRUPOS_CAUSAS) - 1
    edad = 0 if grupo == "Menor de 1" else int(grupo.split("–")[0].split()[0])
    return sum(edad >= limite for limite in (15, 45, 65, 85, 100))


def cargar_datos(raiz, *, incluir_causas=True):
    municipios = {
        fila["cod_divipola"]: fila["nombre"]
        for fila in leer_csv(raiz / "dimensiones" / "dim_territorio.csv", ";")
        if fila["es_bolivar"] == "1" and fila["nivel"] == "Municipio"
    }
    if len(municipios) != 46 or any(not codigo.isdigit() or len(codigo) != 5 for codigo in municipios):
        raise ValueError("Se esperaban los 46 códigos DIVIPOLA municipales de Bolívar")

    carpeta = raiz / "demografia"
    proyecciones = cargar_proyecciones(carpeta)
    nacimientos = cargar_registros(carpeta / "nacimientos.csv")
    defunciones = cargar_registros(carpeta / "defunciones.csv")
    cortes = {}
    for anio in (2018, 2026):
        for nombre, registros in (("nacimientos", nacimientos), ("defunciones", defunciones)):
            suplemento = carpeta / f"{nombre}_{anio}.csv"
            if suplemento.is_file():
                adicionales = cargar_registros(suplemento)
                if adicionales.keys() != {(codigo, anio) for codigo in municipios}:
                    raise ValueError(f"El complemento de {nombre} debe cubrir los 46 municipios en {anio}")
                for identificador, dato in adicionales.items():
                    guardar_unico(registros, identificador, dato)
                if anio == 2026:
                    cortes[anio] = CORTE_2026
    anios = sorted({anio for _, anio in proyecciones})
    claves_esperadas = {(codigo, anio) for codigo in municipios for anio in anios}
    if not anios or proyecciones.keys() != claves_esperadas:
        raise ValueError("La proyección debe cubrir los 46 municipios todos los años publicados")
    for nombre, registros in (("nacimientos", nacimientos), ("defunciones", defunciones)):
        if registros.keys() - claves_esperadas:
            raise ValueError(f"Hay {nombre} sin una proyección del mismo municipio y año")

    mortalidad = cargar_mortalidad(carpeta / "mortalidad_edad.csv", municipios, defunciones, GRUPOS_MORTALIDAD)
    archivo_corte = carpeta / "mortalidad_edad_2026.csv"
    if cortes or archivo_corte.is_file():
        if not all((codigo, 2026) in nacimientos and (codigo, 2026) in defunciones for codigo in municipios):
            raise ValueError("El corte 2026 requiere los dos complementos de registros vitales")
        por_edad = cargar_mortalidad(archivo_corte, municipios, defunciones, GRUPOS_CORTE_2026)
        if por_edad.keys() != {2026}:
            raise ValueError("El corte 2026 requiere el desglose de mortalidad del mismo año")
        guardar_unico(mortalidad, 2026, por_edad[2026])

    return {
        "grupos": GRUPOS,
        "anios": anios,
        "municipios": municipios,
        "geo": cargar_geo(raiz, municipios),
        "cortesVitales": cortes,
        "mortalidad": {
            "grupos": GRUPOS_MORTALIDAD,
            "gruposPorAnio": {2026: GRUPOS_CORTE_2026} if cortes else {},
            "anios": mortalidad,
        },
        "causasMortalidad": cargar_causas(carpeta / ARCHIVO_CAUSAS, mortalidad, municipios) if incluir_causas else {},
        "series": {
            codigo: {
                anio: [proyecciones[codigo, anio], nacimientos.get((codigo, anio)), defunciones.get((codigo, anio))]
                for anio in anios
            }
            for codigo in municipios
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datos", type=Path, default=RAIZ_SITIO / "datos" / "datos_procesados")
    parser.add_argument("--salida", type=Path, default=RAIZ_SITIO / "tableros" / "aprobados" / "sociales" / "demografia" / "poblacion.html")
    argumentos = parser.parse_args()
    datos = cargar_datos(argumentos.datos)
    plantilla = (RAIZ_SITIO / "plantillas" / "demografia" / "plantilla_poblacion.html").read_text(encoding="utf-8")
    plantilla = incrustar_marco(plantilla, argumentos.salida)
    # Evita que texto de un insumo pueda cerrar el elemento script de datos.
    datos_html = json.dumps(datos, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    argumentos.salida.parent.mkdir(parents=True, exist_ok=True)
    argumentos.salida.write_text(plantilla.replace("__DATOS_POBLACION__", datos_html), encoding="utf-8")
    print(f"{len(datos['municipios'])} municipios, {len(datos['anios'])} años: {argumentos.salida}")


if __name__ == "__main__":
    main()
