"""
Mercado laboral — desempleo, participación y ocupación por departamento (Bloque 1)
Reemplaza las celdas 567-597 del notebook.

Fuente: DANE, GEIH — anexo «Mercado laboral por departamentos» (descargar_mercado_laboral.py).
  Se usan las hojas «Departamentos anual», «… hombres» y «… mujeres». El anexo viene en miles;
  aquí se pasa a personas (× 1000), igual que en el tablero.

Hallazgo (07-oct-2026): los archivos Desempleo1/TGP1/TO1 que leía el notebook traen las cifras de
este anexo público (Antioquia 2022: 346 907,28 desocupados = 346,907 miles del DANE; tasa 10,0573 %
idéntica). La única diferencia: el anexo da las poblaciones redondeadas a la persona.
Por eso ya no hacen falta: el Bloque 1 se reproduce desde la fuente primaria abierta.

Ojo: el anexo trae 23 departamentos y NO trae Bogotá. Las filas de «BOGOTÁ» del tablero original
(PET ≈ 20 000 personas) no corresponden a Bogotá (eran un pedazo de Cundinamarca).

Bogotá (decisión de Marcela, 9-oct-2026: buscarla en la GEIH): sale del anexo «Mercado laboral según
sexo» del DANE (hojas «Hombres - 23 Ciud» y «Mujeres - 23 Ciud», serie trimestre móvil de Bogotá D.C.).
El dato anual de cada sexo es el promedio de los cuatro trimestres del año (ene-mar, abr-jun, jul-sep,
oct-dic); el total es hombres + mujeres, y las tasas se calculan con esas poblaciones. Comprobado el
9-oct-2026: así se reproducen exactamente las cifras anuales «Ene - Dic» de Bogotá que el DANE publica
en el anexo mensual de la GEIH (hoja «Año_móvil_32_ciudades»), por ejemplo TD 2022 = 11,418 %.
La población fuera de la fuerza de trabajo de Bogotá es PET − fuerza de trabajo.

Las tasas se toman TAL CUAL las publica el DANE (son las mismas fórmulas del notebook:
  TD = desocupados ÷ FT × 100 · TGP = FT ÷ PET × 100 · TO = ocupados ÷ PET × 100).
  No se recalculan porque, desde 2021, el anexo redondea las poblaciones a personas enteras y
  recalcular movería la tasa en el tercer o cuarto decimal; la tasa publicada trae todos los decimales.

Llaves (modelo común, ENCARGO_6, 9-oct-2026): los hechos traen cod_divipola (texto, código del
departamento) e id_año (el año real). Ya no se generan dep_mercado.csv ni año_mercado.csv: los
reemplazan dim_territorio y dim_tiempo (CSV_Indicadores/_dimensiones/). San Andrés no está en la
GEIH departamental y no se agrega.

Uso:       python mercado_laboral.py
Resultado: CSV_Indicadores/Desempleo/  fact_td, fact_tgp, fact_to
Requiere:  pandas y xlrd (para leer .xls)
"""

import re
import unicodedata

import pandas as pd

from bolivar_en_cifras.procesamiento.dimensiones import cod_territorio, validar_llaves

from bolivar_en_cifras.procesamiento.config import entrada, salida

ARCHIVO_SEXO = "dane_geih-sexo-ciudades.xlsx"   # lo baja descargar_mercado_laboral.py
HOJAS_SEXO = {"H": "Hombres - 23 Ciud", "M": "Mujeres - 23 Ciud"}
TRIMESTRES_DEL_AÑO = ["Ene-Mar", "Abr-Jun", "Jul-Sep", "Oct-Dic"]
CONCEPTOS_SEXO = {  # filas del bloque de Bogotá (en miles)
    "poblacion en edad de trabajar": "PET",
    "fuerza de trabajo": "FT",
    "poblacion ocupada": "OCU",
    "poblacion desocupada": "D",
}

RUTA_CRUDOS = entrada("mercado_laboral")
RUTA_SALIDA = salida("mercado_laboral")
ANIO_INICIO = 2022  # el tablero arranca en 2022

HOJAS = {"total": "Departamentos anual",
         "H": "Departamentos anual hombres",
         "M": "Departamentos anual mujeres"}

# Conceptos del anexo -> nombre corto
CONCEPTOS = {
    "poblacion en edad de trabajar": "PET",
    "fuerza de trabajo": "FT",
    "poblacion ocupada": "OCU",
    "poblacion desocupada": "D",
    "poblacion fuera de la fuerza de trabajo": "FFT",
    # tasas publicadas (vienen en %, con todos los decimales)
    "tasa global de participacion": "TGP",
    "tasa de ocupacion": "TO",
    "tasa de desocupacion": "TD",
}
TASAS = {"TGP", "TO", "TD"}

ALIAS_DEPTO = {"BOGOTÁ D.C.": "BOGOTÁ", "BOGOTÁ, D.C.": "BOGOTÁ", "BOGOTA D.C.": "BOGOTÁ"}


