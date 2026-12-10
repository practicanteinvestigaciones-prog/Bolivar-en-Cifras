# Corrección de estandarización visual — 8 de diciembre de 2026

La copia BEC conservaba estilos del prototipo y ajustes propios de la portada, los tamaños de texto y las pestañas. Cargar los archivos del kit no garantizaba que sus reglas prevalecieran. Se corrigió la integración para aplicar los componentes vigentes sobre los estilos funcionales del prototipo.

## Aplicación del kit existente

El constructor carga primero el CSS funcional, luego `bec.css` y finalmente `codigo/comercio_exterior/kit/ajustes.css`, que adapta los nombres de clases y la composición particular del indicador. Todo el CSS del tablero permanece dentro de `.tablero-bec`. No se modificaron la guía, los tokens ni la plantilla compartida: se aplicaron las reglas vigentes, sin crear una variante nueva.

- Portada de ancho completo, borde recto y remate curvo; título de 1,9 rem en escritorio y 1,5 rem en móvil, subrayado naranja de 64 × 4 px, territorio dorado y distintivo dinámico del periodo. Paisaje inline del kit.
- Tarjetas con clases `tarjetas`, `tarjeta` y `et`; cifras de 1,55 rem y 1,25 rem, radios de 20 px, sombras y chips de variación del kit. Se conservan cuatro indicadores, número permitido por la guía.
- Títulos de panel azules, tamaños y espacios del kit; mapa/empresas y serie/productos mantienen dos paneles iguales, según la variante ya documentada de Comercio exterior.
- Pestañas `pestanas` en forma de píldora, con borde naranja y selección naranja sobre azul. La serie cálida usa `--serie2` (#D96A00); el naranja de marca (#FC8900) identifica controles y acentos.
- Menú de secciones con numeración del kit, filtros en un contenedor y acciones apiladas a la derecha. Se conservan nombres accesibles completos aunque las etiquetas visibles se abrevian para caber en escritorio.
- Notas metodológicas y alcance territorial al pie, después de los gráficos; la base FOB−FOB sigue explícita en tarjetas y ayudas.
- Los cuatro gráficos se inicializan con `BEC.grafico`, que comparte familia tipográfica, paleta, movimiento y registro de redimensionamiento del kit. Se ampliaron los márgenes laterales del Sankey en escritorio para contener sus etiquetas.

## Acceso a la revisión

El índice de `tableros/para_revision/index.html` presenta un único acceso principal a Comercio exterior con kit BEC y un enlace secundario al prototipo previo. El menú de Comercio exterior dentro de la propia revisión apunta a esa misma copia. Los accesos de la portada raíz conservan el HTML aprobado anterior; no se promovió ni sustituyó un aprobado.

La copia previa de constructor, plantilla, CSS generado, HTML de revisión e índice se conserva en `archivo_versiones/comercio_exterior/2026-12-08-antes-ajuste-estandarizacion/`.

## Verificación

`verificar_kit.py` comprueba ahora estilos resueltos en Chromium: tipografía, tamaños de título y KPI, remate de portada, subrayado, color de títulos y pestañas, radio de píldoras, clases de tarjetas y color de la serie importadora. También comprueba el periodo de la portada, la ubicación de metodología y la navegación de regreso a esta copia.

Se conservan las pruebas de filtros, pestañas, teclado, descarga CSV, ayudas, recursos locales y huellas de originales. Las capturas de escritorio y móvil están en `pruebas/tableros/comercio_exterior/capturas_kit/`. La verificación metodológica sigue en `metodologia_dane_20261208/` y la auditoría de datos y redimensionamiento en `revision_20261208/`.

Resultado: comprobación del kit correcta a 1440 y 390 px, auditoría de 51 combinaciones correcta a 1440/1024/768/390/320 px, cambio dinámico de movimiento reducido y redimensionamiento correctos, sin errores de navegador. La prueba FOB concilió 103 meses, 49 combinaciones y tres descargas CSV. Se inspeccionaron las capturas finales de escritorio y móvil. Originales y aprobado conservan sus huellas.
