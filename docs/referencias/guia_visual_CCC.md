# Guía visual · Bolívar en Cifras con la identidad de la Cámara de Comercio de Cartagena

> **Actualización del 23-nov-2026 (versión 2 de las páginas).** Todas las páginas web usan una sola tipografía **sans-serif: IBM Plex Sans** (antes Montserrat), en texto, cifras, códigos y variaciones y también dentro de los gráficos. Las cifras usan números tabulares (mismo ancho) para que se alineen en columnas. No se usa ninguna fuente monoespaciada ni con serifa. La paleta institucional no cambia. Se agregan:
> - chips de variación: fondo azul claro cuando sube, verde azulado claro cuando baja;
> - barras de rango mín–máx;
> - tiras de estadísticas;
> - un gris `#66728A` para las proyecciones y tendencias, que van en línea punteada.


Esta guía toma como base lo que hoy publica cccartagena.org.co (revisión del 23-nov-2026): las hojas de estilo `main.css`, `card.css` y `menu.css`, el logo y la página de inicio.

Su propósito es que todas las páginas web del proyecto se vean de la misma familia. Es una propuesta: puede ampliarse o modificarse si así se determina.

## 1. Lo que usa la Cámara en su sitio

| Elemento | Valor en el sitio | Dónde aparece |
|---|---|---|
| Azul institucional | `#0B3777` | Menú, botones activos, títulos («Adquiere habilidades empresariales»), reverso de tarjetas |
| Azules oscuros | `#04275A`, `#0A336D`, `#003372` | Submenús, franjas de fondo («fondo-azul-medio»), paginador |
| Naranja | `#FC8900` | Color de acento más usado (29 veces en `main.css`): subrayado del menú, bordes de botones y selectores, foco del teclado, viñetas |
| Logo (símbolo) | `#F25100`, `#FC8900`, `#FFB600` | Degradé del naranja al amarillo, con el texto en blanco sobre fondo azul |
| Cian | `#44DEE5` | Borde de las tarjetas «¿Qué quieres hacer hoy?» |
| Dorado | `#BDA680` | Variable `--color-primario`, poco visible en la página actual |
| Texto | `#2D2727` | Párrafos |
| Tipografía | Montserrat | Light para el texto corrido, Bold para los títulos, SemiBold para los intermedios |
| Tarjetas | Radio de 20 px, fondo blanco, sombra `0 18px 40px rgba(112,144,176,.12)` | Beneficios, noticias, buscador |
| Botones y selectores | Forma de píldora (radio de 100 px), borde naranja de 1–2 px. El estado activo lleva fondo naranja con texto azul | Botones de cabecera, filtros, «Volver» |
| Franjas | Bloque azul arriba que pasa a blanco abajo, con esquinas muy redondeadas | Secciones de la página de inicio |

## 2. Cómo se traduce a las páginas del proyecto

Las páginas se ven siempre en modo claro, con fondo blanco, aunque el equipo o el navegador esté en modo oscuro. Los valores de la columna «Oscuro» solo se aplican si se activa a mano poniendo `data-theme="dark"` en `<html>`.

| Token | Claro | Oscuro | Uso |
|---|---|---|---|
| `--brand` | `#0B3777` | `#9DBDF0` | Títulos de panel, cifra de los KPI, enlaces, etiquetas de filtros |
| `--hero` | `#0B3777` | `#04275A` | Franja de cabecera, con el título en blanco |
| `--acento` | `#FC8900` | `#FF9A1F` | Subrayado del título, bordes de selectores y pestañas, pestaña activa, foco, línea del pie |
| `--oro` | `#FFB600` | `#FFC23D` | Antetítulo «Bolívar en Cifras · CEDEC» sobre la franja azul |
| `--ing` | `#0B3777` | `#8FB4EC` | Serie de ingresos y escala azul `--t0…--t4` |
| `--gas` | `#D96A00` | `#FFA040` | Serie de gastos y escala naranja `--s0…--s4` |
| `--neg` | `#1493A3` | `#4ED3DC` | Bajas de precio en escalas divergentes (verde azulado derivado del cian) |
| `--heat0 → --heat1` | `#EDF2F9 → #0B3777` | `#0F3060 → #A9C6F2` | Mapas de calor de un solo sentido |
| Tipografía | IBM Plex Sans 400–700, sans-serif (versión 2; antes Montserrat) | Igual | En todo: texto, cifras (números tabulares) y gráficos |

Decisiones y por qué se tomaron:

- **Naranja de las series.** Para barras y líneas se usa `#D96A00` y no el `#FC8900` de marca, porque este último no llega a contraste 3:1 sobre blanco en marcas pequeñas. El naranja de marca se reserva para los acentos.
- **Texto sobre colores de relleno.** En los treemaps, el texto pasa a blanco u oscuro según lo claro del fondo, para que se lea en modo claro y en modo oscuro.
- **Peso del texto corrido.** Se usa Montserrat Regular (400) y no Light: en pantallas pequeñas y en las cifras de las tablas, el Light se lee mal.
- **Sin rojo ni verde de alarma**, como pide el LEEME. El naranja no se usa para decir «malo»: identifica los gastos.
- **Sin el logo** dentro de las páginas. Usarlo y cómo es una decisión institucional; si se aprueba, va en la franja azul a la izquierda, en su versión para fondo oscuro.

## 3. Estado

| Página | Situación |
|---|---|
| `finanzas_publicas.html` | Con la identidad de la Cámara |
| `inflacion.html` | Con la identidad de la Cámara |
| Prototipos ya aprobados (Comercio exterior, Mercado laboral v3 y demás) | Mantienen el sistema anterior (Bricolage Grotesque, Figtree e índigo) |

Para que todo el proyecto quede igual, basta con cambiar el bloque de estilos base de cada plantilla. Los gráficos solo leen los tokens de color, así que el cambio no toca datos ni lógica.

La versión anterior de las dos páginas nuevas queda guardada en `version_prototipo/` por si se prefiere mantener el sistema de los prototipos.
