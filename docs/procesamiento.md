# Procesamiento local de datos

Etapa 3, iniciada el 10 de diciembre de 2026. Los módulos activos están en `src/bolivar_en_cifras/procesamiento/`; se derivaron de los auxiliares preservados en `archivo_versiones/fuentes_drive/codigo/`, que se conservan intactos.

## Entradas y salidas

- `entrada(tema)` lee `datos/datos_crudos/<tema>/`. `BEC_ENTRADA_<TEMA>` permite indicar otra carpeta de insumos explícitamente.
- `archivo_entrada(tema, nombre)` prefiere el original preservado. Si no existe, busca el archivo de trabajo en intermedios y descargas, en ese orden.
- `salida(tema)` escribe en `.trabajo_datos/procesados/<tema>/`.
- `descargas(tema)` e `intermedio(tema)` separan nuevas descargas e insumos generados del archivo original.
- `BEC_TRABAJO_DATOS` permite usar una carpeta externa o una ubicación dentro de `.trabajo_datos/`. Se rechazan ubicaciones que puedan sobrescribir las carpetas versionadas del proyecto.
- `BEC_DIMENSIONES` selecciona una carpeta de dimensiones explícita; por defecto se utiliza `datos/datos_procesados/dimensiones/`.

Las funciones de rutas no crean carpetas ni ejecutan procesos al importarse. `.trabajo_datos/` queda excluida de Git. Los HTML aprobados y los CSV procesados de referencia se conservan.

## Módulos compartidos

`config.py` define las rutas anteriores. `dim_municipios.py` conserva la tabla y los alias de los 46 municipios del auxiliar histórico. `dimensiones.py` conserva las traducciones de nombres a códigos, los alias, los meses y la validación de llaves del auxiliar histórico.

La dimensión territorial se lee de la tabla local vigente, preservando ceros iniciales, niveles y pertenencias territoriales. Esta etapa no consulta la DIVIPOLA por red ni redefine la geografía. Las funciones de exportación escriben copias de trabajo.

## Primer proceso adaptado: PIB

Desde la raíz del repositorio:

```powershell
uv run --locked python -X utf8 codigo/pib/pib.py
uv run --locked pytest pruebas/test_procesamiento.py -q
```

Insumos: `datos/datos_crudos/pib/2025_dane_pib-departamental-totaldep.xlsx` y `2025_dane_pib-departamental-activecono.xlsx`. El proceso conserva los cálculos y la selección de cuadros del script existente.

| Tabla reproducida | Filas |
|---|---:|
| `pib_bolivar.csv` | 189 |
| `tasa_crecimiento.csv` | 180 |
| `act_economica.csv` | 315 |
| `tasa_act_economica.csv` | 2.400 |
| `tabla_actividades.csv` | 15 |
| `per_capita.csv` | 693 |

Las seis tablas coinciden con las referencias de `datos/datos_procesados/pib/` en filas, columnas y contenido, con tolerancia numérica relativa y absoluta de `1e-10`. La prueba vuelve a ejecutar el proceso desde una carpeta temporal distinta, verifica las tablas y comprueba las huellas de los anexos antes y después.

Esto verifica la reproducción de las tablas locales. No constituye una nueva aprobación estadística ni actualiza los anexos oficiales.

## Extensión a los demás indicadores

La adaptación continúa por indicador, manteniendo separados los procesos de descarga, transformación y presentación. Los insumos incompletos y las diferencias respecto de las tablas de referencia deben quedar registrados; no se completan mediante datos supuestos ni sustituyendo los aprobados.
