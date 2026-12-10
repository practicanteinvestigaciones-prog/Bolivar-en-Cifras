# Bitácora · Página web de Inflación y precios (Encargo 10)

Bolívar en Cifras · DIE, Cámara de Comercio de Cartagena · noviembre de 2026

La entrega cubre los dos bloques del encargo:

- **Bloque A (prioridad):** IPC y Bazurto.
- **Bloque B:** área sembrada y pecuario, como sección «Agropecuario» al final de la página.

## 1. Entregables

| Archivo | Qué es |
|---|---|
| `inflacion.html` | Página autónoma de unos 1,2 MB, con los datos dentro. ECharts 5.5.0 se carga desde cdnjs. |
| `build_inflacion.py` | Lee los 10 CSV de `Inflación/` y `_dimensiones/dim_territorio.csv`. No cambia ninguna cifra. Busca la carpeta de datos por sí solo o usa `BEC_PROCESADO`. |
| `plantilla_inflacion.html` | Diseño y lógica de la página. El script reemplaza `/*__DATA__*/null` por los datos. |
| `capturas/inflacion_escritorio.png` | Captura de la página completa a 1366 px. |
| `capturas/inflacion_celular.png` | Captura de la página completa a 390 px. |
| `capturas/inflacion_pecuario_escritorio.png` | Captura de la pestaña de inventario pecuario. |

Al ejecutarse, el script imprime un control con estas cifras:

- IPC: 2.116 filas, 23 lugares, de 2019-01 a 2026-08.
- Divisiones: 25.392 filas.
- Abastecimiento: 117 meses.
- Precios: 7.038 filas, 123 productos.
- EVA: 26.402 filas → 16.043 combinaciones de municipio, cultivo y año.
- Pecuario: 10.831 filas.

## 2. Pautas de lectura

Estas pautas se establecieron durante el proceso para mantener la página alineada con el proyecto. Cualquiera puede ampliarse o modificarse si así se determina.

- **Separador y decimal.** Todos los CSV del dominio usan separador «;» y decimal «,».
- **Variación y contribución.** La variación anual (%) y la contribución (puntos porcentuales, pp) se muestran tal como vienen.
  - Las contribuciones de una ciudad y un mes se pueden sumar, y su suma da la inflación total.
  - Las variaciones no se suman ni se promedian entre ciudades o divisiones.
- **Ranking.** Se calcula sobre las 22 ciudades. «Otras áreas urbanas» (código 99999) se excluye porque no es una ciudad. El puesto 1 corresponde a la inflación más alta.
- **Bazurto.** El abastecimiento es el total de la plaza: la fuente no lo separa por producto, y la página lo dice. Los precios son mayoristas, en pesos corrientes por kilo.
- **EVA.** Cuando un cultivo tiene varios registros en el año (por ejemplo, por semestre), el total anual suma área y producción. El rendimiento no se suma: se recalcula como producción ÷ área cosechada.
- **Vacíos.** Un vacío siempre se muestra como «sin dato», nunca como cero.
- **Comparaciones.** Siempre contra el mismo mes (o año) del periodo anterior. El año en curso aparece marcado como parcial («2026 (ene–ago)»).

## 3. Qué tiene la página

### Filtros y KPI

- **Filtros (listas desplegables):** Ciudad (Cartagena por defecto), Año y Mes.
- **KPI:**
  - Inflación anual, con su cambio en pp.
  - Puesto entre las 22 ciudades.
  - División de gasto que más aportó (pp).
  - Llegada de alimentos a Bazurto (miles de toneladas), con su cambio frente al mismo mes del año anterior.

### Bloque A · IPC

1. **«Dónde y cuándo se encareció»** (no estándar). Mapa de calor de las 12 divisiones de gasto por cada mes desde 2019.
   - Usa una escala divergente: el verde azulado indica que el precio bajó.
   - Al hacer clic en una celda, la página salta a ese mes.
   - En celular se muestran 24 meses alrededor del mes elegido, para que se pueda leer.
