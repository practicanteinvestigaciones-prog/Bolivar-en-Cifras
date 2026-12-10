# Base FOB de la balanza — 8 de diciembre de 2026

Por instrucción del usuario se aplicó la base de valoración de la [balanza comercial del DANE](https://www.dane.gov.co/index.php/estadisticas-por-tema/comercio-internacional/balanza-comercial): exportaciones FOB menos importaciones FOB. La cobertura del tablero se calcula como exportaciones FOB / importaciones FOB × 100. Esta definición explícita de cobertura es un indicador derivado del tablero, sin atribuir su publicación al DANE.

## Fuente y transformación

`codigo/comercio_exterior/kit/generar_importaciones_fob.py` lee `VALOR_FOB_USD` de `datos/datos_crudos/comercio_exterior/ImpBol2018-2026.csv`. Usa aritmética decimal, agrupa por mes, nombre empresarial exacto, país, aduana y subpartida y alinea los resultados con los grupos del detalle existente. Normaliza países con la misma regla de acentos y caracteres de las dimensiones del detalle. Rechaza claves faltantes, adicionales o duplicadas, valores inválidos y diferencias CIF superiores a medio centavo por grupo. No estima FOB restando porcentajes ni factores al CIF.

Los 483.085 registros originales se conciliaron con los 305.307 grupos de importaciones: el CIF original coincide por grupo con el detalle conservado. El FOB se guarda en un complemento `importaciones_fob.json.gz`; `procedencia_fob.json` registra las huellas, los totales mensuales y las excepciones territoriales preexistentes. El constructor verifica que el complemento corresponde a la huella del detalle y lo incorpora únicamente al HTML de revisión.

Se conservan los archivos originales, cubos, JSON base, detalle CIF y HTML aprobado. La versión anterior de plantilla, constructor y HTML de revisión está en `archivo_versiones/comercio_exterior/2026-12-08-antes-metodologia-dane/`.

## Interfaz y descarga

La balanza, su comparación anterior y la cobertura usan FOB en ambos flujos, con el mismo periodo y filtros. Se conserva el corte común enero–julio de 2026 y la comparación con enero–julio de 2025. Sin importaciones FOB, la cobertura indica «No calculable».

Con el universo local y sin filtros temáticos, 2025 presenta exportaciones FOB de US$ 3.245.497.427,30 e importaciones FOB de US$ 3.753.649.381,22: déficit de US$ 508.151.953,92 y cobertura de 86,46 %. Enero–julio de 2026 presenta déficit de US$ 1.043.892.474,46 y cobertura de 64,92 %. La precisión visible de las tarjetas conserva el formato del kit.

La tarjeta de importaciones y los gráficos conservan CIF, identificado explícitamente. La tarjeta también informa su equivalente FOB. El Sankey representa bandas CIF/FOB, pero su balanza central, Dato clave y ayuda calculan FOB−FOB y explican la diferencia. La ayuda mensual calcula su balanza con el FOB original del mes; no calcula saldo cuando falta uno de los flujos.

El CSV añade `Valor FOB USD` al detalle del año y a la serie histórica, manteniendo `Valor USD` y `Base de valoración` de los gráficos. Para reproducir la balanza se resta el FOB importado del FOB exportado dentro de una misma vista y periodo. No sumar las columnas de valoración entre sí ni las dos vistas.

## Alcance territorial

Este cambio adopta la valoración de la balanza DANE sobre el universo local existente; no certifica una serie departamental oficial ni actualiza las fuentes. El extractor anterior incluye por excepción a Reficar aunque figure con otro departamento de destino: hay 13 registros de importación con `BOGOTA DC` y 11 con `DEPARTAMENTOS VARIOS`. Se conservan para no alterar el universo territorial en esta corrección de valoración y se informa en el pie del tablero. El generador bloquea cualquier destino externo que no corresponda al NIT preexistente de Reficar. El tratamiento territorial requiere un cotejo específico antes de atribuir resultados departamentales al DANE.

## Reproducción y evidencia

Desde `sitio/`, con `.venv/Scripts/python.exe`:

1. `codigo/comercio_exterior/kit/generar_importaciones_fob.py`
2. `codigo/comercio_exterior/kit/build_comercio_exterior_kit.py`
3. `pruebas/tableros/comercio_exterior/verificar_metodologia_dane.py`
4. `pruebas/tableros/comercio_exterior/auditar_revision.py`

La prueba FOB coteja independientemente 103 meses contra los originales, 49 combinaciones de filtros, tres CSV (detalle e histórico), saldo del Sankey, tarjetas, ausencia de saldo sin cobertura, tamaños 1440/390/320 y huellas de los originales protegidos. Guarda informe y capturas en `pruebas/tableros/comercio_exterior/metodologia_dane_20261208/`.

La auditoría general de la revisión también pasó: 51 combinaciones, tres CSV con valores originales CIF/FOB, enlaces locales, teclado, redimensionamiento y movimiento reducido, sin errores de navegador. Se inspeccionaron visualmente las capturas de escritorio y móvil.
