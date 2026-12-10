# Registro de cambios · Tablero PIB · Bolívar en Cifras

Cada versión se guarda completa. Para volver a una anterior basta con abrir su archivo HTML.

| Versión | Archivo | Fecha |
|---|---|---|
| v1 | Tablero original enviado por Yolvis | 1 dic. 2026 |
| v2 | Tres pestañas (Panorama, Actividades, Bolívar en contexto) | 1 dic. 2026 |
| v3 | `pib-v3-dos-pestanas-mapa-de-calor.html` | 1 dic. 2026 |
| v4 | `pib-v4-lenguaje-sencillo.html` | 1 dic. 2026 |
| v5 | `pib-bolivar-en-cifras.html` (actual) | 1 dic. 2026 |

## v5 · Crecimiento del año elegido (actual)

**«¿Qué actividades crecieron más en [año]?»** reemplaza al crecimiento acumulado desde 2005.
- Muestra cuánto creció o cayó cada actividad en el año del filtro frente al año anterior.
- Es la tasa del DANE: (valor agregado en volumen del año ÷ el del año anterior − 1) × 100.
- La frase resume el año. Por ejemplo, Bolívar 2025: arte y otros servicios +11,6 %, minería −6,7 %, 3 actividades cayeron.
- Si se elige 2005 aparece un aviso, porque no hay año anterior.

**Botón de descarga.** Ahora es un ícono junto al de restablecer filtros, con el mismo estilo. Al pasar el cursor dice «Descargar datos (CSV)». En el celular los dos íconos van debajo de los filtros.

## v4 · Lenguaje sencillo

**Títulos como preguntas.** Ejemplos:

| Antes (v3) | Ahora (v4) |
|---|---|
| Evolución del producto interno bruto | ¿Cómo ha crecido la economía desde 2005? |
| Crecimiento en el Caribe | ¿Quién creció más en el Caribe? |
| Valor agregado por actividad | ¿Qué produce Bolívar? |
| ¿En qué se especializa? | ¿En qué se diferencia del país? |
| ¿Qué actividades movieron el crecimiento? | ¿Qué actividades empujaron o frenaron la economía? |
| Peso de Bolívar en la economía nacional | ¿Cuánto pesa Bolívar en la economía del país? |
| Valor agregado municipal | ¿Cuánto produce cada municipio? |
| Participación de cada municipio | ¿Qué municipios producen más? |
| Caída y recuperación tras la pandemia | ¿Cuánto tardó Bolívar en recuperarse de la pandemia? |

Los subtítulos explican cómo leer la gráfica (por ejemplo: «1 = pesa lo mismo que en Colombia; 2 = pesa el doble»).

**Mapa de calor reemplazado** por «¿Qué actividades crecieron más desde 2005?» (en v5 se cambió al crecimiento del año elegido):
- Es un ranking de barras con el crecimiento real acumulado de cada actividad.
- Verde azulado si creció, terracota si produce menos que en 2005.
- Cálculo: (1 + tasa 2006) × (1 + tasa 2007) × … × (1 + tasa del año) − 1.
- Verificado contra los niveles en volumen del DANE para Bolívar 2005–2025:

| Actividad | Crecimiento acumulado |
|---|---|
| Manufactura | +28,4 % |
| Arte y otros servicios | +291,5 % |
| Minería | −4,2 % |

- El código del mapa de calor sigue en el archivo (función `mapaDeCalor`) por si se quiere recuperar.

**Etiqueta visible de la actividad filtrada.** Las gráficas que dependen del filtro de actividad muestran «● Actividad seleccionada: …» debajo del título:
- ¿Qué produce…?
- ¿En qué se diferencia del país?
- ¿Qué actividades empujaron o frenaron…?
- ¿Qué actividades crecieron más…?

**Sección «¿Cómo va 2026?».**
- Ya no usa el grupo «Resto» del DANE: mezcla departamentos de todo el país y no describe a uno solo.
- **Atlántico, Bolívar, Cesar y La Guajira:** crecimiento trimestral frente al mismo trimestre del año anterior. El subtítulo aclara «Toda la economía, no por actividad».
- **Córdoba, Magdalena, Sucre y San Andrés:** crecimiento anual 2015–2025, con la nota de que el DANE aún no publica su dato trimestral por separado.
- La gráfica del último trimestre solo compara los cuatro departamentos con dato propio y Colombia.

**Comparaciones cotidianas.**

| Tarjeta | Texto que se agregó | Pestaña |
|---|---|---|
| PIB per cápita | «Unos $ 2.474.000 al mes por persona» (valor anual ÷ 12) | El Caribe |
| Producción por habitante frente al país | «Por cada $ 100 que produce un colombiano promedio, un bolivarense produce $ 85» | Bolívar en contexto |
| Actividad frente a 2019 | «Produce 14 % más que antes de la pandemia» | Bolívar en contexto |

## v3 · Dos pestañas con índice de secciones

- **Estructura.** Pestañas «El Caribe» y «Bolívar en contexto», cada una con un índice de secciones fijo a la izquierda.
- **Seis ideas incorporadas:**
  - frases automáticas;
  - indicador trimestral (ITAED) hasta 2026-II;
  - aportes al crecimiento que suman exacto;
  - mediana del Caribe;
  - descarga de datos en CSV;
  - mapa de calor del crecimiento por actividad.
- **Datos nuevos del DANE:** valor agregado por actividad de los ocho departamentos del Caribe (2005–2025), ITAED y pobreza multidimensional (2018–2025). Cada descarga se verificó con suma de control.

## Fuentes

- DANE, Cuentas nacionales departamentales:
  - PIB por departamento 2005–2025pr;
  - valor agregado por actividad;
  - valor agregado municipal 2011–2024p;
  - ITAED (actualizado el 29 oct. 2026).
- DANE, Pobreza multidimensional departamental 2025 (ECV).