2. **«Qué explica la inflación del mes»** (no estándar). Cascada de contribuciones por división que termina en la inflación anual.
3. **«El puesto de cada ciudad»** (no estándar). Bump chart con el ranking de diciembre de cada año y del último mes publicado.
   - La ciudad elegida aparece resaltada.
   - Al hacer clic en una línea se cambia de ciudad.
   - Incluye la tabla de cifras.

### Bloque A · Bazurto

4. **Precio mayorista por kilo.** Se elige uno de 123 productos.
   - La línea muestra el promedio del mes.
   - Una barra clara muestra el rango entre el mínimo y el máximo de cada mes.
5. **«Toneladas que llegan»** (no estándar). Calendario de calor por año y mes, de 2017 a 2026, con la cifra en cada celda.

### Bloque B · Agropecuario

Tiene listas de departamento y año, y dos pestañas:

6. **Cultivos.** Treemap de área sembrada por grupo y cultivo, que se puede abrir con clic. Incluye una tabla con los 15 municipios principales.
7. **Inventario pecuario** (no estándar). Una gráfica pequeña por especie, cada una con su propia escala, que marca el año elegido. Incluye una tabla.

### Tablas y notas

8. **Tablas accesibles** («Ver las cifras en tabla») debajo de los visuales principales.
9. **Notas al pie:** IPC, ciudades, vacíos, periodos y fuentes. Se explican las siglas: IPC, EVA, UPRA, ICA, DANE y SIPSA.

## 4. Cifras verificadas contra los CSV (Cartagena, agosto de 2026)

| Indicador | CSV | Página |
|---|---|---|
| Inflación anual | 5,94 % (agosto 2025: 4,48 %) | 5,94 %, ▲ 1,46 pp |
| Puesto | 14.º de 22 (agosto 2025: 15.º) | 14.º, sube 1 puesto |
| División que más aportó | Alojamiento, agua, electricidad, gas…: 1,59 pp (agosto 2025: 0,62 pp) | 1,59 pp, ▲ 0,97 pp |
| Suma de contribuciones | 5,92 pp frente a 5,94 % | Nota «diferencias de redondeo de hasta 0,02 puntos» |
| Abastecimiento en Bazurto | 24.848 t (agosto 2025: 27.731 t) | 24,8 mil t, ▼ 2,9 mil t (−10,4 %) |
| Arroz de primera | $ 3.378/kg (agosto 2025: $ 3.838) | $ 3.378/kg, −12,0 % |
| Área sembrada en Bolívar 2025 · Cereales | 112.437 ha | 112.437 ha |
| Área sembrada en Bolívar 2025 · Raíces y tubérculos | 63.286 ha | 63.286 ha |
| Área sembrada en Bolívar 2025 · Oleaginosas | 54.405 ha | 54.405 ha |
| Área sembrada en Bolívar 2025 · Frutales | 18.706 ha | 18.706 ha |
| Bovinos en Bolívar 2025 | 1.469.079 | 1.469.079 cabezas |
| Aves en Bolívar 2025 | 2.284.428 | 2.284.428 cabezas |
| Porcinos en Bolívar 2025 | 257.533 | 257.533 cabezas |

Para todas las ciudades y meses se cumple que las contribuciones suman la variación con una diferencia de ±0,02 pp.

## 5. Lo raro que se encontró en la fuente

### IPC

1. **2019 casi vacío por división.** Faltan 2.552 valores de variación y 3.036 de contribución. En el mapa de calor aparecen como celdas «sin dato»: 110 de 1.104 en Cartagena.
2. **«Otras áreas urbanas» incompleto.** No tiene 11 meses de 2019.

### Bazurto

3. **`MINIMO` = 0 en 249 filas, todas de 2021,** que afectan a 111 productos. Un precio mínimo de $0 no es real. La página trata ese mínimo como «sin dato», no dibuja el rango de ese mes y lo explica en el subtítulo del gráfico. `PROMEDIO` y `MAXIMO` no tienen ceros, y no hay filas con el mínimo mayor que el promedio ni con el máximo menor que el promedio.
4. **Meses sin precio.** 112 de los 123 productos tienen algún mes sin dato; el máximo por producto es de 67 meses. La línea se corta en esos meses en lugar de unir los puntos. Por ejemplo, a «Arroz de primera» le faltan 2 meses.
5. **Periodos distintos.** El abastecimiento llega a septiembre de 2026, pero el IPC y los precios llegan a agosto. Los KPI usan el mes elegido.

