# Ficha de descarga manual — IPC, Consulta Dinámica del DANE (ciudad-division)

1. **Qué es:** Variación anual y contribución anual del IPC por ciudad y división de gasto (12 divisiones COICOP). Es la fuente de `fact_ipcgrupo.csv` y sus 4 tablas auxiliares.

2. **Sistema / URL exacta:** DANE, Consulta Dinámica del Índice de Precios al Consumidor (IPCV7):
   https://apps.dane.gov.co/pentaho/api/repos/%3Apublic%3AIPC%3AIPCV7.wcdf/generatedContent
   (también se llega desde https://www.dane.gov.co/index.php/estadisticas-por-tema/precios-y-costos/indice-de-precios-al-consumidor-ipc)

3. **Selecciones exactas, en orden:**
   1. Igual que la descarga «ciudad-variacion-anual» (pasos 1 a 7: mismas casillas, años, meses, cobertura, 23 ciudades y nivel de ingresos).
   2. **Niveles de Canasta:** «DIVISION».
   3. Marcar la casilla ☑ **División** y en su menú seleccionar las **12** divisiones.
   4. Grupo, Clase y Subclase: sin marcar.
   5. **Valor a Graficar:** «Variación anual» y «Contribución anual» (las dos).
   6. Clic en «Ejecutar», luego en «Exportar».
   - Renombrar el archivo a `AAAA-MM-DD_dane-ipc-consulta-dinamica_ciudad-division.xlsx` (fecha de la descarga) y guardarlo en esta carpeta.

4. **Por qué no se automatizó:** la Consulta Dinámica del DANE (Pentaho) devuelve error de servidor (501) en toda llamada automática, y un intento con navegador automatizado disparó el firewall del sitio («Web Page Blocked»). Así lo documenta `Asistente/05_DESCARGAS_MANUALES.md`, y el encargo prohíbe volver a intentarlo con un programa. Los anexos que el DANE publica en la página del IPC (`anex-IPC-…`) son solo nacionales, no por ciudad ni por división.

5. **Quién y cuándo:** Liced Xiomara Cuadros Toquica, 6-oct-2026.

6. **Cada cuánto:** **mensual.** El DANE publica el IPC de cada mes hacia el día 5-8 del mes siguiente. Próximo turno: IPC de septiembre de 2026, hacia el 8 de octubre de 2026. Se repite la consulta completa (desde 2019), no solo el mes nuevo, porque el archivo reemplaza al anterior. Se guarda con la fecha de la nueva descarga y el script toma siempre el más reciente.

7. **Verificación rápida:**
   - 25 392 filas de datos (23 ciudades × 12 divisiones × 92 meses, ene-2019 a ago-2026). El límite del sistema es 65 535 filas por exportación; si algún día se acerca, partir la descarga por años.
   - La primera fila es 2019, Ene, «04000000 - Alojamiento, Agua, Electricidad, Gas Y Otros Combustibles», BARRANQUILLA, con variación y contribución vacías (en 2019 muchas divisiones no tienen variación anual por el cambio de canasta).
   - Comparado con el archivo anterior del tablero: los 23 460 valores de ene-2019 a ene-2026 son idénticos.
