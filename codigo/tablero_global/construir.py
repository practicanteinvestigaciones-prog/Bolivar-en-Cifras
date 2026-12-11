"""Arma el tablero global: portada, Mercado laboral y los temas de la carpeta temas/, en un solo HTML que abre sin internet.

No calcula cifras: incrusta los datos y el código de cada tablero ya validado.

Uso, desde la raíz del repositorio:
    uv run --locked python -X utf8 codigo/tablero_global/construir.py
    uv run --locked python -X utf8 codigo/tablero_global/construir.py --ejemplo   (incluye temas/_ejemplo y escribe en .trabajo_datos/)

Para agregar un tema no hay que editar este archivo: basta una carpeta en temas/ (ver README.md).
"""
import argparse
import base64
import gzip
import importlib.util
import json
import pathlib
import re

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
SALIDA = RAIZ / "tableros/para_revision/tablero_global/tablero_global.html"
RECURSOS = RAIZ / "recursos/tableros"


def leer(ruta):
    return ruta.read_text(encoding="utf-8")


def cambia(texto, pares):
    """Reemplaza cada fragmento, que debe aparecer exactamente una vez: si la fuente cambió, se detiene."""
    for viejo, nuevo in pares:
        assert texto.count(viejo) == 1, (texto.count(viejo), viejo[:90])
        texto = texto.replace(viejo, nuevo)
    return texto


