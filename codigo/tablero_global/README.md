# Tablero global de Bolívar en Cifras

Todos los temas en un solo tablero, con la misma plantilla: portada, menú a la izquierda, mapa, tarjetas, dos paneles con pestañas, línea de tiempo y una lectura en una frase. La salida es **un solo HTML que abre sin internet**.

| Listo | Falta agregar | Sin tablero aprobado |
|---|---|---|
| Mercado laboral, Construcción, Seguridad | Demografía, Educación, Salud, Pobreza y condiciones de vida, PIB, Costo de vida, Finanzas públicas, Competitividad, Comercio exterior | Estructura empresarial, Industria, Transporte |

Está **en revisión**, no aprobado: [`tablero_global.html`](../../tableros/para_revision/tablero_global/tablero_global.html).

![Construcción en la plantilla común](../../tableros/para_revision/tablero_global/capturas/construccion.png)

## Armarlo

```powershell
uv run --locked python -X utf8 codigo/tablero_global/construir.py
```

Lee los tableros aprobados y la carpeta `temas/`, y escribe `tableros/para_revision/tablero_global/tablero_global.html`. No cambia ningún tablero aprobado ni calcula cifras de ellos.

## La idea

El código de cada tablero **no se reescribe**. Corre tal cual, oculto dentro de la página, y la plantilla mueve sus piezas (gráficas, títulos, notas, filtros) al lugar que les toca. Por eso las cifras son las mismas del tablero original. Lo único que se escribe por tema es una **ficha** que dice qué pieza va en cada lugar.

| Archivo | Qué es | ¿Se edita al agregar un tema? |
|---|---|---|
| `temas/<tema>/preparar.py` | Saca del tablero original su HTML, sus datos y su código | **Sí** |
| `temas/<tema>/ficha.js` | Dice qué pieza va en cada lugar | **Sí** |
| `temas/<tema>/ficha.css` | Retoques propios del tema | **Sí** |
| `construir.py` | Detecta los temas y arma el HTML | No |
| `armazon.js`, `armazon.css`, `tema.html` | La plantilla común | No: un cambio aquí afecta a todos los temas |
| `tablero.js`, `inicio.js`, `plantilla.html`, `estilos.css` | Menú, portada y Mercado laboral | No |
| `datos_inicio.py`, `inicio.json` | Cifras de la portada, leídas de los tableros aprobados | Solo si cambia un tablero aprobado |

Mercado laboral fue el primero y está escrito directamente en `tablero.js`. **Para copiar, use Seguridad o Construcción, no Mercado laboral.**

## Agregar un tema, paso a paso

1. **Cree una rama** desde la más reciente (ver [COLABORACION.md](../../COLABORACION.md)).
2. **Copie** `temas/_ejemplo` con el nombre del tema, por ejemplo `temas/educacion`. Es un ejemplo mínimo que funciona; para verlo, `construir.py --ejemplo` y abra `.trabajo_datos/tablero_global_ejemplo.html`.
3. **`preparar.py`:** ponga en `TITULO` el nombre exacto del menú (lista `TEMAS` de `tablero.js`) y extraiga del HTML aprobado su cuerpo y sus guiones. Mire `temas/seguridad/preparar.py`: son diez líneas.
   - No copie el tablero a esta carpeta: léalo de `tableros/aprobados/`, así se actualiza solo.
   - ECharts ya está incluido. Todo lo demás debe ir incrustado; si algo apunta a internet, `construir.py` se detiene.
   - Si un texto dice «abajo» o «a la derecha» y ya no es cierto, cámbielo aquí con `cambia(...)`, como en Construcción.
4. **`ficha.js`:** diga qué va en cada lugar, con la tabla de abajo.
5. **Arme y pruebe** (sección «Pruebas»). `probar_temas.py` avisa si quedó alguna gráfica o nota del original sin ubicar.
6. **Coteje las cifras** con el tablero original: copie `pruebas/tableros/tablero_global/cotejo_seguridad.py` y adáptelo.
7. **Suba la rama** y abra un Pull Request.

## Qué lleva la ficha

`ficha.js` llama a `ARMAZON({...})` con esto:

| Campo | Qué es |
|---|---|
| `titulo`, `archivo` | Igual a `TITULO`; nombre base del CSV |
| `terr`, `terrs` | «municipio» / «municipios», o la unidad del mapa |
| `geo` | Lista de territorios: `{c: código, n: nombre, g: geometría GeoJSON}` |
| `todo` | El total, si existe: `{c: 'todos', n: 'Bolívar'}` |
| `isla`, `vb`, `acerca`, `verTodo`, `mapaAria` | Ajustes del mapa: código que va en recuadro (San Andrés), encuadre, acercamiento y textos |
| `sel()`, `elegir(c)` | Leer y cambiar el territorio **usando el filtro del tablero original** |
| `cmp()`, `comparar(c)` | Lo mismo para «Comparar con», si el tema lo tiene |
| `comparte: true` | Solo en mapas de departamentos: conserva el departamento al pasar de un tema a otro |
| `alAnio(a)`, `alInd(i)` | Avisan al original que cambió el año o el indicador |
| `reinicia()` | Devuelve los filtros a su estado inicial |
| `filtros` | Los selectores del original que suben a la barra: `{nodo, title, punto}` |
| `tarjetas` | `nodo` con las tarjetas; `inds`, qué indicador pinta cada una en el mapa (`'>medio'` abre esa pestaña en vez de cambiar el mapa); `ficha(n, caja)`, el texto al pasar el cursor |
| `inds` | Indicadores del mapa (siguiente tabla) |
| `lectura` | Nodo con la frase que resume el tema; cada vista puede tener la suya |
| `vistas` | Secciones del tema: `{k, n, ind, izq: [...], der: [...], lectura, alAbrir}` |
| `cubierto` | Piezas del original que la plantilla reemplaza a propósito (por ejemplo, su mapa) |
| `notas` | Nodos que van en el botón «i» de la barra: fuentes, método y glosario |
| `escenas` | Pasos del botón Presentar: `{v: vista, i: indicador, l: pestaña izquierda, r: pestaña derecha}` |
| `csv` | Función de descarga del original. Si no se pone, se descarga el indicador del mapa |

