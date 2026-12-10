# Recursos del tablero de Educación

Recursos locales de la copia de revisión en `sitio/tableros/para_revision/educacion/educacion.html`.

El HTML conserva incrustados los datos y las visualizaciones originales de SINEB, SIMAT e ICFES. `sitio/codigo/educacion/aplicar_kit_educacion.py` vuelve a generar esa copia con la cabecera y la hoja `estilos.css` del tablero aprobado de Mercado laboral, más los recursos locales del mismo kit. No ejecuta el constructor heredado que dependía de una ruta `G:`. Antes del primer cambio, la versión recibida, la plantilla y el generador quedaron preservados en `sitio/archivo_versiones/educacion/2026-12-08-antes-kit/`.

Los archivos de ECharts, fuentes IBM Plex Sans, estilos y cabecera son copias locales del kit vigente. El CSV exporta todas las series embebidas para el territorio, año y sector seleccionados, más el detalle disponible por grado y zona. Conserva los selectores temáticos y acciones del tablero.

La adaptaci?n conserva las cuatro vistas y las notas metodol?gicas del original. Reutiliza la cabecera com?n y el fondo ilustrado aprobado de Mercado laboral; el marco es de 1440 px, el lateral de 210 px y las acciones de filtros se apilan a la derecha. Las tarjetas y paneles de indicadores son blancos, las lecturas usan crema y los estados seleccionados usan naranja. Los gr?ficos conservan los azules, naranjas y dorados del kit.
