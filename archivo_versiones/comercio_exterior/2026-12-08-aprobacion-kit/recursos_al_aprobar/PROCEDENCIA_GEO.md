# Geometria de los mapas de comercio exterior

`ne_50m_admin_0_countries.geojson` contiene geometria de paises de Natural Earth a escala 1:50m. La fuente oficial describe sus datos vectoriales como dominio publico: https://www.naturalearthdata.com/about/terms-of-use/ . El registro de descargas de Natural Earth incluye la capa cultural 1:50m: https://www.naturalearthdata.com/downloads/50m-cultural-vectors/ .

El tablero simplifica las propiedades necesarias para renderizar el mapa y hace la union por nombre normalizado. Los aliases comerciales (por ejemplo, Estados Unidos de America, Reino Unido, Paises Bajos, Corea, Rusia, Tanzania, Hong Kong y territorios con nombres alternos) estan en `../../../../plantillas/comercio_exterior/kit/plantilla_comercio_exterior.html`, objeto `mapAliases`. Las categorias sin correspondencia geometrica no se asignan a un pais: siguen disponibles en las tablas accesibles.

Cobertura observada para 2025: 81,15 % del valor de importaciones y 94,52 % del valor de exportaciones. Se calcula sobre el total del flujo bajo filtros activos y excluye del poligono las categorias sin geometria, incluidas zonas francas.
