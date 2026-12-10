# Informe de verificación de cifras · Tablero PIB · Bolívar en Cifras

**Fecha de verificación:** 1 de diciembre de 2026
**Archivo verificado:** `pib-bolivar-en-cifras.html` (versión 5)
**Resultado:** las 6.511 cifras de origen del tablero coinciden con los archivos oficiales del DANE. No se encontró ninguna diferencia.

## 1. Método

La verificación fue independiente de las descargas que se usaron para construir el tablero.

1. **Descarga.** Se volvieron a bajar los archivos oficiales desde dane.gov.co el mismo día de la verificación, sin usar copias guardadas.
2. **Recálculo.** Con esos archivos se recalculó cada serie: niveles publicados y tasas de crecimiento.
3. **Huella digital.** Cada conjunto de datos, del DANE y del tablero, se convirtió en una lista ordenada de valores redondeados a la precisión con que se guardan, y se le calculó una huella SHA-256. El script del lado del tablero es `huellas_tablero.py`, en esta carpeta.
4. **Comparación.** Si las huellas son iguales, los datos son idénticos valor por valor.

| Conjunto de datos | Valores | Precisión comparada | Archivo oficial del DANE | Huella DANE | Huella tablero | ¿Coincide? |
|---|---|---|---|---|---|---|
| PIB a precios corrientes, 8 departamentos del Caribe + Colombia, 2005–2025 | 189 | 0,1 | anex-PIBDep-TotalDep-2025pr.xlsx, Cuadro 1 | e957372d4d42a76b | e957372d4d42a76b | Sí |
| PIB per cápita | 189 | 1 peso | anex-PIBDep-TotalDep-2025pr.xlsx, Cuadro 3 | 58d7fc949e778792 | 58d7fc949e778792 | Sí |
| Crecimiento real del PIB | 180 | 0,01 pp | anex-PIBDep-TotalDep-2025pr.xlsx, Cuadro 2 (calculado) | 735a4ff618a2377c | 735a4ff618a2377c | Sí |
| Valor agregado por actividad, precios corrientes (12 actividades + VA + impuestos) | 2.646 | 0,1 | anex-PIBDep-departamento-2025pr.xlsx, Cuadro 1; Colombia: anex-PIBDep-Activecono-2025pr.xlsx, Cuadro 1 | 9223293f46f9611f | 9223293f46f9611f | Sí |
| Crecimiento real por actividad | 2.160 | 0,01 pp | anex-PIBDep-departamento-2025pr.xlsx, Cuadro 2; Colombia: anex-PIBDep-Activecono-2025pr.xlsx, Cuadro 2 (calculado) | 4b7d02e16d89e095 | 4b7d02e16d89e095 | Sí |
| Valor agregado y PIB en volumen de Bolívar | 315 | 0,1 | anex-PIBDep-departamento-2025pr.xlsx, Cuadro 2 | 094bd2ca710d2fcc | 094bd2ca710d2fcc | Sí |
| Pobreza multidimensional, 2018–2025 | 80 | 0,1 pp | anex-PMultidimensional-Departamental-2025.xlsx (IPM_Departamentos, IPM_Regiones); anex-PMultidimensional-2025.xlsx (IPM_Dominios) | 334c8b28bc36de77 | 334c8b28bc36de77 | Sí |
| Valor agregado municipal, 46 municipios de Bolívar, 2011–2024 | 644 | 0,1 | anex-PIBDep-ValorAgreMuni-2011-2024p.xlsx, Cuadro 1 | 1dbd1f8b9bd837a0 | 1dbd1f8b9bd837a0 | Sí |
| ITAED (índice 2015 = 100), 2022-I a 2026-II | 108 | 0,001 | anex-ITAED-IItrim2026.xlsx, Cuadro 1 | 9d9090fcb0170b55 | 9d9090fcb0170b55 | Sí |
| **Total** | **6.511** | | | | | **Todas** |

## 2. Gráfica «Más producción no siempre es menos pobreza» (2025)

| Territorio | PIB per cápita 2025 (millones de pesos) | Pobreza multidimensional 2025 (%) |
|---|---|---|
| Colombia | 34,92 | 9,9 |
| San Andrés | 43,23 | 4,3 |
| Bolívar | 29,69 | 17,0 |
| Atlántico | 28,73 | 8,2 |
| Cesar | 21,46 | 14,8 |
| Magdalena | 17,39 | 17,6 |
| Córdoba | 16,88 | 19,8 |
| La Guajira | 16,65 | 40,1 |
| Sucre | 14,73 | 25,4 |

