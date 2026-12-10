# Guia del tablero PIB

## Entrega vigente

| Archivo | Funcion |
|---|---|
| [`tablero aprobado`](../../../tableros/aprobados/economicos/pib/pib.html) | Unico archivo de la carpeta aprobada. Carga recursos desde `recursos/tableros/pib_kit/`. |
| [`constructor del kit`](../../../codigo/pib/kit/build_pib.py) | Genera el tablero vigente. |
| [`fuentes del constructor`](../../../codigo/pib/kit/) | Datos compilados y procedencia. |
| [`plantillas del kit`](../../../plantillas/pib/kit/) | Plantilla HTML y portada. |
| [`recursos del kit`](../../../recursos/tableros/pib_kit/) | CSS, JavaScript, fuentes y ECharts. |
| [`verificacion`](../../../pruebas/tableros/pib/verificar_kit.py) | Compara los datos con la version anterior y verifica la interfaz. |
| [`version anterior`](../../../archivo_versiones/pib/2026-12-07-pib-aprobado-antes-kit.html) | Respaldo del tablero aprobado antes del cambio. |

## Regenerar

Desde la raiz `sitio/`, ejecuta:

```powershell
& '.venv\Scripts\python.exe' 'codigo\pib\kit\build_pib.py'
```

El constructor anterior `codigo/pib/build_pib.py` se conserva para reconstruir el diseno historico. Su salida predeterminada esta en `archivo_versiones/` y no reemplaza el tablero vigente.

## Datos y metodologia

Consulta [`pib_bitacora.md`](pib_bitacora.md), [`informe-verificacion.md`](informe-verificacion.md) y [`observaciones_estadisticas.md`](kit_bec/observaciones_estadisticas.md). Los datos del tablero y el CSV se mantienen identicos a la version aprobada anterior.