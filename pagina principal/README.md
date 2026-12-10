# Página principal

Portada vigente: [Bolivar-en-Cifras.html.html](Bolivar-en-Cifras.html.html).

Trasladada desde la carpeta superior al repositorio el 10 de diciembre de 2026. Conserva su diseño y utiliza los recursos locales de `../kit_diseno_bolivar_en_cifras/`. Sus enlaces conducen a los tableros aprobados de `../tableros/aprobados/`.

Desde la raíz del repositorio, ejecute `uv run --locked python -m http.server 8000 --bind 127.0.0.1 --directory .` y abra `http://127.0.0.1:8000/pagina%20principal/Bolivar-en-Cifras.html.html`.

La ubicación compartida se define en `../src/bolivar_en_cifras/rutas.py`. La cabecera se reutiliza desde `../codigo/demografia/marco_tableros.py`; al generar un tablero, los enlaces se ajustan a su carpeta de salida. Esta portada es independiente de la demostración generada en `../dist/`.
