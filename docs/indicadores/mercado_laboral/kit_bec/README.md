# Mercado laboral: kit BEC aprobado

El 8 de diciembre de 2026 se inició la adaptación, después de consultar la revisión técnica de Comercio exterior. Su pendiente metodológico FOB–CIF sigue registrado en `../../comercio_exterior/kit_bec/revision_2026-12-08.md`; no se tomó una decisión estadística sobre ese cálculo.

El usuario aprobó el tablero el **8 de diciembre de 2026**, después de solicitar CSV encima de Restablecer al extremo derecho y retirar «Bolívar 2025» del título. La versión vigente está en [mercado_laboral_v3.html](../../../../tableros/aprobados/sociales/mercado_laboral/mercado_laboral_v3.html). Conserva la ruta que ya utilizan los tres accesos de la portada. La copia revisada, sus recursos y el aprobado anterior se archivaron en `archivo_versiones/mercado_laboral/2026-12-08-aprobacion-kit/` desde `sitio/`.

La entrega v3c y su plantilla se conservan intactas en `archivo_versiones/mercado_laboral/2026-12-08-aprobacion-kit/fuentes_originales/`. Se retiraron sus carpetas y su entrada del índice de pendientes. El bloque JSON se toma literalmente del HTML v3c; no se recalculan cifras ni se ejecuta el generador original con rutas antiguas. La aprobación no constituye una nueva validación de microdatos.

## Cambios iniciales

- Cabecera vigente, marca única, título en mayúsculas y fuentes al pie.
- Tipografía y ECharts locales. Estilos del tablero encapsulados para proteger la cabecera.
- Descarga y restablecimiento con iconos apilados al extremo derecho del contenedor de filtros: CSV arriba y Restablecer abajo, también en móvil. Se conservan las dos descargas originales de indicadores en «Datos y notas».
- Se retiró el rótulo «Bolívar 2025» debajo del título por indicación del usuario el 8 de diciembre de 2026; los filtros y las secciones siguen identificando territorio y periodo.
- CSV ampliado con indicadores, composición, retrato informal, ramas, actividades características del turismo, ingreso por grupos y perfiles de calculadora. Las columnas `vista`, `periodo` y `sexo` identifican los alcances; no sumar vistas entre sí. El histórico conserva los años de referencia; la comparación departamental incluye los otros departamentos. Ramas, retrato e ingreso usan ambos sexos como en el tablero original. El retrato conserva su año disponible cuando difiere del seleccionado. La calculadora reúne 2024–2025 y no exporta estimaciones de perfiles no publicables.
- Contadores del kit, preferencia de movimiento actualizable y ajuste del ancho del canvas al redimensionar. Las etiquetas de ramas se distribuyen en varias líneas.
- Se oculta la tabla expandible que duplica los indicadores descargables; el código original sigue manteniendo su contenido.

## Reconstrucción y verificación

Desde `sitio/`:

```powershell
.venv/Scripts/python.exe codigo/mercado_laboral/kit/build_mercado_laboral_kit.py --salida tableros/aprobados/sociales/mercado_laboral/mercado_laboral_v3.html
.venv/Scripts/python.exe pruebas/tableros/mercado_laboral/auditar_kit.py
```

El generador utiliza `ajustes.css` e `interacciones.js` de su misma carpeta y lee las fuentes archivadas. Por defecto reconstruye la ruta aprobada; `--salida` permite usar una copia temporal para nuevos cambios. El compilador general de aprobados también utiliza este generador para Mercado laboral. `procedencia_fuente.json` conserva las huellas de las fuentes v3c y del aprobado anterior archivado; una reconstrucción se detiene si cambiaron. La evidencia se guarda en `pruebas/tableros/mercado_laboral/evidencia_kit/`.

La primera comprobación recorrió 276 combinaciones de departamento, año y sexo, sin errores de JavaScript; cotejó los indicadores del CSV con el JSON; verificó igualdad completa del JSON con la entrega v3c; y comprobó anchos de página y gráficos a 1440, 1024, 768, 390 y 320 px, reduciendo y ampliando la misma ventana. Se inspeccionó la captura móvil. Esto no equivale a una nueva validación de microdatos DANE ni a una auditoría completa del CSV ampliado.

## Alcance de las comprobaciones

La revisión documentada no cubre una auditoría completa de consulta de cada gráfico por teclado y toque, de todos los campos de las ayudas ni de todas las familias del CSV ampliado (la prueba inicial coteja las estimaciones de indicadores). La aprobación del usuario queda registrada sin atribuirle verificaciones adicionales.
