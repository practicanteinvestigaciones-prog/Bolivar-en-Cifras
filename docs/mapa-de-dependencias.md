# Mapa de dependencias de los tableros

Actualizado el 11 de diciembre de 2026. Cubre los 11 tableros aprobados y las tres propuestas en revisión: Construcción, Construcción completo v11 y tablero global. La base del traslado de la portada y del entorno quedó registrada en el commit `7788804`.

El [catálogo estructurado](dependencias_tableros.json) registra las rutas, los comandos, los insumos, las plantillas, los recursos y los pendientes por tablero. Este documento explica su uso y sus límites. Las fuentes mencionadas describen la procedencia documentada; esta revisión no vuelve a certificar las cifras frente a las entidades publicadoras.

## Inventario vigente y verificación automática

El catálogo registra 14 tableros y comprueba **204 rutas locales**. El verificador compara tanto los aprobados como los HTML de revisión con el disco. El índice de revisión y `micrositio_simulado.html` están identificados como páginas auxiliares; los demás HTML deben tener una entrada de tablero.

| Propuesta | Constructor | Insumos y límites |
|---|---|---|
| Construcción | `codigo/construccion/build_construccion.py` | CSV y Excel procesados; conserva su estado de revisión. |
| Construcción completo v11 | `codigo/construccion/construir_completo.py` | Portada, cuerpo HTML y JSON preservados en `codigo/tablero_global/temas/construccion/original/`; incrusta fuentes y ECharts. No ejecuta los procesos R. |
| Tablero global | `codigo/tablero_global/construir.py` | Mercado laboral y Seguridad aprobados, datos de Construcción, `inicio.json`, plantillas y fichas de temas. `datos_inicio.py` actualiza la portada en un paso separado. |

La regeneración de las tablas de Construcción requiere R y los insumos descritos en [la guía del proceso R](../codigo/construccion/proceso_r/README.md). Construir el HTML no equivale a descargar ni conciliar nuevas fuentes.

El workflow [Verificación del repositorio](../.github/workflows/verificacion.yml) ejecuta la suite general y el inventario, construye el tablero global en una carpeta de trabajo y comprueba sus interacciones y los cotejos de Construcción y Seguridad. Los resultados de referencia de las etapas anteriores se conservan a continuación como antecedentes.

## Resultado histórico de la etapa 2

Actualización de la etapa 3: los auxiliares activos están en `src/bolivar_en_cifras/procesamiento/`. En esa etapa se comprobaron 172 rutas, incluidos esos cuatro archivos. Los 24 módulos de descarga y transformación, el validador GEIH y el prototipo histórico de Comercio exterior importan el paquete activo; ya no quedan imports de los auxiliares antiguos ni literales de rutas personales en `codigo/`. La [guía de procesamiento](procesamiento.md) documenta la reproducción ampliada a 35 tablas de siete procesos y las fuentes que faltan. Los apartados siguientes conservan el mapa de construcción HTML, cuyo alcance es distinto del procesamiento estadístico.

- Los 12 tableros tienen un generador identificado y sus dependencias locales registradas.
- La etapa 2 comprobó **168 rutas únicas**, incluidas carpetas de recursos y fuentes. La actualización de la etapa 3 suma cuatro archivos del paquete activo y llega a 172 rutas.
- Nueve tableros aprobados y Construcción tienen constructores ejecutados en una copia temporal el 10 de diciembre, durante el traslado de la portada. Esa comprobación acredita ejecución; queda pendiente conciliar íntegramente las salidas reconstruidas con los aprobados.
- Salud y Competitividad conservan sus constructores, plantillas e insumos, pero requieren adaptar imports, configuración y rutas antes de reconstruir la versión vigente.
- Los CSV procesados y las fuentes originales de referencia están separados de los insumos realmente leídos por cada constructor. Tener un CSV local no implica que el constructor actual lo utilice.

## Flujo de construcción

```mermaid
flowchart LR
    A[Fuentes originales] --> B[Procesamiento por adaptar]
    B --> C[CSV y Excel procesados]
    C --> D[Construcción]
    C --> E[Salud y Competitividad: adaptación pendiente]
    F[HTML históricos y JSON preservados] --> G[Nueve constructores de aprobados]
    H[Portada, kit, plantillas y recursos locales] --> G
    H --> D
    H --> E
    G --> I[HTML generado para comparar]
    D --> I
    E --> I
```

El kit reutiliza datos ya incorporados en HTML históricos o archivos JSON en gran parte de los aprobados. Actualizar las fuentes estadísticas exige un flujo adicional de procesamiento y conciliación.

## Dependencias compartidas

- [pagina principal/Bolivar-en-Cifras.html.html](../pagina%20principal/Bolivar-en-Cifras.html.html)
- [src/bolivar_en_cifras/rutas.py](../src/bolivar_en_cifras/rutas.py)
- [codigo/demografia/marco_tableros.py](../codigo/demografia/marco_tableros.py)
- [kit_diseno_bolivar_en_cifras/bec.css](../kit_diseno_bolivar_en_cifras/bec.css)
- [kit_diseno_bolivar_en_cifras/bec.js](../kit_diseno_bolivar_en_cifras/bec.js)
- [kit_diseno_bolivar_en_cifras/estilos_bec.css](../kit_diseno_bolivar_en_cifras/estilos_bec.css)
- [kit_diseno_bolivar_en_cifras/tokens.json](../kit_diseno_bolivar_en_cifras/tokens.json)
- [kit_diseno_bolivar_en_cifras/plantilla.html](../kit_diseno_bolivar_en_cifras/plantilla.html)
- [kit_diseno_bolivar_en_cifras/plantilla_fuente.html](../kit_diseno_bolivar_en_cifras/plantilla_fuente.html)
- [kit_diseno_bolivar_en_cifras/vendor](../kit_diseno_bolivar_en_cifras/vendor)

