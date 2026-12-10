# Ficha de descarga manual — SIPSA, precios mayoristas de Cartagena, Bazurto (mensual)

1. **Qué es:** precio promedio, mínimo y máximo mensual por artículo en la central mayorista de Cartagena (Bazurto). Es la fuente de `fact_pprom.csv` y sus 3 tablas auxiliares.

2. **Sistema / URL exacta:** DANE, SIPSA, «Consulta de precios mayoristas» (Pentaho SIPSAV17):
   https://apps.dane.gov.co/pentaho/api/repos/%3Apublic%3ASIPSA%3ASIPSAV17.wcdf/generatedContent
   (se llega desde https://www.dane.gov.co/index.php/estadisticas-por-tema/agropecuario/sistema-de-informacion-de-precios-sipsa)

3. **Selecciones exactas:**
   1. **Fuente:** «Cartagena, Bazurto» (solo esa).
   2. **Grupo:** los 8.
   3. **Producto:** todos (382 en la lista).
   4. **Periodicidad:** «Mensual».
   5. **Periodo:** **un año por descarga**, escogiendo las fechas con el calendario (no escribiéndolas). Un periodo de varios años devuelve la tabla vacía.
   6. Esperar a que se llene la tabla de abajo y clic en «Exportar».
   7. Renombrar a `AAAA-MM-DD_dane-sipsa-consulta-precios_bazurto-mensual_<año>.xlsx` (fecha de la descarga) y guardar en esta carpeta.
   - Si dos archivos traen el mismo mes, el script se queda con el del archivo más reciente (por nombre). Los archivos vacíos se ignoran.

4. **Por qué no se automatizó:** es el mismo sistema Pentaho de la Consulta Dinámica del IPC, que bloquea las llamadas automáticas (ver `Asistente/05_DESCARGAS_MANUALES.md`). Las series que el DANE publica en Excel (`anex-SIPSA-SerieHistoricaMayorista-<año>.xlsx`) traen solo el precio promedio, sin mínimo ni máximo, y su promedio no coincide exactamente con este.

5. **Quién y cuándo:** Liced Xiomara Cuadros Toquica, 7-oct-2026 (6 descargas: 2021, 2022, 2023, 2024, 2025 y ene-sep 2026).

6. **Cada cuánto:** **mensual.** Basta con bajar de nuevo **el año en curso** (y el anterior en enero). Los años cerrados no cambian. El 6-oct-2026 el servidor estuvo caído varias horas: si no carga, intentar más tarde.

7. **Verificación rápida:**
   - Aceite girasol, enero 2021: promedio 8 030, mínimo 7 778, máximo 8 519.
   - Aceite girasol, enero 2025: promedio 12 421, mínimo 12 037, máximo 13 426.
   - Comparado con el archivo anterior del tablero (ene-2021 a ene-2026): 6 274 de 6 274 filas idénticas.
