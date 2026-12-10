# Costo de vida: tablero aprobado con el kit BEC

La versión vigente está en [costo_de_vida.html](../../../../tableros/aprobados/economicos/costo_de_vida/costo_de_vida.html). Incluye las tres vistas de `precios_7.html`: Inflación, Bazurto y Cultivos y ganado. El HTML aprobado anterior no existía. La entrega v7 y su código fuente se conservan intactos en `archivo_versiones/costo_de_vida/2026-12-08-aprobacion-kit/fuentes_originales/v7_original/`.

## Construcción

Desde `sitio/`:

```powershell
.venv/Scripts/python.exe codigo/costo_de_vida/kit/build_costo_de_vida_kit.py
.venv/Scripts/python.exe pruebas/tableros/costo_de_vida/verificar_kit.py
```

El generador lee el HTML v7 y conserva literalmente su JSON y sus cálculos. `procedencia.json` fija las huellas de esa fuente y del JSON y detiene la reconstrucción si cambia el original. `ajustes.css` aplica el kit después de los estilos funcionales del prototipo, dentro de `.tablero-bec`; `interacciones.js` conecta el runtime BEC y la descarga. Los recursos locales se guardan en `recursos/tableros/costo_de_vida_kit/`.

## Aplicación del kit

- Cabecera vigente con marca única, portada de paisaje inline, título en mayúsculas, subrayado naranja y territorio dinámico. El territorio distingue las ciudades del IPC, Bazurto y el departamento agropecuario.
- Tipografía IBM Plex Sans en texto, cifras y gráficos, paleta vigente, tarjetas y chips, pestañas en píldora, paneles y sombras del kit. Contadores, animaciones y ayudas respetan movimiento reducido.
- Vistas accesibles con flechas del teclado; filtros agrupados con CSV a la izquierda y restablecimiento a la derecha. Se conservan las fechas independientes de IPC y Bazurto, filtros dependientes, enlaces con estado y las acciones gráficas existentes.
- Dato clave visible y dinámico en cada panel. Ayudas de gráficos con identificación, periodo, valor, descripción e interpretación; consulta con ratón, toque y teclado. Los títulos mantienen sus definiciones y Escape las cierra.
- Las tablas plegables que repetían las descargas dejan de ser visibles. Su lógica original permanece como fuente de las series descargables; los detalles municipales agrícolas y pecuarios se exportan directamente del JSON.

## Descarga y alcance de los filtros

El CSV usa UTF-8 con BOM, separador `;` y coma decimal. Columnas: Vista, Territorio, Periodo, Clasificación, Código, Código municipio, Indicador, Valor, Unidad y Tipo de dato. Vacío conserva ausencia de dato y cero conserva un cero observado. No se deben sumar vistas ni indicadores distintos.

- Inflación: serie histórica de la ciudad, rango de ciudades, tendencia calculada, comparación de ciudades del mes elegido y todas las observaciones históricas por división COICOP. Año/Mes identifican el periodo destacado y el ranking, mientras los gráficos históricos conservan sus periodos.
- Bazurto: serie histórica del producto elegido (promedio, mínimo, máximo y tendencia) y abastecimiento histórico total de la plaza. El producto no filtra el abastecimiento, porque la fuente no contiene esa separación. Mínimos originales cero permanecen tratados como sin dato en el rango, según la lógica preexistente.
- Cultivos y ganado: detalle agrícola municipal del departamento y año elegido, resumen por cultivo con rendimiento, serie histórica del área por grupo y todos los registros municipales pecuarios históricos del departamento. Año destaca un periodo de los gráficos históricos; no recorta sus series. No se limita el detalle a municipios o cultivos visibles en un gráfico.

Las tendencias conservan el cálculo original y se identifican como cálculos, no datos observados ni pronósticos. La adaptación no modifica la metodología estadística de la entrega. El usuario aprobó el kit BEC el 8 de diciembre de 2026; el HTML vigente ocupa una ruta estable en Económicos.

## Evidencia y límites

La evidencia reproducible se guarda en `pruebas/tableros/costo_de_vida/evidencia_kit/`: informe y capturas de las tres vistas en escritorio y móvil. La prueba contrasta el JSON completo con el original; recorre ciudades, productos, departamentos y años; concilia las tres descargas; comprueba controles, ayudas, movimiento, enlaces y redimensionamiento hasta 320 px.

En la revisión visual del 8 de diciembre de 2026 se inspeccionaron las tres vistas en escritorio y móvil. Se sustituyó el paisaje portuario que aparecía en Cultivos y ganado por una ilustración rural estilizada; IPC y Bazurto conservan el paisaje de Cartagena. También se limitó la altura de las ayudas flotantes para que no oculten gran parte del gráfico en pantallas estrechas.

Resultado funcional: **234 selecciones** renderizadas, tres CSV cotejados celda por celda, las tres vistas a 1440/1024/768/390/320 px sin desbordamiento, teclado y movimiento reducido correctos, cero errores de navegador. Se corrigió una ayuda pendiente de ECharts al redimensionar y la permanencia de mensajes «sin dato» al volver a observaciones disponibles. En móvil, el calendario de abastecimiento oculta las etiquetas que se superponían; sus valores siguen disponibles con toque, teclado y CSV.

Esta adaptación no realizó un nuevo cotejo con publicaciones externas del DANE, UPRA o ICA. La fuente y sus advertencias previas están en `archivo_versiones/costo_de_vida/2026-12-08-aprobacion-kit/fuentes_originales/v7_original/inflacion_bitacora.md` y en el pie de cada vista. La serie SIPSA de precios, las coberturas distintas y los censos pecuarios parciales conservan los límites documentados de la entrega. La copia de revisión, sus recursos y la huella de aprobación están en `archivo_versiones/costo_de_vida/2026-12-08-aprobacion-kit/`.
