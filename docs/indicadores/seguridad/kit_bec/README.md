# Seguridad - kit BEC

## Estado

Tablero aprobado por el usuario el 9 de diciembre de 2026. HTML vigente: `../../../../tableros/aprobados/sociales/seguridad/seguridad.html`. El JSON de la ficha se conservo exactamente, con SHA-256 `8efe46282f5b894f7afc3a64d487750355121aabe6a3a8dbb80e1d21c5706deb`. La version aprobada anterior y la copia revisada estan en `../../../../archivo_versiones/seguridad/2026-12-09-aprobacion-kit/`.

## Archivos

- Tablero aprobado: `../../../../tableros/aprobados/sociales/seguridad/seguridad.html`.
- Generador: `../../../../codigo/seguridad/kit/build_seguridad_kit.py`.
- Plantilla de esta copia: `../../../../plantillas/seguridad/kit/plantilla_seguridad.html`.
- Datos de procedencia: `../../../../codigo/seguridad/kit/datos.json` y `procedencia.json`.
- Recursos locales: `../../../../recursos/tableros/seguridad_kit/` y `../../../../recursos/tableros/echarts-5.5.0.min.js`. Mantener estas rutas al mover la carpeta; el HTML se puede abrir directamente, sin servidor ni CDN.
- Verificador y capturas: `../../../../pruebas/tableros/seguridad/verificar_kit.py` y `../../../../pruebas/tableros/seguridad/capturas_kit/`.

Desde `sitio/`, regenerar con `.venv/Scripts/python.exe codigo/seguridad/kit/build_seguridad_kit.py` y verificar con `.venv/Scripts/python.exe pruebas/tableros/seguridad/verificar_kit.py`.

## Cambios de interfaz

- Cabecera compartida actual con una sola marca; la marca no se repite en la portada del indicador.
- Portada azul con SEGURIDAD, Bolívar destacado en dorado y remate naranja.
- Ficha aislada bajo `.tablero-bec`, tipografía IBM Plex Sans, tonos institucionales, tarjetas/paneles de 20 px y navegación de delitos vertical en escritorio y horizontal en móvil.
- Se conserva el orden de filtros, las pestañas por delito, el mapa municipal, ranking, perfil, histórico, notas, tablas accesibles, definiciones emergentes y selección por teclado/toque.
- Se integran contadores de 900 ms, revelado de paneles de 700 ms, elevación de tarjetas de 250 ms, actualización del Dato clave, entrada y actualización de gráficos, y reducción del movimiento del sistema.
- La cartografía y el contenido analítico conservan sus unidades, comparaciones de periodos parciales y categorías propias de la Policía.
- El botón CSV exporta todas las observaciones disponibles para el delito, año, municipio, género y arma/medio seleccionados. Respeta el filtro Año: no limita la descarga a las categorías visibles del ranking ni a los agregados de los gráficos. La granularidad fuente es por fecha, municipio, género, arma/medio y grupo de edad; la cantidad conserva el campo `CANTIDAD` original.
- Los tooltips de gráficos usan el formato compacto de Dato clave, incluyen valor, unidad y periodo, descripción e interpretación condicionada a los filtros. Se consultan con puntero, toque y navegación por teclado; las definiciones de indicadores también se abren con foco o toque.

## Verificación

Playwright con Chromium a 1440 × 900 y 390 × 900: sin scroll horizontal ni errores de consola/recursos; marca única; IBM Plex disponible; cuatro gráficos; filtros por año/municipio, restablecimiento y pestañas funcionan; navegación compartida y combobox municipal operables con teclado; movimiento reducido comprobado. Resultados y capturas están en `pruebas/tableros/seguridad/capturas_kit/`.

No se ejecutó una nueva auditoría estadística sobre los registros; no se modificó ningún cálculo. Los hallazgos previos y las discrepancias ya descritas permanecen en `seguridad_bitacora.md`.

## Ajustes de revisión · 7 de diciembre de 2026

Se leyeron los README del proyecto, tableros, revisión, plantillas, código, recursos e histórico antes de editar, además de la guía, tokens, plantilla del kit, generador y bitácora de Seguridad. Se conservará esta lectura previa en futuros cambios.

