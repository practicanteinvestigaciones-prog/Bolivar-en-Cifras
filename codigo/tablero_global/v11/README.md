# Tablero global v11 · todos los temas aprobados

Resultado: [`tableros/para_revision/tablero_global/tablero_global_v11.html`](../../../tableros/para_revision/tablero_global/tablero_global_v11.html). Es un solo archivo de 15 MB y abre sin internet.

Contiene la portada, Mercado laboral y los 11 tableros aprobados del repositorio:
- **Social:** Demografía, Educación, Salud, Pobreza y condiciones de vida, Seguridad.
- **Económico:** Producto interno bruto, Costo de vida, Finanzas públicas, Competitividad, Construcción.
- **Comercio exterior:** Comercio exterior.

Todos usan la misma plantilla (`armazon.js`).

## Qué no cambia
Las cifras, los textos y los cálculos son los de cada página aprobada en `tableros/aprobados/`. Cada tema entra con sus datos y su código tal como están. La ficha de cada tema solo reubica sus paneles en la plantilla. Solo hay tres cambios al código original, y ninguno toca cifras:
- **Salud:** `history.replaceState` va dentro de `try`, porque en el marco del tablero global el navegador no lo permite. Además, dos formateadores del treemap llevan una guarda: con el panel oculto, ECharts pedía la etiqueta de un nodo vacío.
- **Competitividad:** `history.replaceState` va dentro de `try`. Además, se quita una `@font-face` con ruta local.
- **Demografía:** `seccionDeRuta` lee la sección elegida desde la plantilla.

## Cómo se arma
Desde la raíz del repositorio:

```
python codigo/tablero_global/v11/build_v11.py
```

Qué hace:
- **Base:** parte de `base/tablero_global_v10.html`. Esa base trae la portada «la puerta que se abre», el buscador (Ctrl+K), las migas, el menú lateral y Mercado laboral, que corresponden a las versiones v7 a v10.
- **Temas:** rehace cada tema que corre en su propio marco.
  - Construcción y Seguridad se toman de `codigo/tablero_global/temas/`.
  - Los demás se toman de `v11/temas/<clave>/`: `preparar.py` toma la página aprobada, `ficha.js` la reubica en la plantilla y `ficha.css` le da estilo.
- **Plantilla común:** `armazon.js`, con cuatro ganchos, más `filtro.js` (filtros con buscador) y `capa11.js`/`capa11.css`. La capa pone en cada tema:
  - las migas;
  - el menú «Más»;
  - el mapa grande, normal u oculto;
  - el «Está viendo…» con fichas quitables.
- **Comprobación:** el armado verifica que los datos de Mercado laboral y de la portada queden idénticos a la base.

## Temas sin mapa grande
- Pobreza (departamental).
- Comercio exterior (por país).
- PIB.
- Finanzas públicas.
- Costo de vida.
- Competitividad.
- Aseguramiento, dentro de Salud.

Se marcan con `sinMapa:true` por vista o con `geo:[]`. Los mapas propios de esos tableros (municipios del PIB, mundo, Colombia en Competitividad) quedan como un panel más. Los filtros que solo aplican a una vista llevan `data-en` en su etiqueta.

## Cómo se verificó
Hay un guion por tema en `pruebas/tableros/tablero_global/v11/cot_*.py`. Necesitan Playwright y Microsoft Edge. Cada guion pone la página aprobada y la v11 en los mismos estados de filtros, y compara tarjetas, textos y los datos de cada gráfica. Todos dieron idéntico:

| Tema | Estados idénticos |
|---|---|
| Demografía | 6/6 |
| Educación | 6/6, más los 10 indicadores municipales en los 46 municipios |
| Salud | 10/10, más el mapa grande frente al mapa original en 46/46 municipios |
| Pobreza | 8/8 |
| Comercio exterior | 6/6 |
| PIB | 7/7 |
| Finanzas públicas | 6/6 |
| Costo de vida | 8/8 |
| Competitividad | 6/6 |

Además, el recorrido por clics de todas las vistas y pestañas no dio errores, ni tampoco los 12 temas a 1440, 1024 y 390 px.

## Trampas para quien agregue un tema
- Las claves de pestaña `evo` y `rank` son de la plantilla, que dibuja su propia Evolución y su propio Ranking. Use otras.
- `notas:['footer']` toma el pie de la plantilla. Use un selector exacto.
- La hoja de cada kit viene limitada a `.tablero-bec`. Extiéndala a `@scope (.tablero-bec, .hoja)`, porque `.hoja` es el contenedor de cada panel. Algunos kits ponen `display:flow-root` en `.hoja`; fuerce `display:flex`.
- Si el tablero rehace sus gráficas en cada cambio (PIB), dibújelas fuera de la vista y repártalas después de cada dibujo. Así lo hace `temas/pib/ficha.js`.

## Pendientes conocidos
- En Comercio exterior, a 1440 px los cuatro filtros de arriba se recortan.
- A 390 px, las cifras largas de las tarjetas del PIB se cortan.
- En Salud, el ranking de «Servicios por municipio» ordena por estado del servicio.
- Bazurto abre en el último mes de toneladas, en el que aún no hay precio. Es igual en el aprobado.
