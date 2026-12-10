"""
Configuración común — Bolívar en Cifras
Una sola ruta base, reutilizada por todos los scripts del pipeline (evita
repetir la ruta completa en cada lectura/escritura, como pasaba en el
notebook original).

Mientras se refactoriza dominio por dominio, este proyecto vive en una copia
de trabajo local (`Sistema Marcela/Proyectos/Bolivar en cifras`), no en la
carpeta compartida de CEDEC — se valida contra `CSV_Indicadores_ORIGINAL`
(copia de las salidas actuales) antes de mover el código de vuelta.
"""

from pathlib import Path

# La carpeta del proyecto es la que contiene a CODE/ — así funciona igual en el
# equipo de cualquier persona, sin importar en qué unidad de Drive la tenga.
# (Antes: ruta fija a G:\Mi unidad\Sistema Marcela\..., que solo existe en el equipo de Marcela.)
RUTA_PROYECTO = Path(__file__).resolve().parent.parent
RUTA_DATA_ORIGINAL = RUTA_PROYECTO / "Data_original"
RUTA_CSV_INDICADORES = RUTA_PROYECTO / "CSV_Indicadores"
