# Procesamiento local: revisión del 10 de diciembre de 2026

Se adaptaron las rutas y los imports del proceso a `bolivar_en_cifras.procesamiento`, conservando las operaciones tabulares existentes. Las entradas permanecen en `datos/datos_crudos/finanzas_publicas/` y las salidas se generan en `.trabajo_datos/procesados/finanzas_publicas/`.

Se ejecutó `codigo/finanzas_publicas/finanzas_publicas.py` con los insumos locales y se compararon las tablas con `datos/datos_procesados/finanzas_publicas/`. Las filas, columnas y valores coinciden, con tolerancia relativa y absoluta de `1e-10`. La prueba automática utiliza una carpeta temporal distinta y comprueba las huellas de los insumos antes y después.

| Tabla | Filas |
|---|---:|
| `FinanzasPublicas1.csv` | 1254 |

Esta revisión acredita reproducción de referencias locales. No actualiza las publicaciones oficiales ni sustituye el HTML aprobado.

Configuración y límites: [guía de procesamiento](../../procesamiento.md). Evidencia: [procesamiento_etapa3.json](../../procesamiento_etapa3.json).