def sin_tildes(texto):
    texto = unicodedata.normalize("NFKD", str(texto))
    return "".join(c for c in texto if not unicodedata.combining(c)).lower().strip()


def ultimo_anexo():
    archivos = sorted(RUTA_CRUDOS.glob("*_dane_geih-departamentos.xls*"))
    if not archivos:
        raise SystemExit("No encuentro el anexo departamental de la GEIH. "
                         "Corre primero: python descargar_mercado_laboral.py")
    print(f"Leyendo: {archivos[-1].name}")
    return archivos[-1]


def leer_hoja(ruta, hoja):
    """Devuelve una tabla larga: departamento, año, concepto, valor (en personas)."""
    d = pd.read_excel(ruta, sheet_name=hoja, header=None)
    col0 = d[0]
    filas = []
    for i in range(len(d) - 2):
        # Un bloque empieza con el nombre del departamento y debajo la palabra «Concepto»
        if sin_tildes(col0.iloc[i + 1]) != "concepto" or pd.isna(col0.iloc[i]):
            continue
        depto = str(col0.iloc[i]).strip().upper()
        depto = ALIAS_DEPTO.get(depto, depto)
        anios = {c: int(v) for c, v in d.iloc[i + 2].items() if c != 0 and pd.notna(v)}
        j = i + 3
        while j < len(d) and sin_tildes(col0.iloc[j + 1] if j + 1 < len(d) else "") != "concepto":
            nombre = re.sub(r"\s*\(.*?\)", "", sin_tildes(col0.iloc[j])).strip()  # quita «(PET)»
            if nombre in CONCEPTOS:
                for c, anio in anios.items():
                    valor = d.iloc[j, c]
                    factor = 1 if CONCEPTOS[nombre] in TASAS else 1000  # personas: miles -> personas
                    filas.append((depto, anio, CONCEPTOS[nombre],
                                  float(valor) * factor if pd.notna(valor) else None))
            if nombre.startswith("fuente"):
                break
            j += 1
    if not filas:
        raise SystemExit(f"No encontré bloques de departamentos en la hoja «{hoja}». ¿Cambió el formato?")
    return pd.DataFrame(filas, columns=["DEPARTAMENTO", "AÑO", "concepto", "valor"])


def bogota_por_sexo():
    """Bogotá D.C., anual, por sexo, desde el anexo «según sexo» (trimestre móvil).
    Devuelve la misma tabla larga que leer_hoja: DEPARTAMENTO, AÑO, concepto, valor, sexo."""
    ruta = RUTA_CRUDOS / ARCHIVO_SEXO
    if not ruta.exists():
        raise SystemExit(f"No encuentro {ARCHIVO_SEXO} (de aquí sale Bogotá). Corre primero: python descargar_mercado_laboral.py")
    niveles = {}
    for sexo, hoja in HOJAS_SEXO.items():
        d = pd.read_excel(ruta, sheet_name=hoja, header=None)
        col0 = d[0].map(sin_tildes)
        inicio = col0[col0 == "bogota d.c."].index
        if len(inicio) == 0:
            raise SystemExit(f"No encontré el bloque «Bogotá D.C.» en la hoja «{hoja}». ¿Cambió el formato?")
        i = inicio[0]
        años = pd.to_numeric(d.iloc[i + 1, 1:].astype(str).str[:4], errors="coerce").ffill()
        periodos = d.iloc[i + 2, 1:].astype(str).str.replace(" ", "")
        filas = {}
        for r in range(i + 3, min(i + 16, len(d))):
            nombre = re.sub(r"\s*\(.*?\)", "", sin_tildes(d.iat[r, 0])).strip()
            if nombre in CONCEPTOS_SEXO:
                filas[CONCEPTOS_SEXO[nombre]] = pd.to_numeric(d.iloc[r, 1:], errors="coerce")
        t = pd.DataFrame(filas)
        t["AÑO"], t["periodo"] = años.values, periodos.values
        t = t[t["periodo"].isin(TRIMESTRES_DEL_AÑO)]
        completos = t.groupby("AÑO")["periodo"].nunique()
        t = t[t["AÑO"].isin(completos[completos == 4].index)]  # solo años con los 4 trimestres
        niveles[sexo] = t.groupby("AÑO")[list(CONCEPTOS_SEXO.values())].mean() * 1000  # miles -> personas
    niveles["total"] = niveles["H"] + niveles["M"]
    filas = []
    for sexo, n in niveles.items():
        n = n.copy()
        n["FFT"] = n["PET"] - n["FT"]
        n["TGP"] = n["FT"] / n["PET"] * 100
        n["TO"] = n["OCU"] / n["PET"] * 100
        n["TD"] = n["D"] / n["FT"] * 100
        for anio, fila in n.iterrows():
            for concepto, valor in fila.items():
                filas.append(("BOGOTÁ", int(anio), concepto, float(valor), sexo))
    return pd.DataFrame(filas, columns=["DEPARTAMENTO", "AÑO", "concepto", "valor", "sexo"])


