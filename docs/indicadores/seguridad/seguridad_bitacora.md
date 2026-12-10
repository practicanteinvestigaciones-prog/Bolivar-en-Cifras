# Bitácora de Seguridad

23 de noviembre de 2026 · Encargo 11 · Bolívar en Cifras

## Aprobación e integración · 25 de noviembre de 2026

- El usuario aprobó [Seguridad](../../../tableros/aprobados/sociales/seguridad/seguridad.html) y confirmó conservar la escala del eje X y los grupos de edad de la Policía. La copia archivada del HTML de entrega está en [Versiones archivadas](../../../archivo_versiones/entregas_aprobadas/seguridad/seguridad.html); sus enlaces relativos se ajustaron al moverla. La versión integrada coincidía con la recibida fuera de la cabecera al momento de aprobarse.
- La [portada](../../../../Bolivar-en-Cifras.html.html) enlaza a Seguridad desde el menú Sociales, la vista general de Sociales y la tarjeta de Tableros disponibles. La tarjeta muestra los 390 homicidios registrados en Bolívar del 1 de enero al 31 de agosto de 2026. Se regeneró Demografía con la cabecera común actualizada y se verificó que su contenido fuera de la cabecera es idéntico.
- En Chromium a 1440 y 393 px se verificaron los tres accesos de la portada, los enlaces entre Seguridad y Demografía y el regreso a Inicio. Las pestañas de Seguridad mostraron los conteos de control de 2026: 390 homicidios, 4.366 hurtos y 354 extorsiones, con los cortes de cada delito.
- La revisión de fuentes confirmó que el archivo público de homicidio intencional de 2024 separa menores, adolescentes y adultos, y que el de delitos a nivel de registro de 2026 solo incluye edad agrupada. La descarga de 2025 quedó incompleta. El inventario del SIEDCO documenta una variable de edad y un estudio histórico de la Policía usó rangos más finos. Medicina Legal publica rangos quinquenales con municipio y sexo de la víctima, a partir de su propio registro forense. La decisión de cierre fue conservar la fuente y la agrupación de la Policía para las tres pestañas. [Homicidios 2024](https://www.policia.gov.co/contenido/homicidios-enero-octubre-2024) · [Archivos de la Policía](https://www.policia.gov.co/contenido/informacion-delitos-nivel-registro-ano-2020-2026) · [Inventario del SIEDCO](https://inventariosen.dane.gov.co/rraa/rraa/850/) · [Medicina Legal](https://www.datos.gov.co/d/vtub-3de2)

## Revisión de los gráficos · 25 de noviembre de 2026

- Se retiraron los desplegables de consulta del ranking, el perfil y el histórico. Al pasar el cursor o tocar una barra, el ranking muestra sus casos, el total de referencia y el porcentaje. El perfil muestra edad, género, casos y, cuando están seleccionados todos los géneros, la proporción dentro del grupo de edad. El histórico conserva su ficha mensual. Si ECharts no carga, las tablas aparecen directamente.
- La leyenda del mapa conserva «Los tonos más oscuros indican valores mayores.». Los cuatro paneles comparten una grilla de igual tamaño, con dos columnas en escritorio y una en celular.
- Se ordenaron de menor a mayor los grupos disponibles. En Homicidios, el CSV trae «De 0 a 14 años», «De 14 a 17 años» y «De 18 años y más». Para obtener intervalos de diez años hasta 90–99 y separar a los menores de 10 se requiere una fuente con edades individuales o con ese desglose.
- Chromium a 1440, 1024, 850 y 393 px. Se comprobó la igualdad de los paneles en las tres pestañas, la lectura de las barras con cursor y toque, el clic para filtrar en escritorio, la ficha histórica y la disponibilidad de las tablas sin ECharts. Los totales del Encargo 11 coinciden y el JSON incrustado conserva el SHA-256 `8efe4628…5706deb`.

## Orden de los filtros · 25 de noviembre de 2026

- **Cambio.** Yolvis recordó que los filtros siempre siguen el orden Municipio, Año, Género y luego los propios del tablero. La barra quedó en ese orden: Municipio, Año, Género y Tipo de arma o medio. Antes Año iba primero. La regla quedó en el estándar visual de `AGENTS.md`.
- **Verificaciones.** Se regeneró `seguridad.html` y se revisó a 1440 y 393 px. En celular, Municipio ocupa la primera fila, Año y Género la segunda y Tipo de arma o medio la tercera. Pasaron las 313 de 313 comprobaciones, el JSON incrustado no cambió (`8efe4628…`) y se regeneraron las capturas de escritorio y celular.

## Pestañas por delito e histórico anual · 25 de noviembre de 2026

Yolvis pidió estos cambios después de revisar el Power BI de Bolívar en Cifras 2025, que tiene una página por delito con los filtros Año, Mes y Municipio, total, tasa, histórico, género y tipo de arma.

- **Navegación.** Se retiró el filtro «Delito» con la opción «Todos». Homicidios, Hurtos y Extorsiones son ahora pestañas bajo SEGURIDAD, igual que en Demografía, con las direcciones `#homicidios`, `#hurtos` y `#extorsiones`. Homicidios abre por defecto. Año, municipio y género se comparten entre pestañas. El filtro de arma se reconstruye para cada delito y conserva el medio elegido si existe en el nuevo.
- **Contenido de cada pestaña.**
  - Tres tarjetas: total de casos, tasa por 100.000 habitantes con el nombre del delito, y arma o medio más frecuente, con la misma regla de antes.
  - Mapa por municipio junto a un **ranking por tipo de arma o medio** con casos y %. Los medios identificados van de mayor a menor. «No reportado» y «Sin dato» van al final, en gris. Pulsar una barra filtra por ese medio.
  - **Perfil de las víctimas** junto a un **histórico por año**.
- **Paneles retirados**, por decisión de Yolvis: «Casos por mes» con su año de comparación, «Calendario de casos» y «Detalle territorial».
- **Perfil sin «Sin dato».** No cuenta los registros con género o edad «Sin dato». Una nota indica cuántos se excluyen, y perfil más excluidos suman el total. La opción «Sin dato» salió del filtro Género. Casos excluidos en Extorsiones, de 2020 a 2026: 12, 10, 5, 21, 14, 49 y 74. En 2026 son 280 + 74 = 354.
- **Histórico 2020–2026.**
  - Respeta el municipio, el género y el arma. El año 2026 se marca con un rombo y la etiqueta «2026*», con el intervalo del corte.
  - Al pasar el cursor, enfocar o tocar un año se abre una ficha flotante con el total, el promedio mensual, el mes con más y con menos casos, los semestres, 12 minibarras mensuales y la comparación con el año anterior. Para 2026 se compara con el mismo tramo de 2025. Escape cierra la ficha.
  - El clic en un año cambia el filtro Año. En celular la ficha queda debajo de los botones de año.
- **Colores.** Solo se usan los colores que ya tenía el tablero. Yolvis pidió reutilizarlos, con lo que quedó aceptado el dorado `#a96313`.
- **Control del histórico.** Homicidios 2025 en Bolívar, de enero a diciembre: 55, 56, 47, 50, 56, 70, 66, 82, 71, 52, 62 y 57. Suman 724, con promedio de 60,3, máximo en agosto con 82 y mínimo en marzo con 47. Los semestres suman 334 y 390. En 2026 hubo 390 casos frente a 482 en el mismo tramo de 2025, una diferencia de −92 (−19,1 %).
- **Verificaciones.**
  - Chromium con Playwright a 1440, 1024, 850 y 393 px. Las 313 de 313 comprobaciones se ejecutaron sobre `seguridad.html` final.
  - Los controles de 2020–2026 coinciden en las tres pestañas. Las tasas de 2026 son 17,3, 193,9 y 15,7. Cartagena registra 191 homicidios en 2026, con tasa de 18,9.
  - El ranking y el perfil más los excluidos suman el total.
  - El clic en 2024 deja 699 casos en la tarjeta.
  - No hay desbordamiento horizontal y los contenedores de cada grilla son iguales.
  - Sin ECharts no hay errores.
  - El JSON incrustado no cambió (`8efe4628…`).
- **Hallazgos al cotejar el Power BI de 2025 con los CSV validados**, usando septiembre como muestra:
  - Las tarjetas de tasa del Power BI no corresponden a casos ÷ población × 100.000. Cartagena tiene 26 homicidios y una tasa mostrada de 0,43, cuando el cálculo da 2,6. En extorsiones de Bolívar muestra 0,12 frente a 0,7.
  - El histórico de septiembre coincide con los CSV hasta 2024. En 2025 difiere: hurtos en Cartagena 583 frente a 341, y extorsiones en Bolívar 16 frente a 67. Probablemente se usaron datos preliminares, pero esto no se ha verificado.
- **Pendientes.**
  - Aprobación formal de Yolvis.
  - Migrar Población a `comboboxMunicipal`.
  - Retirar `.claves-mapa` y `.limpiar` de `estilo_tableros.css`.
  - La banda gris del año parcial en el histórico no se ve. El rombo y el asterisco sí distinguen el corte.

## Estándar visual de tableros · 25 de noviembre de 2026

- Se aplicó el [Estándar visual de tableros](../../../datos/AGENTS.md#estándar-visual-de-tableros) con Demografía como referencia. Es un cambio de diseño. Los cálculos y los datos incrustados no cambiaron: el SHA-256 del JSON incrustado es `8efe4628…5706deb` antes y después.
- **Título y fuentes.** El tablero tiene un solo título, «SEGURIDAD». Se retiraron el rótulo «Bolívar en Cifras · CEDEC» y la fuente de la esquina superior derecha. Al final hay un pie único en texto plano: «Fuente · Policía Nacional · Estadística Delictiva · DANE · Proyecciones de población · Marco Geoestadístico Nacional 2025». La nota metodológica del pie anterior pasó a las definiciones emergentes: subregistro, fórmula de la tasa, municipios pequeños, periodos parciales y el significado del cero en el mapa.
- **Filtros.**
  - Están centrados y conservan el orden Año, Municipio, Género, Delito y Tipo de arma o medio.
  - El selector y el buscador separados se reemplazaron por un buscador único que sugiere municipios al escribir. Admite nombres sin tildes y se maneja con clic, toque o teclado.
  - El buscador es el componente compartido `comboboxMunicipal` de `controles_tableros.js`, con sus estilos en `estilo_tableros.css`. Se retiró la función anterior `buscadorMunicipal`. Población conserva por ahora su buscador propio.
  - El botón de restablecer es un icono en la esquina superior derecha de la barra.
- **Definiciones.** Las cuatro tarjetas y los cinco gráficos muestran su definición en un mensaje emergente desde el título. Se abre con el cursor, el teclado o un toque y se cierra con Escape. Se retiraron los desplegables «Definición».
- **Mapa.**
  - Un indicador a la vez, con los botones compactos «Tasa por 100.000» y «Casos». El contexto con territorio, corte, delito y filtros aparece junto al título. La explicación de la escala está debajo de la paleta.
  - Al elegir un municipio se abre una ficha con la medida activa, su lectura frente a Bolívar, los casos o la tasa, los casos del mismo tramo del año anterior, la población proyectada y la proporción de los casos departamentales. La ficha se actualiza con año, género, delito, arma y medida.
  - En escritorio la ficha queda a la izquierda del mapa. En celular se ubica sobre el mapa para no tapar la paleta.
- **Paneles.**
  - Mapa con Casos por mes, y Perfil de las víctimas con Detalle territorial, forman grillas de dos columnas con contenedores de igual tamaño. En celular pasan a una sola columna. El calendario ocupa su propia fila con dos calendarios del mismo tamaño.
  - Las tarjetas comparten altura. Cada gráfico indica territorio, corte y filtros. Las tablas anchas se desplazan dentro de su contenedor.
  - Las leyendas se dibujan en HTML. Los colores de sexo son los de Demografía: Masculino `#067d86` y Femenino `#6a54a3`. El año de comparación se muestra en dorado `#a96313` discontinuo para no confundirlo con Masculino. **Esta elección de color está pendiente de validación por Yolvis.**
- **Verificaciones.**
  - Chromium con Playwright a 1440, 1024, 850 y 393 px, con 109 de 109 comprobaciones correctas. Se revisó que no haya errores ni desplazamiento horizontal, que los contenedores sean iguales dentro de cada grilla (±1 px), el título, que haya un único pie y que no queden URL en el cuerpo.
  - Se probaron las definiciones con foco, Escape y toque, el buscador, el restablecimiento, los botones del mapa y la ficha. Con Cartagena y Homicidios la ficha muestra 191 casos, una tasa de 18,9 y 244 casos en el mismo tramo de 2025. Al filtrar Arma de fuego, la tasa de Cartagena pasa de 422,4 a 126,0.
  - El año de comparación 2024 actualiza la serie y el segundo calendario. Con «Sin comparación» se oculta el segundo calendario. Sin ECharts se ve el aviso y las tablas siguen disponibles.
  - Se mantienen las cifras de control: 5.110 casos, tasa de 227,0 y 45,2 % para «Sin empleo de armas».
- **Pendientes.**
  - Aprobación formal de Yolvis y validación del color de comparación.
  - Migrar Población a `comboboxMunicipal`.
  - Retirar de `estilo_tableros.css` las reglas `.claves-mapa` y `.limpiar`, que ya no usa ningún tablero, cuando no haya otra sesión editando Población.
- Se actualizaron `seguridad_escritorio.png` y `seguridad_celular.png` con la vista inicial.

## Revisión del 24 de noviembre de 2026

- Los filtros quedaron en el orden Año, Municipio, Género, Delito y Tipo de arma o medio. Se agregó un buscador municipal que admite nombres sin tildes, un resumen contextual y definiciones con cifras de la selección.
- La última tarjeta muestra el medio de mayor frecuencia cuando están seleccionados todos, o el medio elegido. Divide los casos de ese medio por todos los casos del mismo año, municipio, género y delito, incluidos los medios faltantes. La variación usa el mismo medio y tramo en el año anterior. En Bolívar, para 2026 parcial con todos los delitos, «Sin empleo de armas» reúne 2.312 de 5.110 casos (45,2 %).
- El selector de año anterior actualiza la serie mensual y los dos calendarios, con el mismo corte por delito y la misma escala diaria. Las tarjetas y la tabla territorial mantienen su comparación con el año previo. En un año bisiesto solo se muestra el 29 de febrero en el año en que existe.
- La paleta provisional va de azul claro a oscuro para valores de menor a mayor. El gris representa falta de cobertura o falta de tasa, el contorno oscuro indica el municipio seleccionado, y cero indica que no se registraron casos para la combinación dentro del periodo cubierto.
- Los tres CSV validados concentran 97 casos en «De 0 a 14 años»: 7 homicidios, 86 hurtos y 4 extorsiones. Ese grupo y «De 14 a 17 años» conservan los rótulos de la fuente, que mencionan 14 en ambos. Las cachés de los tres delitos de 2026 y el script vigente confirman un campo etario agrupado. Hace falta una fuente con edad simple para identificar menores de 10 y construir tramos de diez años. [Cachés de Seguridad](https://drive.google.com/drive/folders/1cPJxqF3oNca6cxxU2SBN6dhjS9kOwM0R) · [Script de origen](https://drive.google.com/file/d/15ZlIDeYYAyzOVEuqkA1UKRfCBCG29LLS/view)
- Verificado en Chromium a 1440 × 1000 y 393 × 852. Se comprobaron las cifras de control, los comparativos 2020–2025 contra 2026 para homicidios, el corte de extorsión del 26 de agosto, el filtro de medio cruzado con género y municipio, y la disponibilidad de tablas y filtros sin ECharts.

Lo que sigue documenta la entrega inicial del 23 de noviembre.

## Visualizaciones y método

- Tarjetas de casos, tasa por 100.000 habitantes y proporción con arma de fuego. La diferencia en cada tarjeta usa la misma unidad del indicador, con puntos porcentuales para la proporción.
- Mapa de los 46 municipios, con selector entre tasa y casos. El tooltip presenta ambas medidas. Al seleccionar un municipio se actualizan los indicadores, las otras gráficas y la tabla. El mapa conserva el contexto departamental.
- Serie mensual con el mismo tramo del año anterior, mapa de calor día por mes y perfil de víctimas por género y grupo de edad. Al elegir una barra del perfil se aplica el filtro de género. Las cuatro gráficas tienen respaldo tabular.
- Se suma `CANTIDAD` y se agrupa por fecha, municipio, género, medio y edad. El código municipal es texto y el mapa usa los códigos de la dimensión oficial. Para la tasa se divide por `Total Hombres + Total Mujeres` de `demografia.csv` del mismo año y se multiplica por 100.000. Con filtros de género o arma, el numerador corresponde al filtro y el denominador sigue siendo la población municipal o departamental total.

## Comprobaciones

| Delito | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 parcial | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Homicidios | 417 | 413 | 632 | 691 | 699 | 724 | 390 | 3.966 |
| Hurtos | 5.035 | 6.456 | 7.561 | 9.176 | 8.558 | 7.046 | 4.366 | 48.198 |
| Extorsiones | 217 | 199 | 448 | 267 | 330 | 612 | 354 | 2.427 |

- En las 21 combinaciones de delito y año, la tarjeta de casos, el mapa, la serie mensual, el calendario, el perfil y el total de la tabla coinciden con la suma de `CANTIDAD` en los CSV y con los controles del encargo. Los 46 códigos del GeoJSON coinciden con la dimensión territorial.
- El primer cálculo parte del 1 de enero. En 2026 el corte llega al 31 de agosto en homicidios y hurtos y al 26 de agosto en extorsiones. Al aplicar esas fechas a 2025, las sumas son 482, 5.144 y 344 respectivamente. La página muestra 5.110 casos frente a 5.970 del mismo periodo de 2025. Del 27 al 31 de agosto el calendario indica qué delitos conservan cobertura.
- Con todos los delitos y municipios, `5.110 ÷ 2.251.190 × 100.000 = 227,0`. Para homicidios en Cartagena en 2026, `191 ÷ 1.010.995 × 100.000 = 18,9`, frente a 244 casos hasta el 31 de agosto de 2025.
- En Chromium con Playwright a 1440 × 920 y 390 × 844 se comprobaron las cuatro gráficas con ECharts 5.5.0, los selectores, el restablecimiento, la selección por clic de municipio y género, el corte por delito y la tabla completa en ambos tamaños. El JavaScript de ECharts se sirvió desde una copia local de la misma versión para la prueba. La consola quedó sin avisos ni errores. Con la conexión al CDN bloqueada siguen disponibles los filtros, las tarjetas y las tablas.

## Hallazgos

- `hurtos.csv` contiene 26 casos sin género, 21 sin grupo de edad y 301 con `NO REPORTADO` en arma o medio. `extorsiones.csv` contiene 185 casos sin género, 138 sin grupo de edad y 16 con `NO REPORTADO` en arma o medio. Las categorías se muestran como «Sin dato» y «No reportado», según el valor de la fuente. En 2026, `OTROS` aparece como medio nuevo en hurtos y extorsiones.
- Homicidios y extorsiones tienen registros en 45 municipios a lo largo de la serie. Hurtos tiene registros en 46. El mapa asigna cero si el municipio pertenece al universo y no hubo casos registrados en el periodo y filtro. El ejemplo de Arroyohondo en el encargo se cumple por delito en 2025 para homicidios y hurtos. El CSV de extorsiones sí registra un caso en Arroyohondo ese año.
- Las cifras provienen de denuncias y registros de la Policía. La página informa el posible subregistro y la sensibilidad de las tasas en municipios pequeños. Las tasas parciales se calculan sobre casos observados y conservan su periodo.

## Referencias

- [Encargo 11](https://drive.google.com/file/d/1ilpAkZCIXjU6CrKhOe0ez3PoQKaz4Ks1/view) y [guía común de tableros HTML](https://drive.google.com/file/d/1nVwi0s5siOdHL_3sHviOLlGGkDzdaiIB/view).
- [CSV de Seguridad](https://drive.google.com/drive/folders/1iiVXRbCkQdiB8scMhADepMsN-VTttOFq), [proyecciones demográficas](https://drive.google.com/file/d/1OcRg4y_91mWwXZssC-v94WBNydAByCnp/view), [dimensión territorial](https://drive.google.com/file/d/1DxEWqQ50iRh43WRJ0p19qFiO1BB8qjE8/view) y [GeoJSON municipal](https://drive.google.com/file/d/1lfq7MOpiv1VeqwRD4NWXRsdZAPTJrAjb/view).
