# Finanzas públicas · copia con kit BEC 1.8

Esta es una copia para revisión del tablero original v5. Conserva la serie embebida, las definiciones, los cálculos de los cuatro gráficos, los filtros y las acciones existentes. La fuente de datos y el tablero original siguen intactos en `../finanzas_publicas/`.

## Archivos y construcción

- HTML de revisión: `finanzas_publicas.html`.
- Generador: `../../../codigo/finanzas_publicas/kit/build_finanzas_publicas_kit.py`.
- Entrada original: `../finanzas_publicas/finanzas_publicas_5.html`.
- Kit 1.8 y recursos locales: `../../../kit_diseno_bolivar_en_cifras/`.

Desde la raíz `sitio/`, reconstruir con:

```powershell
python codigo/finanzas_publicas/kit/build_finanzas_publicas_kit.py
```

## Alcance metodológico que debe conservarse

La serie local comprende 2021-T2 a 2026-T2. Los ingresos representan recaudo departamental y no están desagregados por sección. Los gastos representan pagos de la vigencia actual por sección presupuestal. Los valores están en pesos corrientes y son acumulados en el año; el flujo trimestral se deriva por diferencia entre cortes consecutivos. Los valores negativos se conservan cuando el acumulado de la fuente disminuye.

La línea y el rango de cierre de 2026 son estimaciones propias basadas en el avance estacional de años completos; no son pronósticos oficiales. El cotejo que acompaña la serie reporta datos posteriores de CUIPO para 2026-T3, además de una observación pendiente en una cuenta de la Asamblea. Esos datos no están incorporados en la fuente HTML ni en la base embebida; la copia los identifica como diferencia de cobertura sin cambiar el corte.

El CSV incluye las cuentas disponibles para el corte y los registros completos visibles en la serie histórica y el flujo trimestral, respetando la selección de sección donde existe esa desagregación. Los campos `Vista` y `Tipo de dato` distinguen observaciones y cálculos.
