"""Arma el tablero completo de Construcción (v11) en un solo HTML que abre sin internet.

    uv run --locked python -X utf8 codigo/construccion/construir_completo.py

v11 = v10 con una corrección: en el anexo del cemento (ECG) el código 99 es «Resto» y se mostraba como Vichada, que en DIVIPOLA
también es 99. Los datos se generan con codigo/construccion/proceso_r/ (ver su README).
"""
import base64
import pathlib
import re

RAIZ = pathlib.Path(__file__).resolve().parents[2]
ORIGINAL = RAIZ / "codigo/tablero_global/temas/construccion/original"
LETRA = RAIZ / "recursos/tableros/construccion_kit/vendor"
SALIDA = RAIZ / "tableros/para_revision/construccion_completo/construccion_v11.html"


def leer(ruta):
    return ruta.read_text(encoding="utf-8")


def cambia(texto, viejo, nuevo):
    assert texto.count(viejo) == 1, (viejo[:80], texto.count(viejo))
    return texto.replace(viejo, nuevo)


def pagina(corregir=True):
    fuentes = re.sub(r"url\((ibm-plex-\d\.ttf)\)", lambda m: "url(data:font/ttf;base64," + base64.b64encode((LETRA / m[1]).read_bytes()).decode() + ")", leer(LETRA / "fuentes.css"))
    graficas = leer(RAIZ / "recursos/tableros/echarts-5.5.0.min.js")
    portada = cambia(leer(ORIGINAL / "portada_construccion.html"), "<!--__RECURSOS__-->", "<style>" + fuentes + "</style>\n<script>" + graficas + "</script>")
    datos = leer(ORIGINAL / "datos_tablero_v6.json").strip().replace("</", "<\\/")
    arreglo = "\nD.cem = D.cem.filter(r => r.n !== 'RESTO'); // 99 = «Resto» en el DANE, no Vichada" if corregir else ""
    return portada + cambia(leer(ORIGINAL / "cuerpo_construccion_v10.html"), "const D = /*__DATA__*/null;", "const D = " + datos + ";" + arreglo)


if __name__ == "__main__":
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(pagina(), encoding="utf-8", newline="\n")
    print(SALIDA, f"{SALIDA.stat().st_size / 1048576:.1f} MB")
