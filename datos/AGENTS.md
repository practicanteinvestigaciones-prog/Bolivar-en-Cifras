# Continuidad de datos y tableros

Lee también el [mapa de carpetas](../docs/arquitectura.md) y la [guía de datos](README.md).

## Estructura vigente

- `datos/datos_crudos/<indicador>/`: archivos originales. No editar ni reemplazar; conserva los nombres y la procedencia.
- `datos/datos_procesados/<indicador>/`: tablas preparadas para análisis y tableros. Guarda las dimensiones comunes en `dimensiones/` y `geografia/`.
- `tableros/aprobados/`: HTML aprobados, organizados por rubro e indicador.
- `tableros/para_revision/`: propuestas pendientes. No sustituir un aprobado antes de recibir aprobación explícita.
- `codigo/`, `plantillas/`, `recursos/`, `pruebas/` y `docs/indicadores/`: compiladores, plantillas, dependencias, pruebas y bitácoras, respectivamente.
- `archivo_versiones/`: entregas anteriores y fuentes de referencia conservadas.

No recrees `datos/entrega_yolvis/` ni guardes allí copias auxiliares. No dupliques tableros aprobados en otra carpeta de archivo.

## Reglas de trabajo

- Comprueba fuentes, definición, período, unidad, cobertura territorial y cortes antes de afirmar que una cifra es correcta.
- Mantén los originales y registra cualquier transformación en una bitácora dentro de `docs/indicadores/<tema>/`.
- Los HTML aprobados son salidas autónomas con datos incrustados. Para regenerarlos, usa su builder en `codigo/<tema>/`, la plantilla en `plantillas/<tema>/` y los datos locales; conserva el HTML aprobado hasta verificar una compilación nueva.
- Prueba los filtros dependientes y cada gráfico en escritorio y celular. Comprueba consola, errores de carga y enlaces locales. Registra qué fue probado y qué quedó limitado por una dependencia externa.
- Usa el estándar visual documentado en las bitácoras. Mantén accesibles los mensajes de cobertura temporal cuando un indicador tenga años distintos.
- Los datos de Seguridad suman `CANTIDAD`; comparan cortes parciales contra el mismo tramo del año previo. Las tasas por 100.000 usan proyecciones municipales del DANE del mismo año. No registrado y cero reportado son categorías distintas cuando la fuente las distingue.
- Demografía usa proyecciones DANE, Estadísticas Vitales y el Cuadro 5 de Defunciones No Fetales; las causas están agrupadas con la lista OPS 6/67 basada en CIE-10. Conserva los cortes y estados de revisión descritos en la bitácora.
- PIB aprobado incorpora las pestañas El Caribe y Bolívar en contexto. Las cifras municipales, tasas y posiciones deben seguir la metodología de la bitácora PIB y sus anexos; no mezcles valores de diferentes unidades o años.

## Estado registrado el 2 de diciembre de 2026

- La carpeta `entrega_yolvis` fue distribuida por tipo de archivo y retirada después de quedar vacía.
- Los tableros aprobados y los prototipos están separados en `tableros/`; los anteriores se conservan en `archivo_versiones/`.
- Prueba funcional inicial con Chromium: Demografía, Seguridad, PIB y Finanzas públicas respondieron a los filtros probados. En Educación, los filtros de mapa y ejes no respondieron después de seleccionar valores dependientes. En varias páginas, ECharts no cargó al abrir archivos locales; la revisión de esos gráficos debe repetirse con la biblioteca local para distinguir fallos de red y de la página.
- Sigue pendiente la descarga de algunos archivos grandes de Drive. El [inventario](../docs/datos/indice_drive.md) registra los IDs que no se pudieron descargar y los conjuntos ya locales.
