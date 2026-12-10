# Mercado laboral

## Aprobación del kit BEC · 8 de diciembre de 2026

El usuario aprobó la adaptación de la entrega v3c con CSV arriba de Restablecer al extremo derecho y sin «Bolívar 2025» debajo del título. Ocupa la ruta aprobada existente `tableros/aprobados/sociales/mercado_laboral/mercado_laboral_v3.html`, utilizada por los tres accesos de la portada. El aprobado anterior y la copia revisada se conservaron en `archivo_versiones/mercado_laboral/2026-12-08-aprobacion-kit/`. Se mantuvieron los datos v3c íntegros. Detalles y alcance de verificación en [kit_bec/README.md](kit_bec/README.md).

## Antecedentes

El 30 de noviembre de 2026 se descargó la versión 3 de Drive, modificada el 24 de noviembre a las 12:33 p. m., hora de Bogotá. El original está en [insumos/drive](../../../archivo_versiones/fuentes_drive/mercado_laboral_v3.html). La [versión aprobada](../../../tableros/aprobados/sociales/mercado_laboral/mercado_laboral_v3.html) se integró a Sociales en la portada de trabajo. [Entrega de Drive](https://drive.google.com/file/d/1TiSeykomDp-hbUHv3Kus5ZXU2Ujg--Au/view)

Se aplicaron la cabecera común, el título en mayúsculas, el pie de fuentes, las definiciones flotantes, las grillas adaptables y el botón de restablecimiento. El selector territorial usa departamentos y agregados conforme a la cobertura de la GEIH. Se añadió una tabla de consulta para la composición de la población en edad de trabajar.

La compilación conserva el bloque de datos incrustado de la entrega. En el cotejo de Bolívar para 2025 se observaron diferencias de hasta dos personas en el HTML de origen.

| Indicador | Control DANE | HTML de Drive |
| --- | ---: | ---: |
| Población de 15 años o más | 1.716.232 | 1.716.233 |
| Fuerza de trabajo | 999.848 | 999.846 |
| Ocupados | 906.036 | 906.035 |
| Desocupados | 93.812 | 93.812 |

La tarjeta de desempleo muestra 9,4 %, cifra que coincide con la referencia a un decimal. El cubo abarca 23 departamentos de 2022 a 2025, con la información metodológica en el tablero. [Control por departamento y sexo](https://drive.google.com/file/d/1L9sWwLYnwhxkQrkgf-K1gVZETehS-XjV/view) · [Bitácora de los cubos de mercado laboral](https://drive.google.com/file/d/1iM1a8Bgmz_AhI2FhiT8LecqoEDrGWmNH/view)

Se comprobó en Chromium a 1.440, 1.024, 850 y 393 px la carga de los gráficos, los filtros generales, el cambio a la vista por departamentos, las definiciones con cursor, teclado y toque, la tabla y el retorno a Inicio. Se abrieron los tres accesos desde la portada. Las pruebas utilizaron la copia local de ECharts.
