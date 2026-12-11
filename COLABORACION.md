# Trabajo en equipo

Este es el repositorio público del proyecto **Bolívar en Cifras**. `main` es la referencia compartida. Cada integrante trabaja en una rama propia y propone sus cambios mediante un Pull Request.

## Preparar el proyecto

1. Instala Git, Git LFS y uv según el [README](README.md).
2. Clona el repositorio y descarga los originales LFS:

```powershell
git lfs install
git clone https://github.com/practicanteinvestigaciones-prog/Bolivar-en-Cifras.git
cd Bolivar-en-Cifras
git lfs pull
uv sync --locked
```

Consultar o clonar el proyecto no requiere invitación. Para publicar una rama en este repositorio necesitas permiso de escritura; también puedes proponer cambios desde un fork.

## Proponer cambios

```powershell
git switch main
git pull --ff-only origin main
git switch -c tipo/descripcion-breve
# Edita y revisa tus archivos
git add ruta/de/los/archivos
git commit -m "Describe el cambio"
git push -u origin tipo/descripcion-breve
```

Abre un PR hacia `main` con un título claro, el problema que resuelve y las verificaciones realizadas. `main` exige un PR y el check `Pruebas del repositorio` aprobado con la rama actualizada. El workflow instala las versiones fijadas, obtiene los originales LFS y ejecuta la suite general, el inventario y las pruebas del tablero global. Las pruebas no actualizan fuentes estadísticas ni cambian aprobaciones.

Para incorporar cambios recientes de `main` en una rama que ya tiene commits propios, usa `git fetch origin` y `git merge origin/main`; resuelve los conflictos y vuelve a ejecutar las pruebas. Evita reescribir el historial de ramas compartidas.

Después de fusionar, actualiza `main` local con `git pull --ff-only origin main` y retira las ramas de funcionalidad terminadas. Conserva `YB` si se sigue usando como rama personal. La eliminación automática de ramas al fusionar permanece desactivada para no retirar ramas personales reutilizadas.

Nombres sugeridos: `feat/...` para funcionalidades, `fix/...` para correcciones, `docs/...` para documentación y `chore/...` para mantenimiento.

## Datos y archivos grandes

Conserva los originales y su procedencia. Los archivos grandes nuevos deben evaluarse antes del commit: usa Git LFS para binarios y conjuntos grandes, o un manifiesto con origen y huellas cuando deban mantenerse fuera del repositorio. Las salidas temporales van en `.trabajo_datos/`, que está excluida de Git.

El historial existente y los archivos de `archivo_versiones/` se conservan. Migrar archivos históricos a LFS requiere un trabajo separado porque puede reescribir commits compartidos. No incluyas contraseñas, tokens ni datos personales en los commits.

## Estructura del proyecto

Consulta el [README](README.md), la [arquitectura](docs/arquitectura.md), el [contrato de datos](docs/contrato-de-datos.md) y las instrucciones de [datos/AGENTS.md](datos/AGENTS.md) al trabajar con datos. Los tableros aprobados y las propuestas viven en `tableros/aprobados/` y `tableros/para_revision/`.
