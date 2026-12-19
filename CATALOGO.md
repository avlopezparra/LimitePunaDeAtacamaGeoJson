# Catálogo: qué usar según lo que se quiera mostrar

| Si quieres mostrar… | Usa |
| --- | --- |
| La línea que reclamaba cada país | `geojson/puna_trazados.geojson`, o cada línea suelta en `geojson/trazados/` |
| La línea que fijó el laudo y sus revisiones | `geojson/puna_limites.geojson` si existe; si no, el borde de las zonas del lado del laudo |
| Cuánto territorio reclamó cada parte y quedó para la otra | `geojson/puna_zonas.geojson` (propiedad `km2`) |
| Un mapa de Chile y Argentina tal como los veía cada parte | `geojson/versiones/posicion_chile.geojson` y `posicion_argentina.geojson` |
| El mapa con el límite de hoy | `geojson/versiones/limite_vigente.geojson` |
| Todo junto en Google Earth, con carpetas y colores | `kml/puna.kml` |
| Lo mismo en QGIS o ArcGIS | la carpeta `shp/`, con la misma organización que `geojson/` |
| El trazado original antes de ajustarlo al relieve | `fuentes/` y la carpeta de respaldo dentro del KML |

Propiedades: `nombre`, `grupo`, `descripcion` y `km` (líneas) o `km2` (áreas). En los shapefiles: `nombre`, `grupo` y `medida`.
