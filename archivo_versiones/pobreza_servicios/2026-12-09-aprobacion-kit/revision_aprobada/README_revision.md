# Pobreza y condiciones de vida · copia con kit BEC

Esta copia adapta al kit de diseño la entrega de Drive recibida el 7 de diciembre de 2026. El HTML original, la plantilla y el generador recibidos permanecen intactos en `../pobreza_servicios/`. La copia no sustituye un tablero aprobado.

## Reconstrucción

Desde la raíz del proyecto:

```powershell
python sitio/codigo/pobreza/kit/build_pobreza_servicios_kit.py
```

El generador lee el HTML original, conserva literalmente el objeto de datos embebido y escribe `pobreza_servicios.html` en esta carpeta. Los recursos locales del kit están en `sitio/recursos/tableros/pobreza_servicios_kit/`.

## Cobertura y notas metodológicas conservadas

| Sección | Periodo | Cobertura |
| --- | --- | --- |
| Pobreza monetaria y desigualdad | 2021–2025; por sexo, 2023–2025 | Siete departamentos del Caribe continental y Colombia. San Andrés no tiene registros de pobreza en la fuente. |
| Servicios públicos | 2020–2025 | Siete departamentos del Caribe continental, San Andrés y Colombia. Teléfono fijo y hogares sin servicios: sin dato para 2024. |
| Déficit habitacional | 2023–2025 | Hogares en viviendas distintas de las tradicionales indígenas; déficit total = cuantitativo + cualitativo. |

La base no incluye municipios ni población, así que el tablero no calcula un total regional del Caribe. Se mantiene la nota de que hace falta confirmar con el DANE la comparabilidad de los datos nacionales de servicios de la ECV 2025 frente a años anteriores. Las coberturas de servicios se calculan como hogares con el servicio dividido por el total de hogares, con las cifras en miles de la ECV.

## Cambios de interfaz

- Cabecera compartida del sitio y portada BEC, con IBM Plex Sans y paleta oficial.
- El menú izquierdo controla las tres secciones; retiré la fila duplicada de botones bajo los filtros. El contenedor de año y territorio queda debajo de la cabecera al desplazarse y no la cubre.
- Filtros de año y territorio, control de reinicio y descarga CSV accesibles.
- El selector de año refleja los cortes de cada pestaña. El CSV incluye el detalle embebido de la vista, el historial disponible hasta el año elegido y los territorios de comparación usados en los gráficos; identifica el alcance de cada fila y conserva unidades, áreas, componentes y coeficientes de variación cuando están disponibles.
- ECharts, fuentes y estilos se cargan desde recursos locales.

La entrega original coincide con el archivo registrado en Drive (155.908 bytes; MD5 `d0035bb58dd2dcf9bd08448df373faa5`). La transformación es visual y de interacción; no actualiza ni recalcula las cifras fuente.
