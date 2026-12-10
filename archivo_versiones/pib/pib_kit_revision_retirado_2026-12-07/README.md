# PIB · copia en revisión de Bolívar en Cifras

Ajuste del 7 de diciembre de 2026. Abre `pib.html` y conserva esta carpeta completa. Los datos, ECharts y las fuentes están incluidos: los gráficos funcionan sin Internet. También puedes servirla con `python -m http.server 8000 --bind 127.0.0.1`.

## Cambios

- Cabecera idéntica a `Bolivar-en-Cifras.html.html`, con Inicio, Sociales, Económicos y Comercio exterior: HTML, fuente DM, CSS y controlador originales, cambiando únicamente rutas. Los estilos del tablero están aislados con `@scope (.tablero-bec)` en `estilos_bec.css`; no alcanzan la cabecera. El contenido del tablero y todos los gráficos conservan IBM Plex Sans.
- La marca del kit se trasladó a esa cabecera, sustituyendo la anterior, y se eliminó de encima del título del indicador. Se usa una sola vez, con sus barras y texto blanco/dorado sobre un bloque azul. La misma regla quedó en la versión 1.1 del kit y en su prompt.
- Título PRODUCTO INTERNO BRUTO; retirados los textos territoriales y de fuente debajo del título y el enlace redundante de regreso. Los territorios, cortes y unidades siguen presentes en filtros, subtítulos y gráficos. Las fuentes permanecen juntas al final y cambian con la vista.
- Departamento, Año y Actividad permanecen en una misma fila, también en móvil. En móvil el selector muestra el año abreviado; el estado provisional/preliminar se conserva en su nombre accesible, ayuda y subtítulos. Descarga CSV y restablecimiento están juntos a la derecha, como iconos compactos de 32 px con nombre accesible, ayuda por cursor/foco y foco visible.
- Cada elemento gráfico tiene identidad, descripción e interpretación. Se distingue PIB corriente de crecimiento real, porcentaje de puntos porcentuales, participación de tasa e índice de nivel. Se indican periodos propios del punto, cortes trimestrales y ausencia de comparación. El mapa muestra el monto municipal original, participación y puesto; la escala logarítmica se utiliza solamente para el color.
- Cada gráfico ofrece “Explorar los datos del gráfico”: un selector nativo para consultar la misma lectura con teclado o toque. El botón Aplicar selección mantiene las acciones del gráfico. Los municipios conservan su buscador con teclado y la selección directa sobre el mapa.
- Retirados Consultar las cifras, tabla, búsqueda y paginación, junto con su controlador. Se conserva la descarga CSV completa e idéntica.
- Mensajes flotantes compactos de 260 px y letra de 11,5 px, con fondo y distintivo Dato clave; se retira “Lectura del dato”. La descripción flotante se resume a su primera oración; la definición completa permanece en las ayudas y en la consulta accesible.
- Se mantienen tarjetas, paneles, paleta y paisaje del kit. Por petición posterior, las animaciones se hacen más perceptibles: gráficos de 1800 ms al entrar por primera vez en pantalla, contadores de 1600 ms también al hacerse visibles, actualizaciones de 1100 ms, revelado de 1000 ms y destello de 1400 ms. Los gráficos que están fuera de pantalla esperan a ser visibles, en vez de consumir su animación durante la carga. Se respeta movimiento reducido inicial y dinámico. Los tiempos se adaptan en la capa del PIB; el kit original no se modifica.

## Archivos

`pib.html` es la entrega lista para abrir. `plantilla_pib.html`, `portada.html` y `build_pib.py` permiten reconstruirla. `informacion.js` genera las lecturas por elemento; `pib.js` y `mapa_pib.js` conservan datos y cálculos del aprobado. `bec.css`, `bec.js` y `tokens.json` son copias exactas del kit original. `cabecera.html`, `cabecera.css`, `cabecera.js` y `licencias_cabecera.txt` acompañan la cabecera extraída.

Ejecuta `python build_pib.py` en esta carpeta. Dentro del proyecto se vuelve a extraer la cabecera de la portada; fuera del proyecto se reutilizan los archivos de cabecera incluidos. El builder comprueba la huella de `datos.json` antes de generar el HTML.

## Verificación

Desde `sitio/`: `./.venv/Scripts/python.exe pruebas/tableros/pib/verificar_kit.py`.

Pasaron 62 configuraciones comparadas con el aprobado (21 años en ambas vistas, ocho departamentos y 12 actividades): coinciden tarjetas, detalles, tendencias, resúmenes, fuentes y todas las series. Los datos embebidos coinciden exactamente y el CSV es idéntico byte por byte. No se modifica el aprobado ni el kit original.

Chromium: ambas vistas a 1440 y 390 px, sin desplazamiento horizontal de página; cabecera con la marca trasladada de 76 y 149,59375 px, respectivamente; filtros, ayuda/foco de iconos, submenús por teclado y Escape, lecturas de todos los elementos de los 13 gráficos, municipios mediante teclado, selección de año por ratón/teclado/toque, CSV y movimiento reducido. Sin errores JavaScript ni recursos fallidos. Informe: `sitio/pruebas/tableros/pib/verificacion_kit.json`; capturas: `capturas_kit/` en esa carpeta de pruebas.

## Límites

La verificación usa Chromium y sus eventos de teclado/toque; no se realizó una auditoría con lectores de pantalla ni dispositivos físicos. El aislamiento CSS requiere un navegador con soporte para `@scope`. Los enlaces de la cabecera apuntan a la estructura del proyecto: extraer solamente este kit fuera de ella permite ejecutar el PIB, pero los destinos del portal requieren conservar esa estructura. Las cifras se verifican contra el aprobado, sin un nuevo cotejo externo con publicaciones del DANE. Véase `observaciones_estadisticas.md`.
