# Plantillas recuperadas

Inventario vigente del 10-dic-2026: el [mapa de dependencias](../docs/mapa-de-dependencias.md) identifica la plantilla o el HTML fuente que utiliza cada constructor. Algunas versiones actuales reutilizan HTML históricos y no las plantillas recuperadas que se describen a continuación. Salud y Competitividad conservan sus plantillas en el archivo histórico y requieren adaptar sus constructores.

Actualización 8-dic-2026: Comercio exterior utiliza el kit BEC aprobado y la plantilla `comercio_exterior/kit/plantilla_comercio_exterior.html`, con el generador `../codigo/comercio_exterior/kit/build_comercio_exterior_kit.py`. El compilador general de aprobados delega en él para conservar el diseño y la balanza FOB−FOB vigentes.

Restauradas el 7 de diciembre de 2026. No había una copia de esta carpeta en el historial Git local.

- `base.html`, `inicio.html` y `ficha.html`: reconstruidas en Jinja2 desde las páginas de demostración conservadas en `dist/` y el contrato de `src/bolivar_en_cifras/compilar.py`.
- `demografia/`, `seguridad/`, `pib/`, `mercado_laboral/` y `comercio_exterior/`: extraídas de los cinco HTML aprobados. Los bloques de datos y recursos compartidos se sustituyeron por los marcadores que esperan sus builders actuales.

La procedencia y las huellas SHA-256 están en [`recuperacion.json`](recuperacion.json). Estas son fuentes reconstruidas; no se afirma haber recuperado byte por byte los archivos de plantilla desaparecidos.

## Verificación realizada

Las 16 pruebas de la demo pasan, incluidas las de navegación con Chromium a 360 y 1280 px. Los cinco builders de tableros se ejecutaron en salidas temporales: su contenido coincide íntegramente con los HTML aprobados salvo la cabecera compartida. La cabecera se genera desde la portada actual, cuyos enlaces usan fragmentos distintos de los conservados en los HTML aprobados. Los cinco HTML aprobados permanecen intactos, comprobado con sus huellas.

Para regenerar un tablero, utiliza el builder de su indicador en `../codigo/`, primero con una salida temporal. Mercado laboral y Comercio exterior utilizan `../codigo/general/build_tableros_aprobados.py`; este script escribe por defecto en las rutas aprobadas, por lo que la verificación de recuperación redirigió su salida a una carpeta temporal.

Las plantillas de propuestas en revisión siguen junto a sus HTML en `../tableros/para_revision/`.

Actualización 8-dic-2026: Mercado laboral utiliza el kit aprobado y la plantilla fuente v3c de `../archivo_versiones/mercado_laboral/2026-12-08-aprobacion-kit/fuentes_originales/`. Su generador vigente es `../codigo/mercado_laboral/kit/build_mercado_laboral_kit.py`; el compilador general delega en él para no restaurar el diseño anterior. Comandos en `../docs/indicadores/mercado_laboral/kit_bec/README.md`.
