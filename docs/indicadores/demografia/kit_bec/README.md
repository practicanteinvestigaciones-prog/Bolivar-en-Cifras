# Demografia | Kit BEC aprobado

La copia Kit BEC fue aprobada el 8 de diciembre de 2026 y ocupa `sitio/tableros/aprobados/sociales/demografia/poblacion.html`. La version aprobada anterior y la revision final se conservan en `sitio/archivo_versiones/demografia/2026-12-08-aprobacion-kit/`.

El generador parte de la fuente original archivada, no del HTML que produce, y escribe directamente el destino aprobado.

## Archivos

- HTML aprobado: `sitio/tableros/aprobados/sociales/demografia/poblacion.html`.
- Generador de la copia: `sitio/codigo/demografia/kit/build_demografia_kit.py`.
- Datos y procedencia: `sitio/codigo/demografia/kit/datos.json` y `procedencia.json`.
- Recursos locales: `sitio/recursos/tableros/demografia_kit/` (kit BEC, tipografías, paisaje y licencia).
- Verificador y capturas: `sitio/pruebas/tableros/demografia_kit/`.

Para regenerar la copia, desde `sitio/` ejecuta:

```powershell
.\.venv\Scripts\python.exe codigo\demografia\kit\build_demografia_kit.py
```

El generador incorpora la cabecera vigente de `Bolivar-en-Cifras.html.html`, adapta sus rutas relativas y deja la marca solo en esa cabecera. La hoja de estilos de Demografía y los estilos BEC quedan encapsulados dentro de `.tablero-bec`. IBM Plex Sans, ECharts y el paisaje se cargan desde archivos locales.

## Verificación

Desde `sitio/`, ejecuta:

```powershell
.\.venv\Scripts\python.exe pruebas\tableros\demografia_kit\verificar_kit.py
```

La comprobación usa Chromium a 1440 × 1000 y 390 × 844, movimiento reducido y movimiento normal. Revisa el desbordamiento de página, marca única, tipografía, filtros, restablecimiento, pestañas, navegación por teclado, paisaje animado con parallax, recursos y errores de consola. Los resultados están en `sitio/pruebas/tableros/demografia_kit/verificacion.json`; las capturas son `demografia-1440.png` y `demografia-390.png`.

El SHA-256 del JSON incrustado coincide con el tablero aprobado: `2de98ad3a5998f918e1b781d12654f18ea0ba6d9fa3e6215fbadfd8424582db7`.

## Estado

Aprobado por el usuario el 8 de diciembre de 2026. La version anterior se conserva en `archivo_versiones/demografia/2026-12-08-aprobacion-kit/fuentes_originales/`; la copia aprobada final se conserva en `revision_aprobada/`. Los datos, formulas, metodologia y fuentes conservan su procedencia. Las observaciones estadisticas conocidas quedan en [`observaciones_estadisticas.md`](observaciones_estadisticas.md).

## Presentación revisada · 8 de diciembre de 2026

### Corrección posterior: composición completa del kit

El usuario señaló que la primera revisión conservaba la composición del tablero antiguo. Se rehízo el marco usando como referencia visual Mercado laboral y Comercio exterior aprobados: portada a todo el ancho antes del contenido, sin «Bolívar» debajo del título; marco máximo de 1440 px con lateral de 210 px desde 1100 px; navegación horizontal bajo la portada en móvil; CSV sobre Restablecer al extremo derecho del contenedor de filtros; pestañas y controles pill naranjas; tarjetas compactas y paneles sin borde con los radios, rellenos y tipografía de los aprobados.

Las tarjetas conservan sus cinco indicadores de población y cuatro de registros vitales. Muestran periodo/unidad y cambio resumido; la lectura extensa y el cambio completo siguen disponibles en la ayuda accesible del indicador. Se utiliza azul institucional para la serie primaria y la escala municipal; naranja para la segunda serie, con los azules del kit en la matriz de causas. Se conservaron las lecturas dinámicas incorporadas antes de esta corrección.

