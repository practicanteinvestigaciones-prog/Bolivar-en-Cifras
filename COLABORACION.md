# Trabajo en equipo

Este es el repositorio privado del proyecto **Bolivar en Cifras**. La rama `main` es la referencia compartida. Cada integrante debe trabajar en una rama propia y proponer sus cambios mediante un Pull Request; as? el equipo puede revisarlos antes de incorporarlos.

## Preparar el proyecto

1. Acepta la invitaci?n al repositorio privado.
2. Instala Git y Git LFS.
3. Clona el repositorio y prepara LFS:

```powershell
git lfs install
git clone https://github.com/practicanteinvestigaciones-prog/Bolivar-en-Cifras.git
cd Bolivar-en-Cifras
```

Los archivos grandes versionados con LFS se descargan durante el clonado.

## Proponer cambios

```powershell
git switch main
git pull
git switch -c tipo/descripcion-breve
# Edita y revisa tus archivos
git add ruta/de/los/archivos
git commit -m "Describe el cambio"
git push -u origin tipo/descripcion-breve
```

Despu?s, abre un Pull Request en GitHub hacia `main`. Usa un t?tulo claro y explica qu? cambiaste y c?mo lo revisaste. No incluyas contrase?as, tokens ni datos personales en los commits.

Nombres de rama sugeridos: `feat/...` para funcionalidades, `fix/...` para correcciones y `docs/...` para documentaci?n. Mant?n intactos los datos originales; agrega o actualiza los datos procesados y su documentaci?n correspondiente.

## Estructura del proyecto

Consulta el [README del proyecto](README.md), la [arquitectura](docs/arquitectura.md), el [contrato de datos](docs/contrato-de-datos.md) y las instrucciones de trabajo en `AGENTS.md`. Los tableros aprobados y los que est?n en revisi?n viven en `tableros/aprobados/` y `tableros/para_revision/`.
