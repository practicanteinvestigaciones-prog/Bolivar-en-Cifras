# Memoria de contexto — Bolívar en cifras

Actualizado: 10 de diciembre de 2026

## Recuperación de fuentes: 10 de diciembre de 2026

Actualización que sustituye los faltantes SINEB/EVA de las notas anteriores: 80 archivos verificados por tamaño, MD5 de Drive y SHA256 local; Educación y Costo de vida reproducen 19 tablas adicionales, para 35 de siete procesos. Suite Windows: 36 passed, dos avisos pandas. Originales existentes, referencias y aprobados intactos. Informe: `docs/datos/localizacion_fuentes_2026-12-10.md`.

Se localizaron 16 módulos GEIH 2022–2025 (8,43 GB), aún sin descargar. Factor departamental 2025 local y verificado; factores 2022–2024 no localizados en las carpetas inspeccionadas. Comercio aprobado corta en julio de 2026: extractos mensuales localizados permiten plantear recuperación y conciliación FOB–FOB; no afirmar equivalencia desde los DTA acumulados incompletos. Continúan Seguridad, etapa 4 de constructores, etapa 5 publicable y etapa 6 automatización. Catálogo: `docs/datos/fuentes_pendientes_2026-12-10.json`.

## Estado vigente del repositorio: 10 de diciembre de 2026

Etapa 3 autorizada en la continuación del plan: commit base `f8b672c` subido a `YB`, con módulos de procesamiento activos y PIB aislado. Se extendió la adaptación a los 24 módulos de descarga/transformación y se retiraron las rutas personales del validador GEIH y el prototipo histórico de Comercio exterior. Las salidas van a `.trabajo_datos/` o una carpeta externa configurada; los originales y aprobados se conservan. Se reprodujeron 16 tablas de cinco indicadores. Educación/SINEB, Inflación/agro y los módulos GEIH completos siguen con faltantes; no afirmar que se cerró toda la reproducción desde fuentes. Alcance y evidencia: `docs/procesamiento.md` y `docs/procesamiento_etapa3.json`. Salud y Competitividad siguen pendientes de adaptación de constructores en la etapa 4.

Etapas 1 y 2 autorizadas por el usuario, con commits en la rama `YB`: la base quedó en `7788804` y se subió a `origin/YB`. El mapa de la etapa 2 está en `docs/mapa-de-dependencias.md`, con catálogo y verificación JSON. Registra 11 aprobados y Construcción, 168 rutas locales disponibles, los bloqueos de los constructores archivados de Salud y Competitividad, las dependencias entre tableros y los módulos del procesamiento heredado. El verificador no ejecuta constructores ni valida cifras. La suite incorpora tres pruebas de inventario y pasa a 22 casos.

Esta actualización sustituye los estados pendientes descritos en las notas anteriores. Hay 11 tableros aprobados: Demografía, Mercado laboral, Seguridad, Salud, Educación, Pobreza y condiciones de vida, PIB, Costo de vida, Finanzas públicas, Competitividad y Comercio exterior. Solo Construcción permanece en revisión.

Por instrucción del usuario, la portada se trasladó a `pagina principal/Bolivar-en-Cifras.html.html`, dentro del repositorio. Los enlaces activos y los generadores utilizan esa ubicación, definida en `src/bolivar_en_cifras/rutas.py`. Los históricos y las fuentes originales se conservaron. Se declararon e instalaron las dependencias de procesamiento y Excel con `uv`; los pasos están en el README.

La suite general pasa 19 pruebas, incluyendo navegación entre la portada y los 11 tableros a 390/1440 px. Se comprobó por separado que el cambio de rutas conserva los scripts y los datos embebidos de los aprobados. Los scripts heredados del procesamiento original de Drive todavía requieren una adaptación integral de sus módulos auxiliares y rutas; no confundirlos con los generadores actuales de tableros.

## Instrucciones del usuario — 8 de diciembre de 2026

- Mercado laboral fue promovido con el kit BEC a `tableros/aprobados/sociales/mercado_laboral/mercado_laboral_v3.html` el 8 de diciembre de 2026. La v3c y la versión aprobada anterior están archivadas.
- Comercio exterior fue aprobado con kit y balanza FOB−FOB en `tableros/aprobados/comercio_exterior/comercio_exterior/comercio_exterior.html` el 8 de diciembre de 2026. Su revisión y versión anterior están archivadas.
- Costo de vida fue aprobado con kit BEC en `tableros/aprobados/economicos/costo_de_vida/costo_de_vida.html` el 8 de diciembre de 2026. La v7 original, su código, las fuentes y la revisión aprobada están en `archivo_versiones/costo_de_vida/2026-12-08-aprobacion-kit/`.
- Evidencia reproducible de la revisión: `pruebas/tableros/comercio_exterior/revision_20261208/`; scripts `auditar_revision.py`, `auditar_fuentes_crudas.py` y `verificar_interacciones.py` junto al verificador existente. La copia anterior está en `archivo_versiones/comercio_exterior/2026-12-08-antes-revision-completa/`.

