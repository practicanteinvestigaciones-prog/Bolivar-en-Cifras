# Bitácora · Página web de Finanzas públicas (Encargo 10)

Bolívar en Cifras · DIE, Cámara de Comercio de Cartagena · noviembre de 2026

## 1. Entregables

| Archivo | Qué es |
|---|---|
| `finanzas_publicas.html` | Página autónoma (68 KB). Los datos van dentro del archivo y se abre sin servidor. ECharts 5.5.0 se carga desde cdnjs. |
| `build_finanzas_publicas.py` | Lee `Finanzas Públicas/FinanzasPublicas1.csv` y genera la página. No cambia ninguna cifra del CSV. Encuentra la carpeta de datos por sí solo (estructura nueva o la de Marcela) o la toma de la variable `BEC_PROCESADO`. |
| `plantilla_finanzas_publicas.html` | Diseño, estilos y lógica. El script reemplaza `/*__DATA__*/null` por los datos. |
| `capturas/finanzas_publicas_escritorio.png`, `capturas/finanzas_publicas_celular.png` | Capturas a 1366 px y 390 px. |

Para regenerar la página: `python build_finanzas_publicas.py`. Al terminar, el script imprime los totales de control.

## 2. Datos y cómo se leen

- **Fuente:** CSV final del dominio, con 1.254 filas y 38 cuentas. Va de 2021-T2 a 2026-T2.
- **Montos acumulados.** Cada valor es lo acumulado en el año hasta el cierre del trimestre, y la página lo muestra como «acumulado a T*n*». La única excepción es el mapa de calor, que muestra el valor del trimestre (acumulado de ese trimestre menos acumulado del anterior); la página lo indica.
- **Ingresos y gastos.** Ingresos corresponde al recaudo y gastos a los pagos de la vigencia. Es la definición que ya traía el CSV.
- **Sección.** La columna «Entidad territorial» es en realidad la sección presupuestal del gasto. Por eso la página la llama **Sección**: Administración central, Educación, Salud, Contraloría y Asamblea.
- **Niveles del árbol.** Nunca se suman niveles distintos del árbol de cuentas. Si los hijos no alcanzan el valor del padre, la diferencia se muestra como «Sin desagregar».
- **Comparaciones.** Siempre contra el mismo trimestre del año anterior, en la misma magnitud: pesos y %.

Estas pautas se establecieron durante el proceso para que la página quede alineada con el resto del proyecto. Cualquiera de ellas puede ampliarse o modificarse si así se determina.

## 3. Qué tiene la página

1. **Filtros (listas desplegables):** Año, «Acumulado a» (trimestre) y Sección. El periodo parcial queda marcado: en 2026 solo hay T1 y T2.
2. **KPI:**
   - Ingresos (recaudo).
   - Gastos (pagos).
   - Recaudo menos pagos.
   - Transferencias recibidas (cuenta 1.1.02.06), con su peso en el recaudo.
   - Si se elige una sección, la tercera y la cuarta tarjeta cambian a «Participación en el gasto» e «Inversión».
3. **Sankey «de dónde viene y a dónde va»** (visual no estándar). Muestra el flujo fuentes de ingreso → Gobernación → secciones → tipo de gasto (funcionamiento, servicio de la deuda, inversión). Incluye un nodo «Recaudado y aún no pagado» para que el flujo cuadre. Al hacer clic en una sección se filtra la página.
4. **Treemap con desglose** (visual no estándar). Muestra el árbol de cuentas de ingreso o de gasto, y se puede bajar de nivel con clic.
5. **«Ritmo del año»:** una línea acumulada por año, trimestre a trimestre, para ver si este año va más rápido o más lento que los anteriores.
6. **Mapa de calor trimestral** (visual no estándar). Cruza cuentas con trimestres usando el valor del trimestre. El color se normaliza por fila y las celdas vacías corresponden a «sin dato». Al hacer clic en una celda se fijan el año y el trimestre.
7. **Tabla accesible** con las cifras del periodo elegido.
8. **Notas al pie:** definiciones, siglas y advertencias de la fuente.

## 4. Cifras verificadas contra el CSV (2026-T2 frente a 2025-T2)

| Indicador | CSV | Página |
|---|---|---|
| Ingresos (código 1) | $ 1.285.976.170.263 | $ 1.286 mil M; +$ 231 mil M (+21,9 %) |
| Gastos (código 2, suma de secciones) | $ 913.392.776.061 | $ 913 mil M; +$ 164 mil M (+21,8 %) |
| Recaudo menos pagos | $ 372.583.394.202 | +$ 373 mil M; +$ 67,9 mil M (+22,3 %) |
| Transferencias (1.1.02.06) | $ 704.012.470.364 (54,7 % del recaudo) | $ 704 mil M; +$ 63,7 mil M (+10,0 %); 55 % |

