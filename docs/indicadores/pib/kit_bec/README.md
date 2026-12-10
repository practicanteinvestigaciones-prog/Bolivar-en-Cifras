# PIB con kit BEC

El HTML aprobado es `tableros/aprobados/economicos/pib/pib.html` y esta solo en su carpeta. La propuesta que estaba en revision se retiro de `tableros/para_revision/` despues de la aprobacion y se archivo para trazabilidad.

- Constructor e insumos: `codigo/pib/kit/`.
- Plantilla y portada: `plantillas/pib/kit/`.
- Recursos locales (CSS, JS, ECharts y fuentes): `recursos/tableros/pib_kit/`.
- Informe de diferencias estadisticas: `observaciones_estadisticas.md`.
- Verificacion de datos, filtros, graficos y navegacion: `pruebas/tableros/pib/verificar_kit.py`.

Desde `sitio/`, genera el tablero con `python codigo/pib/kit/build_pib.py`. El HTML se escribe en `tableros/aprobados/economicos/pib/pib.html`; la carpeta aprobada no debe recibir plantillas, fuentes de datos, scripts ni recursos adicionales.