Implementación reproducible en `composicion.css` y `tarjetas.js` junto al generador. La decisión se registró en la guía, prompt, tokens y plantilla del **kit 1.7**, regenerado con `construir_kit.py`. La copia anterior está en `archivo_versiones/demografia/2026-12-08-antes-composicion-kit/`.

`auditar_presentacion.py` ahora compara estilos efectivos de tarjetas y paneles con Mercado laboral aprobado, además de comprobar portada, lateral, disposición de acciones y lecturas bajo filtros. La comparación de tipografía, tamaños, pesos, radios, bordes y rellenos comunes pasó. Se revisaron las capturas de escritorio y móvil. La copia conserva su estado de revisión.

### Primera revisión de las lecturas

Se añadieron recuadros visibles de **Dato clave** a los seis paneles principales: pirámide poblacional, indicadores municipales, serie de registros vitales, mapa de registros vitales, pirámide de mortalidad y causas por edad. Reutilizan las lecturas y funciones estadísticas existentes. Los mapas explican el indicador, periodo y sexo activos y muestran el municipio elegido o el mayor valor observado, contemplando empates. La serie conserva la advertencia de corte parcial y no calcula cambios frente a periodos no comparables.

Las lecturas cambian al seleccionar filtros e indicadores; la pirámide conserva su interpretación durante la reproducción y la comparación de años. Los resúmenes usan `role="status"` y `aria-live="polite"`. Se mantiene la matriz de causas como visualización principal de su panel.

Se uniformaron títulos, cifras y tipografía con el kit, se compactaron las tarjetas en móvil y se corrigió el desbordamiento que provocaban las ayudas de los paneles a 320 px. El generador incorpora `presentacion.js` y `presentacion.css` de su misma carpeta. No se introdujeron reglas compartidas nuevas ni se cambió el kit general.

Verificación: `verificar_kit.py` comprueba filtros, CSV, navegación, ayudas por teclado, movimiento reducido y normal, y la integridad del JSON y del aprobado. La espera del cambio de movimiento ahora comprueba el estado efectivo de los gráficos, en lugar de asumir que termina en 40 ms. `auditar_presentacion.py` verifica las lecturas en ambas secciones a 1440, 390 y 320 px, reduciendo y ampliando la ventana, y su actualización con Cartagena, mujeres, 2025 y cambios de indicador. Ambos verificadores terminaron sin errores de navegador. Se inspeccionaron visualmente las capturas móviles de Población y Registros vitales.

Evidencia: `pruebas/tableros/demografia_kit/presentacion_20261208.json`, `presentacion_poblacion_1440.png`, `presentacion_poblacion_390.png`, `presentacion_vitales_1440.png` y `presentacion_vitales_390.png`. La copia y el generador anteriores se conservaron en `archivo_versiones/demografia/2026-12-08-antes-presentacion/`; `huellas.json` registra el aprobado protegido. El JSON conserva SHA-256 `2de98ad3a5998f918e1b781d12654f18ea0ba6d9fa3e6215fbadfd8424582db7`.


## Revisión del 7 de diciembre de 2026

Se leyeron los README de sitio, tableros, revisión, código, plantillas y recursos, la arquitectura, la guía del kit, sus tokens y el prompt vigente. Se revisaron el generador, la plantilla recuperada, la copia aprobada, la copia de revisión y su verificador. Se conservaron los archivos anteriores en `sitio/archivo_versiones/demografia/2026-12-07-antes-ajuste-revision/`.

- Cabecera vigente con una sola marca y CSS del tablero aislado. Navegación lateral en escritorio y botones horizontales que se reorganizan en móvil.
- Filtros en un contenedor blanco, controles pill, CSV a la izquierda y restablecimiento a la derecha. En móvil se distribuyen sin cortes. Se redujeron alturas vacías de paneles y se aplicaron columnas 6/3/2 a las tarjetas existentes.
- Contadores de 900 ms, elevación de 250 ms, destello del resumen de 900 ms y gráficos con entrada de 1000 ms y actualización de 700 ms. La preferencia de movimiento reducido también se aplica al cambiarla con la página abierta.
- Se repararon textos mal codificados en el generador. Las ayudas conservan las definiciones; gráficos y matriz ofrecen consulta mediante teclado y toque. Escape cierra la ficha anual y devuelve el foco al año. Se evita que un tooltip antiguo desborde la página después de reducir la ventana.