Gastos por sección en 2026-T2 según el CSV:

| Sección | Monto |
|---|---|
| Educación | $ 573.586 M |
| Administración central | $ 285.746 M |
| Salud | $ 44.036 M |
| Contraloría | $ 5.497 M |
| Asamblea | $ 4.528 M |

Los valores del sankey y de la tabla coinciden con estas cifras.

Otras comprobaciones del árbol:

- Los hijos suman al padre en todo el árbol.
- Las secciones suman el total de gastos.
- No hay filas duplicadas por cuenta, sección, año y trimestre.

## 5. Lo raro que se encontró en la fuente

1. **Series acumuladas que bajan dentro del año.** En 10 series el acumulado de un trimestre es menor que el del anterior. Por ejemplo:
   - Código 1.2, 2021: el T3 es igual a 0.
   - Código 1.2.08, 2023: el T4 es menor que el T3.
   - Contraloría, 2023: el T2 es menor que el T1.
   - Código 2.1.3 en Administración central, 2025: el T2 es menor que el T1.

   Como consecuencia, el mapa de calor muestra una celda trimestral negativa (Contraloría, T2 2023). No se corrigió nada. Conviene revisarlo con la fuente (CHIP / FUT).
2. **Dos códigos con el mismo nombre.** Los códigos 2.2.1 (solo en 2021) y 2.2.2 se llaman igual: «Servicio de la deuda pública interna» (alerta 17). La página los muestra tal como vienen y lo advierte en las notas al pie.
3. **Nombres de sección con espacios al final** en el CSV. Se limpian al leer, sin tocar el archivo.
4. **Cobertura incompleta en los extremos.** 2021 empieza en T2 y 2026 solo tiene T1 y T2. Por eso 2021 no tiene año anterior contra el cual compararse.
5. **Columna `Vigencia`.** No aporta información y no se usa.

## 6. Límites de esta entrega

- No se tuvo acceso al PDF del tablero de Power BI ni a la ruta nueva del CEDEC (`4_Salidas`). La página se construyó desde el CSV de la carpeta de Marcela y desde las reglas de `00_LEEME_tableros_HTML.md`.
- Los cruces que el CSV no permite (por ejemplo, ingresos por sección) no se inventan. La página indica que no se pueden hacer.

## 7. Identidad visual

La página usa la identidad de la Cámara de Comercio de Cartagena, tomada de cccartagena.org.co:

- azul institucional `#0B3777`, con acentos en naranja `#FC8900` y amarillo `#FFB600`;
- tipografía Montserrat;
- tarjetas de radio 20 px y filtros en forma de píldora.

El detalle está en `guia_visual_CCC.md`. Los colores de los datos siguen siendo los mismos en toda la página:

- ingresos: azul;
- gastos y secciones: naranja;
- celdas que bajan: verde azulado.

No se usan rojo ni verde de alarma. La versión con el sistema de los prototipos anteriores queda en `version_prototipo/`. Es una propuesta y puede ajustarse si así se determina.

## 8. Mejoras de interacción

- **Tarjeta de Inversión con una sección filtrada.** Además del peso de la inversión en lo pagado por la sección, muestra cuánto se pagó en funcionamiento (2.1) y la brecha entre inversión y funcionamiento. Si la fuente no trae funcionamiento, dice «sin movimiento registrado».
- **Estado vacío común.** Sankey, treemap, ritmo y mapa de calor muestran «Sin movimiento registrado…» cuando no hay qué graficar, en lugar de quedar en blanco.
- **Modo oscuro automático retirado.** La página se ve siempre en modo claro; el redibujo al cambiar el tamaño de la ventana se mantiene.
- **Mapa de calor:**
  - clic en una celda cambia solo el año y el trimestre;
  - clic en el nombre de una fila de pagos filtra la sección, y otro clic sobre la misma (o «Quitar sección») la quita;
  - la fila filtrada lleva borde naranja y la columna del periodo elegido, borde azul;
  - la nota debajo del gráfico indica qué fila está resaltada.
- **Treemap:**
  - el nodo explorado se conserva al cambiar de año o trimestre;
  - si en el nuevo corte no tiene movimiento, se vuelve a la raíz, la miga lo avisa y ofrece ir al nivel superior más cercano que sí existe;
  - la miga tiene un botón «↑ Nivel superior».