### EVA

6. **Llaves repetidas.** `fact_asem` tiene 10.359 combinaciones de año, municipio y cultivo repetidas, casi siempre por registros semestrales. Se suman, como se explica en la sección 2.
7. **Área cosechada mayor que la sembrada.** En Bolívar 2025, los cereales tienen 113.761 ha cosechadas frente a 112.437 ha sembradas. Puede deberse a siembras del año anterior. No se corrigió, pero conviene confirmarlo con la fuente.

### Pecuario (Bolívar)

8. **Aves sin dato en 2026.**
9. **Porcinos idénticos en 2022 y 2023:** 260.527 cabezas ambos años, lo que hace pensar en un dato repetido.
10. **Caídas bruscas en 2026.** Los ovinos pasan de 16.900 a 2.868 y los caprinos de 4.581 a 1.468, lo que sugiere un censo 2026 aún parcial.
11. **Caída de equinos en 2025:** de 99.343 a 56.868.

Nada de esto se corrigió. Se deja para revisarlo con el ICA.

### Cobertura y territorio

12. **Departamentos disponibles.** El Bloque B cubre los departamentos del Caribe que trae el proyecto, entre ellos el 88 (San Andrés) en pecuario. El nombre del departamento sale de `dim_territorio`, en las filas de nivel «Departamento».
13. **Sin mapa municipal.** En la carpeta de Marcela no hay GeoJSON municipal; solo existe en la ruta nueva del CEDEC, a la que no hubo acceso. Por eso el Bloque B usa treemap y tablas en lugar de mapa. Si se habilita el GeoJSON, puede añadirse un mapa coroplético.

## 6. Límites de esta entrega

- No hubo acceso al PDF del tablero de Power BI ni a la ruta `4_Salidas` del CEDEC. La página se construyó desde los CSV de la carpeta de Marcela y desde `00_LEEME_tableros_HTML.md`.
- Pruebas: Playwright a 1366 px y 390 px, en modo claro y oscuro, sin errores de JavaScript. El único aviso de consola es la fuente tipográfica bloqueada en el entorno de prueba.

## 7. Identidad visual

La página usa la identidad de la Cámara de Comercio de Cartagena, tomada de cccartagena.org.co:

- azul institucional `#0B3777`, con acentos en naranja `#FC8900` y amarillo `#FFB600`;
- tipografía Montserrat;
- tarjetas de radio 20 px y filtros en forma de píldora.

El detalle está en `guia_visual_CCC.md`. Los colores de los datos siguen siendo los mismos en toda la página:

- variaciones positivas y ranking: azul;
- aportes positivos y ciudad elegida: naranja;
- bajas: verde azulado.

No se usan rojo ni verde de alarma. La versión con el sistema de los prototipos anteriores queda en `version_prototipo/`. Es una propuesta y puede ajustarse si así se determina.

## 8. Revisión del 23-nov-2026

- **Archivo completo.** La página que se genera pesa unos 1,2 MB porque lleva todos los datos dentro (IPC, precios de Bazurto, EVA y pecuario). Algunos visores o pegados la cortan; el archivo entregado termina bien y abre sin errores de consola.
- **División 10 del IPC.** La tabla de la fuente trae el nombre cortado («…conservación ordinaria del»). La página lo completa como «…del hogar» y muestra los 12 nombres con mayúscula inicial, como los publica el DANE. El CSV no se toca: el ajuste está en `build_inflacion.py`.
- **Tarjetas sin dato.** Cuando falta el dato del mes elegido, la tarjeta ya no dice «sin dato para el año anterior», sino que no hay dato en ese mes para comparar.
- **Tema y tamaño.** Se quitó el redibujo por modo oscuro automático, porque la página se ve siempre en modo claro. Si se activa el tema oscuro a mano, todos los gráficos se repintan. Se comprobó que los siete gráficos (más las gráficas pequeñas de pecuario) se ajustan al cambiar el ancho a 1366, 1024, 700 y 390 px.
- **Notas al pie.**
  - Ciudades: ahora dice «la consulta trae 22 ciudades». Se quitó la mención a Quibdó, que no se podía comprobar con los datos.
  - Pecuario: se aclara que el año más reciente puede venir incompleto (2026 sin aves en Bolívar) y que San Andrés solo aparece en pecuario.
