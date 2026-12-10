# Pobreza y condiciones de vida · kit BEC

Aprobado por el usuario el 9 de diciembre de 2026. La versión vigente está en `sitio/tableros/aprobados/sociales/pobreza_servicios/pobreza_servicios.html` y se enlaza desde el menú y el catálogo de Sociales.

## Reconstrucción

Desde la raíz del proyecto:

```powershell
python sitio/codigo/pobreza/kit/build_pobreza_servicios_kit.py
```

El generador transforma el HTML recibido, conserva literalmente el objeto de datos embebido y escribe directamente en la ruta aprobada. Las fuentes originales, la copia final y sus huellas están en `sitio/archivo_versiones/pobreza_servicios/2026-12-09-aprobacion-kit/`.

## Cobertura y límites

| Sección | Periodo | Cobertura |
| --- | --- | --- |
| Pobreza monetaria y desigualdad | 2021–2025; por sexo, 2023–2025 | Siete departamentos del Caribe continental y Colombia. San Andrés no tiene registros de pobreza en la fuente. |
| Servicios públicos | 2020–2025 | Siete departamentos del Caribe continental, San Andrés y Colombia. Teléfono fijo y hogares sin servicios: sin dato para 2024. |
| Déficit habitacional | 2023–2025 | Hogares en viviendas distintas de las tradicionales indígenas; déficit total = cuantitativo + cualitativo. |

La base no incluye municipios ni población, por lo que no se calcula un total regional del Caribe. Se conserva la advertencia de que falta confirmar con el DANE la comparabilidad de los datos nacionales de servicios de la ECV 2025 frente a años anteriores. La cobertura se calcula como hogares con el servicio dividido por el total de hogares, usando cifras en miles de la ECV.

El tablero ofrece CSV completo por pestaña, con el historial hasta el año elegido y los territorios de comparación que aparecen en los gráficos. Las columnas identifican el alcance, la unidad y las dimensiones disponibles. La transformación es de presentación e interacción; no recalcula las cifras fuente.
