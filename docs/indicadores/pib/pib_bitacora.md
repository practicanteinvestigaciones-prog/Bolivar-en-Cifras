# Producto interno bruto

## Lecturas para público general y estabilidad

Se redujo el tamaño del resumen y se simplificó su texto en las dos pestañas. La tarjeta **Peso en el Caribe** muestra el puesto de Bolívar entre las ocho economías del Caribe por PIB corriente.

La estabilidad usa la desviación estándar muestral de tres tasas anuales consecutivas de crecimiento real. La primera ventana del tablero es 2008–2010. El filtro indica el año de inicio de la ventana y, en los extremos, muestra el primer o último grupo de tres tasas completo. En **El Caribe**, al elegir 2005 se muestran las tasas de 2006 en las tarjetas y gráficos que dependen de crecimiento y la cifra de pobreza de 2018 en su tarjeta. El gráfico de composición conserva el valor agregado de 2005 y usa colores neutros cuando no hay tasas de ese año. Cada indicador identifica su corte.

La ficha municipal aparece en una columna a la izquierda del mapa en escritorio. En pantallas estrechas queda alineada a la izquierda debajo del mapa. Se actualiza con el puntero, el toque, el buscador y el ranking. Indica monto, participación, puesto y cambio frente al año anterior. En el corte inicial muestra la mediana municipal como referencia.

En **El Caribe**, el pie de «¿Qué actividades crecieron más?» identifica el Cuadro 2 del DANE y explica que se ordenan las tasas publicadas por actividad. La definición del gráfico recoge la fórmula.

## Cobertura de pobreza y consulta municipal

En **Bolívar en contexto**, el gráfico de producción y pobreza muestra 2018 cuando el filtro selecciona un año anterior. Ambos indicadores del gráfico corresponden al mismo año. El mapa y la tarjeta de Cartagena muestran 2011 para años anteriores y 2024 provisional al seleccionar 2025. Los subtítulos indican el corte mostrado y el año elegido cuando difieren. Los pies indican desde cuándo hay datos.

El mapa concentra el valor agregado, la participación y el ranking en un solo panel. Pasar el cursor muestra el monto, porcentaje del total y puesto entre los 46 municipios. El clic, el toque, el buscador y las primeras nueve filas del ranking permiten fijar el municipio. Chromium verificó los cortes y la selección a 1440, 1024, 850 y 393 px.

