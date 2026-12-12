# Bolívar en Cifras

Repositorio público de trabajo del micrositio y sus tableros estadísticos. Contiene la página principal, 11 tableros aprobados y tres propuestas en revisión: Construcción, Construcción completo v11 y tablero global. Incluye datos locales, generadores, plantillas, recursos y pruebas. Actualizado el 11 de diciembre de 2026.

## Preparar el entorno

Se utiliza Python **3.14.10**, fijado en `.python-version` y `pyproject.toml`. Las dependencias y sus versiones resueltas están registradas en `uv.lock`. Se requiere Git, Git LFS y `uv`; en este equipo se verificó `uv` **0.12.5** en Windows. El script de Ubuntu utiliza **0.13.9**.

Desde la raíz del repositorio:

```powershell
git lfs install
git lfs pull
uv sync --locked
uv run --locked playwright install chromium
uv pip check
```

`uv sync --locked` prepara `.venv/` e instala las dependencias de desarrollo. Requiere que Python 3.14.10 esté disponible; para instalarlo con `uv`, ejecute `uv python install 3.14.10`. Si ya dispone del intérprete local en `.python/`, puede seleccionarlo con `uv sync --locked --python .\.python\python.exe`.

| Dependencia | Uso |
|---|---|
| Jinja2 | Plantillas y generación de la demostración. |
| pandas y NumPy | Lectura, transformación y agregación de tablas. |
| Requests | Descarga de fuentes desde los scripts que la requieren. |
| openpyxl, xlrd y python-calamine | Lectura de libros Excel; openpyxl también permite escribir XLSX. |
| msoffcrypto-tool | Apertura de libros protegidos que contempla el procesamiento de inflación. |
| pytest y Playwright | Pruebas automáticas y navegación en Chromium. |

No es necesario instalar paquetes para consultar los HTML ya generados. ECharts y las fuentes de las páginas activas se sirven desde los recursos locales. Los enlaces a las entidades que publican las fuentes requieren conexión.

## Abrir la página principal y los tableros reales

La portada vigente está en [`pagina principal/Bolivar-en-Cifras.html.html`](pagina%20principal/Bolivar-en-Cifras.html.html). Sus recursos y los enlaces de los tableros se resuelven dentro del repositorio; ya no depende del HTML que estaba en la carpeta superior.

```powershell
uv run --locked python -m http.server 8000 --bind 127.0.0.1 --directory .
```

