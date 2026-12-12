"""Comprueba el inventario local sin importar ni ejecutar los constructores."""

import argparse
import ast
import json
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[2]


def auditar(raiz: Path, catalogo: dict) -> dict:
    raiz = raiz.resolve()
    errores = []
    rutas = set(catalogo.get("compartidas", []))
    tableros = catalogo.get("tableros", [])
    ids = [tablero["id"] for tablero in tableros]
    if len(ids) != len(set(ids)):
        errores.append("Hay identificadores de tablero repetidos")
    registrados = set()
    revision = set()
    auxiliares = set(catalogo.get("paginas_auxiliares_revision", []))
    rutas.update(auxiliares)
    for tablero in tableros:
        rutas.update([tablero["html"], tablero["generador"]])
        for campo in ("entradas", "plantillas", "recursos", "referencias"):
            rutas.update(tablero.get(campo, []))
        if tablero["estado"] == "aprobado":
            registrados.add(tablero["html"])
        elif tablero["estado"] == "revision":
            revision.add(tablero["html"])
        for otro in tablero.get("depende_de", []):
            if otro not in ids:
                errores.append(f"{tablero['id']}: dependencia de tablero desconocida: {otro}")
    for ruta in sorted(rutas):
        relativa = Path(ruta)
        destino = (raiz / relativa).resolve()
        if relativa.is_absolute() or not destino.is_relative_to(raiz):
            errores.append(f"Ruta fuera del repositorio: {ruta}")
        elif not destino.exists():
            errores.append(f"Falta: {ruta}")
    presentes = {
        ruta.relative_to(raiz).as_posix()
        for ruta in (raiz / "tableros/aprobados").rglob("*.html")
    }
    if presentes != registrados:
        errores.append(
            "Inventario de aprobados diferente del disco: "
            f"sin registrar={sorted(presentes - registrados)}, "
            f"sin HTML={sorted(registrados - presentes)}"
        )

    presentes_revision = {
        ruta.relative_to(raiz).as_posix()
        for ruta in (raiz / "tableros/para_revision").rglob("*.html")
    }
    if presentes_revision != revision | auxiliares:
        errores.append(
            "Inventario de revisión diferente del disco: "
            f"sin registrar={sorted(presentes_revision - revision - auxiliares)}, "
            f"sin HTML={sorted((revision | auxiliares) - presentes_revision)}"
        )

    # Las referencias archivadas no convierten un import heredado en ejecutable.
    modulos = {nombre: [] for nombre in ("config", "dimensiones", "dim_municipios")}
    activos = []
    rutas_personales = []
    for script in sorted((raiz / "codigo").rglob("*.py")):
        tree = ast.parse(script.read_text(encoding="utf-8-sig"))
        relativo = script.relative_to(raiz).as_posix()
        for nodo in ast.walk(tree):
            if isinstance(nodo, ast.ImportFrom) and nodo.module in modulos:
                modulos[nodo.module].append(relativo)
            if isinstance(nodo, ast.ImportFrom) and (nodo.module or "").startswith("bolivar_en_cifras.procesamiento"):
                activos.append(relativo)
            if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str):
                # Solo literales que empiezan con una unidad Windows; omite docstrings.
                valor = nodo.value
                if len(valor) > 2 and valor[0].isalpha() and valor[1:3] == ":\\":
                    rutas_personales.append({"script": relativo, "linea": nodo.lineno, "ruta": valor})
    return {
        "fecha_inventario": catalogo.get("fecha_revision"),
        "tableros_aprobados": len(registrados),
        "tableros_revision": sum(t["estado"] == "revision" for t in tableros),
        "rutas_unicas_comprobadas": len(rutas),
        "errores": errores,
        "reconstruccion_por_adaptar": [
            {"id": t["id"], "bloqueos": t.get("bloqueos", [])}
            for t in tableros if t.get("estado_reconstruccion") == "requiere_adaptacion"
        ],
        "procesamiento_heredado": {
            "modulos_activos": [
                "src/bolivar_en_cifras/procesamiento/config.py",
                "src/bolivar_en_cifras/procesamiento/dimensiones.py",
                "src/bolivar_en_cifras/procesamiento/dim_municipios.py",
            ],
            "scripts_con_imports_activos": sorted(set(activos)),
            "scripts_que_importan_modulos_compartidos": {k: sorted(set(v)) for k, v in modulos.items()},
            "rutas_personales_en_literales": rutas_personales,
        },
        "limite": "Comprueba existencia y cobertura del inventario. No ejecuta generadores, no valida cifras ni certifica equivalencia de salidas.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogo", type=Path, default=RAIZ / "docs/dependencias_tableros.json")
    parser.add_argument("--json", action="store_true", help="emitir el informe completo en JSON")
    args = parser.parse_args()
    catalogo = json.loads(args.catalogo.read_text(encoding="utf-8"))
    informe = auditar(RAIZ, catalogo)
    if args.json:
        print(json.dumps(informe, ensure_ascii=False, indent=2))
    else:
        print(f"Aprobados: {informe['tableros_aprobados']}; en revisión: {informe['tableros_revision']}")
        print(f"Rutas locales comprobadas: {informe['rutas_unicas_comprobadas']}")
        for error in informe["errores"]:
            print(f"ERROR: {error}")
        pendientes = ", ".join(t["id"] for t in informe["reconstruccion_por_adaptar"])
        print(f"Reconstrucción pendiente de adaptación: {pendientes or 'ninguna registrada'}")
        print(informe["limite"])
    return int(bool(informe["errores"]))


if __name__ == "__main__":
    raise SystemExit(main())
