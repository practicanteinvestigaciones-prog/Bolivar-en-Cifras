# Observaciones estadísticas: Comercio exterior

**Actualización del 8 de diciembre de 2026:** por instrucción del usuario se cambió la base de balanza y cobertura de la copia de revisión a FOB/FOB. Los comentarios de conservación de fórmulas y el pendiente FOB–CIF que siguen describen la revisión anterior. Véase [la actualización metodológica](metodologia_dane_2026-12-08.md), incluidas sus limitaciones territoriales. Los originales permanecen intactos.

No se alteraron datos aprobados, resultados, formulas ni metodologia. El JSON base conserva su huella. El detalle usado para los filtros, mapas y rankings se construye desde `Fact_exp.csv` y `Fact_imp.csv`.

## Reconciliacion de datos

`generar_datos_detalle.py` procesó 104.383 filas de exportaciones y 305.307 de importaciones. Las diferencias anuales frente a los agregados redondeados del JSON base van de -42,11 a +26,85 USD; corresponden al redondeo del agregado preexistente. No se cambió ninguna cifra aprobada.

Caso combinado validado: 2025, febrero, subpartida 3903900000, Argentina y Aduanas de Cartagena para exportaciones. `Fact_exp.csv` arroja 10 filas y US$ 611.295,14 FOB; `Fact_imp.csv` arroja 4 filas y US$ 43.613,52 CIF. El CSV descargado conserva las 14 filas y concilia exactamente con ambos cubos. La aduana de salida solo filtra exportaciones; importaciones mantienen su campo de aduana presentada.

## Mapas y cobertura

Para 2025, las geometrías cubren 81,15 % del valor de importaciones por origen y 94,52 % del valor de exportaciones por destino. Las categorías comerciales sin polígono, incluidas zonas francas, se conservan en el CSV completo y no se representan como países. La fuente cartográfica Natural Earth 1:50m es de dominio público; ver `PROCEDENCIA_GEO.md`. Los alias para normalizar nombres de países están en `mapAliases` dentro de la plantilla.

La evidencia reproducible de viewport, filtros, descarga, teclado/toque, movimiento reducido y hash del aprobado está en `capturas_kit/verificacion_graficos.json`.


El JSON base contiene algunos signos de interrogacion en cadenas de nombres (por ejemplo, nombres de empresas como `Compa?ia`). Se conservaron literalmente para no alterar los datos; los textos nuevos de interfaz y etiquetas de filtros se comprobaron en Unicode.


## Cotejo completo y advertencia de valoración — 8 de diciembre de 2026

Los extractos originales locales (385.183 registros de exportaciones y 483.085 de importaciones) concilian por mes con los cubos. El detalle incrustado concilia registro por registro: 104.383 exportaciones y 305.307 importaciones. No se modificaron las fuentes ni el detalle. La serie cubre agosto de 2026 en exportaciones y julio en importaciones; los resúmenes de 2026 usan enero–julio.

Queda pendiente la denominación y base de valoración de Balanza comercial: el cálculo conservado resta importaciones CIF de exportaciones FOB; el DANE publica la balanza en FOB para ambos flujos. La interfaz advierte esta diferencia. La decisión de renombrar o incorporar importaciones FOB requiere validación del responsable estadístico. Evidencia, fuentes oficiales y alcance en [la revisión completa](revision_2026-12-08.md).
