# Litigio de la Puna de Atacama entre Argentina y Chile

Líneas reclamadas por Chile y por Argentina en la Puna de Atacama en 1898, la línea del laudo de 1899 con sus revisiones de 1902 y 1904, y las áreas que cada parte reclamó y quedaron para la otra.

Todo en WGS 84 (EPSG:4326), coordenadas en orden longitud, latitud. Cada entidad está en GeoJSON y en shapefile, sola y dentro de la colección de su categoría; `kml/` trae el KML completo, con sus carpetas y estilos.

![Mapa de comprobación](comprobaciones/mapa.png)

## Trazados (líneas reclamadas por cada parte)

Colección: `geojson/puna_trazados.geojson` y `shp/puna_trazados.*`.

| Archivo (`geojson/trazados/` y `shp/trazados/`) | Entidad | Grupo | Medida |
| --- | --- | --- | --- |
| `linea_reclamada_por_argentina_en_1898_altas_cumbres` | Línea reclamada por Argentina en 1898 - altas cumbres | Reclamo argentino 1898 - altas cumbres | 714 km |
| `linea_reclamada_por_chile_en_1898_divisoria_de_aguas` | Línea reclamada por Chile en 1898 - divisoria de aguas | Reclamo chileno 1898 - divisoria de aguas | 972 km |

## Límites (laudo, revisiones y frontera acordada)

Colección: `geojson/puna_limites.geojson` y `shp/puna_limites.*`.

| Archivo (`geojson/limites/` y `shp/limites/`) | Entidad | Grupo | Medida |
| --- | --- | --- | --- |
| `laudo_1899` | Laudo 1899 | Laudos, revisiones y frontera acordada (calcados) | 471 km |
| `revision_1902` | Revisión 1902 | Laudos, revisiones y frontera acordada (calcados) | 69 km |
| `revision_1904` | Revisión 1904 | Laudos, revisiones y frontera acordada (calcados) | 14 km |
| `frontera_acordada_negra` | Frontera acordada (negra) | Laudos, revisiones y frontera acordada (calcados) | 342 km |

## Zonas (áreas entre las líneas)

Colección: `geojson/puna_zonas.geojson` y `shp/puna_zonas.*`.

| Archivo (`geojson/zonas/` y `shp/zonas/`) | Entidad | Grupo | Medida |
| --- | --- | --- | --- |
| `area_reclamada_por_chile_y_otorgada_a_argentina` | Área reclamada por Chile y otorgada a Argentina | Reclamado por Chile (1898), otorgado a Argentina | 64.446 km² |
| `area_reclamada_por_argentina_y_otorgada_a_chile` | Área reclamada por Argentina y otorgada a Chile | Reclamado por Argentina (1898), otorgado a Chile | 12.319 km² |

## Versiones (países según cada posición)

En `geojson/versiones/` y `shp/versiones/`: Chile y Argentina completos tal como quedarían con cada línea. La base es el límite vigente de Natural Earth 1:10.000.000 corregido; a quien reclama se le suma la zona que reclamó y no obtuvo, y se le resta al otro.

| Archivo | Versión | Chile | Argentina |
| --- | --- | --- | --- |
| `limite_vigente` | Límite vigente | 743.059 km² | 2.777.611 km² |
| `posicion_chile` | Posición de Chile | 807.508 km² | 2.713.162 km² |
| `posicion_argentina` | Posición de Argentina | 730.699 km² | 2.789.971 km² |

Las superficies de país incluyen todo su territorio continental e insular de la base, sin la Antártica. Ver también [CATALOGO.md](CATALOGO.md).

Las medidas son geodésicas sobre el elipsoide WGS 84 y se calculan de las geometrías de este repositorio; miden estos contornos, no son cifras oficiales. Los nombres dentro del KML llevan km² calculados antes con otro método y difieren en menos de 1 %.

## Fuentes y método

- `fuentes/` trae el KML original del autor con los trazados de partida.
- `kml/puna.kml` es la versión trabajada: calcado de la cartografía del caso publicada en Wikimedia Commons, con las líneas ajustadas al relieve (divisoria de aguas para la posición chilena, altas cumbres para la argentina). Su carpeta «Calcado original del mapa Commons (respaldo)» conserva el calcado sin ajustar y no se exporta a GeoJSON ni a shapefile.
- Las áreas son el espacio entre la línea reclamada por cada parte y la línea del laudo.

Las geometrías son una reconstrucción cartográfica y no tienen valor oficial.

## Regenerar

`scripts/armar_repo_conflicto.py` lee el KML y escribe todo lo demás, comprobando que cada shapefile se lea de vuelta igual. Sus rutas apuntan a la carpeta de trabajo original.

## Licencia

Apache 2.0.