- **Ritmo del año.** El tooltip agrega, para cada año, la variación frente al mismo trimestre del año anterior cuando existen los dos datos.
- **Enlace con estado:**
  - año, trimestre, sección y pestañas quedan en la dirección de la página (por ejemplo `#y=2025&q=4&sec=1&tree=gas&ritmo=gas`), así que se puede compartir una vista exacta;
  - al abrir la página se valida el enlace: si el periodo no existe o la sección no es válida, se usa la vista por defecto.

No cambia ninguna cifra, ni la paleta, ni el inicio en T2 2021, ni la marca de periodo parcial.

## 9. Versión 2: fuente confirmada, lectura tipo terminal financiera y proyección

**Cotejo con la fuente pública** (`verificar_cuipo.py`, reproducible, sin credenciales):
- Se consultó la API de datos.gov.co: CUIPO, ejecución de ingresos `9axr-9gnb` (campo `total_recaudo`) y ejecución de gastos `4f7r-epif` (`pagos`, vigencia actual). Entidad: Departamento de Bolívar, código CGN 111313000.
- **822 de 822** cifras de 2023-T1 a 2026-T2 son iguales al peso: ingresos 248/248 y gastos 574/574.
- CUIPO ya publica el recaudo a **T3 2026** ($ 1.874.841 M), pero aún no los pagos de ese trimestre. No se agregó a la página porque el archivo del proyecto llega a T2: queda señalado en la ficha.
- 2021–2022 vienen de CHIP, que no tiene API abierta. Su cotejo queda pendiente y se dice así en la página.

**Chequeos internos** (en `build_finanzas_publicas.py`; no cambian ninguna cifra):
- En 399 casos las subcuentas suman exactamente la cuenta superior.
- En 1 caso la cuenta superior es mayor; la diferencia se muestra como «Sin desagregar».
- En ningún caso las subcuentas superan a la cuenta superior.
- 10 series acumuladas bajan dentro del año.
- El único nombre repetido entre cuentas hermanas es 2.2.1 / 2.2.2.
- Los nombres compartidos entre ramas distintas (por ejemplo, 2.1.1 y 2.3.1 «Gastos de personal») son la estructura normal del catálogo.

**Ficha «Fuente confirmada y trazabilidad».** Va al final de la página y tiene un enlace desde la cabecera y desde el sello del corte. Incluye:
- entidad emisora, sistema, entidad que reporta, alcance, periodicidad, unidad y naturaleza (acumulado frente a flujo);
- definiciones de ingresos y gastos, y la regla de la sección;
- el resultado del cotejo y la novedad de T3 2026;
- las advertencias: «Sin desagregar», acumulados que bajan, cuentas con el mismo nombre, «sin movimiento» nunca es cero y la proyección no es dato.

**Mapa de calor:**
- Se revisó el cálculo:
  - T1 = su propio acumulado;
  - T2 2021 queda sin dato porque falta T1 para restar;
  - si la cuenta no tiene fila en el trimestre anterior, el flujo es el acumulado (no había movimiento antes).
- Los flujos negativos ya no se pintan como cero: van en su propia serie en verde azulado.

**Ritmo del año:**
- Tira de estadísticas: último corte, variación frente al mismo corte del año anterior, máximo y mínimo históricos al mismo corte, cierre del año anterior y proyección.
- Proyección estacional, solo para el año incompleto:
  - cierre = acumulado observado ÷ promedio de la fracción del total anual que ese trimestre representó en los años completos;
  - el rango sale de la fracción más alta y la más baja;
  - va en línea punteada gris, con una nota que explica el método y lo compara con el ritmo anualizado simple (× 4 ÷ trimestres).
- Para 2026 (con T2 publicado): recaudo proyectado $ 3.289 mil M (rango 2.998–3.592); pagos proyectados $ 2.579 mil M (rango 2.511–2.662).

**Presentación:**
- Tipografía IBM Plex Sans para el texto e IBM Plex Mono para las cifras, también dentro de los gráficos.
- Chips de variación: azul si sube, verde azulado si baja; no se usan rojo ni verde.
- Barras de rango «mín–máx del mismo trimestre 2021–2026» en las tarjetas.
- Tablas compactas.
- Alturas reducidas: sankey 400, ritmo 280; el mapa de calor se ajusta a sus 6 filas (220). El treemap toma el alto que deja el panel vecino.
- Los estados vacíos encogen el gráfico a 110 px.
- Las etiquetas del treemap muestran el código de cuenta.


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