- **Código.** Revisión con ESLint (`no-undef`): no hay variables sin declarar; se quitó una variable que no se usaba. Se recorrieron las 23 ciudades, todos los departamentos, las dos pestañas y los 123 productos sin errores.

## 9. Versión 2: fuente confirmada, lectura tipo terminal financiera y tendencias

**Cotejo con las publicaciones del DANE** (`verificar_dane.py`, reproducible, sin credenciales):
- **IPC: 1.495 de 1.495 cifras iguales** a la hoja 6 de los anexos del boletín mensual. Se cotejaron agosto 2026, junio 2026, diciembre 2025, agosto 2025 y diciembre 2024, con la variación anual total y de las 12 divisiones de las 22 ciudades y «Otras áreas urbanas».
- **Abastecimiento: 3 de 3 meses iguales** al boletín SIPSA de abastecimiento (septiembre, agosto y junio de 2026; por ejemplo, agosto 2026 = 24.848 t).
- **Precios mayoristas: consistentes, no idénticos.** En agosto 2026 hay 24 productos comparables de Cartagena:
  - la dirección del cambio anual coincide en 24 de 24;
  - la diferencia con el boletín SIPSA va de 0 a 3,4 pp (mediana 0,8 pp; 17 productos por debajo de 1 pp);
  - la diferencia viene de que la serie del proyecto y el boletín no promedian igual;
  - no se cambió ninguna cifra; queda marcado en la ficha.
- **Cultivos (UPRA, EVA) e inventario pecuario (ICA):** no son publicaciones del DANE, como decía el encargo; se corrigió la atribución. No se cotejaron con una fuente externa en esta revisión y así se indica.

**Chequeos internos** (en `build_inflacion.py`):
- Las contribuciones suman la inflación con una diferencia máxima de **0,03 pp**. El texto anterior decía 0,02: ahora el dato sale de los datos.
- 2.552 variaciones por división vienen vacías.
- 249 filas tienen el precio mínimo en 0 (111 productos, 2021).
- EVA trae 10.359 registros repetidos de año, municipio y cultivo.

**Etiquetas de las divisiones:**
- Llevan su código COICOP (01–12) y van en el orden oficial del DANE.
- En los ejes se usa una etiqueta corta («04 · Alojamiento, agua, electricidad y gas»); en tooltips y tarjetas, el nombre completo.

**Nuevo panel «Inflación anual»:**
- Serie de la ciudad elegida con la banda mín–máx de las 22 ciudades.
- Tira de estadísticas: último dato, frente al mes anterior y al mismo mes del año anterior, máximo y mínimo de 12 meses, mediana de las 22 ciudades y tendencia.
- Tendencia de corto plazo: recta de mínimos cuadrados sobre los últimos 6 meses, extendida 3 meses, en línea punteada y con una nota de sus límites. No es un pronóstico.

**Bazurto:**
- Precio: tira de estadísticas (último promedio, frente al mes anterior y al año anterior, rango del mes, máximo y mínimo de 12 meses, tendencia) y la misma tendencia punteada.
- Abastecimiento: tira con último mes, variaciones, promedio, máximo y mínimo de 12 meses.

**Presentación:**
- Tipografía IBM Plex Sans / IBM Plex Mono, también en los gráficos.
- Chips de variación azul / verde azulado.
- Barras de rango de 12 meses en las tarjetas de inflación y Bazurto.
- Alturas compactas: cascada, mapa de calor y calendario se ajustan al número de filas.
- Ficha «Fuente confirmada y trazabilidad» con entidad, periodicidad, naturaleza, cotejos y advertencias.


## 10. Tipografía única sans-serif

