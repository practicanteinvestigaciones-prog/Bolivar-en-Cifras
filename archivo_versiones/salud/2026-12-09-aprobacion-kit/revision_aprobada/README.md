# Salud

Entrega descargada de Drive el 9 de diciembre de 2026. Se conservan las cinco pestañas originales: aseguramiento, vacunación, mortalidad, capacidad instalada y servicios por municipio. La copia de revisión aplica navegación global, cabecera y paleta del kit BEC, IBM Plex Sans, ECharts local y filtros móviles que caben al ancho de pantalla. Los nombres de prestadores y sedes siguen excluidos del HTML.

## Fuentes y reconstrucción

- CSV nuevos de Salud y resúmenes GEIH 2022–2025: ../../../archivo_versiones/salud/2026-12-09-fuentes-drive/. Dimensión territorial, población y geometría usados también están copiados en esa instantánea.
- Manifiesto de tamaños y SHA-256: [fuentes_drive_manifest.json](../../../archivo_versiones/salud/2026-12-09-fuentes-drive/fuentes_drive_manifest.json).
- PowerShell: establecer $env:BEC_PROCESADO en esta carpeta más /CSV_Indicadores, $env:BEC_GEO al GeoJSON de municipios y $env:BEC_SALIDA en esta carpeta; ejecutar python build_salud.py.

Controles del constructor: afiliados por régimen 64/64; suma de mortalidad municipal 49/49; fórmula de tasas 2.254/2.254; mapa 46/46 municipios. Hay 18 registros atípicos señalados por la fuente y mortalidad 2025 preliminar; revisar la bitácora del encargo antes de aprobar. La cobertura de vacunación mayor a 100 % se muestra según fuente (42 observaciones).


## Estandarizacion para revision

La portada usa el paisaje y el degradado del kit, con el menu global en la cabecera principal. Las secciones pasan al indice lateral de escritorio y a pestanas horizontales en movil. Los estilos del tablero estan aislados en tablero-bec. El contenedor de filtros reune los controles y coloca Descarga CSV sobre Restablecer al extremo derecho. El CSV cambia con la seccion activa; Servicios por municipio exporta modalidades y naturalezas del filtro vigente.

La revision manual en Chromium recorrio las cinco secciones en 390 y 1440 px, sin desbordamiento ni errores de JavaScript. Se comprobo la descarga de CSV de afiliacion (8 anos), vacunacion, mortalidad, capacidad y servicios.

Los cuatro mapas municipales (vacunacion, mortalidad, capacidad y servicios) usan el zoom automatico del kit: al seleccionar un municipio centran la vista con una transicion de 1.800 ms; al volver a hacer clic en el mismo, recuperan la vista completa y mantienen el municipio seleccionado. El Dato clave cambia con la seleccion y conserva las unidades y advertencias propias de cada indicador. Revision manual en Chromium: los cuatro mapas responden, el texto se actualiza y no hay desbordamiento horizontal en 390 px.

Al seleccionar un municipio, aparece una ficha flotante guiada por Mercado laboral y los tableros aprobados: tarjeta marfil con borde naranja, municipio, periodo, valor destacado, definición formal, descripción, interpretación y fuente. Se ubica en el cuadrante opuesto a la selección, se mantiene al alejar el mapa y se oculta al cambiar de sección. Las ayudas de los indicadores distinguen Definición, Cómo leerlo y Fuente. El Dato clave visible se actualiza con BEC.actualizarClave y permanece separado del tooltip.
