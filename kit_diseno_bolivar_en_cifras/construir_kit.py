"""Build the local kit using the current shared site header (no downloads)."""
from pathlib import Path
from html import escape, unescape
import re
import sys

O = Path(__file__).resolve().parent
try:
    from bolivar_en_cifras.rutas import PORTADA
except ModuleNotFoundError:
    # Una copia independiente del kit puede reutilizar la cabecera incluida.
    PORTADA = O.parent / "pagina principal/Bolivar-en-Cifras.html.html"

SITIO = O.parent


def main():
    portada = PORTADA
    if portada.is_file():
        sys.path.insert(0, str(SITIO / "codigo/demografia"))
        from marco_tableros import extraer_componente, enlace_desde_tablero
        fuente = portada.read_text(encoding="utf-8")
        cabecera = extraer_componente(fuente, "header", "cabecera-sitio")[0]
        cabecera = re.sub(r'href="([^"]+)"', lambda m: 'href="' + escape(enlace_desde_tablero(unescape(m[1]), O), quote=True) + '"', cabecera)
        (O / "cabecera.html").write_text(cabecera, encoding="utf-8")
        estilo = extraer_componente(fuente, "style", "estilos-cabecera")[1]
        font = next(f for f in re.findall(r"@font-face\s*\{[^}]*\}", fuente) if "font-family:DM;" in f)
        base = "html{font-size:16px}body{margin:0}#cabecera-sitio,#cabecera-sitio *{box-sizing:border-box}"
        (O / "cabecera.css").write_text(font + base + estilo, encoding="utf-8")
        (O / "cabecera.js").write_text(extraer_componente(fuente, "script", "controles-cabecera")[1], encoding="utf-8")
        licencias = [c for c in re.findall(r"<!--(.*?)-->", fuente, re.S) if "Copyright" in c]
        (O / "licencias_cabecera.txt").write_text("\n".join(licencias), encoding="utf-8")
    css = (O / "bec.css").read_text(encoding="utf-8")
    css = re.sub(r"(?<![-\w])(?::root|html|body)(?![-\w])", ":scope", css)
    (O / "estilos_bec.css").write_text("@scope (.tablero-bec) {\n" + css + "\n}\n", encoding="utf-8")
    fuente = (O / "plantilla_fuente.html").read_text(encoding="utf-8")
    pagina = fuente.replace("__CABECERA__", (O / "cabecera.html").read_text(encoding="utf-8"))
    (O / "plantilla.html").write_text(pagina, encoding="utf-8", newline="\n")
    print("Kit generado:", O / "plantilla.html")


if __name__ == "__main__":
    main()
