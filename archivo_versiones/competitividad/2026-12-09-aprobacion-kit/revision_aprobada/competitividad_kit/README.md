# Competitividad

Entrega descargada de Drive el 9 de diciembre de 2026. La plantilla conserva IDC (33 territorios) e ICC (44 ciudades), con pestañas, filtros y gráficas originales. La copia de revisión aplica navegación global, cabecera y paleta del kit BEC, IBM Plex Sans y ECharts local; se corrigió el desbordamiento del selector departamental en móvil y se añadió exportación CSV de la ficha seleccionada y edición activa.

## Fuentes y reconstrucción

- Fuentes descargadas y conservadas en ../../../archivo_versiones/competitividad/2026-12-09-fuentes-drive/; el mapa departamental está en ../../../archivo_versiones/fuentes_drive/prototipo_web/geo/. 
- Manifiesto de tamaños y SHA-256: [fuentes_drive_manifest.json](../../../archivo_versiones/competitividad/2026-12-09-fuentes-drive/fuentes_drive_manifest.json).
- Los insumos locales _dimensiones/dim_territorio.csv y la geometría se copian al área de trabajo para reconstruir sin modificar datos originales.
- PowerShell: establecer $env:BEC_PROCESADO en esta carpeta más /CSV_Indicadores y $env:BEC_SALIDA en esta carpeta; ejecutar python build_competitividad.py.

Chequeos del constructor: 34.257 filas IDC, 37.614 ICC y coincidencia del territorio del mapa con los datos.


## Revision frente al tablero aprobado de Mercado laboral

Se comparo la copia IDC/ICC con `../../aprobados/sociales/mercado_laboral/mercado_laboral_v3.html` y la guia vigente del kit. La version recibida ya tenia una cabecera global injertada, pero su plantilla conservaba tipografias y tokens anteriores, una portada con marca repetida, controles de texto para filtros y mensajes emergentes que no seguian el tratamiento BEC. La descarga original solo exportaba la fila del territorio seleccionado, aunque los graficos muestran todos los territorios.

La adaptacion conserva el contenido propio de Competitividad (resumen de territorio, pilares, mapa y comparacion de ciudades) y estandariza la cabecera, portada, paleta, IBM Plex Sans, anchos, radios, sombras, filtros con iconos, tooltips con descripcion e interpretacion, definiciones accesibles, callouts Dato clave y animaciones con movimiento reducido. El CSV incluye todos los territorios e indicadores disponibles para la edicion seleccionada. No se modifican puntajes, puestos ni metodos de calculo.