Por decisión del 23-nov-2026, todas las páginas web del proyecto usan una sola familia sans-serif, **IBM Plex Sans**, en el texto, en las cifras y dentro de los gráficos. Se retiró IBM Plex Mono. Las cifras se alinean con números tabulares (todos del mismo ancho). Se verificó en el navegador que la única familia en uso es IBM Plex Sans y que la consola no muestra errores.

## 11. Versión 3: lectura editorial

La versión 3 no cambia ningún dato del objeto `D`, ninguna regla de vacíos, periodos parciales ni proyecciones, ni la paleta institucional. Se mantiene IBM Plex Sans con números tabulares. Lo que cambia es la presentación y la navegación.

**Presentación:**
- Menos cajas: los bloques se separan con filetes de 1 px y aire, sin tarjetas con sombra.
- Los indicadores van en una sola franja con divisores.
- Las bandas suaves (#F6F8FB) se usan solo para los bloques temáticos.

**Encabezado y filtros:**
- Encabezado a todo el ancho en #04275A, con accesos directos a «Metodología y fuente».
- Filtros con borde fino. El naranja queda solo para la pestaña activa, el foco y la marca de periodo parcial.

**Cinta de estado** (fija con los filtros):
- Muestra qué se está viendo y si el periodo es parcial.
- En Finanzas, además, la sección filtrada.
- Incluye un botón «Restablecer vista» y el sello del cotejo con la fuente.

**Titulares dinámicos:**
- Cada bloque titula su hallazgo con el filtro activo; por ejemplo, «2026 va 21,9 % por encima de 2025 al mismo corte» o «Cartagena ocupa el puesto 14 de 22 en ago 2026».
- Los subtítulos son de una línea.
- Las explicaciones largas pasaron a la ficha.

**Descarga CSV en cada bloque:**
- Separador «;» y decimal «,».
- Una celda vacía = sin dato.
- Las proyecciones y tendencias van en su propia columna o fila, marcadas «no es dato».

**Enlace con estado:**
- Finanzas conserva año, trimestre, sección y pestañas en la dirección.
- Inflación ahora también guarda ciudad, mes, producto, departamento, año y pestaña del bloque agropecuario.

**Finanzas: banda de la proyección.** La proyección del ritmo dibuja una banda transparente entre la fracción estacional más alta y la más baja.

**Inflación: bloques temáticos.** Bazurto y Agropecuario van en bandas propias, con sus filtros locales.

**Ficha «Metodología, fuente y trazabilidad».** Tiene tres pestañas: *Cotejo y fuentes*, *Reglas de lectura* y *Advertencias del dataset*. Conserva todos los conteos de cotejo y las advertencias de la versión 2.

**Pruebas:**
- Se recorrieron todos los filtros, ciudades, productos y departamentos.
- Se probaron los anchos 1366, 1000, 767 y 390 px, sin desborde horizontal de la página. El sankey y el mapa de calor se desplazan dentro de su propio contenedor.
- Se probaron el tema oscuro manual, todas las descargas CSV, «Restablecer vista» y la lectura del enlace.
- La consola no muestra errores y ESLint no encuentra variables sin declarar.

## 12. Versión 4: publicación editorial para lectores no especialistas

En el proceso se estableció una versión pensada para que cualquier persona de Bolívar entienda en pocos segundos el tema, la geografía, el periodo y la fecha de actualización. Las decisiones se tomaron para alinear el proyecto y pueden ampliarse o modificarse si así se determina.

**Cabecera compacta:**
- Marca textual «Bolívar en cifras · Cámara de Comercio de Cartagena» y navegación entre páginas.
- Bajada con la cobertura real de los datos; fechas de corte y de cotejo tomadas de los metadatos; fuente principal.
- Una frase de lectura construida solo con cifras del estado calculado (sin causas). Cambia con los filtros.

**Filtros:** barra con etiquetas visibles, estado actual en una línea, botón «Restablecer filtros» y estado guardado en la dirección. Un clic en un gráfico que cambia el periodo o la ciudad muestra un aviso breve en la línea de estado.

**Indicadores:** máximo cuatro, cada uno con definición breve, periodo, comparación y «sin dato» explícito.

**En cada gráfico:**
- Una pregunta como subtítulo y una nota «Cómo leerlo».
- Nota de fuente y fecha al pie.
- Tabla de datos equivalente, ordenable, que reutiliza las mismas filas del CSV. En tablas y CSV, «sin dato» = la fuente no trae el valor (no es cero) y «—» = no aplica (por ejemplo, la columna de proyección en meses observados).
- Descarga CSV.
- Aviso de desplazamiento local en pantallas angostas.

**Leyendas:** el mapa de calor tiene leyenda numérica con vacíos y negativos diferenciados. La proyección y la tendencia se rotulan como «no es una observación ni un pronóstico oficial».

**Inflación en tres tareas:**
1. IPC de ciudades, con la diferencia entre variación anual, mensual y año corrido, y la geografía exacta.
2. Bazurto, con la aclaración de que el gráfico no muestra que el abastecimiento explique el precio.
3. Cultivos y ganado, con advertencias de cobertura junto al control del año.

**Accesibilidad:**
- Contraste AA verificado en textos secundarios. Las etiquetas naranjas pequeñas usan un tono más oscuro (#A84800, 5,85:1).
- Controles de 44 px en celular, foco visible, `aria-sort` en tablas y `aria-selected` en pestañas.
- Las animaciones duran 220 ms y se apagan con «reducir movimiento».

**Pruebas:**
- Todas las descargas CSV, el orden de tablas, el clic en el mapa de calor, «Restablecer filtros», el cambio de año con teclado y la lectura del enlace.
- Anchos 1366, 1000, 767 y 390 px sin desborde horizontal; cada gráfico visible ocupa exactamente su contenedor.
- Sin errores de consola.

## 13. Versión 5: tablero más visual y con menos texto

Esta versión responde a la revisión de coordinación: las páginas parecían un documento y no un tablero. Las decisiones se tomaron para que las páginas se vean como parte de un mismo producto. Cualquiera de ellas puede ampliarse o modificarse si así se determina.

**Mismo sistema visual de los prototipos del tablero (Comercio exterior, Mercado laboral, Pobreza):**
- Fondo gris azulado y tarjetas blancas.
- Fuentes Figtree (texto) y Bricolage Grotesque (títulos).
- Verde azulado para ingresos y la serie principal; ámbar para gastos y la ciudad elegida.
- Cabecera con «Bolívar en cifras · CEDEC» y la fuente a la derecha.

**Menos texto:**
- Salieron la frase de lectura, la bajada, las notas «Cómo leerlo» de cada gráfico, las notas de fuente bajo cada gráfico y la ficha «Metodología, fuente y trazabilidad».
- Cada gráfico tiene un título corto y una línea de subtítulo.
- La fuente y una nota breve de lectura van al pie.
- Las definiciones de los indicadores van en una tarjeta flotante que aparece al pasar el cursor, con el teclado o al tocar.
- Las tablas de datos siguen disponibles, plegadas.

**Descarga CSV:** queda dentro de «Ver las cifras en tabla», sin botón visible en la cabecera de cada gráfico. Su permanencia está pendiente de revisión con el equipo.

**Inflación y precios pasa a «Precios y alimentos», con tres pestañas:**
1. Inflación.
2. Bazurto.
3. Cultivos y ganado.

Cada pestaña tiene sus propios filtros e indicadores.

**Revisión de la utilidad de cada gráfico:**
- La gráfica de puestos por año (bump) se reemplazó por barras de las 22 ciudades en el mes elegido. El puesto por sí solo oculta cuánto separa a una ciudad de otra: en agosto de 2026, entre el puesto 10 (Cúcuta, 6,02 %) y el 14 (Cartagena, 5,94 %) hay 0,08 puntos. Las barras muestran el puesto y la magnitud a la vez, con la mediana marcada.
- La cascada de aportes y el mapa de calor por división quedaron en un solo panel con selector («Aporte del mes» / «Mes a mes»).
- En Cultivos y ganado había un solo gráfico. Se agregaron:
  - indicadores: área sembrada, producción, cultivo con más área y ganado bovino;
  - un gráfico de área sembrada año a año por grupo de cultivo;
  - el ganado, que ahora se ve junto con los cultivos en lugar de en otra pestaña.
- Ajuste posterior (24-11-2026): «Qué se siembra» se mantiene como mapa de rectángulos, con etiquetas más grandes, el color del texto elegido por contraste y una lista debajo con todos los grupos, su área y su peso, porque los rectángulos pequeños no alcanzan a mostrar el nombre. Los recuadros de ganado se hicieron más altos para que se lean los años.
- El año inicial de esa pestaña es el último con cultivos, porque el último censo pecuario viene incompleto.

**Datos:** no se cambió ninguna cifra ni ningún cálculo. Se mantienen las marcas de «sin dato», año parcial y proyección o tendencia («no es dato»).

**Pruebas:**
- Las tres pestañas y los filtros.
- Las 13 tablas y descargas CSV.
- Los clics en los gráficos (celda del mapa de calor, barra de ciudad, año de cultivos).
- «Restablecer filtros», el enlace con estado y las flechas del teclado en las pestañas.
- Las tarjetas flotantes con cursor y con foco.
- Anchos de 1366, 1000, 767 y 390 px, sin desborde.
- Contraste AA de los textos.
- Sin errores de consola.

## Estandarización con referencia al PIB — 2 de diciembre de 2026

La versión vigente se presenta como **Costo de vida** y permanece en `tableros/para_revision/`; no se añadió a la navegación ni se clasificó en un rubro aprobado. Se siguió el patrón del tablero aprobado de PIB:

- Un solo título principal en mayúsculas; sin rótulo adicional ni fuente en la esquina superior.
- Filtros centrados y ordenados por año y luego por territorio/producto; el botón de restablecimiento queda arriba a la derecha.
- Cada tarjeta y cada gráfico tiene una definición, lectura o advertencia accesible desde su título con cursor, teclado o toque; Escape cierra la ayuda.
- Las fuentes, periodos de cobertura y fecha de cotejo se reúnen en un pie de texto plano que cambia según la vista activa. Se eliminaron las atribuciones repetidas en tooltips.
- Se conservan en los subtítulos los territorios y cortes, las unidades y las alertas de cobertura. Las tendencias se identifican como cálculos, no como datos o pronósticos.

No se modificaron datos ni cálculos. Revisión visual en Chromium: vista inicial, Bazurto y Cultivos y ganado en escritorio (1440 px); vista inicial también en celular (390 px). En esas revisiones no hubo errores de JavaScript ni desbordamiento horizontal. Se comprobó que las ayudas se abran y cierren con Escape y que Restablecer filtros recupere la selección inicial. Capturas de esa revisión en `sitio/pruebas/precios_estandarizado.png` y `sitio/pruebas/precios_estandarizado_movil.png`.

## Revisión de escritura, código y diseño — 3 de diciembre de 2026

- Se reparó la codificación UTF-8 de los textos y nombres, y se precisaron las ayudas sobre la mediana, la variación anual del precio y la distribución de los aportes positivos.
- Se aplicó el patrón del PIB aprobado a las tres vistas, con filtros agrupados, resumen con territorio y periodo, y fuentes al pie. Las pestañas funcionan con teclado y el mapa de calor permite recorrer todo el periodo en móvil.
- Se corrigió la representación de valores negativos en la banda del IPC y en la cascada de aportes. Al seleccionar un mes sin aportes, se limpian la tabla y la descarga. Los parámetros inválidos en enlaces compartidos se descartan y el foco se mantiene al ordenar las tablas.
- El generador vuelve a producir `precios_7.html` desde `plantilla_inflacion.html` y los CSV locales. El conjunto de datos resultante coincide íntegramente con el de la versión anterior tras reparar su codificación, incluido el cotejo del DANE del 23 de noviembre. El tablero permanece en revisión.
- Chromium verificó las tres vistas en escritorio y móvil, incluidos 320 px, y los casos de valores negativos, periodos sin aportes, descarga CSV y uso del teclado.