## Recuperación de plantillas — 7 de diciembre de 2026

- En la revisión se detectó que faltaba toda la carpeta `plantillas/`; las pruebas terminaban con 10 casos aprobados y 6 errores por ese motivo. El usuario pidió recuperarla.
- Se reconstruyeron `base.html`, `inicio.html` y `ficha.html` desde la demo conservada en `dist/` y se extrajeron las cinco plantillas de tableros aprobados desde sus HTML actuales. Procedencia, límites y huellas en `plantillas/README.md` y `plantillas/recuperacion.json`.
- La suite vuelve a pasar: **16 passed**, incluida navegación en Chromium a 360 y 1280 px. Para evitar un conflicto de permisos en la carpeta temporal preexistente de pytest, se utilizó `--basetemp` con una ruta temporal nueva.
- Los cinco builders se verificaron con salidas temporales. Reproducen el contenido aprobado salvo la cabecera, que se toma de la portada actual y tiene diferencias de fragmentos de navegación. No se sustituyeron los HTML aprobados; sus hashes siguen intactos.
- La bitácora de Costo de vida contiene una revisión posterior a las notas antiguas de esta memoria: 3 de diciembre de 2026. El kit visual conserva una referencia del 4 de diciembre. Antes de continuar con diseño, consultar esos archivos además de los antecedentes de abajo.

## Forma de trabajo y decisiones

- Última corrección de marca: el usuario pidió trasladar el conjunto Bolívar en Cifras con barras, que estaba sobre el título del indicador, a la cabecera común, sustituyendo la marca anterior. Se actualizó la portada raíz `Bolivar-en-Cifras.html.html`, la copia PIB en revisión y el kit v1.1 (plantilla, fuente editable, recursos de marca, guía, tokens y prompt). La marca debe aparecer una sola vez en la cabecera; nunca encima del título del indicador. La navegación se conserva. La portada anterior está archivada en `archivo_versiones/portada/2026-12-07-antes-de-marca-kit.html`. Los HTML aprobados no se sustituyeron. El kit ahora se reconstruye con recursos locales mediante `construir_kit.py`, sin depender del archivo de auditoría ausente ni descargar recursos.

- Últimas correcciones del PIB: mensajes flotantes más pequeños con el diseño Dato clave y sin el rótulo “Lectura del dato”. El usuario indicó que las animaciones no se apreciaban; ahora gráficos y contadores se activan al entrar en pantalla. Tiempos de la adaptación: entrada gráfica 1800 ms, contador 1600 ms, actualización 1100 ms, revelado 1000 ms, destello 1400 ms. Se conserva la preferencia de movimiento reducido y el kit original queda intacto. Se verificó movimiento real con tres fotogramas distintos y los flotantes a 1440/390; informe adicional en `pruebas/tableros/pib/verificacion_movimiento_flotantes.json`.

- Ajuste posterior del mismo día: el usuario corrigió la ubicación de las acciones. CSV y restablecer van juntos a la derecha y más pequeños (32 px); Departamento, Año y Actividad deben permanecer en una misma fila, también en móvil. Esta indicación sustituye la ubicación anterior de CSV a la izquierda. Implementado en la copia `pib_kit`.

- Correcciones posteriores del PIB con kit, solicitadas el 7 de diciembre y ejecutadas por un subagente con contexto independiente: conservar exactamente la cabecera de la portada (Inicio, Sociales, Económicos y Comercio exterior), aislando los estilos del kit; filtros en un contenedor con icono CSV a la izquierda y restablecer a la derecha; título PRODUCTO INTERNO BRUTO sin departamento/fuente debajo; retirar el enlace redundante de Inicio y la sección Consultar las cifras. Las ayudas de cada dato incluyen identificación, descripción e interpretación y alternativa con teclado/toque en ambas vistas; las fuentes siguen al final. La ubicación de entrega permanece en `tableros/para_revision/pib_kit/`. Se comprobó por separado igualdad de estilos y geometría de cabecera a 1440/390 px, además de las huellas originales de portada y PIB aprobado. La propuesta conserva su estado de revisión.

- El 7 de diciembre el usuario aprobó el PIB con el kit y pidió sustituir el tablero aprobado. La carpeta aprobada `tableros/aprobados/economicos/pib/` contiene solo `pib.html`; constructor, plantilla y recursos están en `codigo/`, `plantillas/` y `recursos/` según sus README. La versión aprobada anterior se conserva en `archivo_versiones/pib/2026-12-07-pib-aprobado-antes-kit.html`; la propuesta se archivó en `archivo_versiones/pib/pib_kit_revision_retirado_2026-12-07/` y se retiró su ZIP de revisión. `pruebas/tableros/pib/verificar_kit.py` comprueba la versión promovida frente al archivo histórico, los datos y el kit, y verifica ambas vistas a 1440/390 px, teclado, mapa, descarga y movimiento reducido.

