# Ficha de descarga manual — GEIH, factor de expansión departamental 2025

| Campo | Valor |
|---|---|
| **Tema** | Mercado laboral (Bloque 2: ocupados por educación, actividad e ingreso) |
| **Entidad** | DANE |
| **Operación** | GEIH — Factores de Expansión Departamental 2007-2025 (catálogo de microdatos 789) |
| **Página** | https://microdatos.dane.gov.co/index.php/catalog/789/get-microdata |
| **Archivo** | `Factor expansion departamental 2025.zip` (12 MB; trae `DTA/TOTAL_25.DTA`, `CSV/TOTAL_25.CSV` y `SAV/TOTAL_25.SAV`) |
| **Dónde está** | esta carpeta: `Data_original/_descargas_manuales/Mercado laboral/` (sin descomprimir) |
| **Por qué es manual** | el botón de descarga del catálogo pide reCAPTCHA |
| **Quién y cuándo** | Liced Cuadros · 13-oct-2026 |
| **Cada cuánto** | una vez al año, cuando el DANE publique el factor del año siguiente (sale junto con el anexo departamental, hacia abril) |

## Contenido (comprobado el 13-oct-2026)

748 277 personas, columnas DIRECTORIO, SECUENCIA_P, ORDEN, MES (1 a 12), DPTO y FEX_DPTO: el mismo
formato que `TOTAL_2024.dta` de «Modulos GEIH». 23 departamentos (sin Bogotá ni los 9 departamentos
nuevos). Suma del factor: 43,5 millones de personas (2024: 43,1 millones).

## Cómo lo usa el script

`mercado_laboral_bloque2.py` busca primero `TOTAL_2025.dta` en `Modulos GEIH\MODULOS GEIH_2025`; si no
está, toma el DTA de este ZIP. Para años siguientes basta con dejar aquí el ZIP de ese año.
