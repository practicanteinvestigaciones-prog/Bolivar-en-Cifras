"""Construye el tablero PIB con el kit BEC en su propia carpeta."""
import hashlib
import json
import re
import sys
from html import escape, unescape
from pathlib import Path

RAIZ = Path(__file__).resolve().parent


def main():
    datos = (RAIZ / "datos.json").read_text(encoding="utf-8")
    procedencia = json.loads((RAIZ / "procedencia.json").read_text(encoding="utf-8"))
    json.loads(datos)
    if hashlib.sha256(datos.encode("utf-8")).hexdigest() != procedencia["sha256_datos"]:
        raise ValueError("Los datos difieren de la copia registrada del PIB aprobado")
    # El kit se limita al contenedor del tablero; nunca alcanza la cabecera.
    css = "\n".join((RAIZ / nombre).read_text(encoding="utf-8") for nombre in ("bec.css", "pib.css"))
    css = re.sub(r"(?<![-\w])(?::root|html|body)(?![-\w])", ":scope", css)
    (RAIZ / "estilos_bec.css").write_text("@scope (.tablero-bec) {\n" + css + "\n}\n", encoding="utf-8")
    proyecto = next((p for p in RAIZ.parents if (p / "Bolivar-en-Cifras.html.html").is_file()), None)
    if proyecto is None:
        raise FileNotFoundError("No se encontró Bolivar-en-Cifras.html.html en las carpetas superiores")
    portada = proyecto / "Bolivar-en-Cifras.html.html"
    if portada.is_file():
        sys.path.insert(0, str(proyecto / "sitio/codigo/demografia"))
        from marco_tableros import extraer_componente, enlace_desde_tablero
        fuente = portada.read_text(encoding="utf-8")
        cabecera = extraer_componente(fuente, "header", "cabecera-sitio")[0]
        cabecera = re.sub(r'href="([^"]+)"', lambda m: 'href="' + escape(enlace_desde_tablero(unescape(m[1]), RAIZ), quote=True) + '"', cabecera)
        (RAIZ / "cabecera.html").write_text(cabecera, encoding="utf-8")
        estilo = extraer_componente(fuente, "style", "estilos-cabecera")[1]
        font = next(f for f in re.findall(r"@font-face\s*\{[^}]*\}", fuente) if "font-family:DM;" in f)
        base = "html{font-size:16px}body{margin:0}#cabecera-sitio,#cabecera-sitio *{box-sizing:border-box} .salto-sitio{position:fixed;top:8px;left:12px;z-index:100;padding:10px 18px;background:white;color:#112b3c;transform:translateY(-150%)}.salto-sitio:focus{transform:none}"
        (RAIZ / "cabecera.css").write_text(font + base + estilo, encoding="utf-8")
        licencias = [c for c in re.findall(r"<!--(.*?)-->", fuente, re.S) if "Copyright" in c]
        (RAIZ / "licencias_cabecera.txt").write_text("\n".join(licencias), encoding="utf-8")
        controles = extraer_componente(fuente, "script", "controles-cabecera")[1]
        (RAIZ / "cabecera.js").write_text(controles, encoding="utf-8")
    pagina = (RAIZ / "plantilla_pib.html").read_text(encoding="utf-8")
    pagina = pagina.replace("__CABECERA__", (RAIZ / "cabecera.html").read_text(encoding="utf-8"))
    pagina = pagina.replace("__PORTADA__", (RAIZ / "portada.html").read_text(encoding="utf-8"))
    pagina = pagina.replace("__DATOS_PIB__", datos.replace("<", "\\u003c"))
    destino = RAIZ / "pib.html"
    destino.write_text(pagina, encoding="utf-8", newline="\n")
    print(f"Propuesta generada: {destino}")


if __name__ == "__main__":
    main()
