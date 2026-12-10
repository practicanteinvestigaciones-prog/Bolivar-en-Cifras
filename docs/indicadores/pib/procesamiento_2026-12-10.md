# Procesamiento local: revisión del 10 de diciembre de 2026

Se adaptaron las rutas y los imports del proceso a `bolivar_en_cifras.procesamiento`, conservando las operaciones tabulares existentes. Las entradas permanecen en `datos/datos_crudos/pib/` y las salidas se generan en `.trabajo_datos/procesados/pib/`.

Se ejecutó `codigo/pib/pib.py` con los insumos locales y se compararon las tablas con `datos/datos_procesados/pib/`. Las filas, columnas y valores coinciden, con tolerancia relativa y absoluta de `1e-10`. La prueba automática utiliza una carpeta temporal distinta y comprueba las huellas de los insumos antes y después.

| Tabla | Filas |
|---|---:|
| `act_economica.csv` | 315 |
| `per_capita.csv` | 693 |
| `pib_bolivar.csv` | 189 |
| `tabla_actividades.csv` | 15 |
| `tasa_act_economica.csv` | 2400 |
| `tasa_crecimiento.csv` | 180 |

Esta revisión acredita reproducción de referencias locales. No actualiza las publicaciones oficiales ni sustituye el HTML aprobado.

Configuración y límites: [guía de procesamiento](../../procesamiento.md). Evidencia: [procesamiento_etapa3.json](../../procesamiento_etapa3.json).