**Cotejo con publicaciones oficiales y de prensa:**
- El comunicado del DANE da para Colombia una pobreza multidimensional de 9,9 % en 2025.
- El Universal (14 abr. 2026), citando al DANE, da para Bolívar 17 %, con un aumento de 1,4 pp frente a 2024.
- La definición usada en el tablero coincide con el boletín técnico del DANE: 5 dimensiones y 15 indicadores; un hogar es pobre si tiene privaciones en al menos el 33 % de ellos.

**Frase fija de la gráfica.** La gráfica dice que «Bolívar y Atlántico producen casi lo mismo por habitante». Se comprobó para todos los años con dato de pobreza (2018–2025): la diferencia de PIB per cápita entre los dos nunca supera el 3,3 %, y en todos esos años la pobreza de Bolívar es mayor que la de Atlántico.

## 3. Cálculos propios del tablero, revisados por separado en Python

| Cálculo | Fórmula | Resultado de control |
|---|---|---|
| Participación en el Caribe | PIB del departamento ÷ suma del PIB de los 8 departamentos × 100 | Bolívar 2025: 24,06 %. El PIB del Caribe da 276.634 miles de millones (14,9 % del país), igual a lo publicado. |
| Mediana del Caribe | Valor del medio de los 8 departamentos (promedio de los dos centrales) | Crecimiento 2025: 2,3 %. PIB per cápita: $19,4 millones. Pobreza: 17,3 %. |
| Especialización | (VA actividad ÷ VA total del departamento) ÷ (lo mismo en Colombia) | Construcción en Bolívar 2025: 2,0 (9,4 % frente a 4,7 %). Minería en La Guajira: 6,9. |
| Aportes al crecimiento | Peso de la actividad en el PIB corriente del año anterior × crecimiento real de la actividad | En Bolívar, la suma con los impuestos reproduce la tasa oficial con diferencia de 0,000 pp en todos los años. En los demás departamentos, los impuestos se obtienen como diferencia. |
| Índice 2019 = 100 | Tasas anuales encadenadas | Bolívar 2025: 114,2. Colombia: 115,9. |
| Volatilidad | Desviación estándar muestral de las tasas 2006–2025 | Bolívar: 5,25 pp. Colombia: 3,59 pp. |
| Peso de Cartagena | VA de Cartagena ÷ suma del VA municipal de Bolívar | 2024: 64,6 %. La suma municipal coincide con el VA departamental del DANE en todos los años 2011–2024. |
| Crecimiento trimestral (ITAED) | Índice del trimestre ÷ índice del mismo trimestre del año anterior − 1 | Bolívar 2026-II: 3,0 %. Colombia: 3,6 %. |

## 4. Advertencias para la lectura

- **Cifras sujetas a revisión.**
  - PIB departamental: 2024 es provisional y 2025 preliminar.
  - ITAED: 2024 es provisional; 2025 y 2026 son preliminares. Las cifras trimestrales cambian en cada publicación. Por ejemplo, el primer trimestre de 2026 de Bolívar pasó de estar entre 0,8 % y 1,9 % en la primera publicación a 0,5 % en la del segundo trimestre.
- **Series encadenadas de volumen.** Sus componentes no suman exactamente el total. Por eso el tablero compara tasas de crecimiento y no suma niveles.
- **Valor agregado municipal.** No es un PIB municipal medido directamente: el DANE lo estima repartiendo el valor agregado departamental con indicadores directos e indirectos.
- **PIB per cápita.** No equivale al ingreso de las personas.

## 5. Archivos oficiales usados

Todos se descargaron de www.dane.gov.co el 1 de diciembre de 2026:

| Archivo | Ruta | Fecha de actualización (según el archivo) |
|---|---|---|
| PIB por departamento | /files/operaciones/PIB/anex-PIBDep-TotalDep-2025pr.xlsx | 3 jul. 2026 |
| PIB por departamento y actividad (12 agrupaciones) | /files/operaciones/PIB/anex-PIBDep-departamento-2025pr.xlsx | |
| Valor agregado por actividad, todos los departamentos | /files/operaciones/PIB/anex-PIBDep-Activecono-2025pr.xlsx | |
| Valor agregado por municipio 2011–2024p | /files/operaciones/PIB/anex-PIBDep-ValorAgreMuni-2011-2024p.xlsx | |
| ITAED | /files/operaciones/ITAED/anex-ITAED-IItrim2026.xlsx | 29 oct. 2026 |
| Pobreza multidimensional departamental | /files/operaciones/PM/anex-PMultidimensional-Departamental-2025.xlsx | 14 abr. 2026 |
| Pobreza multidimensional nacional | /files/operaciones/PM/anex-PMultidimensional-2025.xlsx | |
