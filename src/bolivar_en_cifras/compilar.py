"""Construye la demostración estática a partir de las series validadas."""

import shutil
from decimal import Decimal
from pathlib import Path
from tempfile import mkdtemp

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

from .datos import Observacion, cargar_datos


RECURSOS = ("estilos.css", "marca.svg", "cartagena.webp")


def _texto_valor(valor: Decimal | None) -> str:
    if valor is None:
        return "Sin dato"
    texto = format(valor, "f")
    return (texto.rstrip("0").rstrip(".") if "." in texto else texto).replace(".", ",")


def _grafico(serie: list[Observacion]):
    valores = [item.valor for item in serie if item.valor is not None]
    inicial, final = serie[0].periodo, serie[-1].periodo
    etiquetas_anio = [inicial] if inicial == final else [inicial, final]

    def posicion_x(periodo):
        if inicial == final:
            return "320"
        return f"{110 + Decimal(periodo - inicial) * 486 / (final - inicial):.2f}"

    etiquetas = [(periodo, posicion_x(periodo)) for periodo in etiquetas_anio]
    if not valores:
        return [], etiquetas, []
    minimo, maximo = min(valores), max(valores)
    tramos = []
    tramo = []
    anterior = None
    for item in serie:
        if item.valor is None or (anterior is not None and item.periodo > anterior + 1):
            if tramo:
                tramos.append(tramo)
                tramo = []
        anterior = item.periodo
        if item.valor is not None:
            altura = 100 if minimo == maximo else 166 - 132 * (item.valor - minimo) / (maximo - minimo)
            tramo.append((posicion_x(item.periodo), f"{altura:.2f}"))
    if tramo:
        tramos.append(tramo)
    escala = [(minimo, 100)] if minimo == maximo else [(maximo, 34), (minimo, 166)]
    return tramos, etiquetas, escala


def _generar(raiz: Path, insumos: Path, salida: Path) -> None:
    datos = cargar_datos(insumos)
    entorno = Environment(
        loader=FileSystemLoader(raiz / "plantillas"),
        autoescape=select_autoescape(("html",)),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    entorno.filters["valor_es"] = _texto_valor
    fichas = []
    for (id_indicador, id_territorio), serie in datos.series.items():
        ruta = Path("indicadores", id_indicador, id_territorio, "index.html")
        destino = salida / ruta
        destino.parent.mkdir(parents=True)
        indicador = datos.catalogo.indicadores[id_indicador]
        territorio = datos.catalogo.territorios[id_territorio]
        reciente = next((item for item in reversed(serie) if item.valor is not None), None)
        tramos, etiquetas, escala = _grafico(serie)
        destino.write_text(
            entorno.get_template("ficha.html").render(
                raiz="../" * len(ruta.parent.parts),
                titulo=indicador.nombre, indicador=indicador, territorio=territorio,
                serie=serie, reciente=reciente, tramos=tramos, etiquetas=etiquetas, escala=escala,
                fuentes=list(dict.fromkeys(item.fuente for item in serie)),
            ),
            encoding="utf-8", newline="\n",
        )
        fichas.append(dict(ruta=ruta.as_posix(), indicador=indicador, territorio=territorio, reciente=reciente))

    (salida / "index.html").write_text(
        entorno.get_template("inicio.html").render(raiz="./", titulo="Bolívar en Cifras", fichas=fichas),
        encoding="utf-8", newline="\n",
    )
    recursos = salida / "recursos"
    recursos.mkdir()
    for nombre in RECURSOS:
        shutil.copyfile(raiz / "recursos" / nombre, recursos / nombre)


def compilar(raiz: Path, insumos: Path) -> Path:
    raiz = raiz.resolve()
    salida = raiz / "dist"
    bloqueo = raiz / ".compilacion.lock"
    try:
        bloqueo.touch(exist_ok=False)
    except FileExistsError as error:
        raise RuntimeError("hay una compilación en curso o quedó un bloqueo de una ejecución interrumpida") from error

    try:
        if salida.is_symlink() or salida.is_junction() or (salida.exists() and not salida.is_dir()):
            raise RuntimeError("dist debe ser una carpeta del proyecto")
        trabajo = Path(mkdtemp(prefix=".compilacion-", dir=raiz))
        nueva = trabajo / "nueva"
        anterior = trabajo / "anterior"
        try:
            nueva.mkdir()
            _generar(raiz, insumos, nueva)
            if salida.exists():
                salida.rename(anterior)
            try:
                nueva.rename(salida)
            except OSError:
                if anterior.exists():
                    anterior.rename(salida)
                raise
        finally:
            # Conserva la versión previa si el sistema impide restaurarla.
            if salida.exists() or not anterior.exists():
                shutil.rmtree(trabajo)
    finally:
        bloqueo.unlink()
    return salida
