"""
Finanzas Públicas — arma FinanzasPublicas1.csv (ejecución presupuestal del Departamento de Bolívar)
Fuente 2023 en adelante: CUIPO de la Contaduría en datos.gov.co (lo baja descargar_finanzas_publicas.py).
  · Ingresos: total_recaudo por cuenta. Se toman las cuentas de hasta 3 niveles (1, 1.1, 1.1.01,
    1.2.10…) y, dentro de los ingresos corrientes, también el 4.º nivel (1.1.01.01, 1.1.02.06…),
    que son las mismas que trae el tablero.
  · Gastos: VIGENCIA ACTUAL, por sección presupuestal (Administración central, Salud, Educación,
    Contraloría, Asamblea), cuentas de hasta 3 niveles (2, 2.1, 2.1.1…), con la medida MEDIDA_GASTOS.
  Comprobado el 7-oct-2026: ingresos iguales al peso en todos los trimestres 2023-2025 (salvo
  2025-T4, que la Gobernación corrigió después).
  ⚠ El archivo anterior mezclaba medidas: «pagos» en los I-III trimestres y «compromisos» en los IV
  (y en 2025-T2 a T4). Aquí se usa una sola medida para toda la serie: **pagos** (decisión de Marcela,
  7-oct-2026). Con pagos, todo trimestre en que el original ya usaba pagos queda igual al peso.
  Las cuentas sin movimiento no aparecen en el CUIPO; el archivo anterior las traía en 0. No se
  inventan filas en 0: las sumas no cambian.
Fuente 2021-2022: el CUIPO de datos.gov.co empieza en 2023. Esos trimestres están en
Data_original/Finanzas Públicas/historico_2021-2022_chip.csv: ingresos del archivo que el tablero ya
usaba; gastos (pagos) consultados en el CHIP el 9-oct-2026 (ficha en
_descargas_manuales/Finanzas Públicas/). No cambian: son años cerrados.

Llaves del modelo común (ENCARGO_6): «Año» -> id_año (el año real) y cod_divipola = "13"
(todo es del Departamento de Bolívar). «Entidad territorial» es la sección presupuestal, no un lugar.

Formato: igual al original, salvo el código de cuenta. El notebook lo dejaba entre comillas literales y con
un espacio al final («"1.1 "») para que Excel/Power BI no lo leyera como número. Desde el 16-oct-2026 se
escribe limpio («1.1»). En Power BI (Power Query) la columna «Código» debe quedar con tipo TEXTO; si no, «1.1»
se leería como número y «1.1.01» daría error.
Uso:     python finanzas_publicas.py       (después de python descargar_finanzas_publicas.py)
Salida:  CSV_Indicadores/Finanzas Públicas/FinanzasPublicas1.csv
"""

import pandas as pd

from bolivar_en_cifras.procesamiento.dimensiones import COD_BOLIVAR, validar_llaves

from bolivar_en_cifras.procesamiento.config import entrada, archivo_entrada, salida

RUTA_CRUDOS = entrada("finanzas_publicas")
RUTA_HISTORICO = archivo_entrada("finanzas_publicas", "historico_2021-2022_chip.csv")
RUTA_SALIDA = salida("finanzas_publicas")
TRIMESTRES = {"03": "Q1", "06": "Q2", "09": "Q3", "12": "Q4"}
MEDIDA_GASTOS = "pagos"  # decisión de Marcela, 7-oct-2026 (antes: "compromisos"; opciones: "compromisos", "obligaciones", "pagos") (columnas del CUIPO de gastos)
COLUMNAS = ["Entidad territorial", "Vigencia", "Código", "Nombre", "Año", "TRIMESTRE", "Monto - corrientes"]


def nivel(cuenta):
    return len(cuenta.split("."))


def cuenta_ingreso_del_tablero(c):
    return nivel(c) <= 3 or (nivel(c) == 4 and c.startswith("1.1."))


def orden(cuenta):
    return [int(x) for x in cuenta.split(".")]


def periodo_a_columnas(df):
    df["Año"] = df["periodo"].str[:4].astype(int)
    df["TRIMESTRE"] = df["periodo"].str[4:6].map(TRIMESTRES)
    return df


