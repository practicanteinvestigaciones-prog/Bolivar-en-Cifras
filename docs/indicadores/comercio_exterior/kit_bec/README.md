# Comercio exterior: kit BEC aprobado

## Aprobación del 8 de diciembre de 2026

El usuario aprobó el tablero estandarizado con balanza FOB−FOB. La versión vigente está en [comercio_exterior.html](../../../../tableros/aprobados/comercio_exterior/comercio_exterior/comercio_exterior.html), en la misma ruta que ya utiliza la portada principal. Se conservaron el aprobado anterior y la copia revisada en `archivo_versiones/comercio_exterior/2026-12-08-aprobacion-kit/`, con recursos y registro `aprobacion.json`. Los apartados siguientes documentan el trabajo previo a esta aprobación.

Para reconstruir el aprobado desde `sitio/`:

```powershell
.venv/Scripts/python.exe codigo/comercio_exterior/kit/build_comercio_exterior_kit.py --salida tableros/aprobados/comercio_exterior/comercio_exterior/comercio_exterior.html
```

Sin `--salida`, el generador prepara una nueva copia de revisión. El compilador general de aprobados delega en el generador del kit para conservar la versión vigente. Los verificadores del indicador ahora comprueban el aprobado; las huellas históricas se contrastan con el aprobado anterior archivado.

El prototipo anterior, su plantilla y su generador también se retiraron de `para_revision/` y están en `archivo_versiones/comercio_exterior/2026-12-08-aprobacion-kit/fuentes_originales/`. El índice de pendientes ya no incluye Comercio exterior.

## Corrección de la integración visual

Se corrigió la prioridad del CSS para que los componentes del kit prevalezcan sobre el prototipo. Portada, tipografía, tarjetas, chips, pestañas, navegación y notas siguen el kit vigente. La implementación y los accesos previos a la aprobación se describen en [estandarizacion_2026-12-08.md](estandarizacion_2026-12-08.md). El constructor utiliza `codigo/comercio_exterior/kit/ajustes.css`.

## Actualización metodológica del 8 de diciembre de 2026

La balanza de la copia actual usa **exportaciones FOB − importaciones FOB**, con el campo FOB original de importaciones. La cobertura usa FOB/FOB. Se actualizaron tarjetas, comparaciones, ayudas, saldo del Sankey y CSV. El detalle de transformación, alcance territorial y comandos está en [metodologia_dane_2026-12-08.md](metodologia_dane_2026-12-08.md). Esta actualización sustituye el pendiente de valoración documentado en la revisión previa. Conserva el estado de revisión.

Esta carpeta registra la adaptación para revisión. El HTML se encuentra en `../../../../tableros/para_revision/comercio_exterior_kit/comercio_exterior.html`. El tablero aprobado no se modifico.

## Archivos de construcción y soporte

- Plantilla: `../../../../plantillas/comercio_exterior/kit/plantilla_comercio_exterior.html`.
- Generador: `../../../../codigo/comercio_exterior/kit/build_comercio_exterior_kit.py`.
- Datos base preservados: `../../../../codigo/comercio_exterior/kit/datos.json`.
- Detalle por flujo y dimensiones para filtros: `../../../../codigo/comercio_exterior/kit/datos_detalle.json.gz`.
- Procedencia cartográfica y cobertura: `../../../../recursos/tableros/comercio_exterior_kit/PROCEDENCIA_GEO.md`.
- Verificacion E2E y capturas: `../../../../pruebas/tableros/comercio_exterior/capturas_kit/`.
- Observaciones estadísticas: [`observaciones_estadisticas.md`](observaciones_estadisticas.md).

Para reconstruir desde `sitio/`: `.venv/Scripts/python.exe codigo/comercio_exterior/kit/build_comercio_exterior_kit.py`. Para los filtros/detalle: `.venv/Scripts/python.exe codigo/comercio_exterior/kit/generar_datos_detalle.py`.

La huella SHA-256 del JSON base es `24976d362188d18d60241cad47cb957622962a7ff87f6f97941c4eca078b4f96`. El HTML aprobado de referencia conserva SHA-256 `c3de328e5e637f4000abb3d1f6e1e34f38402110f72b3aa732a58e72b8558d15`.

La evidencia de la ampliación incluye `verificacion_graficos.json` y capturas `nuevos-1440.png` y `nuevos-390.png`. Cubre mapas, serie, Sankey, Top 10 empresas y Top 10 productos, con cambio Exportaciones/Importaciones, filtros, CSV, tablas accesibles, movimiento reducido y ausencia de desbordamiento horizontal.


La composicion de esta version coloca el mapa y el Top 10 de empresas en dos
paneles iguales; la serie mensual y el Top 10 de productos ocupan otro par.
El mapa alterna exportaciones por pais de destino e importaciones por pais de
origen. El Top 10 de productos alterna ambos flujos y actualiza unidades, Dato clave
y herramienta emergente. Los iconos CSV y restablecer se apilan al extremo
derecho del contenedor, con CSV arriba. Esta variante esta descrita en el kit
visual v1.4.


Actualizacion 2026-12-07: se retiraron los controles y tablas visibles redundantes de detalle; el CSV conserva el detalle completo bajo los filtros. Se incorporaron recuadros visibles y dinamicos de Dato clave en las cinco secciones principales (flujo, mapa, empresas, serie mensual y productos). Los tooltips mantienen identificacion, periodo, valor, unidad, descripcion e interpretacion, sin el encabezado ?Lectura del dato?. Verificacion automatizada en 1440 y 390 px: filtros, pestanas, CSV, teclado, movimiento reducido y sin desbordamiento; cero errores de navegador. El HTML aprobado permanece intacto.


## Revisión completa del 8 de diciembre de 2026

La revisión y sus límites están en [revision_2026-12-08.md](revision_2026-12-08.md). Se conservan las cifras originales, el JSON base, el detalle comprimido y el HTML aprobado. Se corrigieron navegación, teclado, descarga histórica, textos de ayudas y adaptación al reducir la ventana.

La descarga separa `Detalle del año` y `Serie mensual histórica` mediante la columna `Vista`. Ambas incluyen territorio y unidad; **no se deben sumar entre sí**. Año limita el detalle; los demás filtros también limitan la serie histórica. El restablecimiento conserva el año seleccionado y su ayuda lo indica.

Desde `sitio/`, ejecutar con `.venv/Scripts/python.exe`:

- `pruebas/tableros/comercio_exterior/auditar_fuentes_crudas.py`: cotejo mensual de extractos originales locales con los cubos.
- `pruebas/tableros/comercio_exterior/auditar_revision.py`: cotejo completo de registros del detalle, filtros, CSV, teclado, recursos locales, redimensionamiento y preferencia de movimiento.
- `pruebas/tableros/comercio_exterior/verificar_interacciones.py`: uso táctil, ayudas, mapa por teclado y filtros sin observaciones.
- `pruebas/tableros/comercio_exterior/verificar_kit.py`: comprobación existente del kit y capturas de escritorio/móvil. Ya no deja valores ficticios en el Dato clave mensual de las capturas.

Los resultados están en `pruebas/tableros/comercio_exterior/revision_20261208/` desde la raíz de `sitio/`. No se introdujeron reglas nuevas en el kit compartido; se aplicaron sus contratos vigentes. El tablero conserva su estado de revisión.