- Se sustituyó el CSS global del kit por `estilos_bec.css`, limitado a `.tablero-bec`. Esto elimina el espacio y el remate curvo que ese CSS añadía indebidamente a la cabecera blanca. La cabecera se extrae de la portada vigente, incluida su fuente y su estructura de navegación.
- Los cuatro filtros comparten fila a 1440 px; las etiquetas van sobre las píldoras para que quepan. En móvil Municipio y Medio ocupan filas completas, Año y Género comparten fila. CSV y restablecimiento tienen el mismo icono circular de 38 px, ayuda visible con foco o puntero, cierre con Escape y nombre accesible.
- Los paneles se apilan a 1000 px. Las tres tarjetas mantienen tres columnas desde 621 px; en móvil la tercera completa la fila. Se igualaron tipografía, radios, espaciado, sombras y elevación de tarjetas de −4 px / 250 ms con el kit. Se corrigió la visibilidad de las variables locales de las minibarras y se retiró la etiqueta duplicada del detalle histórico.
- Los gráficos responden también al cambio de movimiento reducido durante la sesión; su redimensionado espera 150 ms.
- El CSV UTF-8 con BOM conserva todas las observaciones del año seleccionado y añade unidad, departamento, indicador, cobertura y fechas inicial/final. Incluye además el histórico anual y mensual que muestra el tablero, con los mismos filtros territoriales, de género y de medio, para todos sus años. `Vista` distingue `Detalle del año seleccionado`, `Histórico anual` e `Histórico mensual`: no se deben sumar entre sí. Los meses sin cobertura no se convierten en ceros. Este alcance se explica en la ayuda del icono.
- Se sincronizan en cada compilación los recursos oficiales del kit que utiliza Seguridad. Son correcciones de aplicación de reglas vigentes; no se añadió una nueva regla compartida al kit.

Verificación ampliada con Chromium: escritorio 1440 × 900 y móvil 390 × 900, cambio de tamaño entre ambos y apilado a 1000 px; marca única, cuatro gráficos, filtros, pestañas, ayudas, teclado, ausencia de desbordamiento y errores de recursos/JavaScript. Se comprobaron 24 CSV: los tres delitos en sus siete años más tres combinaciones de municipio, género y medio. El detalle coincide en cantidad de observaciones y suma de CANTIDAD; el histórico coincide con la serie utilizada por el tablero. También se cotejó la suma de los meses con el total anual. Esto verifica la exportación contra los datos embebidos, no contra una nueva descarga de la Policía.

La copia anterior y sus fuentes se guardan en `../../../../archivo_versiones/seguridad/2026-12-07-antes-ajustes-kit/`, con huellas SHA-256. El JSON original sigue intacto; la promocion aprobada y la version anterior quedaron archivadas. Evidencia reproducible: `../../../../pruebas/tableros/seguridad/capturas_kit/verificacion.json` y las dos capturas de esa carpeta.


## Zoom automático del mapa · 9 de diciembre de 2026

Al hacer clic en un municipio, el mapa lo centra y lo acerca automáticamente; al volver a hacer clic en el mismo municipio, regresa a la vista completa y mantiene la selección y su ficha. Si se elige un municipio desde el buscador, el mapa también lo enfoca. Un clic en otro municipio desplaza el encuadre hacia ese lugar. La transición de actualización dura 1.800 ms con aceleración `cubicInOut` y usa actualización combinada de ECharts para que se anime el cambio de centro y escala. El foco del municipio se calcula con el polígono contiguo de mayor superficie. Se revisó el recorrido manualmente en escritorio y en un viewport móvil de 390 px: no hubo errores de JavaScript ni desbordamiento horizontal.

El tablero se regeneró y se revisó visualmente la animación en escritorio y móvil. La copia aprobada no se modificó.


## Aprobacion - 9 de diciembre de 2026

El usuario aprobo el tablero con el mapa municipal interactivo. Se promovio a `tableros/aprobados/sociales/seguridad/seguridad.html`; la version anterior, la copia revisada y los recursos quedan en `archivo_versiones/seguridad/2026-12-09-aprobacion-kit/`. El generador admite escribir en la ruta aprobada y ajusta alli las rutas relativas de recursos. Los datos embebidos conservan su huella original.
