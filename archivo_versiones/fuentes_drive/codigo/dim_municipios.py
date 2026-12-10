"""
Dimensión de Municipios de Bolívar — tabla estática, no derivada de otro dominio
En el notebook original, la tabla de municipios se construía dinámicamente a
partir de los municipios que aparecían en los datos de Seguridad (homicidios +
hurtos + extorsiones), con un ID secuencial sin significado (1, 2, 3...). Eso
hacía que Demografía y Salud dependieran silenciosamente del orden de
ejecución de Seguridad, y que un municipio sin delitos registrados en la
ventana de datos usada se quedara sin ID (merge left -> nulo).

Esta versión es una tabla fija de los 46 municipios de Bolívar con su código
DIVIPOLA real (5 dígitos), verificada cruzando dos fuentes de datos crudas
reales (no de memoria):
- 45 de 46: columna "CODIGO DANE" de los reportes de Policía Nacional
  (Data_original/seguridad/{Homicidios,Hurto,Extorsión}, archivos de 2025),
  truncando a los primeros 5 dígitos (departamento + municipio).
- Arroyohondo (13062): no tuvo homicidios/hurtos/extorsiones reportados en
  esas ventanas de 2025, se tomó del registro de Cámara de Comercio de
  Cartagena (BD_Depurada_2026.xlsx, proyecto RM - Registro Mercantil).

Uso: from dim_municipios import cargar_dim_municipios
"""

import pandas as pd

from config import RUTA_CSV_INDICADORES

MUNICIPIOS_BOLIVAR = [
    (13001, "Cartagena de Indias"),
    (13006, "Achí"),
    (13030, "Altos del Rosario"),
    (13042, "Arenal"),
    (13052, "Arjona"),
    (13062, "Arroyohondo"),
    (13074, "Barranco de Loba"),
    (13140, "Calamar"),
    (13160, "Cantagallo"),
    (13188, "Cicuco"),
    (13212, "Córdoba"),
    (13222, "Clemencia"),
    (13244, "El Carmen de Bolívar"),
    (13248, "El Guamo"),
    (13268, "El Peñón"),
    (13300, "Hatillo de Loba"),
    (13430, "Magangué"),
    (13433, "Mahates"),
    (13440, "Margarita"),
    (13442, "María La Baja"),
    (13458, "Montecristo"),
    (13468, "Mompós"),
    (13473, "Morales"),
    (13490, "Norosí"),
    (13549, "Pinillos"),
    (13580, "Regidor"),
    (13600, "Río Viejo"),
    (13620, "San Cristóbal"),
    (13647, "San Estanislao"),
    (13650, "San Fernando"),
    (13654, "San Jacinto"),
    (13655, "San Jacinto del Cauca"),
    (13657, "San Juan Nepomuceno"),
    (13667, "San Martín de Loba"),
    (13670, "San Pablo"),
    (13673, "Santa Catalina"),
    (13683, "Santa Rosa"),
    (13688, "Santa Rosa del Sur"),
    (13744, "Simití"),
    (13760, "Soplaviento"),
    (13780, "Talaigua Nuevo"),
    (13810, "Tiquisio"),
    (13836, "Turbaco"),
    (13838, "Turbaná"),
    (13873, "Villanueva"),
    (13894, "Zambrano"),
]

# Nombres tal como aparecen en las fuentes crudas de Demografía/Salud (todo
# mayúsculas, con variantes) -> nombre estándar de esta dimensión. Reemplaza
# los dos diccionarios "replacements" duplicados (nacimientos/defunciones)
# del notebook original, que eran casi idénticos.
ALIAS_MUNICIPIOS = {
    "CARTAGENA DE INDIAS": "Cartagena de Indias",
    "CARTAGENA": "Cartagena de Indias",
    "CARTAGENA (CT)": "Cartagena de Indias",  # así la etiqueta Policía Nacional en Seguridad
    "SANTA CRUZ DE MOMPOX": "Mompós",
    "MOMPOX": "Mompós",
    "EL CARMEN DE BOLÍVAR": "El Carmen de Bolívar",
    **{nombre.upper(): nombre for _, nombre in MUNICIPIOS_BOLIVAR},
}


def cargar_dim_municipios():
    df = pd.DataFrame(MUNICIPIOS_BOLIVAR, columns=["id_municipio", "municipio_name"])
    assert len(df) == 46, f"Se esperaban 46 municipios de Bolívar, hay {len(df)}"
    assert df["id_municipio"].is_unique, "Código DIVIPOLA duplicado en dim_municipios"
    return df


def estandarizar_municipio(serie):
    """Mayúsculas -> nombre estándar de la dimensión. Deja NaN si el nombre no
    se reconoce, en vez de dejarlo pasar silenciosamente con otro texto."""
    return serie.str.strip().str.upper().map(ALIAS_MUNICIPIOS)


def main():
    dim = cargar_dim_municipios()
    (RUTA_CSV_INDICADORES / "Demografia").mkdir(parents=True, exist_ok=True)
    dim.to_csv(RUTA_CSV_INDICADORES / "Demografia" / "dim_municipios.csv", index=False)
    print(f"dim_municipios: {len(dim)} municipios guardados en "
          f"{RUTA_CSV_INDICADORES / 'Demografia' / 'dim_municipios.csv'}")


if __name__ == "__main__":
    main()