def compacto(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def empaca(texto):
    return base64.b64encode(gzip.compress(texto.encode("utf-8"), 9, mtime=0)).decode()


def cargar_temas(con_ejemplo=False):
    """Lee temas/<clave>/preparar.py. Las carpetas que empiezan por «_» no se publican."""
    temas = {}
    for ruta in sorted(AQUI.glob("temas/*/preparar.py")):
        clave = ruta.parent.name
        if clave.startswith("_") and not con_ejemplo:
            continue
        spec = importlib.util.spec_from_file_location("tema_" + clave, ruta)
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        temas[clave] = modulo
    return temas


def pagina_tema(titulo, carpeta, original, guiones):
    """Une la plantilla común (tema.html, armazon.*) con el tablero original y su ficha."""
    seguro = lambda s: s.replace("</script", "<\\/script")
    html = leer(AQUI / "tema.html").replace("/*__TITULO__*/", titulo)
    html = cambia(html, [("/*__ARMAZON_CSS__*/", leer(AQUI / "armazon.css")), ("/*__CSS_TEMA__*/", leer(carpeta / "ficha.css")), ("<!--__ORIGINAL__-->", original)])
    js = ["/*__ECHARTS__*/", *guiones, leer(AQUI / "armazon.js") + "\nwindow.INICIAL=/*__INICIAL__*/null;", leer(carpeta / "ficha.js")]
    html = html.replace("</body></html>", "\n".join(f"<script>{x if x.startswith('/*__E') else seguro(x)}</script>" for x in js) + "\n</body></html>")
    externos = re.findall(r'<(?:script|link|img)[^>]+(?:src|href)="(?!data:)[^"]*', html)
    assert not externos, f"{titulo}: hay recursos que no están incrustados: {externos[:3]}"
    return html


def mercado_laboral():
    """Datos, textos y paisaje tal cual del tablero aprobado."""
    h = leer(RAIZ / "tableros/aprobados/sociales/mercado_laboral/mercado_laboral_v3.html")
    saca = lambda patron: re.search(patron, h, re.S).group(1)
    D = json.loads(saca(r"const D = (.*?);\s*const C ="))
    fil = lambda t, *k: [[r[x] for x in k] for r in D[t]]
    datos = {k: D[k] for k in ("dptos", "anios", "calc_edu", "centros", "version")} | {
        "corto": D["ramas_corto"], "smmlv": {a: x["real2025"] for a, x in D["smmlv"].items()},
        "geo": [[f["properties"]["name"], f["geometry"]] for f in D["geo"]["features"]],
        "ind": fil("indicadores", "d", "a", "s", "i", "est", "li", "ls", "calidad", "cambio", "sig", "cv"),
        "sk": fil("sankey", "d", "a", "s", "t", "v", "p"), "ret": fil("retrato", "d", "a", "c", "g", "v", "li", "ls", "cal", "part"),
        "ram": fil("ramas", "d", "a", "r", "pct", "ocu", "cv", "cal"), "tur": fil("turismo_grupos", "d", "a", "g", "pct", "cal"),
        "ing": fil("ingreso", "d", "a", "c", "g", "v", "cv", "n", "cal"), "calc": fil("calc", "d", "s", "e", "u", "f", "v", "li", "ls", "n", "ok"),
        "notas": saca(r"<summary>Notas metodológicas</summary>(.*?)</details>") + '<h2 style="margin-top:20px">Glosario</h2>'
        + re.sub(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", r"<h3>\1</h3><p>\2</p>", saca(r'<dl class="glosario">(.*?)</dl>'), flags=re.S).replace('<span class="of">', "<br><span>")}
    paisaje = saca(r'(<svg class="paisaje".*?</svg>)').replace('viewBox="0 0 1440 240"', 'viewBox="500 10 860 202"').replace("xMidYMax slice", "xMidYMax meet")
    return datos, paisaje, saca(r"(const DEFS = \{.*?\n\};)")


def construir(salida, con_ejemplo=False):
    temas = cargar_temas(con_ejemplo)
    codigo = leer(AQUI / "tablero.js")
    inicio = json.loads(leer(AQUI / "inicio.json"))
    paginas = {}
    for clave, modulo in temas.items():
        assert f"['{modulo.TITULO}'," in codigo, f"{clave}: TITULO debe ser igual a un nombre de la lista TEMAS de tablero.js"
        p = modulo.preparar(RAIZ)
        paginas["tema-" + clave] = pagina_tema(modulo.TITULO, AQUI / "temas" / clave, p["html"], p["guiones"])
        inicio |= {modulo.TITULO: p["inicio"]} if p.get("inicio") else {}
    paginas["tema-echarts"] = leer(RECURSOS / "echarts-5.5.0.min.js")
    assert "</script" not in paginas["tema-echarts"]
    datos, paisaje, definiciones = mercado_laboral()
    letra = RECURSOS / "mercado_laboral_kit/vendor"
    fuentes = re.sub(r"url\((ibm-plex-\d\.ttf)\)", lambda m: "url(data:font/ttf;base64," + base64.b64encode((letra / m[1]).read_bytes()).decode() + ")", leer(letra / "fuentes.css"))
    html = cambia(leer(AQUI / "plantilla.html"), [
        ("/*__ESTILOS__*/", leer(AQUI / "estilos.css")), ("/*__FUENTES__*/", fuentes), ("/*__PAISAJE__*/", paisaje),
        ("/*__CODIGO__*/", codigo), ("/*__EXT__*/{}", compacto({m.TITULO: k for k, m in temas.items()})), ("/*__CASA__*/", leer(AQUI / "inicio.js")),
        ("/*__INICIO__*/null", compacto(inicio)), ("/*__DEFS__*/", definiciones), ("/*__DATOS__*/null", compacto(datos).replace("</", "<\\/")),
        ("/*__TEMAS__*/", "\n".join(f'<script type="text/plain" id="{k}">{empaca(v)}</script>' for k, v in paginas.items()))])
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(html, encoding="utf-8", newline="\n")
    print(f"{salida} · {salida.stat().st_size / 1048576:.1f} MB · temas: Mercado laboral, " + ", ".join(m.TITULO for m in temas.values()))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--ejemplo", action="store_true", help="incluye temas/_ejemplo; no toca la versión en revisión")
    p.add_argument("--salida", type=pathlib.Path)
    a = p.parse_args()
    construir(a.salida or (RAIZ / ".trabajo_datos/tablero_global_ejemplo.html" if a.ejemplo else SALIDA), a.ejemplo)