- Mantener los tableros aprobados separados de los tableros que siguen en revisión. No clasificar ni enlazar como aprobado un tablero hasta recibir aprobación explícita.
- Finanzas públicas sigue en revisión. Costo de vida ya está aprobado e integrado en la navegación de Económicos.
- Para estandarizar tableros, usar como referencia visual y funcional el tablero aprobado de Producto Interno Bruto (PIB): título, distribución y orden de filtros, definiciones, ubicación de fuentes y periodo/corte, ayudas accesibles y adaptación a móvil.
- No decidir por cuenta propia cambios de clasificación, aprobación o contenido económico. Si una decisión de alcance no se desprende de lo ya acordado, consultar al usuario.
- El usuario autorizó delegar tareas en subagentes cuando ayude a acelerar el trabajo.

## Organización del proyecto

- Proyecto local: carpeta `Bolivar en cifras/sitio`.
- Se está organizando una estructura para entrega web: tableros aprobados, tableros para revisión, datos crudos y procesados, código, recursos, plantillas, pruebas y archivo de versiones anteriores.
- En `datos` deben permanecer los datos crudos y procesados; los tableros van en sus carpetas de aprobados o revisión.
- El usuario indicó que no quiere una carpeta duplicada de “archivos entregas aprobadas”. Se pueden conservar Plantillas, Pruebas, Recursos y Archivo de versiones anteriores.
- Se había pedido inventariar y descargar archivos desde Drive, revisar las fuentes y que recursos como imágenes y enlaces correspondan a archivos locales. La copia íntegra del Drive no quedó confirmada como terminada.
- También está pendiente revisar todos los tableros aprobados cuando estén disponibles: filtros, años con datos, fuentes/enlaces, texto cortado y visualización. No afirmar que los doce tableros ya fueron auditados; previamente solo se informó una revisión de cinco, antes de que llegaran los restantes.

## Estado de Costo de vida

- Archivo vigente: `tableros/aprobados/economicos/costo_de_vida/costo_de_vida.html`.
- Fuente v7 y bitácora: `archivo_versiones/costo_de_vida/2026-12-08-aprobacion-kit/fuentes_originales/v7_original/`.
- El usuario señaló que una estandarización anterior solo había cubierto la cabecera. Solicitó revisar el tablero completo siguiendo el PIB: fuentes, definiciones, filtros y ubicación de elementos.
- Se estandarizaron las tres vistas con kit BEC y se adaptó la ilustración de portada de Cultivos y ganado. La aprobación incluye las vistas de Inflación, Bazurto y Cultivos y ganado.
- No se cambiaron datos ni cálculos. La verificación recorre 234 selecciones, concilia las tres descargas CSV y revisa las tres vistas a cinco anchos (320, 390, 768, 1024 y 1440 px), con cero errores de navegador.
- Incidente reciente: el tablero dejó de cargar por una expresión regular literal de diacríticos en el helper de `slug`. Se corrigió usando escapes Unicode en el patrón (`/[\\u0300-\\u036f]/g`). Revisión posterior con Chromium: título y tablero visibles, sin errores de JavaScript; las tres vistas cargaron sus fuentes. Si se edita este HTML con PowerShell, conservar UTF-8 correctamente; evitar reescribir el archivo completo con codificación predeterminada.

## Otros antecedentes

- Tablero PIB: el usuario pidió comprobar cifras y filtros, mensajes cuando el año seleccionado precede a la cobertura disponible, resumen accesible y comprensible, mapa municipal con panel fijo a la izquierda, comparación/participación municipal y uso cauteloso de tasas de crecimiento. Extender a la vista Caribe cuando corresponda.
- Se solicitó una ficha de fuentes e interpretación por indicador aprobado: Demografía, Seguridad y PIB; Mercado laboral y Comercio exterior se dejaron pendientes hasta que existan/estén aprobados.
- En Demografía, las defunciones se describieron como datos del Cuadro 5 de Estadísticas Vitales del DANE, con causas agrupadas mediante OPS 6/67 basadas en CIE-10. Revisar la fuente y los cortes directamente antes de volver a afirmar periodos específicos.
- La portada del micrositio y sus enlaces a tableros fueron objeto de revisión; comprobar rutas locales al mover archivos y no asumir que toda la sincronización de Drive quedó completa.

## Próximo foco

Finanzas públicas sigue pendiente de revisión y aprobación. Para cualquier promoción futura, conservar la versión fuente, fijar la ruta aprobada y sus enlaces de navegación, actualizar los índices y registrar la huella junto con la verificación.