**Cada indicador** (`inds`): `n` nombre, `anios` lista, `v(c, a)` valor, `f(x)` formato y `fte` fuente. Opcionales: `def` año inicial, `parcial` y `nparcial` (año incompleto y hasta cuándo llega), `fc` formato corto, `raiz: 1` para escalas muy desiguales, `dom(a)` mínimo y máximo, `ref` línea de referencia, `ficha(c, a)` datos adicionales al pasar el cursor, `sin(c)` por qué no hay dato.

**Cada pestaña** (`izq`, `der`): `k` clave, `t` nombre, `h` título, `b` lista con las gráficas, `d` notas y definiciones, `c` controles propios, `alto` si necesita desplazarse y `pinta` la función que la dibuja. Las pestañas `'evo'` (Evolución) y `'rank'` (Ranking) ya vienen hechas: basta escribir su nombre.

La «i» de cada panel muestra los nodos con clase `.fi` que estén en `d`; debajo de la gráfica se ven dos renglones de las notas y «Ver todo» abre el resto.

## Reglas que ya se acordaron

- **Nada se pierde:** toda gráfica, definición, nota y filtro del tablero aprobado sigue en el global. Si no cabe, va en otra pestaña.
- **Las cifras no se recalculan.** Si el mapa necesita una que el original no tiene, se suma o se toma de los datos ya validados y la fuente lo dice («suma de los meses publicados»). Solo se suman cantidades de cada periodo; los índices, porcentajes y saldos no se suman.
- **El mapa azul siempre está a la vista** y las tarjetas cambian lo que muestra.
- Entre cuatro y seis tarjetas; una gráfica por pestaña; texto corto y en lenguaje sencillo.
- Los años incompletos llevan asterisco y dicen hasta cuándo llegan.
- La portada no lleva gráficas.

## Los temas que faltan

La columna «Mapa» dice qué límites trae hoy cada página aprobada.

| Tema | Tablero aprobado (`tableros/aprobados/`) | Mapa |
|---|---|---|
| Demografía | `sociales/demografia/poblacion.html` | Municipios de Bolívar |
| Educación | `sociales/educacion/educacion.html` | Municipios de Bolívar |
| Salud | `sociales/salud/salud.html` | Municipios de Bolívar |
| Pobreza y condiciones de vida | `sociales/pobreza_servicios/pobreza_servicios.html` | Su página no trae mapa: definir |
| Producto interno bruto | `economicos/pib/pib.html` | Municipios de Bolívar |
| Competitividad | `economicos/competitividad/competitividad.html` | Departamentos |
| Costo de vida | `economicos/costo_de_vida/costo_de_vida.html` | Su página no trae mapa; compara ciudades: definir |
| Finanzas públicas | `economicos/finanzas_publicas/finanzas_publicas.html` | Su página no trae mapa: definir |
| Comercio exterior | `comercio_exterior/comercio_exterior/comercio_exterior.html` | Países |

Conviene empezar por Demografía o Educación, que se parecen a Seguridad. **La plantilla siempre muestra un mapa de polígonos:** en los temas sin mapa hay que decidir qué límites usar (los 33 departamentos están en `datos/datos_procesados/construccion/geo/`) o ajustar `armazon.js`.

## Pruebas

```powershell
uv run --locked python -X utf8 pruebas/tableros/tablero_global/probar_temas.py            # cualquier tema, sin editarla
uv run --locked python -X utf8 pruebas/tableros/tablero_global/cotejo_construccion.py     # cifras contra el original
uv run --locked python -X utf8 pruebas/tableros/tablero_global/cotejo_seguridad.py
```

La primera abre el HTML solo, desde una carpeta vacía y sin internet; recorre territorios, vistas, pestañas y botones, y revisa que nada se salga en 1440 px, 1366 px y celular. Con `--capturas <carpeta>` guarda una imagen de cada pestaña: **mírelas**, la prueba no juzga si algo se ve mal.

Resultado del 10 de diciembre de 2026: sin errores; Construcción igual al original en 33 departamentos y 30 gráficas; Seguridad, en 282 combinaciones y 12 mapas. Falta probarlo en un celular real y en navegadores distintos de Edge y Chromium.

## Pendiente de decidir

- Si en el micrositio va insertado en la página o se abre en una ventana: [`micrositio_simulado.html`](../../tableros/para_revision/tablero_global/micrositio_simulado.html) muestra las dos formas.
- La lista definitiva de los 15 temas.
