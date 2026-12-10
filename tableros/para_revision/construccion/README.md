# Construcción · tablero para revisión

Versión inicial del tablero de Construcción con tres secciones: Licencias (ELIC), Costos de construcción (ICOCED) y Edificaciones (CEED). Se generó desde las tablas procesadas existentes; no modifica los archivos originales.

## Generar de nuevo

Desde la raíz del proyecto:

```powershell
python -X utf8 sitio/codigo/construccion/build_construccion.py
```

El proceso genera `construccion.html` en esta carpeta. El controlador está en `sitio/codigo/construccion/construccion.js` y los recursos locales del kit en `sitio/recursos/tableros/construccion_kit/`.

## Cobertura y reglas

- **ELIC:** 2013–2026, 43 municipios; la tabla procesada conserva año, municipio, destino, estrato, modalidad, clasificación VIS, área, unidades y licencias. No contiene estado de obra ni mes. 2026 tiene menos observaciones y debe tratarse como corte parcial; el mes exacto no se puede confirmar desde esta tabla.
- **ICOCED:** índice mensual para 20 dominios geográficos, de enero de 2022 a agosto de 2026. El dominio Cartagena AU está disponible. Las variaciones por grupos/insumos provienen del campo `Anual` del archivo detallado. La serie total se calcula comparando cada índice con el mismo mes del año anterior.
- **CEED:** 2013–2025, tres municipios (Cartagena, Clemencia y Turbaco), con corte del IV trimestre. Los registros corresponden a obras; el área se agrega por estado de la obra, destino y municipio según los filtros.
- **Grupos ICOCED:** se calcula un promedio ponderado de la variación anual de los insumos usando el peso publicado por dominio. Es un agregado derivado para exploración; confirmar con la metodología DANE si se requiere presentarlo como variación oficial del grupo.
- El archivo `despacho_cemento.csv` existe como serie complementaria, pero queda fuera de esta primera versión porque no es medida de licencias, área censada ni costo de edificación.

La descarga CSV incluye los registros disponibles bajo los filtros vigentes. En ICOCED combina la serie mensual del índice hasta el periodo elegido con el detalle de grupos e insumos del mes seleccionado.
