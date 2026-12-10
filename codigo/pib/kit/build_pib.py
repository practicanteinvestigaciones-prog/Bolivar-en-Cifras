"""Builds the approved PIB kit dashboard and refreshes its local assets."""
import hashlib
import json
import re
import sys
from html import escape, unescape
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SITIO = RAIZ.parents[2]
PROYECTO = next((p for p in SITIO.parents if (p / "Bolivar-en-Cifras.html.html").is_file()), None)
RECURSOS = SITIO / "recursos/tableros/pib_kit"
PLANTILLA = SITIO / "plantillas/pib/kit"
DESTINO = SITIO / "tableros/aprobados/economicos/pib/pib.html"


def main():
    datos = (RAIZ / "datos.json").read_text(encoding="utf-8")
    procedencia = json.loads((RAIZ / "procedencia.json").read_text(encoding="utf-8"))
    json.loads(datos)
    if hashlib.sha256(datos.encode("utf-8")).hexdigest() != procedencia["sha256_datos"]:
        raise ValueError("Los datos difieren de la huella registrada")

    css = "\n".join((RECURSOS / nombre).read_text(encoding="utf-8") for nombre in ("bec.css", "pib.css"))
    css = re.sub(r"(?<![-\w])(?::root|html|body)(?![-\w])", ":scope", css)
    (RECURSOS / "estilos_bec.css").write_text("@scope (.tablero-bec) {\n" + css + "\n}\n", encoding="utf-8")

    if PROYECTO is not None:
        sys.path.insert(0, str(SITIO / "codigo/demografia"))
        from marco_tableros import extraer_componente, enlace_desde_tablero

        portada_sitio = (PROYECTO / "Bolivar-en-Cifras.html.html").read_text(encoding="utf-8")
        cabecera = extraer_componente(portada_sitio, "header", "cabecera-sitio")[0]
        def ajustar_enlace(match):
            ruta = enlace_desde_tablero(unescape(match[1]), DESTINO.parent)
            # A same-page link must name the HTML file; "." resolves to a directory.
            if ruta in (".", "./"):
                ruta = "pib.html"
            return 'href="' + escape(ruta, quote=True) + '"'

        cabecera = re.sub(r'href="([^"]+)"', ajustar_enlace, cabecera)
        (RECURSOS / "cabecera.html").write_text(cabecera, encoding="utf-8")
        estilo = extraer_componente(portada_sitio, "style", "estilos-cabecera")[1]
        font = next(f for f in re.findall(r"@font-face\s*\{[^}]*\}", portada_sitio) if "font-family:DM;" in f)
        base = "html{font-size:16px}body{margin:0}#cabecera-sitio,#cabecera-sitio *{box-sizing:border-box} .salto-sitio{position:fixed;top:8px;left:12px;z-index:100;padding:10px 18px;background:white;color:#112b3c;transform:translateY(-150%)}.salto-sitio:focus{transform:none}"
        (RECURSOS / "cabecera.css").write_text(font + base + estilo, encoding="utf-8")
        licencias = [c for c in re.findall(r"<!--(.*?)-->", portada_sitio, re.S) if "Copyright" in c]
        (RECURSOS / "licencias_cabecera.txt").write_text("\n".join(licencias), encoding="utf-8")
        controles = extraer_componente(portada_sitio, "script", "controles-cabecera")[1]
        (RECURSOS / "cabecera.js").write_text(controles, encoding="utf-8")

    pagina = (PLANTILLA / "plantilla_pib.html").read_text(encoding="utf-8")
    pagina = pagina.replace("__CABECERA__", (RECURSOS / "cabecera.html").read_text(encoding="utf-8"))
    pagina = pagina.replace("__PORTADA__", (PLANTILLA / "portada.html").read_text(encoding="utf-8"))
    pagina = pagina.replace("__DATOS_PIB__", datos.replace("<", "\\u003c"))
    DESTINO.write_text(pagina, encoding="utf-8", newline="\n")
    print(f"Approved PIB dashboard generated: {DESTINO}")


if __name__ == "__main__":
    main()