def construir():
    ing = pd.read_csv(RUTA_CRUDOS / "cuipo_ingresos_bolivar.csv", dtype=str)
    gas = pd.read_csv(RUTA_CRUDOS / "cuipo_gastos_bolivar.csv", dtype=str)
    print(f"Leyendo CUIPO: {len(ing)} filas de ingresos y {len(gas)} de gastos")

    ing = ing[ing["cuenta"].map(cuenta_ingreso_del_tablero)].copy()
    ing["monto"] = pd.to_numeric(ing["total_recaudo"])
    ing = (ing.groupby(["periodo", "cuenta"], as_index=False)
              .agg(nombre=("nombre_cuenta", "first"), monto=("monto", "sum")))
    ing["entidad"], ing["vigencia"] = "", ""

    gas = gas[(gas["nom_vigencia_del_gasto"].str.strip() == "VIGENCIA ACTUAL") & (gas["cuenta"].map(nivel) <= 3)].copy()
    gas["monto"] = pd.to_numeric(gas[MEDIDA_GASTOS])
    gas["entidad"] = gas["nom_seccion_presupuestal"].str.replace("ENTIDADES TERRITORIALES - ", "", regex=False).str.strip() + " "
    gas = (gas.groupby(["periodo", "entidad", "cuenta"], as_index=False)
              .agg(nombre=("nombre_cuenta", "first"), monto=("monto", "sum")))
    gas["vigencia"] = "VIGENCIA ACTUAL "

    nuevo = pd.concat([ing, gas], ignore_index=True)
    nuevo = periodo_a_columnas(nuevo)
    nuevo["_orden"] = nuevo["cuenta"].map(orden)
    nuevo = nuevo.sort_values(["Año", "TRIMESTRE", "entidad", "_orden"], key=lambda s: s if s.name != "_orden" else s.map(tuple))
    nuevo = pd.DataFrame({
        "Entidad territorial": nuevo["entidad"], "Vigencia": nuevo["vigencia"],
        "Código": '"' + nuevo["cuenta"] + ' "', "Nombre": nuevo["nombre"].str.strip() + " ",
        "Año": nuevo["Año"], "TRIMESTRE": nuevo["TRIMESTRE"], "Monto - corrientes": nuevo["monto"].round().astype("int64"),
    })

    historico = pd.read_csv(RUTA_HISTORICO, dtype=str, keep_default_na=False)[COLUMNAS]
    historico = historico[historico["Año"].astype(int) < nuevo["Año"].min()]  # solo lo que el CUIPO no trae
    historico["Año"] = historico["Año"].astype(int)
    historico["Monto - corrientes"] = pd.to_numeric(historico["Monto - corrientes"]).astype("int64")
    final = pd.concat([historico, nuevo[COLUMNAS]], ignore_index=True)
    final["Código"] = codigo_limpio(final["Código"])
    ultimo = final.iloc[-1]
    print(f"  {len(historico)} filas 2021-2022 (histórico CHIP) + {len(nuevo)} filas CUIPO "
          f"({nuevo['Año'].min()} a {ultimo['Año']}-{ultimo['TRIMESTRE']})")
    return final


def codigo_limpio(codigo):
    """«"1.1 "» -> «1.1»: sin comillas literales ni espacios (criterio del 16-oct-2026)."""
    return codigo.astype(str).str.replace('"', "", regex=False).str.strip()


def main():
    final = construir()
    # Llaves del modelo común: el año real como id_año y el lugar como cod_divipola (texto)
    final = final.rename(columns={"Año": "id_año"})
    final["cod_divipola"] = COD_BOLIVAR
    validar_llaves(final, nombre="Finanzas Públicas")
    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    final.to_csv(RUTA_SALIDA / "FinanzasPublicas1.csv", index=False, encoding="utf-8")
    print(f"  FinanzasPublicas1.csv  {len(final)} filas\nGuardado en: {RUTA_SALIDA}\n"
          'Siguiente paso: python validar_dominio.py "Finanzas Públicas"')


if __name__ == "__main__":
    main()
