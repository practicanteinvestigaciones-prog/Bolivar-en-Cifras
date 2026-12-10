# Recuperación de insumos — costo_de_vida

Se recuperaron ICA, EVA, abastecimiento y consultas manuales en datos_crudos/inflacion, conservando nombres y bytes. Se ejecutó inflacion.py: diez tablas iguales a las referencias. IPC/Bazurto hasta agosto 2026; abastecimiento septiembre 2026; EVA 2019–2025. ICA según índice 2019–2026, con Aves hasta 2025.

No se cambiaron transformaciones, unidades, referencias procesadas ni HTML aprobados. Salidas de trabajo aisladas en `.trabajo_datos/procesados/`; comparación de filas, columnas y valores con tolerancia relativa y absoluta `1e-10`, y huellas de entrada conservadas. No constituye nueva aprobación estadística.

Procedencia, huellas y límites: [informe de fuentes](../../datos/localizacion_fuentes_2026-12-10.md), [manifiesto](../../datos/recuperacion_fuentes_2026-12-10.json) y [evidencia](../../datos/verificacion_fuentes_recuperadas.json).
