# Cotejo de Finanzas públicas

## Series históricas de CHIP

Se comparó el CSV procesado por año, trimestre, código de cuenta y sección presupuestal. Para construir la clave se quitaron las comillas y espacios sobrantes de los códigos y se uniformaron las tildes y los espacios de las secciones. Los montos se cotejaron en pesos corrientes, sin redondeo. [CSV procesado](https://drive.google.com/file/d/10ekFkBfD_UcAo4iju8K7gUDHhvDgzHVf/view) · [Histórico CHIP](https://drive.google.com/file/d/1PO9L_OHYNsOZFjhbihpR6g57H0o9UT8P/view) · [Pagos CHIP/CUIPO](https://drive.google.com/file/d/1GvcxEykp1m6lXwz9OY1lQJZMOAUorpGm/view) · [Ficha de procedencia](https://docs.google.com/document/d/1gh07mloIfYazwS2BSM4M07_2hTe3k983/edit)

| Período | Ingresos iguales al histórico | Gastos iguales a pagos CHIP/CUIPO |
| --- | ---: | ---: |
| 2021 T2 | 20 | 39 |
| 2021 T3 | 20 | 41 |
| 2021 T4 | 20 | 42 |
| 2022 T1 | 20 | 39 |
| 2022 T2 | 20 | 41 |
| 2022 T3 | 20 | 44 |
| 2022 T4 | 20 | 46 |
| **Total** | **140** | **292** |

Los 292 gastos también coinciden con el histórico CHIP. En los cruces hubo 432 claves únicas en el CSV procesado para estos años, sin claves faltantes, adicionales ni duplicadas. La serie empieza en 2021 T2. El cotejo usa los archivos de CHIP guardados en Drive.

Se compararon también las **1.254 filas** incrustadas en `finanzas_publicas_5.html` con el CSV procesado, desde 2021 T2 hasta 2026 T2. Todas las claves y montos coinciden.

## Cortes de 2026 en CUIPO

El 25 de noviembre de 2026 se consultó la API pública para el Departamento de Bolívar (código 111313000). Se tomó `total_recaudo` de la cuenta 1 y se sumó `pagos` de la cuenta 2 para las cinco secciones, con `nom_vigencia_del_gasto` igual a `VIGENCIA ACTUAL`. Los períodos en la API son `20260601` y `20260901`, con valores acumulados hasta el fin del trimestre. [Ingresos CUIPO](https://www.datos.gov.co/d/9axr-9gnb) · [Gastos CUIPO](https://www.datos.gov.co/d/4f7r-epif)

| Período | Recaudo | Pagos |
| --- | ---: | ---: |
| 2026 T2 | $1.285.976.170.263 | $913.392.776.061 |
| 2026 T3 | $1.874.840.675.842 | $1.564.930.613.473 |

El cruce detallado con CUIPO de 2023 T1 a 2026 T2 coincide en **822 de 822 montos** (248 de recaudo y 574 de pagos), sin claves faltantes ni adicionales para las cuentas del tablero. El cotejo registrado el 23 de noviembre de 2026 solo había encontrado recaudo a septiembre. La consulta del 25 de noviembre devuelve también pagos a septiembre. El CSV procesado y el HTML de versión 5 siguen con corte en junio.

Para 2026 T3, CUIPO devuelve **17 cuentas de ingresos y 45 combinaciones de cuenta y sección de pagos** dentro de las cuentas del tablero. Están presentes todas las claves de junio. Se añaden dos combinaciones de pagos para la cuenta 2.1.3, correspondientes a Asamblea y Contraloría. En Asamblea, los pagos acumulados de la cuenta 2.1.2 bajan de $1.152.984.686 en junio a $525.962.223 en septiembre. La diferencia que se obtendría al restar los acumulados es −$627.022.463. Esta caída está en la fuente y conviene revisarla si se incorpora el corte.
