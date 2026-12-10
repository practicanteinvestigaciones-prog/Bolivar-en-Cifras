# Procesamiento local: revisión del 10 de diciembre de 2026

Se adaptaron las rutas y los imports del proceso a `bolivar_en_cifras.procesamiento`, conservando las operaciones tabulares existentes. Las entradas permanecen en `datos/datos_crudos/demografia/` y las salidas se generan en `.trabajo_datos/procesados/demografia/`.

Se ejecutó `codigo/demografia/demografia.py` con los insumos locales y se compararon las tablas con `datos/datos_procesados/demografia/`. Las filas, columnas y valores coinciden, con tolerancia relativa y absoluta de `1e-10`. La prueba automática utiliza una carpeta temporal distinta y comprueba las huellas de los insumos antes y después.

| Tabla | Filas |
|---|---:|
| `defunciones.csv` | 322 |
| `demografia.csv` | 414 |
| `nacimientos.csv` | 322 |
| `piramide_poblacional.csv` | 8280 |

Esta revisión acredita reproducción de referencias locales. No actualiza las publicaciones oficiales ni sustituye el HTML aprobado; el proceso base no incluye todos los importadores adicionales de mortalidad, causas y cortes vitales.

Configuración y límites: [guía de procesamiento](../../procesamiento.md). Evidencia: [procesamiento_etapa3.json](../../procesamiento_etapa3.json).