Los HTML activos utilizan bibliotecas y fuentes locales. Los constructores necesitan el entorno definido en `pyproject.toml` y `uv.lock`; la reconstrucción de tablas usa además los paquetes de procesamiento y Excel declarados allí.

## Resumen por tablero

| Tablero | Estado | Datos que lee el constructor | Reconstrucción |
|---|---|---|---|
| [Demografía](#demografia) | Aprobado | HTML histórico con datos embebidos | Ejecutado en copia |
| [Mercado laboral](#mercado-laboral) | Aprobado | HTML histórico con datos embebidos | Ejecutado en copia |
| [Seguridad](#seguridad) | Aprobado | JSON extraído del aprobado | Ejecutado en copia |
| [Educación](#educacion) | Aprobado | HTML histórico con datos embebidos | Ejecutado en copia |
| [Salud](#salud) | Aprobado | CSV procesados | Por adaptar |
| [Pobreza y condiciones de vida](#pobreza-servicios) | Aprobado | HTML histórico con datos embebidos | Ejecutado en copia |
| [Producto interno bruto](#pib) | Aprobado | JSON y huella preservados | Ejecutado en copia |
| [Costo de vida](#costo-de-vida) | Aprobado | HTML histórico con datos embebidos | Ejecutado en copia |
| [Finanzas públicas](#finanzas-publicas) | Aprobado | HTML histórico con datos embebidos | Ejecutado en copia |
| [Competitividad](#competitividad) | Aprobado | CSV procesados | Por adaptar |
| [Comercio exterior](#comercio-exterior) | Aprobado | JSON y detalle comprimido | Ejecutado en copia |
| [Construcción](#construccion) | En revisión | CSV y Excel procesados | Ejecutado en copia |

Los apartados usan anclas explícitas para mantener los enlaces del resumen.

## Cómo comprobar el inventario

Desde la raíz del repositorio:

```powershell
uv run --locked python -X utf8 codigo/general/verificar_dependencias.py
uv run --locked python -X utf8 codigo/general/verificar_dependencias.py --json
uv run --locked pytest pruebas/test_dependencias.py -q
```

El verificador comprueba existencia, ubicación dentro del repositorio y cobertura de los HTML aprobados; también enumera los imports heredados y los literales con rutas personales en `codigo/`. No importa ni ejecuta constructores. Devuelve un código distinto de cero si falta una ruta, se sale del repositorio o el inventario no cubre los aprobados. Los bloqueos conocidos de reconstrucción aparecen por separado y no se confunden con archivos faltantes.

La salida registrada está en [verificacion-dependencias.json](verificacion-dependencias.json). Sus recuentos corresponden al inventario de esta fecha, no al total de archivos del proyecto.

## Comandos y efectos de escritura

Los comandos de cada ficha son referencias de reconstrucción. Varios escriben directamente en la ruta aprobada y todos pueden actualizar recursos o metadatos adicionales. La opción `--salida`, donde existe, cambia el HTML de destino y no aísla necesariamente las demás escrituras. Para revisar una reconstrucción completa, utilice una copia temporal del repositorio.

Salud y Competitividad incluyen un comando histórico **pendiente de adaptación**. Registrar ese comando no lo convierte en una reconstrucción lista para usar.

<a id="demografia"></a>

## Demografía

- HTML vigente: [tableros/aprobados/sociales/demografia/poblacion.html](../tableros/aprobados/sociales/demografia/poblacion.html).
- Constructor identificado: [codigo/demografia/kit/build_demografia_kit.py](../codigo/demografia/kit/build_demografia_kit.py).
- Modo de entrada: HTML histórico con datos embebidos.
- Salida por defecto: `tableros/aprobados/sociales/demografia/poblacion.html`.
- Fuentes documentadas: Proyecciones de población y Estadísticas Vitales del DANE; las causas siguen OPS 6/67 según la bitácora.

Comando desde la raíz del repositorio:

```powershell
uv run --locked python codigo/demografia/kit/build_demografia_kit.py
```

Insumos directos del constructor:

- [archivo_versiones/demografia/2026-12-08-aprobacion-kit/fuentes_originales/poblacion_aprobada_antes_kit.html](../archivo_versiones/demografia/2026-12-08-aprobacion-kit/fuentes_originales/poblacion_aprobada_antes_kit.html)
- [codigo/demografia/kit/presentacion.css](../codigo/demografia/kit/presentacion.css)
- [codigo/demografia/kit/presentacion.js](../codigo/demografia/kit/presentacion.js)
- [codigo/demografia/kit/composicion.css](../codigo/demografia/kit/composicion.css)
- [codigo/demografia/kit/tarjetas.js](../codigo/demografia/kit/tarjetas.js)
- [recursos/tableros/estilo_tableros.css](../recursos/tableros/estilo_tableros.css)

Plantillas o HTML que aportan la estructura:

- [plantillas/demografia/plantilla_poblacion.html](../plantillas/demografia/plantilla_poblacion.html)

Recursos usados o generados:

- [recursos/tableros/demografia_kit](../recursos/tableros/demografia_kit)

Referencias de procedencia y procesamiento, separadas de los insumos directos:

- [datos/datos_crudos/demografia](../datos/datos_crudos/demografia)
- [datos/datos_procesados/demografia](../datos/datos_procesados/demografia)
- [docs/indicadores/demografia](../docs/indicadores/demografia)

Observaciones:

- El constructor extrae el JSON del HTML histórico y vuelve a escribir datos.json y procedencia.json en codigo/demografia/kit/.
- La reconstrucción visual no actualiza por sí sola las fuentes DANE.

<a id="mercado-laboral"></a>

## Mercado laboral

- HTML vigente: [tableros/aprobados/sociales/mercado_laboral/mercado_laboral_v3.html](../tableros/aprobados/sociales/mercado_laboral/mercado_laboral_v3.html).
- Constructor identificado: [codigo/mercado_laboral/kit/build_mercado_laboral_kit.py](../codigo/mercado_laboral/kit/build_mercado_laboral_kit.py).
- Modo de entrada: HTML histórico con datos embebidos.
- Salida por defecto: `tableros/aprobados/sociales/mercado_laboral/mercado_laboral_v3.html`.
- Fuentes documentadas: GEIH del DANE; fuentes, coberturas y límites en la bitácora.

Comando desde la raíz del repositorio:

```powershell
uv run --locked python codigo/mercado_laboral/kit/build_mercado_laboral_kit.py
```

Insumos directos del constructor:

- [archivo_versiones/mercado_laboral/2026-12-08-aprobacion-kit/fuentes_originales/mercado_laboral_v3c.html](../archivo_versiones/mercado_laboral/2026-12-08-aprobacion-kit/fuentes_originales/mercado_laboral_v3c.html)
- [archivo_versiones/mercado_laboral/2026-12-08-aprobacion-kit/fuentes_originales/plantilla_mercado_laboral_v3c.html](../archivo_versiones/mercado_laboral/2026-12-08-aprobacion-kit/fuentes_originales/plantilla_mercado_laboral_v3c.html)
- [archivo_versiones/mercado_laboral/2026-12-08-aprobacion-kit/mercado_laboral_v3_anterior.html](../archivo_versiones/mercado_laboral/2026-12-08-aprobacion-kit/mercado_laboral_v3_anterior.html)
- [codigo/mercado_laboral/kit/procedencia_fuente.json](../codigo/mercado_laboral/kit/procedencia_fuente.json)
- [codigo/mercado_laboral/kit/ajustes.css](../codigo/mercado_laboral/kit/ajustes.css)
- [codigo/mercado_laboral/kit/interacciones.js](../codigo/mercado_laboral/kit/interacciones.js)

Plantillas o HTML que aportan la estructura:

- [archivo_versiones/mercado_laboral/2026-12-08-aprobacion-kit/fuentes_originales/plantilla_mercado_laboral_v3c.html](../archivo_versiones/mercado_laboral/2026-12-08-aprobacion-kit/fuentes_originales/plantilla_mercado_laboral_v3c.html)

Recursos usados o generados:

- [recursos/tableros/mercado_laboral_kit](../recursos/tableros/mercado_laboral_kit)

Referencias de procedencia y procesamiento, separadas de los insumos directos:

- [datos/datos_crudos/mercado_laboral](../datos/datos_crudos/mercado_laboral)
- [datos/datos_procesados/mercado_laboral](../datos/datos_procesados/mercado_laboral)
- [docs/indicadores/mercado_laboral](../docs/indicadores/mercado_laboral)

Observaciones:

- Comprueba las huellas de los tres HTML protegidos antes de reconstruir.
- Reconstruye con los datos de v3c; no vuelve a procesar los microdatos GEIH.

<a id="seguridad"></a>

## Seguridad

- HTML vigente: [tableros/aprobados/sociales/seguridad/seguridad.html](../tableros/aprobados/sociales/seguridad/seguridad.html).
- Constructor identificado: [codigo/seguridad/kit/build_seguridad_kit.py](../codigo/seguridad/kit/build_seguridad_kit.py).
- Modo de entrada: JSON extraído del aprobado.
- Salida por defecto: `tableros/para_revision/seguridad_kit/seguridad.html`.
- Fuentes documentadas: Registros de delitos de la Policía Nacional y población DANE para las tasas, según la bitácora.

Comando desde la raíz del repositorio:

```powershell
uv run --locked python codigo/seguridad/kit/build_seguridad_kit.py
```

Insumos directos del constructor:

- [tableros/aprobados/sociales/seguridad/seguridad.html](../tableros/aprobados/sociales/seguridad/seguridad.html)
- [recursos/tableros/estilo_tableros.css](../recursos/tableros/estilo_tableros.css)
- [recursos/tableros/controles_tableros.js](../recursos/tableros/controles_tableros.js)

Plantillas o HTML que aportan la estructura:

- [plantillas/seguridad/kit/plantilla_seguridad.html](../plantillas/seguridad/kit/plantilla_seguridad.html)

Recursos usados o generados:

- [recursos/tableros/seguridad_kit](../recursos/tableros/seguridad_kit)
- [recursos/tableros/echarts-5.5.0.min.js](../recursos/tableros/echarts-5.5.0.min.js)

Referencias de procedencia y procesamiento, separadas de los insumos directos:

- [datos/datos_crudos/seguridad](../datos/datos_crudos/seguridad)
- [datos/datos_procesados/seguridad](../datos/datos_procesados/seguridad)
- [docs/indicadores/seguridad](../docs/indicadores/seguridad)

Observaciones:

- Lee el JSON del HTML aprobado: existe una dependencia del propio producto aprobado.
- Escribe datos.json y procedencia.json en codigo/seguridad/kit/ y actualiza recursos compartidos.
- Su main(dest=...) permite una salida alternativa desde Python; la CLI no ofrece --salida.

<a id="educacion"></a>

## Educación

- HTML vigente: [tableros/aprobados/sociales/educacion/educacion.html](../tableros/aprobados/sociales/educacion/educacion.html).
- Constructor identificado: [codigo/educacion/aplicar_kit_educacion.py](../codigo/educacion/aplicar_kit_educacion.py).
- Modo de entrada: HTML histórico con datos embebidos.
- Salida por defecto: `tableros/aprobados/sociales/educacion/educacion.html`.
- Fuentes documentadas: MEN/SINEB y resultados Saber 11, con definiciones conservadas en el tablero y scripts de procesamiento.
- Dependencia de otros tableros: mercado_laboral.

Comando desde la raíz del repositorio:

```powershell
uv run --locked python codigo/educacion/aplicar_kit_educacion.py
```

Insumos directos del constructor:

- [archivo_versiones/educacion/2026-12-08-antes-kit/educacion.html](../archivo_versiones/educacion/2026-12-08-antes-kit/educacion.html)
- [archivo_versiones/educacion/2026-12-08-antes-kit/plantilla_educacion.html](../archivo_versiones/educacion/2026-12-08-antes-kit/plantilla_educacion.html)
- [archivo_versiones/educacion/2026-12-08-antes-kit/build_educacion.py](../archivo_versiones/educacion/2026-12-08-antes-kit/build_educacion.py)
- [tableros/aprobados/sociales/mercado_laboral/mercado_laboral_v3.html](../tableros/aprobados/sociales/mercado_laboral/mercado_laboral_v3.html)
- [recursos/tableros/mercado_laboral_kit/cabecera.css](../recursos/tableros/mercado_laboral_kit/cabecera.css)
- [recursos/tableros/mercado_laboral_kit/cabecera.js](../recursos/tableros/mercado_laboral_kit/cabecera.js)
- [recursos/tableros/mercado_laboral_kit/estilos.css](../recursos/tableros/mercado_laboral_kit/estilos.css)
- [recursos/tableros/mercado_laboral_kit/vendor](../recursos/tableros/mercado_laboral_kit/vendor)

Plantillas o HTML que aportan la estructura:

- [archivo_versiones/educacion/2026-12-08-antes-kit/plantilla_educacion.html](../archivo_versiones/educacion/2026-12-08-antes-kit/plantilla_educacion.html)

Recursos usados o generados:

- [recursos/tableros/educacion_kit](../recursos/tableros/educacion_kit)

Referencias de procedencia y procesamiento, separadas de los insumos directos:

- [datos/datos_crudos/educacion](../datos/datos_crudos/educacion)
- [datos/datos_procesados/educacion](../datos/datos_procesados/educacion)
- [codigo/educacion/educacion_sineb.py](../codigo/educacion/educacion_sineb.py)

Observaciones:

- Adapta el HTML histórico; la plantilla y el constructor archivados se verifican como archivos preservados.
- Usa el HTML y recursos de Mercado laboral para el bloque de portada.
- Escribe SHA256.txt en el archivo histórico; aislar esa escritura al unificar los generadores.

<a id="salud"></a>

## Salud

- HTML vigente: [tableros/aprobados/sociales/salud/salud.html](../tableros/aprobados/sociales/salud/salud.html).
- Constructor identificado: [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/build_salud.py](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/build_salud.py).
- Modo de entrada: CSV procesados.
- Salida por defecto: `tableros/aprobados/sociales/salud/salud.html`.
- Fuentes documentadas: Fuentes de afiliación, vacunación, REPS y Estadísticas Vitales descritas en los CSV preservados y el manifiesto; usa población DANE y resúmenes GEIH.
- Dependencia de otros tableros: mercado_laboral.

Comando histórico, pendiente de resolver los bloqueos indicados:

```powershell
uv run --locked python archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/build_salud.py
```

Insumos directos del constructor:

- [tableros/para_revision/kit_tableros_revision.py](../tableros/para_revision/kit_tableros_revision.py)
- [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/fact_afiliacion.csv](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/fact_afiliacion.csv)
- [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/fact_vacunacion.csv](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/fact_vacunacion.csv)
- [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/fact_vacunacion_municipio.csv](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/fact_vacunacion_municipio.csv)
- [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/indicadores_mortalidad_eevv.csv](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/indicadores_mortalidad_eevv.csv)
- [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/fact_mortalidad_eevv_departamento.csv](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/fact_mortalidad_eevv_departamento.csv)
- [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/fact_mortalidad_eevv_municipio.csv](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/fact_mortalidad_eevv_municipio.csv)
- [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/fact_capinstalada.csv](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/fact_capinstalada.csv)
- [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/fact_estado_red.csv](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/fact_estado_red.csv)
- [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/fact_servicios.csv](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/fact_servicios.csv)
- [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/fact_sedes.csv](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/salud/fact_sedes.csv)
- [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/_dimensiones/dim_territorio.csv](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/_dimensiones/dim_territorio.csv)
- [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/Demografia/demografia.csv](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/Demografia/demografia.csv)
- [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/Desempleo/tablero_v3c/retrato_informal_v2_2022.csv](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/Desempleo/tablero_v3c/retrato_informal_v2_2022.csv)
- [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/Desempleo/tablero_v3c/retrato_informal_v2_2023.csv](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/Desempleo/tablero_v3c/retrato_informal_v2_2023.csv)
- [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/Desempleo/tablero_v3c/retrato_informal_v2_2024.csv](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/Desempleo/tablero_v3c/retrato_informal_v2_2024.csv)
- [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/Desempleo/tablero_v3c/retrato_informal_v2_2025.csv](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/CSV_Indicadores/Desempleo/tablero_v3c/retrato_informal_v2_2025.csv)
- [archivo_versiones/salud/2026-12-09-fuentes-drive/geografia/bolivar_municipios.geojson](../archivo_versiones/salud/2026-12-09-fuentes-drive/geografia/bolivar_municipios.geojson)

Plantillas o HTML que aportan la estructura:

- [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/plantilla_salud.html](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/plantilla_salud.html)

Recursos usados o generados:

- [recursos/tableros/mercado_laboral_kit](../recursos/tableros/mercado_laboral_kit)
- [kit_diseno_bolivar_en_cifras/paisaje-cartagena.svg](../kit_diseno_bolivar_en_cifras/paisaje-cartagena.svg)

Referencias de procedencia y procesamiento, separadas de los insumos directos:

- [datos/datos_crudos/salud](../datos/datos_crudos/salud)
- [archivo_versiones/salud/2026-12-09-fuentes-drive/fuentes_drive_manifest.json](../archivo_versiones/salud/2026-12-09-fuentes-drive/fuentes_drive_manifest.json)
- [archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/README.md](../archivo_versiones/salud/2026-12-09-aprobacion-kit/revision_aprobada/README.md)

Bloqueos de reconstrucción:

- El import kit_tableros_revision busca en la carpeta padre del constructor archivado; el módulo está en tableros/para_revision/.
- BEC_PROCESADO debe apuntar a la instantánea CSV_Indicadores de revision_aprobada; el valor por defecto apunta a otra carpeta.
- BEC_GEO debe señalar la geometría preservada y BEC_SALIDA una carpeta de revisión.
- El integrador contiene rutas de recursos relativas a una salida antigua; deben adaptarse antes de considerar reproducible el resultado vigente.

Observaciones:

- El constructor ejecuta lecturas y escrituras al importarlo; no usar runpy para un inventario de solo lectura.
- El globo del retrato informal permite omitir silenciosamente los CSV si la carpeta está mal configurada.
- La instantánea trae los insumos identificados, pero no se ha conciliado una nueva salida con el HTML aprobado.

<a id="pobreza-servicios"></a>

## Pobreza y condiciones de vida

- HTML vigente: [tableros/aprobados/sociales/pobreza_servicios/pobreza_servicios.html](../tableros/aprobados/sociales/pobreza_servicios/pobreza_servicios.html).
- Constructor identificado: [codigo/pobreza/kit/build_pobreza_servicios_kit.py](../codigo/pobreza/kit/build_pobreza_servicios_kit.py).
- Modo de entrada: HTML histórico con datos embebidos.
- Salida por defecto: `tableros/aprobados/sociales/pobreza_servicios/pobreza_servicios.html`.
- Fuentes documentadas: DANE: pobreza monetaria y desigualdad, y Encuesta Nacional de Calidad de Vida para servicios públicos y déficit habitacional, según las notas del HTML preservado.

Comando desde la raíz del repositorio:

```powershell
uv run --locked python codigo/pobreza/kit/build_pobreza_servicios_kit.py
```

Insumos directos del constructor:

- [archivo_versiones/pobreza_servicios/2026-12-09-aprobacion-kit/fuentes_originales/pobreza_servicios.html](../archivo_versiones/pobreza_servicios/2026-12-09-aprobacion-kit/fuentes_originales/pobreza_servicios.html)

Plantillas o HTML que aportan la estructura:

- [archivo_versiones/pobreza_servicios/2026-12-09-aprobacion-kit/fuentes_originales/pobreza_servicios.html](../archivo_versiones/pobreza_servicios/2026-12-09-aprobacion-kit/fuentes_originales/pobreza_servicios.html)

Recursos usados o generados:

- [recursos/tableros/pobreza_servicios_kit](../recursos/tableros/pobreza_servicios_kit)
- [recursos/tableros/echarts-5.5.0.min.js](../recursos/tableros/echarts-5.5.0.min.js)

Referencias de procedencia y procesamiento, separadas de los insumos directos:

- [datos/datos_crudos/pobreza](../datos/datos_crudos/pobreza)
- [datos/datos_procesados/pobreza](../datos/datos_procesados/pobreza)
- [docs/indicadores/pobreza](../docs/indicadores/pobreza)

Observaciones:

- La estructura y el JSON se extraen del HTML fuente preservado; usa el kit para la adaptación.
- La CLI y construir(salida=...) admiten una salida alternativa; --salida no aísla la escritura de recursos compartidos.

<a id="pib"></a>

## Producto interno bruto

- HTML vigente: [tableros/aprobados/economicos/pib/pib.html](../tableros/aprobados/economicos/pib/pib.html).
- Constructor identificado: [codigo/pib/kit/build_pib.py](../codigo/pib/kit/build_pib.py).
- Modo de entrada: JSON y huella preservados.
- Salida por defecto: `tableros/aprobados/economicos/pib/pib.html`.
- Fuentes documentadas: Cuentas nacionales departamentales y valor agregado municipal del DANE según los anexos y la bitácora PIB.

Comando desde la raíz del repositorio:

```powershell
uv run --locked python codigo/pib/kit/build_pib.py
```

Insumos directos del constructor:

- [codigo/pib/kit/datos.json](../codigo/pib/kit/datos.json)
- [codigo/pib/kit/procedencia.json](../codigo/pib/kit/procedencia.json)
- [recursos/tableros/pib_kit/bec.css](../recursos/tableros/pib_kit/bec.css)
- [recursos/tableros/pib_kit/pib.css](../recursos/tableros/pib_kit/pib.css)

Plantillas o HTML que aportan la estructura:

- [plantillas/pib/kit/plantilla_pib.html](../plantillas/pib/kit/plantilla_pib.html)
- [plantillas/pib/kit/portada.html](../plantillas/pib/kit/portada.html)

Recursos usados o generados:

- [recursos/tableros/pib_kit](../recursos/tableros/pib_kit)

Referencias de procedencia y procesamiento, separadas de los insumos directos:

- [datos/datos_crudos/pib](../datos/datos_crudos/pib)
- [datos/datos_procesados/pib](../datos/datos_procesados/pib)
- [docs/indicadores/pib](../docs/indicadores/pib)

Observaciones:

- Comprueba la huella de datos.json; el builder del kit no lee directamente los CSV ni los anexos DANE.
- Reescribe estilos_bec.css y la cabecera en recursos/tableros/pib_kit/.

<a id="costo-de-vida"></a>

## Costo de vida

- HTML vigente: [tableros/aprobados/economicos/costo_de_vida/costo_de_vida.html](../tableros/aprobados/economicos/costo_de_vida/costo_de_vida.html).
- Constructor identificado: [codigo/costo_de_vida/kit/build_costo_de_vida_kit.py](../codigo/costo_de_vida/kit/build_costo_de_vida_kit.py).
- Modo de entrada: HTML histórico con datos embebidos.
- Salida por defecto: `tableros/aprobados/economicos/costo_de_vida/costo_de_vida.html`.
- Fuentes documentadas: Inflación, precios de Bazurto y Cultivos y ganado, con las fuentes y coberturas conservadas en v7.

Comando desde la raíz del repositorio:

```powershell
uv run --locked python codigo/costo_de_vida/kit/build_costo_de_vida_kit.py
```

Insumos directos del constructor:

- [archivo_versiones/costo_de_vida/2026-12-08-aprobacion-kit/fuentes_originales/v7_original/precios_7.html](../archivo_versiones/costo_de_vida/2026-12-08-aprobacion-kit/fuentes_originales/v7_original/precios_7.html)
- [codigo/costo_de_vida/kit/procedencia.json](../codigo/costo_de_vida/kit/procedencia.json)
- [codigo/costo_de_vida/kit/ajustes.css](../codigo/costo_de_vida/kit/ajustes.css)
- [codigo/costo_de_vida/kit/interacciones.js](../codigo/costo_de_vida/kit/interacciones.js)

Plantillas o HTML que aportan la estructura:

- [archivo_versiones/costo_de_vida/2026-12-08-aprobacion-kit/fuentes_originales/v7_original/precios_7.html](../archivo_versiones/costo_de_vida/2026-12-08-aprobacion-kit/fuentes_originales/v7_original/precios_7.html)

Recursos usados o generados:

- [recursos/tableros/costo_de_vida_kit](../recursos/tableros/costo_de_vida_kit)

Referencias de procedencia y procesamiento, separadas de los insumos directos:

- [datos/datos_crudos/costo_de_vida](../datos/datos_crudos/costo_de_vida)
- [datos/datos_procesados/costo_de_vida](../datos/datos_procesados/costo_de_vida)
- [docs/indicadores/costo_de_vida](../docs/indicadores/costo_de_vida)

Observaciones:

- Conserva el bloque de datos de precios_7.html y comprueba la procedencia.
- No ejecuta automáticamente los scripts de descarga o cálculo de inflación.

<a id="finanzas-publicas"></a>

## Finanzas públicas

- HTML vigente: [tableros/aprobados/economicos/finanzas_publicas/finanzas_publicas.html](../tableros/aprobados/economicos/finanzas_publicas/finanzas_publicas.html).
- Constructor identificado: [codigo/finanzas_publicas/kit/build_finanzas_publicas_kit.py](../codigo/finanzas_publicas/kit/build_finanzas_publicas_kit.py).
- Modo de entrada: HTML histórico con datos embebidos.
- Salida por defecto: `tableros/aprobados/economicos/finanzas_publicas/finanzas_publicas.html`.
- Fuentes documentadas: Contaduría General de la Nación: CUIPO y CHIP, según las notas y los datos de procedencia del HTML preservado.

Comando desde la raíz del repositorio:

```powershell
uv run --locked python codigo/finanzas_publicas/kit/build_finanzas_publicas_kit.py
```

Insumos directos del constructor:

- [archivo_versiones/finanzas_publicas/2026-12-09-aprobacion-kit/fuentes_originales/finanzas_publicas_5.html](../archivo_versiones/finanzas_publicas/2026-12-09-aprobacion-kit/fuentes_originales/finanzas_publicas_5.html)
- [codigo/finanzas_publicas/kit/ajustes.css](../codigo/finanzas_publicas/kit/ajustes.css)
- [codigo/finanzas_publicas/kit/interacciones.js](../codigo/finanzas_publicas/kit/interacciones.js)

Plantillas o HTML que aportan la estructura:

- [archivo_versiones/finanzas_publicas/2026-12-09-aprobacion-kit/fuentes_originales/finanzas_publicas_5.html](../archivo_versiones/finanzas_publicas/2026-12-09-aprobacion-kit/fuentes_originales/finanzas_publicas_5.html)

Recursos usados o generados:

- [recursos/tableros/finanzas_publicas_kit](../recursos/tableros/finanzas_publicas_kit)

Referencias de procedencia y procesamiento, separadas de los insumos directos:

- [datos/datos_crudos/finanzas_publicas](../datos/datos_crudos/finanzas_publicas)
- [datos/datos_procesados/finanzas_publicas](../datos/datos_procesados/finanzas_publicas)
- [docs/indicadores/finanzas_publicas](../docs/indicadores/finanzas_publicas)

Observaciones:

- Usa el HTML fuente y sus datos embebidos; el kit aporta la estructura visual.
- La CLI y construir(salida=...) admiten una salida alternativa; --salida no aísla la escritura de recursos compartidos.

<a id="competitividad"></a>

## Competitividad

- HTML vigente: [tableros/aprobados/economicos/competitividad/competitividad.html](../tableros/aprobados/economicos/competitividad/competitividad.html).
- Constructor identificado: [archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/build_competitividad.py](../archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/build_competitividad.py).
- Modo de entrada: CSV procesados.
- Salida por defecto: `tableros/aprobados/economicos/competitividad/competitividad.html`.
- Fuentes documentadas: Índices IDC e ICC de los CSV y catálogos preservados; definiciones y periodos en el propio tablero.
- Dependencia de otros tableros: mercado_laboral.

Comando histórico, pendiente de resolver los bloqueos indicados:

```powershell
uv run --locked python archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/build_competitividad.py
```

Insumos directos del constructor:

- [tableros/para_revision/kit_tableros_revision.py](../tableros/para_revision/kit_tableros_revision.py)
- [archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/CSV_Indicadores/Competitividad/catalogo_idc.csv](../archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/CSV_Indicadores/Competitividad/catalogo_idc.csv)
- [archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/CSV_Indicadores/Competitividad/catalogo_icc.csv](../archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/CSV_Indicadores/Competitividad/catalogo_icc.csv)
- [archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/CSV_Indicadores/Competitividad/fact_idc.csv](../archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/CSV_Indicadores/Competitividad/fact_idc.csv)
- [archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/CSV_Indicadores/Competitividad/fact_icc.csv](../archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/CSV_Indicadores/Competitividad/fact_icc.csv)
- [archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/CSV_Indicadores/Competitividad/ciudades_icc.csv](../archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/CSV_Indicadores/Competitividad/ciudades_icc.csv)
- [archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/CSV_Indicadores/Competitividad/datos_basicos_idc.csv](../archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/CSV_Indicadores/Competitividad/datos_basicos_idc.csv)
- [archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/CSV_Indicadores/_dimensiones/dim_territorio.csv](../archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/CSV_Indicadores/_dimensiones/dim_territorio.csv)
- [archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/geo/mgn2024_departamentos_simplificado.geo.json](../archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/geo/mgn2024_departamentos_simplificado.geo.json)

Plantillas o HTML que aportan la estructura:

- [archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/plantilla_competitividad.html](../archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/plantilla_competitividad.html)

Recursos usados o generados:

- [recursos/tableros/mercado_laboral_kit](../recursos/tableros/mercado_laboral_kit)

Referencias de procedencia y procesamiento, separadas de los insumos directos:

- [archivo_versiones/competitividad/2026-12-09-fuentes-drive/fuentes_drive_manifest.json](../archivo_versiones/competitividad/2026-12-09-fuentes-drive/fuentes_drive_manifest.json)
- [archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/README.md](../archivo_versiones/competitividad/2026-12-09-aprobacion-kit/revision_aprobada/competitividad_kit/README.md)

Bloqueos de reconstrucción:

- El import kit_tableros_revision busca en la carpeta padre del constructor archivado; el módulo está en tableros/para_revision/.
- BEC_PROCESADO debe señalar CSV_Indicadores dentro de competitividad_kit; el valor por defecto apunta a otra carpeta.
- BEC_SALIDA debe señalar una carpeta de revisión y el integrador necesita adaptar las rutas relativas de recursos.
- Los archivos de trabajo siguen bajo archivo_versiones; falta fijar un constructor y una plantilla activos.

Observaciones:

- El constructor ejecuta lecturas y escrituras al importarlo.
- Los archivos necesarios están preservados; no se ha conciliado una nueva salida con el HTML aprobado.

<a id="comercio-exterior"></a>

## Comercio exterior

- HTML vigente: [tableros/aprobados/comercio_exterior/comercio_exterior/comercio_exterior.html](../tableros/aprobados/comercio_exterior/comercio_exterior/comercio_exterior.html).
- Constructor identificado: [codigo/comercio_exterior/kit/build_comercio_exterior_kit.py](../codigo/comercio_exterior/kit/build_comercio_exterior_kit.py).
- Modo de entrada: JSON y detalle comprimido.
- Salida por defecto: `tableros/para_revision/comercio_exterior_kit/comercio_exterior.html`.
- Fuentes documentadas: Comercio exterior DANE/DIAN y cartografía mundial local; valoración FOB−FOB documentada en la bitácora.

Comando desde la raíz del repositorio:

```powershell
uv run --locked python codigo/comercio_exterior/kit/build_comercio_exterior_kit.py --salida tableros/aprobados/comercio_exterior/comercio_exterior/comercio_exterior.html
```

Insumos directos del constructor:

- [codigo/comercio_exterior/kit/datos.json](../codigo/comercio_exterior/kit/datos.json)
- [codigo/comercio_exterior/kit/procedencia.json](../codigo/comercio_exterior/kit/procedencia.json)
- [codigo/comercio_exterior/kit/datos_detalle.json.gz](../codigo/comercio_exterior/kit/datos_detalle.json.gz)
- [codigo/comercio_exterior/kit/importaciones_fob.json.gz](../codigo/comercio_exterior/kit/importaciones_fob.json.gz)
- [codigo/comercio_exterior/kit/ajustes.css](../codigo/comercio_exterior/kit/ajustes.css)
- [recursos/tableros/comercio_exterior_kit/ne_50m_admin_0_countries.geojson](../recursos/tableros/comercio_exterior_kit/ne_50m_admin_0_countries.geojson)

Plantillas o HTML que aportan la estructura:

- [plantillas/comercio_exterior/kit/plantilla_comercio_exterior.html](../plantillas/comercio_exterior/kit/plantilla_comercio_exterior.html)
- [kit_diseno_bolivar_en_cifras/plantilla_fuente.html](../kit_diseno_bolivar_en_cifras/plantilla_fuente.html)

Recursos usados o generados:

- [recursos/tableros/comercio_exterior_kit](../recursos/tableros/comercio_exterior_kit)
- [recursos/tableros/echarts-5.5.0.min.js](../recursos/tableros/echarts-5.5.0.min.js)

Referencias de procedencia y procesamiento, separadas de los insumos directos:

- [datos/datos_crudos/comercio_exterior](../datos/datos_crudos/comercio_exterior)
- [datos/datos_procesados/comercio_exterior](../datos/datos_procesados/comercio_exterior)
- [docs/indicadores/comercio_exterior](../docs/indicadores/comercio_exterior)
- [codigo/comercio_exterior/kit/generar_datos_detalle.py](../codigo/comercio_exterior/kit/generar_datos_detalle.py)
- [codigo/comercio_exterior/kit/generar_importaciones_fob.py](../codigo/comercio_exterior/kit/generar_importaciones_fob.py)

Observaciones:

- El kit consume JSON base y detalle comprimido, no una descarga directa de las fuentes.
- Los scripts generar_datos_detalle.py y generar_importaciones_fob.py son pasos previos separados.

<a id="construccion"></a>

## Construcción

- HTML vigente: [tableros/para_revision/construccion/construccion.html](../tableros/para_revision/construccion/construccion.html).
- Constructor identificado: [codigo/construccion/build_construccion.py](../codigo/construccion/build_construccion.py).
- Modo de entrada: CSV y Excel procesados.
- Salida por defecto: `tableros/para_revision/construccion/construccion.html`.
- Fuentes documentadas: ELIC, ICOCED y CEED del DANE según las tablas procesadas locales.

Comando desde la raíz del repositorio:

```powershell
uv run --locked python codigo/construccion/build_construccion.py
```

Insumos directos del constructor:

- [datos/datos_procesados/csv_indicadores_drive/Construcción/fact_elic.csv](../datos/datos_procesados/csv_indicadores_drive/Construcci%C3%B3n/fact_elic.csv)
- [datos/datos_procesados/csv_indicadores_drive/Construcción/fact_ceed.csv](../datos/datos_procesados/csv_indicadores_drive/Construcci%C3%B3n/fact_ceed.csv)
- [datos/datos_procesados/csv_indicadores_drive/Construcción/icoced.csv](../datos/datos_procesados/csv_indicadores_drive/Construcci%C3%B3n/icoced.csv)
- [datos/datos_procesados/csv_indicadores_drive/Construcción/ICOCED_.xlsx](../datos/datos_procesados/csv_indicadores_drive/Construcci%C3%B3n/ICOCED_.xlsx)
- [datos/datos_procesados/csv_indicadores_drive/Construcción/tabla_destino.csv](../datos/datos_procesados/csv_indicadores_drive/Construcci%C3%B3n/tabla_destino.csv)
- [datos/datos_procesados/csv_indicadores_drive/Construcción/tabla_estrato.csv](../datos/datos_procesados/csv_indicadores_drive/Construcci%C3%B3n/tabla_estrato.csv)
- [datos/datos_procesados/csv_indicadores_drive/Construcción/tabla_modalidad.csv](../datos/datos_procesados/csv_indicadores_drive/Construcci%C3%B3n/tabla_modalidad.csv)
- [datos/datos_procesados/csv_indicadores_drive/Construcción/tabla_visnovis.csv](../datos/datos_procesados/csv_indicadores_drive/Construcci%C3%B3n/tabla_visnovis.csv)
- [datos/datos_procesados/csv_indicadores_drive/Construcción/tabla_destino_ceed.csv](../datos/datos_procesados/csv_indicadores_drive/Construcci%C3%B3n/tabla_destino_ceed.csv)
- [datos/datos_procesados/csv_indicadores_drive/Construcción/tabla_estrato_ceed.csv](../datos/datos_procesados/csv_indicadores_drive/Construcci%C3%B3n/tabla_estrato_ceed.csv)
- [datos/datos_procesados/csv_indicadores_drive/Construcción/tabla_estado_ceed.csv](../datos/datos_procesados/csv_indicadores_drive/Construcci%C3%B3n/tabla_estado_ceed.csv)
- [datos/datos_procesados/csv_indicadores_drive/Construcción/tabla_cambioest_ceed.csv](../datos/datos_procesados/csv_indicadores_drive/Construcci%C3%B3n/tabla_cambioest_ceed.csv)
- [datos/datos_procesados/dimensiones/dim_territorio.csv](../datos/datos_procesados/dimensiones/dim_territorio.csv)

Plantillas o HTML que aportan la estructura:

- [codigo/construccion/construccion.template.html](../codigo/construccion/construccion.template.html)

Recursos usados o generados:

- [recursos/tableros/construccion_kit](../recursos/tableros/construccion_kit)
- [codigo/construccion/construccion.js](../codigo/construccion/construccion.js)

Referencias de procedencia y procesamiento, separadas de los insumos directos:

- [datos/datos_crudos/Construcción](../datos/datos_crudos/Construcci%C3%B3n)
- [tableros/para_revision/construccion/README.md](../tableros/para_revision/construccion/README.md)

Observaciones:

- El generador no utiliza despacho_cemento.csv.
- Continúa en revisión. Las limitaciones de 2026 y la agregación derivada de ICOCED están documentadas en su README.

## Trabajo que pasa a las etapas 3 y 4

| Prioridad | Hallazgo | Acción siguiente |
|---|---|---|
| 1 | Módulos activos y rutas de procesamiento adaptados en la etapa 3. | Completar las fuentes pendientes y extender la conciliación documentada; cinco indicadores ya reproducen 16 tablas locales. |
| 1 | Salud y Competitividad importan un integrador desde una ubicación que ya no coincide con su archivo histórico. | Fijar constructores y plantillas activos; configurar insumos y salidas de revisión sin alterar el histórico. |
| 1 | Las rutas personales se retiraron de los literales activos en la etapa 3. | Proveer los insumos externos restantes mediante las variables de configuración documentadas. |
| 2 | Seguridad usa su HTML aprobado como fuente; Educación depende de Mercado laboral. | Separar los datos y componentes requeridos, conservando huellas y comportamiento. |
| 2 | Las opciones de salida y las escrituras auxiliares varían entre constructores. | Unificar la interfaz y aislar HTML, recursos y metadatos en una salida de revisión. |
| 2 | La ejecución de constructores no certifica igualdad con el aprobado. | Conciliar datos, cálculos, navegación y comportamiento antes de promover resultados. |

Los módulos históricos de referencia están en [archivo_versiones/fuentes_drive/codigo/config.py](../archivo_versiones/fuentes_drive/codigo/config.py), [archivo_versiones/fuentes_drive/codigo/dimensiones.py](../archivo_versiones/fuentes_drive/codigo/dimensiones.py) y [archivo_versiones/fuentes_drive/codigo/dim_municipios.py](../archivo_versiones/fuentes_drive/codigo/dim_municipios.py). Los originales permanecen intactos; la etapa 3 activó sus adaptaciones en `src/bolivar_en_cifras/procesamiento/`.

La auditoría estadística completa, la aprobación de Construcción, la carpeta publicable y el despliegue siguen siendo trabajos posteriores.
