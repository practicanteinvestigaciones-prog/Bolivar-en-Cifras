# Datos del tablero completo de Construcción

Scripts en R que leen los anexos del DANE, los validan contra los totales publicados y producen las tablas de [`datos/datos_procesados/construccion/`](../../../datos/datos_procesados/construccion/).

## Regenerar los datos del tablero (no requiere los anexos)

```powershell
uv run --locked python -X utf8 codigo/construccion/proceso_r/regenerar_datos.py --rscript "C:/Program Files/R/R-4.5.2/bin/Rscript.exe"
```

Comprobado el 10 de diciembre de 2026: da un archivo idéntico al vigente. Requiere R con `data.table` y `jsonlite`.

## Actualizar con un corte nuevo

1. Descargue los anexos del DANE en `.trabajo_datos/construccion/data/raw/<operación>/` (lista al final).
2. Ajuste en cada script el nombre del archivo y del mes de corte.
3. Corra, en orden: `01` a `08`, `10`, `13`, `14` y `09_datos_tablero_v6`. El `11` es la primera versión del reloj del ciclo, solo para Bolívar; `13` la usa como control.
4. Revise las validaciones en `.trabajo_datos/construccion/doc/auditoria/` y reemplace `codigo/tablero_global/temas/construccion/original/datos_tablero_v6.json`.
5. Arme `construir_completo.py` y `codigo/tablero_global/construir.py`.

Cree antes las carpetas `data/raw`, `data/final` y `doc/auditoria`. Las rutas se cambian con `BEC_CONSTRUCCION`, `BEC_GEIH` y `BEC_CEED_CSV`. Además de los paquetes anteriores, requiere `readxl`.

## Qué no está en el repositorio

- **Los anexos originales y el microdato del CEED** (434 MB comprimido): se descargan del DANE.
- **El cubo de la GEIH** con el que `07` calcula la informalidad en construcción (`cubo_ramas_<año>.csv`, microdato 2022-2025 expandido con `FEX_DPTO`). Su resultado sí está, en `empleo_construccion_dpto.csv`; sin el cubo, ese script no corre.
- **Los límites municipales por departamento** que lee `13` (`data/raw/geo/mpios_dpto/`): MGN 2024 del DANE, capa 317 del servicio DIVIPOLA. El resultado está en `datos/datos_procesados/construccion/geo/`.
- Los scripts `01` a `08`, `10`, `11`, `13` y `14` se copiaron con las rutas adaptadas y no se volvieron a correr desde esta carpeta.

## Archivos del DANE utilizados

| Archivo | Bytes | SHA-256 (inicio) |
|---|---|---|
| `CEED/2026-10-06_dane-ceed-microdatos_II-trim-2026.zip` | 434065897 | `808a6481118fa7de` |
| `CEED/anex-CEED-EstructuraSeriesDestino-IIItrim2026.xlsx` | 822514 | `596b5f8cbbfa0d5f` |
| `CEED/anex-CEED-EstructuraSeriesMun-IIItrim2026.xlsx` | 881928 | `ca39f50c1999875a` |
| `CEED/anex-CEED-IIItrim2026.xlsx` | 3576629 | `82472bd0674593bf` |
| `CEED/anex-CEED-SerieTipoBaseCausada-IIItrim2026.xlsx` | 3177646 | `39aa17ff6b41cfd4` |
| `EC/anex-EC-InfCobertura-oct2026.xlsx` | 50323 | `df6d718a6cc601af` |
| `EC/anex-EC-NotaInformativaActualizacion-sep2025.pdf` | 293321 | `bfddccbd1f7c01a7` |
| `EC/anex-EC-oct2026.xlsx` | 263551 | `efe2d827754b2551` |
| `ECG/anex-ECG-oct2026.xlsx` | 1578966 | `69311c75d7631d79` |
| `ELIC/anex-ELIC-SerieCoberGeo-sep2026.xlsx` | 122807 | `12361e99bfecf645` |
| `ELIC/anex-ELIC-SerieHist1000Mun-sep2026.xlsx` | 81613 | `96fc95f0c0f65a2d` |
| `ELIC/anex-ELIC-SerieTipoBaseMun-sep2026.xlsx` | 20689973 | `c5794fcd48fd99e0` |
| `ELIC/anex-ELIC-sep2026.xlsx` | 182306 | `c798c57ac9fc713c` |
| `ELIC/bol-ELIC-sep2026.pdf` | 714522 | `a1189a959c2ec193` |
| `FIVI/anex-FIVI-IIItrim2026.xlsx` | 1096095 | `e7ae39b25184c4fc` |
| `ICOCED/anex-ICOCED-oct2026.xlsx` | 3951941 | `3aa5fb73ee42156b` |
| `IPVN/anex-IPVN-IIItrim2026.xlsx` | 90256 | `4c11b5eeedd1d037` |
| `IPVN/anex-IPVN-IndicesAreaUrbaMetro-IIItrim2026.xlsx` | 44797 | `1369948b849f8f14` |
| `IPVN/anex-IPVN-VarAnualAreaUrbaMetro-IIItrim2026.xlsx` | 49345 | `932b4b297b5d899d` |
| `PIB/anex-PIBDep-Activecono-2025pr.xlsx` | 835339 | `9b625ba709ae8516` |
| `PIB/anex-PIBDep-departamento-2025pr.xlsx` | 949050 | `1aefd50699d85e50` |
