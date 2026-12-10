# Tableros para revisión

Estas páginas son prototipos o entregas de Drive pendientes de aprobación formal. Están separadas de `../aprobados/`; las versiones aprobadas se retiran de aquí y se conservan en `../archivo_versiones/` para trazabilidad.

## Páginas disponibles

| Tema | HTML para revisar | Archivo de construcción | Estado |
| --- | --- | --- | --- |
| Construcción | [construccion/construccion.html](construccion/construccion.html) | `../../codigo/construccion/build_construccion.py` | En revisión |
| Construcción, tablero completo | [construccion_completo/construccion_v11.html](construccion_completo/construccion_v11.html) | `../../codigo/construccion/construir_completo.py` | En revisión |
| Tablero global | [tablero_global/tablero_global.html](tablero_global/tablero_global.html) | `../../codigo/tablero_global/construir.py` | En revisión |

Abre el [índice](index.html) para navegar a cada HTML. Los datos procesados están en `../../datos/datos_procesados/<tema>/`. Los originales disponibles están en `../../datos/datos_crudos/<tema>/`. Las plantillas y los recursos reutilizables están en la raíz del proyecto; las bitácoras, en `../../docs/indicadores/`.

Comercio exterior fue aprobado el 8 de diciembre de 2026: versión vigente en `../aprobados/comercio_exterior/comercio_exterior/comercio_exterior.html`, con kit BEC y balanza FOB−FOB. La copia revisada se conserva en `../../archivo_versiones/comercio_exterior/2026-12-08-aprobacion-kit/revision_aprobada/` y el prototipo anterior, su plantilla y su generador en `fuentes_originales/` de ese mismo archivo histórico. Comercio exterior ya no figura entre los pendientes ni conserva carpetas en esta ubicación.

Costo de vida fue aprobado el 8 de diciembre de 2026: versión vigente en `../aprobados/economicos/costo_de_vida/costo_de_vida.html`, con kit BEC para Inflación, Bazurto y Cultivos y ganado. La revisión aprobada, la entrega v7 y sus fuentes se conservan en `../../archivo_versiones/costo_de_vida/2026-12-08-aprobacion-kit/`. Costo de vida ya no figura entre los pendientes ni conserva carpetas en esta ubicación.

El kit de Mercado laboral fue aprobado el 8 de diciembre de 2026 y pasó a `../aprobados/sociales/mercado_laboral/mercado_laboral_v3.html`. La copia revisada se conserva en `../../archivo_versiones/mercado_laboral/2026-12-08-aprobacion-kit/revision_aprobada/`. Los insumos originales v3c se trasladaron a `../../archivo_versiones/mercado_laboral/2026-12-08-aprobacion-kit/fuentes_originales/`; Mercado laboral ya no figura entre los pendientes.

## Recursos y límites

La descarga de Mercado laboral del 7 dic. 2026 incluye el HTML v3c, su plantilla y su generador. Los tres archivos coinciden en tamaño y MD5 con Drive; la procedencia está en `../../archivo_versiones/mercado_laboral/2026-12-08-aprobacion-kit/fuentes_originales/descarga_drive_2026-12-07.json`.

Revisión funcional del 7 dic. 2026 en Chromium: 12 gráficos inicializados, 276 combinaciones de filtros, 1.012 vistas alternativas y 1.472 perfiles de calculadora comprobados, sin errores de JavaScript. Los 2.760 indicadores tienen claves completas y únicas; pasaron las comprobaciones internas de totales, tasas e intervalos. Ambos CSV coinciden con los indicadores embebidos. Esto no constituye un cotejo con las fuentes originales del DANE. Pendientes visuales: al reducir la ventana de 1.440 a 390 px quedan gráficos demasiado anchos (página de 594 px); al cargar directamente a 390 px no hay desbordamiento horizontal, pero algunas etiquetas largas de ramas se recortan. El HTML descargado permanece intacto. Evidencia y capturas en `../../pruebas/revision_mercado_laboral_v3c/`; script reproducible: `../../pruebas/auditar_mercado_laboral_v3c.py`.

La descarga de Educación y Pobreza del 7 dic. 2026 incluye los dos HTML, sus plantillas y sus generadores. Los seis archivos coinciden en tamaño y MD5 con Drive; la procedencia está en `descarga_educacion_pobreza_2026-12-07.json`. Las copias anteriores que cambiaron se conservaron en `../../archivo_versiones/tableros_antes_descarga_2026-12-07/`.

Los recursos reutilizables están en `../../recursos/tableros/`. Algunos prototipos cargan ECharts y tipografías desde CDN/Google Fonts; requieren conexión para esas dependencias. Las páginas incluyen sus datos embebidos; los CSV se guardan aparte para revisión y regeneración.

La copia de Drive aún tiene faltantes de fuentes crudas grandes y archivos históricos de seguridad. Consulta [`../../docs/datos/indice_drive.md`](../../docs/datos/indice_drive.md) para la lista precisa. No se borró contenido de Drive.

Demografia fue aprobada el 8 de diciembre de 2026 y paso a `../aprobados/sociales/demografia/poblacion.html`. La revision final se conserva en `../../archivo_versiones/demografia/2026-12-08-aprobacion-kit/revision_aprobada/`; la version aprobada anterior se conserva en `fuentes_originales/` del mismo archivo. Demografia ya no figura entre los pendientes ni conserva carpeta en esta ubicacion.

Educación fue aprobada el 9 de diciembre de 2026 y pasó a `../aprobados/sociales/educacion/educacion.html`. La revisión aprobada y sus archivos de trabajo se conservan en `../../archivo_versiones/educacion/2026-12-09-aprobacion-kit/revision_aprobada/`; el original anterior al kit permanece en `../../archivo_versiones/educacion/2026-12-08-antes-kit/`. Educación ya no figura entre los pendientes.

Finanzas p?blicas fue aprobado el 9 de diciembre de 2026 y pas? a `../aprobados/economicos/finanzas_publicas/finanzas_publicas.html`. La revisi?n final y las fuentes originales se conservan en `../../archivo_versiones/finanzas_publicas/2026-12-09-aprobacion-kit/`; el tablero ya no figura entre los pendientes.


Seguridad fue aprobado el 9 de diciembre de 2026 y paso a `../aprobados/sociales/seguridad/seguridad.html`. La copia aprobada, su plantilla, generador y recursos se conservan en `../../archivo_versiones/seguridad/2026-12-09-aprobacion-kit/`. Seguridad ya no figura entre los pendientes.

Pobreza y condiciones de vida fue aprobado el 9 de diciembre de 2026 y pasó a `../aprobados/sociales/pobreza_servicios/pobreza_servicios.html`. La revisión aprobada y la entrega original de Drive se conservan en `../../archivo_versiones/pobreza_servicios/2026-12-09-aprobacion-kit/`; ya no figura entre los pendientes.
Construcción se prepara como tablero de revisión desde las tablas locales de ELIC, ICOCED y CEED. Alcance, limitaciones y reconstrucción: [`construccion/README.md`](construccion/README.md).


Salud fue aprobado por el usuario el 9 de diciembre de 2026 y paso a `../aprobados/sociales/salud/salud.html`. La revision, plantilla, constructor y CSV de trabajo se conservan en `../../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/`. Salud ya no figura entre los pendientes.

Competitividad fue aprobado por el usuario el 9 de diciembre de 2026 y paso a `../aprobados/economicos/competitividad/competitividad.html`. La revision, plantilla, constructor y fuentes de trabajo se conservan en `../../archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/`. Competitividad ya no figura entre los pendientes.