Abra [la página principal local](http://127.0.0.1:8000/pagina%20principal/Bolivar-en-Cifras.html.html). Desde allí puede consultar los tableros aprobados. El [índice de revisión](http://127.0.0.1:8000/tableros/para_revision/index.html) permite abrir Construcción. Detenga el servidor con **Ctrl+C**.

La ruta común de la portada se define en `src/bolivar_en_cifras/rutas.py`. Los generadores adaptan la navegación a la carpeta de salida mediante `codigo/demografia/marco_tableros.py`. La portada conserva el nombre original de su archivo.

## Estado de los tableros

| Rubro | Aprobados |
|---|---|
| Sociales | Demografía, Mercado laboral, Seguridad, Salud, Educación y Pobreza y condiciones de vida. |
| Económicos | Producto interno bruto, Costo de vida, Finanzas públicas y Competitividad. |
| Comercio exterior | Comercio exterior. |

**Construcción permanece en revisión**, con Licencias (ELIC), Costos de construcción (ICOCED) y Edificaciones (CEED). Los índices de [aprobados](tableros/aprobados/README.md) y [revisión](tableros/para_revision/README.md) registran las ubicaciones y las aprobaciones.

## Generar los tableros

Los generadores se ejecutan desde esta raíz mediante `uv run --locked python ruta/al/script.py`. Los insumos y las instrucciones de cada indicador están en `docs/indicadores/`, `codigo/README.md` y los README específicos.

El [mapa de dependencias](docs/mapa-de-dependencias.md) identifica los insumos directos, plantillas, recursos, comandos y bloqueos de los 11 tableros aprobados y las tres propuestas en revisión. Su [catálogo JSON](docs/dependencias_tableros.json) se comprueba sin ejecutar los constructores:

```powershell
uv run --locked python -X utf8 codigo/general/verificar_dependencias.py
```

El inventario actualizado comprueba 204 rutas locales sin faltantes y detecta HTML de revisión sin registrar. Salud y Competitividad conservan sus insumos, pero sus constructores archivados requieren adaptar imports, configuración y rutas. El informe distingue estos bloqueos de los archivos faltantes.

| Tablero o componente | Generador vigente |
|---|---|
| Kit visual común | `kit_diseno_bolivar_en_cifras/construir_kit.py` |
| PIB | `codigo/pib/kit/build_pib.py` |
| Demografía | `codigo/demografia/kit/build_demografia_kit.py` |
| Mercado laboral | `codigo/mercado_laboral/kit/build_mercado_laboral_kit.py` |
| Comercio exterior | `codigo/comercio_exterior/kit/build_comercio_exterior_kit.py` |
| Costo de vida | `codigo/costo_de_vida/kit/build_costo_de_vida_kit.py` |
| Finanzas públicas | `codigo/finanzas_publicas/kit/build_finanzas_publicas_kit.py` |
| Pobreza y condiciones de vida | `codigo/pobreza/kit/build_pobreza_servicios_kit.py` |
| Educación | `codigo/educacion/aplicar_kit_educacion.py` |
| Seguridad | `codigo/seguridad/kit/build_seguridad_kit.py` |
| Construcción | `codigo/construccion/build_construccion.py` |
| Construcción, tablero completo (en revisión) | `codigo/construccion/construir_completo.py` |
| Tablero global (en revisión) | `codigo/tablero_global/construir.py` · [cómo agregar un tema](codigo/tablero_global/README.md) |

Los archivos de trabajo de Salud y Competitividad se conservan en `archivo_versiones/<tema>/2026-12-09-aprobacion-kit/revision_aprobada/`; sus HTML vigentes están en `tableros/aprobados/`.

Algunos generadores escriben por defecto sobre las rutas aprobadas y otros generan una propuesta. Consulte su comando y destino antes de ejecutarlos y pruebe los cambios en una copia de revisión. El estado de aprobación solo cambia con autorización explícita. Los datos originales y las entregas históricas se conservan.

Para reconstruir el tablero de revisión de Construcción:

```powershell
uv run --locked python codigo/construccion/build_construccion.py
```

Sus coberturas y límites están en [`tableros/para_revision/construccion/README.md`](tableros/para_revision/construccion/README.md). Los 24 módulos heredados de descarga y transformación ya utilizan las rutas y dimensiones del paquete activo. El validador GEIH y el prototipo histórico de Comercio exterior también dejaron las rutas personales. La [guía de procesamiento](docs/procesamiento.md) registra los resultados y los insumos todavía incompletos. Estos procesos no se ejecutan automáticamente al instalar el entorno.

## Procesamiento de datos

La [guía de procesamiento](docs/procesamiento.md) documenta la etapa 3 y las variables de configuración. Los resultados se escriben en `.trabajo_datos/`, excluida de Git. Se reprodujeron 35 tablas de PIB, Finanzas públicas, Pobreza, Mercado laboral, Demografía, Educación y Costo de vida contra las referencias locales, conservando los originales. Comercio exterior y el parser histórico de Seguridad también se ejecutaron, con los límites documentados. Se recuperaron y verificaron 80 insumos de Educación e Inflación/agro. Los módulos GEIH anuales y los extractos mensuales de comercio están localizados; faltan materializarlos y conciliarlos, y ubicar los factores departamentales GEIH 2022–2024. Consulte el [informe de fuentes y cortes](docs/datos/localizacion_fuentes_2026-12-10.md).

## Demostración de la infraestructura

El comando `bolivar` valida y compila una demostración con datos ficticios. Esta salida es independiente de la portada y los tableros reales.

```powershell
uv run --locked bolivar validar
uv run --locked bolivar compilar
uv run --locked python -m http.server 8001 --bind 127.0.0.1 --directory dist
```

Abra [la demostración local](http://127.0.0.1:8001/). Por defecto se utiliza `pruebas/ejemplos/`. Para otro conjunto compatible, añada `--datos <carpeta>`; debe contener `catalogo.json` y `observaciones.csv` conforme al [contrato de datos](docs/contrato-de-datos.md).

`dist/` es una salida generada y no contiene los tableros reales. Una compilación correcta reemplaza su contenido; si falla la validación o la generación, se conserva la salida previa. Tras una interrupción, compruebe que no haya un compilador activo antes de retirar `.compilacion.lock`. Si falta `dist/` y existe `.compilacion-*/anterior/`, conserve esa copia para recuperar la salida válida.

## Verificación

```powershell
uv run --locked pytest -q
uv pip check
```

Las pruebas verifican datos y compilación de la demo, conservación de la salida previa, escape de texto, navegación con teclado y tamaño móvil/escritorio. También comprueban que las referencias HTML locales de las páginas activas permanezcan dentro del repositorio y abren los 11 tableros desde la portada, con regreso a Inicio, a **390 y 1440 px**, controlando errores de JavaScript y de carga. El inventario de dependencias se contrasta con los aprobados y las propuestas en revisión y detecta insumos ausentes, rutas externas y HTML sin registrar. Las pruebas de procesamiento comprueban las rutas protegidas, los alias y llaves, la conservación de históricos y la reproducción aislada de 35 tablas de siete procesos. La suite general contiene 37 pruebas; los scripts de interacción y cotejo del tablero global se ejecutan además en el workflow.

Durante el traslado de la portada se ejecutaron el generador del kit y los diez generadores de tableros listados arriba en una copia temporal con otro nombre y sin portada externa. Las auditorías estadísticas y funcionales de cada indicador están en `pruebas/tableros/`; la suite general no reemplaza el cotejo con las fuentes oficiales.

En Ubuntu con WSL 2:

```powershell
wsl.exe -d Ubuntu -- bash ./verificar-ubuntu.sh --con-dependencias
```

La opción `--con-dependencias` instala las bibliotecas del sistema para Chromium y puede requerir `sudo`; puede omitirse en verificaciones posteriores. El script conserva su entorno Linux en `~/.local/share/bolivar-en-cifras/`, salvo que se defina `XDG_DATA_HOME`. La revisión del 10 de diciembre se ejecutó en Windows; no se repitió WSL.

## Estructura

| Carpeta | Función |
|---|---|
| `pagina principal/` | Portada vigente del micrositio. |
| `tableros/aprobados/` | Los 11 HTML aprobados, agrupados por rubro. |
| `tableros/para_revision/` | Construcción e índice de revisión. |
| `datos/datos_crudos/` | Archivos originales, sin modificaciones. |
| `datos/datos_procesados/` | Tablas preparadas y dimensiones compartidas. |
| `codigo/` | Generadores y scripts por indicador. |
| `plantillas/` | Fuentes HTML y plantillas Jinja2. |
| `recursos/` | Estilos, controladores, fuentes, cartografía y bibliotecas locales. |
| `kit_diseno_bolivar_en_cifras/` | Guía, tokens y componentes del kit BEC 1.9. |
| `src/bolivar_en_cifras/` | CLI de demostración, validación, compilación y ruta común de la portada. |
| `pruebas/` | Suite general, ejemplos ficticios y auditorías por tablero. |
| `docs/` | Arquitectura, contrato de datos, metodología y bitácoras. |
| `archivo_versiones/` | Fuentes preservadas y entregas anteriores. |
| `dist/` | Demostración generada, excluida de Git. |

El [inventario de Drive](docs/datos/indice_drive.md) detalla las copias disponibles y los faltantes. El repositorio no representa una copia completa de todo Drive. El libro de proyecciones poblacionales y los libros recuperados de SINEB e ICA se versionan con Git LFS (ejecute `git lfs pull` después de clonar); `.python/` y `.venv/` son locales y están excluidos de Git.

## Trabajo en equipo

El repositorio es público. Cada integrante trabaja en una rama y propone cambios mediante un Pull Request hacia `main`; consulte [COLABORACION.md](COLABORACION.md). Antes de editar un indicador, lea sus instrucciones, README, bitácora y la guía del kit. Registre las transformaciones y conserve las fuentes originales.

El workflow [Verificación del repositorio](.github/workflows/verificacion.yml) ejecuta en Ubuntu la suite general, la comprobación de dependencias y LFS, la construcción del tablero global y las pruebas de interacción y cotejo de Construcción y Seguridad. Se activa en los PR hacia `main`, los pushes a `main` y `YB`, y manualmente. `main` exige un PR y el check `Pruebas del repositorio` aprobado sobre una rama actualizada.

En el traslado del 10 de diciembre se actualizaron las rutas de navegación de los HTML aprobados y se comprobó que sus scripts y datos embebidos permanecieran intactos. La arquitectura y el alcance de la demo se describen en [docs/arquitectura.md](docs/arquitectura.md).