### Alcance del CSV

Población exporta el año mostrado en la pirámide y, si se selecciona, su año de comparación; respeta municipio y sexo. Ya no exporta todos los años sin relación con la selección. Los indicadores municipales conservan los 46 municipios porque el mapa sigue mostrándolos aunque uno esté destacado. Los resúmenes usan el año activo.

Registros vitales conserva todos los años de la serie histórica, más el detalle del año activo en mapas, mortalidad y causas. Las causas incluyen su código original y todos los registros disponibles, sin limitarse a las filas visibles. La ayuda del icono explica el alcance; la descarga usa UTF-8 con BOM y columnas de territorio, periodo, dimensiones, indicador, valor, unidad y clasificación.

### Resultados

Chromium a 1440 × 1000 y 390 × 844: marca única, ausencia de desbordamiento, filtros, restablecimiento, teclado, Escape, CSV, fuentes locales y consola sin errores. Se probó también reducir y ampliar la ventana con gráficos ya creados, y cambiar la preferencia de movimiento. CSV inicial: 277 registros de población (42 por edad/sexo, 230 de mapas y 5 resúmenes) y 1073 de registros vitales. Se comprobó además Cartagena, mujeres, año 2025 y comparación 2024.

Las capturas `poblacion-1440.png`, `poblacion-390.png`, `demografia-1440.png` y `demografia-390.png`, junto con `verificacion.json`, están en la carpeta del verificador. Las 16 pruebas generales del sitio pasaron usando `--basetemp .pytest_cache/demografia_revision_20261207`; el temporal predeterminado de Windows devolvió acceso denegado.

Estos cambios aplican reglas ya documentadas del kit; no introducen nuevas reglas compartidas ni requieren regenerarlo. Los datos incrustados y el HTML aprobado conservan sus huellas. Las observaciones sobre Friz y el corte preliminar de 2025 siguen pendientes y se documentan aparte.

### Ajuste de navegacion en Demografia

A solicitud del usuario, la copia de revision omite el contenedor lateral "En este tablero" y usa el ancho disponible del marco hasta 1440 px. Es una variante exclusiva de Demografia; no cambia la plantilla general ni la navegacion de los demas tableros. El generador y `composicion.css` reflejan esta composicion. Se conservan la cabecera, los filtros, los graficos, el contenido y los datos.

### Definiciones visibles y reproduccion de la piramide | 8 dic 2026

Todos los elementos visibles rotulados Dato clave, incluidos los recuadros, tooltips de graficos, mapas y celdas de la matriz, muestran unicamente la definicion formal de la medida o visualizacion. Los tooltips ya no agregan periodo, valor, interpretacion ni fuente. Las lecturas que cambian con el periodo, sexo, municipio o seleccion permanecen disponibles en las descripciones accesibles de los graficos; no se muestran como hallazgos en esos recuadros. En mapas, la definicion sigue el indicador elegido. Para la serie de registros vitales se conservan las definiciones de nacimientos y defunciones.

La reproduccion de la piramide poblacional usa intervalos de 1450 ms y transiciones de 1150 ms con curva cubicInOut para que el cambio de un ano a otro se perciba. La actualizacion conserva las series del grafico para interpolar los valores. El control cambia de Reproducir a Pausar durante la secuencia. Respeta la preferencia de movimiento reducido en el resto de la interfaz; al pulsar Reproducir, la animacion solicitada se ejecuta aunque esa preferencia este activa. El reproductor fue abierto en Chromium: avanzaron los anos y cambiaron los valores de la piramide sin errores de JavaScript.

El ajuste esta en `presentacion.js` y `build_demografia_kit.py`; queda registrado en kit 1.8. La huella de datos sigue siendo `2de98ad3a5998f918e1b781d12654f18ea0ba6d9fa3e6215fbadfd8424582db7`.
