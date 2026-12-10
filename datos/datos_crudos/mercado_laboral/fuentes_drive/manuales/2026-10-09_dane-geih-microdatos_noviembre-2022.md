# Ficha de descarga manual — GEIH, microdatos de noviembre de 2022

| Campo | Valor |
|---|---|
| **Tema** | Mercado laboral (Bloque 2: ocupados por nivel educativo) |
| **Entidad** | DANE |
| **Operación** | Gran Encuesta Integrada de Hogares (GEIH) 2022 — catálogo de microdatos 771 |
| **Página** | https://microdatos.dane.gov.co/index.php/catalog/771/get-microdata |
| **Archivo a bajar** | `Noviembre_2022_Marco_2018.act.zip` |
| **Dónde guardarlo** | esta carpeta: `Data_original/_descargas_manuales/Mercado laboral/` (sin descomprimir) |
| **Por qué es manual** | el botón de descarga del catálogo pide reCAPTCHA |
| **Quién y cuándo** | Liced Cuadros · (fecha en que lo bajes) |
| **Cada cuánto** | una sola vez (es un dato histórico que no cambia) |

## Por qué hace falta

En la carpeta compartida «Modulos GEIH», el archivo
`Caracteristicas_generales_seguridad_social_en_salud_y_educacion_2022.dta` no trae noviembre, y en el
archivo anual `GEIH_2022.dta` noviembre viene con la columna de nivel educativo (P3042) vacía
(comprobado el 9-oct-2026). Sin noviembre, los ocupados por nivel educativo de 2022 quedan un 8 % por
debajo (Bolívar: 837 162 en vez de 934 941).

## Cómo lo usa el script

`mercado_laboral_bloque2.py` busca en esta carpeta un ZIP con «Noviembre_2022» en el nombre, toma de
adentro el módulo «Características generales, seguridad social en salud y educación» (CSV) y usa sus
columnas DIRECTORIO, SECUENCIA_P, ORDEN y P3042 para completar noviembre.

## Comprobación

Después de correr el script, «Bolívar 2022» debe dar **934 941 ocupados** (igual que el original y que el
total de ocupados del Bloque 1).
