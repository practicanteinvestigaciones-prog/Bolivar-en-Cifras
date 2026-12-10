# Recursos para tableros

Biblioteca compartida ECharts 5.5.0, estilos y controladores comunes. Los HTML y plantillas activos cargan ECharts desde esta copia local.

El tablero PIB aprobado carga recursos especificos desde `pib_kit/`, incluidos ECharts, IBM Plex Sans, estilos y controladores. Su HTML independiente vive en `tableros/aprobados/economicos/pib/pib.html`. Mantener los recursos fuera de la carpeta aprobada.

El tablero aprobado de Comercio exterior usa `comercio_exterior_kit/` para IBM Plex Sans, estilos BEC, controladores y cabecera común. Su HTML vigente está en `tableros/aprobados/comercio_exterior/comercio_exterior/comercio_exterior.html`; los recursos permanecen separados del HTML.

El tablero aprobado de Seguridad usa `seguridad_kit/` para IBM Plex Sans, bec.css y bec.js. Su HTML vigente esta en `sitio/tableros/aprobados/sociales/seguridad/seguridad.html`; el mapa aplica el patron municipal version 1.9 del kit de diseno: acercamiento automatico de 1800 ms y segundo clic para volver a la vista completa conservando seleccion y ficha, sin boton de zoom.

La copia de revisi?n de Educaci?n conserva sus datos embebidos y reutiliza en `educacion_kit/` la cabecera y el fondo ilustrado del tablero aprobado de Mercado laboral, con la paleta del kit en paneles, indicadores y gr?ficos. El generador est? en `sitio/codigo/educacion/aplicar_kit_educacion.py`; su registro y procedencia est?n en `sitio/archivo_versiones/educacion/2026-12-08-antes-kit/`.

El tablero aprobado de Pobreza y condiciones de vida usa `pobreza_servicios_kit/` para los recursos locales del kit BEC, ECharts y la cabecera común. Su HTML vigente está en `sitio/tableros/aprobados/sociales/pobreza_servicios/pobreza_servicios.html`; las fuentes originales están en `sitio/archivo_versiones/pobreza_servicios/2026-12-09-aprobacion-kit/`.

El tablero de Construcción en revisión usa `construccion_kit/` con IBM Plex Sans, ECharts local, cabecera común y tokens BEC. Su HTML y código de control están en `sitio/tableros/para_revision/construccion/` y `sitio/codigo/construccion/`.
