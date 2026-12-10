# Arquitectura de Bolívar en Cifras

## Organización de archivos

```text
sitio/
├── pagina principal/Bolivar-en-Cifras.html.html
├── datos/
│   ├── datos_crudos/<indicador>/
│   └── datos_procesados/<indicador>/
├── tableros/
│   ├── aprobados/<rubro>/<indicador>/*.html
│   └── para_revision/<indicador>/*.html
├── codigo/<indicador>/
├── plantillas/<indicador>/
├── recursos/tableros/ y recursos/capturas/
├── pruebas/
├── docs/indicadores/<indicador>/
└── archivo_versiones/  # históricos, fuentes originales y entregas archivadas
```

`datos/` se reserva para crudos y procesados. Los tableros aprobados y los prototipos en revisión están separados bajo `tableros/`; aprobar una versión implica moverla explícitamente de estado. Los scripts usan las rutas de esta estructura y no dependen de una carpeta de entrega temporal. Las fuentes históricas se conservan bajo `archivo_versiones/`.

La [guía de datos](../datos/README.md), el [inventario de Drive](datos/indice_drive.md), las [fichas de indicadores](indicadores/) y el [índice de tableros en revisión](../tableros/para_revision/index.html) complementan este mapa.

La portada real y los 11 tableros aprobados están integrados mediante enlaces y recursos locales dentro del repositorio. La ubicación de la portada se define en `src/bolivar_en_cifras/rutas.py`; la navegación se adapta mediante `codigo/demografia/marco_tableros.py`. Construcción permanece en revisión.

El [mapa de dependencias](mapa-de-dependencias.md) y su [catálogo estructurado](dependencias_tableros.json) relacionan cada HTML con su constructor, insumos, plantillas y recursos. El verificador de `codigo/general/verificar_dependencias.py` comprueba las rutas sin ejecutar constructores; registra por separado los bloqueos de Salud y Competitividad y las dependencias del procesamiento heredado.

El comando `bolivar` conserva, por separado, la demostración de la primera etapa con datos ficticios. Esta etapa implementa el flujo local. El sitio público previsto consume archivos estáticos. Python y sus dependencias se usan durante la validación, la compilación y las pruebas.

```mermaid
flowchart LR
    A["Catálogo JSON y serie CSV ficticia"] --> B["Validación en datos.py"]
    B --> C["Compilación en compilar.py"]
    D["Plantillas Jinja2 y recursos"] --> C
    C --> E["dist/ · vista previa local"]
    E --> F["Pruebas en Chromium"]
```

## Controles incluidos

- La validación bloquea una compilación con registros defectuosos. Se comprueban las referencias de cada observación y se informa el archivo y la línea del error en el CSV.
- Las plantillas escapan el texto de entrada. Los identificadores usados en las rutas tienen un formato restringido y portable entre Windows y Linux.
- La salida incluye páginas generadas y tres recursos identificados en el compilador. Los archivos originales de trabajo se mantienen fuera de la carpeta que sirve la vista previa.
- La compilación termina la nueva versión antes de reemplazar la anterior. Un bloqueo impide que dos compilaciones escriban a la vez.

## Pendientes para producción

Adaptar el procesamiento heredado y los constructores de Salud y Competitividad, unificar salidas de revisión y conciliar los resultados con los aprobados. Preparar una carpeta publicable independiente de la demo. Definir quién puede cargar, revisar y aprobar cada versión. Elegir el alojamiento y configurar sus permisos, HTTPS, cabeceras de seguridad y despliegue. Conservar un historial de publicaciones y ensayar su restauración.