Se recalcularon las 1.920 tasas departamentales del ranking de actividades dividiendo el nivel en volumen por el del año anterior, restando 1 y multiplicando por 100. Los resultados coincidieron con las columnas publicadas del Cuadro 2 a la precisión de los datos. El tablero usa las tasas publicadas y las ordena por departamento y año. [Anexo del DANE por actividad económica](https://www.dane.gov.co/files/operaciones/PIB/anex-PIBDep-Activecono-2025pr.xlsx)

## Cotejo de datos y filtros del 1 de diciembre de 2026

Se descargaron nuevamente los siete anexos oficiales y se cotejaron **6.811 valores del HTML**. Coincidieron las 6.511 cifras del [informe de la entrega](informe-verificacion.md) y las 300 tasas de Bolívar por rama, valor agregado, impuestos y PIB contenidas en el bloque `tasasSector`. Se comparó cada serie a la precisión del informe y las tasas adicionales a 0,01 puntos porcentuales. El JSON y los 46 polígonos del HTML coinciden con los insumos. [PIB departamental y valor agregado municipal](https://www.dane.gov.co/index.php/estadisticas-por-tema/cuentas-nacionales/cuentas-nacionales-departamentales) · [Pobreza multidimensional](https://www.dane.gov.co/index.php/estadisticas-por-tema/pobreza-y-condiciones-de-vida/pobreza-multidimensional) · [ITAED, segundo trimestre de 2026](https://www.dane.gov.co/files/operaciones/ITAED/bol-ITAED-IItrim2026.pdf)

El año se comparte entre pestañas. En **Bolívar en contexto** aparece en el resumen y en las cifras clave. Las series históricas marcan el año y permiten seleccionarlo desde un punto. La ficha, el mapa y el ranking municipal distinguen el año elegido del último corte disponible (2024 provisional). La pobreza departamental empieza en 2018 y el valor agregado municipal en 2011. El seguimiento trimestral de **El Caribe** identifica su propio corte, 2026-II. Al elegir 2019, la tarjeta del índice indica que es el año base.

Se centraron los filtros y se alineó el restablecimiento arriba a la derecha. Se mantuvieron los gráficos en dos columnas en escritorio y una en celular, con un pie de fuentes por pestaña. El índice de secciones mueve también el foco para navegar con el teclado. El gráfico de producción y pobreza describe la comparación entre territorios.

En Chromium se recorrieron los 21 años en ambas pestañas, los ocho departamentos y las 12 actividades. Se comprobó la selección de año, departamento y actividad desde gráficos, la consulta por municipio sin tilde, la actualización de su ficha, el botón de restablecimiento y los avisos de cobertura. Se recorrieron las vistas a 1440, 1024, 850 y 393 px y se comprobó que la descarga conserva el CSV entregado de 6.188 filas.

Tras revisar la vista de evolución municipal, el usuario pidió retirar el botón y la gráfica. En **Bolívar en contexto**, el selector de año quedó alineado a la izquierda. Se comprobó el filtro, el buscador municipal y el ranking anual en Chromium a 1440, 1024, 850 y 393 px.

El ranking de actividades lee las tasas anuales en volumen del departamento y año elegidos y las ordena de mayor a menor. Se cotejaron las 1.920 tasas departamentales con las columnas de crecimiento del Cuadro 2. [Anexo del DANE por actividad económica](https://www.dane.gov.co/files/operaciones/PIB/anex-PIBDep-Activecono-2025pr.xlsx)

## Revisión integrada el 1 de diciembre de 2026

El [tablero aprobado](../../../tableros/aprobados/economicos/pib/pib.html#panorama) incorpora la versión 5 de la entrega. Sus pestañas **El Caribe** y **Bolívar en contexto** incluyen un índice por secciones, resúmenes según los filtros y comparaciones con Colombia y la mediana del Caribe. Se incorporaron el ranking anual por actividad, el seguimiento trimestral (ITAED), la pobreza multidimensional y el botón de descarga CSV de la versión entregada. La portada sigue enlazando el tablero desde sus tres accesos.

El compilador lee `datos-tablero.json` y `municipios-bolivar.geojson` de [insumos/PIB](../../../datos/datos_procesados/pib/tablero_pib/). Allí están también el CSV y el XLSX de consulta junto a los CSV utilizados por la versión anterior. El importador de anexos del 26 de noviembre genera los CSV de esa revisión histórica. La [guía del paquete](LEEME.md) describe cómo actualizar las series del JSON y el [registro de cambios](registro-de-cambios.md) documenta las cinco versiones. Las cuatro anteriores se conservan en [versiones-anteriores](../../../archivo_versiones/pib/).

Se reprodujeron las nueve huellas de las 6.511 cifras de origen del [informe de la entrega](informe-verificacion.md). El JSON y la geometría incrustados coinciden con los archivos suministrados. En Chromium, a 1440, 1024, 850 y 393 px, se comprobaron las dos pestañas, el índice, los filtros, el restablecimiento y la consulta de Cartagena en el mapa. El CSV descargado coincidió byte por byte con el archivo de la entrega.

## Integración del 30 de noviembre de 2026

El usuario aprobó la incorporación a Económicos. El [tablero aprobado](../../../tableros/aprobados/economicos/pib/pib.html#panorama) se genera con el compilador del PIB y se abre desde el menú, la vista general de Económicos y las tarjetas de Inicio. La portada muestra el PIB corriente de Bolívar de 2025 preliminar, en miles de millones de pesos. Se retiró del tablero el rótulo de prototipo.

El bloque de datos coincide con el HTML de revisión. En Chromium se verificaron los tres accesos, el regreso a Inicio, las dos pestañas, los filtros y la consulta de Cartagena en el mapa, a 1440, 1024, 850 y 393 píxeles.

## Revisión de Panorama general · 26 de noviembre de 2026

- El indicador **Producto interno bruto** y su serie histórica usan precios corrientes. La tarjeta **PIB per cápita** equivale al PIB por habitante y se expresa en pesos corrientes por persona. Los montos de PIB y valor agregado se muestran en miles de millones de pesos en ambas pestañas. Los subtítulos y las definiciones indican la base de precios. [Anexo de PIB total por departamentos](https://www.dane.gov.co/files/operaciones/PIB/anex-PIBDep-TotalDep-2025pr.xlsx)
- Las dos tarjetas de crecimiento agregado de Panorama general se reemplazaron por una tasa de crecimiento por actividad para el departamento seleccionado. El gráfico compara la misma rama en Bolívar y Colombia con las variaciones anuales en volumen del Cuadro 2. **Crecimiento en el Caribe** conserva la comparación del PIB total en volumen de los ocho departamentos. [Anexo de resultados por actividad económica](https://www.dane.gov.co/files/operaciones/PIB/anex-PIBDep-Activecono-2025pr.xlsx)
- El mapa reemplaza la serie histórica del PIB por habitante. Usa el **valor agregado municipal a precios corrientes**, la medida publicada por el DANE para los 46 municipios de Bolívar. El corte municipal más reciente es 2024 provisional y se muestra con ese rótulo al consultar 2025. La serie municipal comienza en 2011. [Anexo de valor agregado por municipio](https://www.dane.gov.co/files/operaciones/PIB/anex-PIBDep-ValorAgreMuni-2011-2024p.xlsx)

El importador extrae 189 valores de PIB corriente, 2.160 tasas por actividad y 644 valores municipales. Los controles fueron 66.546,95 miles de millones de pesos de PIB corriente para Bolívar en 2025 preliminar, −1,31 % y 1,87 % de crecimiento manufacturero en Bolívar y Colombia para ese mismo año, y 35.578,72 miles de millones de pesos de valor agregado para Cartagena en 2024 provisional.

En Chromium se probaron las dos pestañas a 1440, 1024, 850 y 393 píxeles. Se verificaron los ocho departamentos del Caribe, las dos series del gráfico por actividad, el año municipal 2024 al consultar 2025, el buscador de municipios por teclado, la ausencia de datos municipales antes de 2011, las definiciones, el restablecimiento y la consistencia de unidades.

Para reproducir los CSV de esta revisión, guarda juntos los tres anexos y ejecuta el importador desde `sitio`.

```powershell
python codigo/pib/importar_anexos_pib.py ruta_a_los_anexos
```

## Versión inicial del 26 de noviembre de 2026

El tablero pertenece a **Económicos**. El [copia archivada del HTML recibido](../../../archivo_versiones/entregas_aprobadas/pib/pib.html) usa la cabecera común y los estilos de Demografía. **Panorama general** compara los departamentos del Caribe y usa el crecimiento de Colombia como referencia. **Actividades económicas** se concentra en Bolívar y permite recorrer las 12 ramas. Las dos pestañas comparten el año y abren en 2025 preliminar. La actividad inicial es manufactura.

El [inventario del Power BI de 2025](https://drive.google.com/file/d/1XYUSvo0i8KGsUWrSPPoqNCAEtDeDWRh5/view) registra una página PIB con filtros de año, departamento y actividad, tarjetas de PIB y PIB por habitante, una serie de PIB y crecimiento y un gráfico de crecimiento por actividad. El prototipo retoma esos indicadores y añade comparaciones de crecimiento en el Caribe y series de valor agregado por actividad.

La captura de la página PIB compartida el 26 de noviembre confirma los cuatro indicadores. Con Bolívar y manufactura seleccionados, el Power BI muestra 2018–2024 y representa el crecimiento sectorial con una cascada. El prototipo muestra las tasas sectoriales año a año y las ubica en Actividades económicas. El nivel real de 2018 coincide al redondear a un decimal, con 30.804,1 miles de millones de pesos. Para 2024, la captura muestra 35,91 billones de pesos de PIB real y $ 27.018.869 por habitante. Los CSV del prototipo muestran 35,73 billones y $ 27.698.967. La captura no identifica la fecha de corte de los datos del Power BI.

## Datos y metodología

- Se usaron las seis [tablas procesadas del proyecto en Drive](https://drive.google.com/drive/folders/1JIj_pe0SoIUOEQr5AzmGorXk3FufbBm9). Las copias locales conservan encabezados, decimales y códigos territoriales. `pib_bolivar.csv` contiene niveles reales y `tasa_crecimiento.csv` contiene tasas. `per_capita.csv` contiene niveles nominales por habitante. Las otras tres tablas aportan niveles sectoriales, tasas y etiquetas.
- El PIB real y el valor agregado real se muestran en billones de pesos, tras dividir los miles de millones de la base entre mil. Las cifras son volúmenes encadenados con referencia 2015. Los niveles se muestran por separado porque los volúmenes encadenados carecen de aditividad fuera del año de referencia. El PIB por habitante se muestra en pesos corrientes y la serie histórica del gráfico se expresa en millones de pesos por persona. [DANE, metodología del PIB departamental](https://www.dane.gov.co/files/operaciones/PIB/departamental/DSO-PIB-DEP-MET-001-V8.pdf)
- La serie abarca de 2005 a 2025. Las tasas comienzan en 2006. Para 2024 se indica provisional y para 2025 preliminar, según la publicación del 3 de julio de 2026. La cobertura de los filtros corresponde al nivel departamental. [DANE, boletín técnico 2025 preliminar](https://www.dane.gov.co/files/operaciones/PIB/bol-PIBDep-2025pr.pdf)

## Controles

El compilador verifica la cobertura por año y territorio, recalcula las tasas anuales de PIB para cotejarlas con el CSV y concilia los totales de los archivos de actividades con los de Bolívar. Para 2025, los controles de Bolívar son 36,46 billones de pesos de PIB real, 2,04 % de crecimiento y $ 29.691.467 por habitante. El 2,04 % departamental y el 2,57 % nacional corresponden a 2,0 % y 2,6 % al redondear como el boletín del DANE.

Se probaron las dos pestañas en Chromium a 1440, 1024, 850 y 393 píxeles. Se comprobó el estado inicial, el cambio de territorio, año y actividad, el primer año sin tasa, el restablecimiento, la selección desde los gráficos, la ayuda con cursor, teclado y toque y el ancho de la página en ambas vistas.

Para regenerar el tablero aprobado desde la raíz de `sitio`:

```powershell
python codigo/pib/kit/build_pib.py
```
## Approval of the BEC kit

The user approved the kit version on 2026-12-07. The approved folder contains only `tableros/aprobados/economicos/pib/pib.html`. Its builder and inputs are in `codigo/pib/kit/`, its template is in `plantillas/pib/kit/`, and runtime assets are in `recursos/tableros/pib_kit/`. The previous approved HTML is preserved at `archivo_versiones/pib/2026-12-07-pib-aprobado-antes-kit.html`. Data and CSV match the previous version. The review copy was retired from `tableros/para_revision/` and moved to the historical archive.