def main():
    ruta = ultimo_anexo()
    partes = []
    for sexo, hoja in HOJAS.items():
        t = leer_hoja(ruta, hoja)
        t["sexo"] = sexo
        partes.append(t)
    largo = pd.concat(partes)
    if (largo["DEPARTAMENTO"] == "BOGOTÁ").any():
        raise SystemExit("El anexo departamental ahora trae Bogotá: revisa si se debe dejar de usar el anexo según sexo.")
    bogota = bogota_por_sexo()
    ultimo = largo["AÑO"].max()
    largo = pd.concat([largo, bogota[bogota["AÑO"] <= ultimo]])  # Bogotá hasta el mismo año que los departamentos
    largo = largo[largo["AÑO"] >= ANIO_INICIO]

    ancho = largo.pivot_table(index=["AÑO", "DEPARTAMENTO"], columns=["concepto", "sexo"],
                              values="valor", aggfunc="first")
    ancho.columns = [f"{c}_{s}" for c, s in ancho.columns]
    personas = [c for c in ancho.columns if c.split("_")[0] not in TASAS]
    ancho[personas] = ancho[personas].round(0)  # miles × 1000 deja residuos como 1047938,0000000001
    ancho = ancho.reset_index()

    # Llaves del modelo común: año real y código DIVIPOLA del departamento (texto).
    ancho["id_año"] = ancho["AÑO"].astype(int)
    ancho["cod_divipola"] = cod_territorio(ancho["DEPARTAMENTO"], nivel="departamento", permitir_nacional=False)
    ancho = ancho.sort_values(["id_año", "cod_divipola"]).reset_index(drop=True)
    repetidas = ancho.duplicated(["id_año", "cod_divipola"], keep=False)
    if repetidas.any():
        raise ValueError(f"Departamento-año repetido en el anexo:\n{ancho.loc[repetidas, ['DEPARTAMENTO', 'id_año']]}")

    g = lambda c: ancho[c]
    llaves = {"cod_divipola": g("cod_divipola"), "id_año": g("id_año")}
    td = pd.DataFrame({
        **llaves,
        "Total_Desocupados": g("D_total"), "Hombres.D": g("D_H"), "Mujeres.D": g("D_M"),
        "Hombres_FT": g("FT_H"), "Mujeres_FT": g("FT_M"), "Total_FT": g("FT_total"),
        "Hombres_FFT": g("FFT_H"), "Mujeres_FFT": g("FFT_M"), "Total_FFT": g("FFT_total"),
    })
    td["Tasa_Desocupacion_total"] = g("TD_total")
    td["Tasa_Desocupacion_H"] = g("TD_H")
    td["Tasa_Desocupacion_M"] = g("TD_M")

    tgp = pd.DataFrame({
        **llaves,
        "Hombres_FT": g("FT_H"), "Mujeres_FT": g("FT_M"), "Total_FT": g("FT_total"),
        "Hombres_PET": g("PET_H"), "Mujeres_PET": g("PET_M"), "Total_PET": g("PET_total"),
    })
    tgp["TGP_total"] = g("TGP_total")
    tgp["TGP_H"] = g("TGP_H")
    tgp["TGP_M"] = g("TGP_M")

    to = pd.DataFrame({
        **llaves,
        "Hombres_PET": g("PET_H"), "Mujeres_PET": g("PET_M"), "Total_PET": g("PET_total"),
        "Hombres_OCU": g("OCU_H"), "Mujeres_OCU": g("OCU_M"), "Total_OCU": g("OCU_total"),
    })
    to["TO_Total"] = g("TO_total")
    to["TO_H"] = g("TO_H")
    to["TO_M"] = g("TO_M")

    for nombre, df in [("Mercado laboral · TD", td), ("Mercado laboral · TGP", tgp), ("Mercado laboral · TO", to)]:
        validar_llaves(df, nombre=nombre)

    RUTA_SALIDA.mkdir(parents=True, exist_ok=True)
    # Ya no hay dep_mercado ni año_mercado: son dim_territorio y dim_tiempo.
    for obsoleto in ("dep_mercado.csv", "año_mercado.csv"):
        (RUTA_SALIDA / obsoleto).unlink(missing_ok=True)
    for nombre, df in [("fact_td.csv", td), ("fact_tgp.csv", tgp), ("fact_to.csv", to)]:
        df.to_csv(RUTA_SALIDA / nombre, sep=";", decimal=",", index=False)
        print(f"  {nombre}: {len(df)} filas")

    print(f"Años: {ancho['id_año'].min()}-{ancho['id_año'].max()} · Departamentos con datos: {ancho['cod_divipola'].nunique()}")
    for _, r in td[td["cod_divipola"] == "13"].iterrows():
        print(f"  Bolívar {r['id_año']}: desempleo {r['Tasa_Desocupacion_total']:.1f} %")
    print(f"Guardado en: {RUTA_SALIDA}")
    print("Siguiente paso: python validar_dominio.py Desempleo --traducido")


if __name__ == "__main__":
    main()
