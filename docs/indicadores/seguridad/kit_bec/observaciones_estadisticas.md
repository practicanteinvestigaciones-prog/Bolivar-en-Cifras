# Observaciones estadísticas · propuesta BEC de Seguridad

No se modificaron cifras, fórmulas, metodologías, fuentes ni cortes. El bloque de datos de la copia coincide con el aprobado, SHA-256 `8efe46282f5b894f7afc3a64d487750355121aabe6a3a8dbb80e1d21c5706deb`.

La adaptación visual no constituye una auditoría de los datos. Se mantienen como antecedentes los hallazgos documentados en `../seguridad_bitacora.md`: cobertura parcial en 2026, datos sin género/edad o sin medio reportado y discrepancias del Power BI 2025 frente a algunos CSV que no se han verificado. No se alteraron ni se reinterpretaron resultados a partir de esos hallazgos.

La descarga CSV sigue la semántica de los filtros: exporta las observaciones fuente que corresponden al delito, año y filtros territoriales/demográficos/de medio activos. Incluye el detalle disponible por fecha y dimensiones del registro, no solo el top del gráfico. La fuente no ofrece mayor desagregación que `CANTIDAD` por observación; no se expanden cantidades en filas ficticias. Los indicadores de tasa se construyen con casos y población proyectada del mismo territorio y año, sin sustituir valores faltantes.

Revisión del 7 de diciembre de 2026: la descarga incluye también los totales anuales y mensuales del histórico completo, porque en ese panel Año solo destaca el punto activo. La columna `Vista` separa estos agregados del detalle del año seleccionado; no sumar esas vistas entre sí. Se conservan periodos parciales y se omiten meses sin cobertura. El CSV incorpora unidad explícita (`casos`), territorio, indicador y fechas de cobertura; no agrega desagregaciones ni recalcula las tasas. Las pruebas de exportación cubren 24 descargas contra el JSON y la serie del tablero. No se detectaron nuevos errores estadísticos en ese alcance.
