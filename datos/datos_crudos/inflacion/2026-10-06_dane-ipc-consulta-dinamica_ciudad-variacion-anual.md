# Ficha de descarga manual — IPC, Consulta Dinámica del DANE (ciudad-variacion-anual)

1. **Qué es:** Variación anual del IPC por ciudad (total canasta). Es la fuente de `fact_IPC_anual.csv`.

2. **Sistema / URL exacta:** DANE, Consulta Dinámica del Índice de Precios al Consumidor (IPCV7):
   https://apps.dane.gov.co/pentaho/api/repos/%3Apublic%3AIPC%3AIPCV7.wcdf/generatedContent
   (también se llega desde https://www.dane.gov.co/index.php/estadisticas-por-tema/precios-y-costos/indice-de-precios-al-consumidor-ipc)

3. **Selecciones exactas, en orden:**
   1. Abrir la URL y esperar a que cargue.
   2. Marcar las casillas ☑ Año, ☑ Mes, ☑ Cobertura Geográfica, ☑ Ciudad, ☑ Nivel de ingresos, ☑ Niveles de Canasta (las casillas agregan esas columnas al archivo).
   3. **Año:** 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026 (8 años; en la próxima descarga, agregar el año nuevo cuando exista).
   4. **Mes:** los 12.
   5. **Cobertura Geográfica:** «Total Nacional y Ciudades».
   6. **Ciudad:** las 23 (todas, incluida «Otras areas urbanas»).
   7. **Nivel de ingresos:** «Total Nivel de Ingresos».
   8. **Niveles de Canasta:** «TOTAL CANASTA».
   9. **Valor a Graficar:** «Variación anual».
   10. Clic en «Ejecutar», luego en «Exportar». El archivo baja con extensión .xlsx pero es un Excel antiguo (.xls); se deja así.
   - Renombrar el archivo a `AAAA-MM-DD_dane-ipc-consulta-dinamica_ciudad-variacion-anual.xlsx` (fecha de la descarga) y guardarlo en esta carpeta.

4. **Por qué no se automatizó:** la Consulta Dinámica del DANE (Pentaho) devuelve error de servidor (501) en toda llamada automática, y un intento con navegador automatizado disparó el firewall del sitio («Web Page Blocked»). Así lo documenta `Asistente/05_DESCARGAS_MANUALES.md`, y el encargo prohíbe volver a intentarlo con un programa. Los anexos que el DANE publica en la página del IPC (`anex-IPC-…`) son solo nacionales, no por ciudad ni por división.

5. **Quién y cuándo:** Liced Xiomara Cuadros Toquica, 6-oct-2026.

6. **Cada cuánto:** **mensual.** El DANE publica el IPC de cada mes hacia el día 5-8 del mes siguiente. Próximo turno: IPC de septiembre de 2026, hacia el 8 de octubre de 2026. Se repite la consulta completa (desde 2019), no solo el mes nuevo, porque el archivo reemplaza al anterior. Se guarda con la fecha de la nueva descarga y el script toma siempre el más reciente.

7. **Verificación rápida:**
   - 2 116 filas de datos (23 ciudades × 92 meses, ene-2019 a ago-2026).
   - Cartagena de Indias, enero de 2019: 3,31 %.
   - Medellín, enero de 2019: 3,82 %.
