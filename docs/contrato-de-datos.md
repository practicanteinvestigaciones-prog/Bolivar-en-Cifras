# Contrato de datos de la demostración

El compilador recibe una carpeta con `catalogo.json` y `observaciones.csv` en UTF-8. El lector también admite archivos con marca BOM.

## Catálogo

El JSON contiene tres objetos. Cada uno tiene al menos una entrada y se indexa por identificador. Los identificadores usan minúsculas ASCII y dígitos separados opcionalmente por guiones. Se excluyen los nombres de dispositivo reservados de Windows.

| Objeto | Campos obligatorios |
|---|---|
| `indicadores` | `nombre`, `tema`, `unidad` y `definicion`. |
| `territorios` | `nombre`. |
| `fuentes` | `nombre`, `fecha_corte` en formato `AAAA-MM-DD` y `metodologia`. |

Los campos son textos no vacíos. La unidad se define en el catálogo para toda la serie de un indicador. Si cambia la unidad, debe definirse un indicador distinto en este formato.

## Observaciones

El CSV usa coma como separador y debe incluir estas columnas, en cualquier orden.

| Columna | Regla |
|---|---|
| `indicador` | Identificador presente en `indicadores`. |
| `territorio` | Identificador presente en `territorios`. |
| `periodo` | Año de cuatro dígitos. |
| `valor` | Número decimal con punto, de hasta 18 dígitos enteros y 6 decimales, o celda vacía si falta el dato. Se admiten cero y valores negativos. |
| `estado` | `disponible` para un número o `faltante` para una celda vacía. |
| `fuente` | Identificador presente en `fuentes`. |

Cada combinación de indicador, territorio y período aparece una sola vez. La ficha se genera por indicador y territorio y ordena las observaciones por año. El gráfico interrumpe la línea cuando falta un valor o cuando dos observaciones válidas no pertenecen a años consecutivos.
