# Código de tableros

Los scripts están agrupados por indicador. Los datos que consumen se encuentran en `../datos/datos_crudos/` y `../datos/datos_procesados/`; las plantillas, en `../plantillas/`; y los recursos comunes, en `../recursos/tableros/`.

- `demografia/`: compilador de Demografía, importadores y marco común.
- `seguridad/`: compilador de Seguridad.
- `pib/`: compilador y lógica del tablero PIB.
- `comercio_exterior/`, `mercado_laboral/`, `educacion/`, `pobreza/`, `costo_de_vida/` y `finanzas_publicas/`: scripts de cada tema.
- `general/`: compilador para las entregas fuente de Mercado laboral y Comercio exterior, además del cuaderno general.
- `pobreza/kit/`: reconstruye el tablero aprobado de Pobreza y condiciones de vida desde la fuente archivada y conserva los datos embebidos.

Las salidas aprobadas están en `../tableros/aprobados/`; los prototipos, en `../tableros/para_revision/`. Los pasos de regeneración y las fuentes se documentan en `../docs/indicadores/` y en [`../docs/datos/indice_drive.md`](../docs/datos/indice_drive.md).
- `construccion/`: genera el tablero de revisión de Construcción desde las tablas procesadas de ELIC, ICOCED y CEED.
