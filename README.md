# Bolívar en Cifras

Primera etapa de la infraestructura del sitio. Genera una portada y una ficha a partir de datos ficticios. La compilación utiliza los archivos de esta carpeta y puede ejecutarse en una copia independiente.

## Entorno

- Python **3.14.10**, fijado en `.python-version` y `pyproject.toml`.
- `uv` **0.12.5** en Windows y **0.13.9** en Ubuntu con WSL 2 para gestionar el entorno virtual y las dependencias.
- Jinja2 **3.1.6** para generar HTML.
- pytest **9.2.0** y Playwright **1.65.2** para las pruebas. Playwright instala la revisión de Chromium correspondiente a esa versión.
- Git para versionar el código y una terminal PowerShell para ejecutar los comandos en Windows.

Ejecuta estos comandos desde la raíz de `sitio/`. Con Python 3.14.10 ya disponible, ejecuta `uv sync --locked`. Si `uv` no encuentra esa versión, puedes extraerla con el instalador oficial de Python para Windows dentro de la carpeta del proyecto y seleccionarla al crear el entorno.

```powershell
py install --target=.\.python 3.14.10
uv sync --locked --python .\.python\python.exe
```

`uv sync --locked` instala exactamente las dependencias de `uv.lock` y falla si el archivo de bloqueo necesita actualizarse. La carpeta `.python/` contiene el intérprete local y `.venv/` contiene las dependencias instaladas. Git excluye ambas.

## Verificación en Ubuntu con WSL 2

Ejecuta desde PowerShell, en la carpeta `sitio/` del proyecto:

```powershell
wsl.exe -d Ubuntu -- bash ./verificar-ubuntu.sh --con-dependencias
```

El script instala `uv` 0.13.9, que puede descargar Python 3.14.10 según `.python-version`. Prepara un entorno local de Linux, valida los datos ficticios, genera `dist/` y ejecuta las pruebas, incluidas las de navegación con Chromium. La opción `--con-dependencias` instala también las bibliotecas de Ubuntu que necesita Chromium y puede pedir la contraseña de `sudo`. En verificaciones posteriores se puede omitir esa opción. El entorno de Linux se guarda en `~/.local/share/bolivar-en-cifras/` salvo que `XDG_DATA_HOME` indique otra ubicación.

## Validar, compilar y abrir

```powershell
uv run --locked bolivar validar
uv run --locked bolivar compilar
uv run --locked python -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Abre [la vista previa local](http://127.0.0.1:8000/) y detén el servidor con **Ctrl+C** al terminar. `validar` y `compilar` usan `pruebas/ejemplos/` por defecto. Para ensayar una variante local, agrega `--datos <carpeta>` a cualquiera de los dos comandos. La carpeta debe contener `catalogo.json` y `observaciones.csv` conforme al [contrato de datos](docs/contrato-de-datos.md). Toda salida de esta etapa lleva la etiqueta de demostración.

`dist/` es una carpeta generada. Una compilación correcta reemplaza su contenido. Si los datos o la generación fallan, se conserva la salida previa. Tras una interrupción abrupta, verifica que el compilador esté detenido antes de retirar el archivo `.compilacion.lock`. Si `dist/` falta y existe una copia en `.compilacion-*/anterior/`, conserva esa copia y vuelve a generar el sitio con los insumos de la versión válida.

## Pruebas

```powershell
$env:PLAYWRIGHT_SKIP_BROWSER_GC = '1'
uv run --locked playwright install chromium
uv run --locked pytest
```

Las pruebas cubren validación, conservación de la salida previa, contenido generado y navegación con teclado en Chromium a tamaños móvil y de escritorio. Los insumos de prueba se copian a carpetas temporales para cada caso.

## Estructura

| Carpeta | Función |
|---|---|
| `src/bolivar_en_cifras/` | Comandos, validación y generación del sitio. |
| `plantillas/` | Estructura compartida, portada y ficha. |
| `recursos/` | Estilos, marca y fotografía procedentes del diseño base. |
| `datos/` | Fuentes crudas y tablas procesadas, separadas por indicador. |
| `tableros/aprobados/` | HTML aprobados para publicación. |
| `tableros/para_revision/` | Tableros que esperan revisión y aprobación. |
| `codigo/`, `plantillas/`, `recursos/` | Builders, plantillas y recursos comunes. |
| `pruebas/` | Pruebas y archivos ficticios. |
| `docs/` | Arquitectura y contrato de datos. |
| `dist/` | Salida estática generada. |

Consulta [la arquitectura](docs/arquitectura.md) para ver el alcance actual y las siguientes etapas.

## Trabajo en equipo

El c?digo, los tableros aprobados, las revisiones y los datos del proyecto se versionan aqu?. El repositorio es privado y el acceso se concede solo a integrantes designados. Trabaja en una rama y abre un Pull Request para revisar los cambios antes de integrarlos a `main`.

Lee [COLABORACION.md](COLABORACION.md) para clonar el proyecto, trabajar con Git LFS, crear commits y proponer cambios.

