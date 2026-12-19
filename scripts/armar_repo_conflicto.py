# -*- coding: utf-8 -*-
"""Arma el repositorio de un conflicto limítrofe a partir de su KML final: una entidad por archivo en GeoJSON y shapefile,
colecciones por categoría, mapa de comprobación y README.
Uso: python armar_repo_conflicto.py laudo|puna   (requiere shapely, pyshp, pyproj y matplotlib)"""
import json, os, re, shutil, sys, unicodedata
import xml.etree.ElementTree as ET
import shapefile
from pyproj import Geod
from shapely.geometry import LineString, Polygon, mapping, shape
from shapely.ops import linemerge, unary_union
from shapely import make_valid

AQUI = os.path.dirname(os.path.abspath(__file__)); KML_USUARIO = r'D:\Mapas KML'
CASOS = {
    'laudo': dict(
        destino=r'D:\Claude\LimiteLaudoDe1902GeoJson', prefijo='laudo1902',
        kml=os.path.join(AQUI, 'laudo', 'Laudo 1902 - Commons + ajustes.kml'),
        fuente=os.path.join(KML_USUARIO, 'Laudo de 1902 entre Argentina y Chile.kml'),
        titulo='Laudo de 1902 entre Argentina y Chile',
        resumen='Líneas reclamadas por Chile (divisoria de aguas) y por Argentina (altas cumbres) en el litigio resuelto por el laudo '
                'arbitral británico de 1902, entre el lago Lácar y el seno Última Esperanza, y las áreas que cada parte reclamó y el laudo dio a la otra.'),
    'puna': dict(
        destino=r'D:\Claude\LimitePunaDeAtacamaGeoJson', prefijo='puna',
        kml=os.path.join(AQUI, 'puna', 'Puna de Atacama - Commons + ajustes.kml'),
        fuente=os.path.join(KML_USUARIO, 'Litigio de la Puna de Atacama entre Argentina y Chile.kml'),
        titulo='Litigio de la Puna de Atacama entre Argentina y Chile',
        resumen='Líneas reclamadas por Chile y por Argentina en la Puna de Atacama en 1898, la línea del laudo de 1899 con sus revisiones '
                'de 1902 y 1904, y las áreas que cada parte reclamó y quedaron para la otra.'),
}
NS = {'k': 'http://www.opengis.net/kml/2.2'}; GEOD = Geod(ellps='WGS84')
WGS84 = 'GEOGCS["GCS_WGS_1984",DATUM["D_WGS_1984",SPHEROID["WGS_1984",6378137.0,298.257223563]],PRIMEM["Greenwich",0.0],UNIT["Degree",0.0174532925199433]]'
TITULOS = {'trazados': 'Trazados (líneas reclamadas por cada parte)', 'limites': 'Límites (laudo, revisiones y frontera acordada)', 'zonas': 'Zonas (áreas entre las líneas)'}

def slug(t):
    s = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')[:70]
def coords(e): return [tuple(float(v) for v in c.split(',')[:2]) for c in e.text.split()]
def geometrias(pm):
    gs = [LineString(coords(c)) for c in pm.iterfind('.//k:LineString/k:coordinates', NS)]
    for p in pm.iterfind('.//k:Polygon', NS):
        ext = coords(p.find('k:outerBoundaryIs//k:coordinates', NS))
        gs.append(Polygon(ext, [coords(c) for c in p.iterfind('k:innerBoundaryIs//k:coordinates', NS)]))
    return gs
def km2(g): return abs(GEOD.geometry_area_perimeter(g)[0]) / 1e6
def km(g): return GEOD.geometry_length(g) / 1000

def lee(ruta):
    """Entidades del KML, uniendo los placemarks que comparten carpeta y nombre; la carpeta de respaldo (calcado original) no entra."""
    grupos = {}
    for carpeta in ET.parse(ruta).getroot().iterfind('.//k:Document/k:Folder', NS):
        nc = carpeta.findtext('k:name', '', NS)
        if nc.startswith('Calcado original'): continue
        for pm in carpeta.iterfind('k:Placemark', NS):
            nombre = re.sub(r'\s*\([\d.]+ km²\)$', '', pm.findtext('k:name', '', NS))
            e = grupos.setdefault((nc, nombre), dict(nombre=nombre, grupo=nc, descripcion=(pm.findtext('k:description', '', NS) or '').strip(), partes=[]))
            e['partes'] += geometrias(pm)
    sal = []
    for e in grupos.values():
        pol = [p for p in e['partes'] if p.geom_type == 'Polygon']
        g = make_valid(unary_union([p.buffer(0) for p in pol])) if pol else (e['partes'][0] if len(e['partes']) == 1 else linemerge(unary_union(e['partes'])))
        assert not g.is_empty and g.is_valid and (not pol or len(pol) == len(e['partes'])), e['nombre']
        cat = 'zonas' if pol else ('limites' if e['grupo'].startswith('Laudos') else 'trazados')
        pr = dict(nombre=e['nombre'], grupo=e['grupo'])
        if e['descripcion']: pr['descripcion'] = e['descripcion']
        pr['km2' if pol else 'km'] = round(km2(g) if pol else km(g), 1)
        sal.append((cat, slug(e['nombre']), {'type': 'Feature', 'properties': pr, 'geometry': json.loads(json.dumps(mapping(g)))}))
    assert len({(c, s) for c, s, _ in sal}) == len(sal), 'dos entidades con el mismo nombre de archivo'
    return sal

def escribe_shp(base, feats):
    with shapefile.Writer(base, encoding='utf-8') as w:
        w.field('nombre', 'C', 200); w.field('grupo', 'C', 200); w.field('medida', 'N', 12, 1)   # km² en las áreas, km en las líneas
        for f in feats:
            p = f['properties']; w.shape(f['geometry']); w.record(p['nombre'], p['grupo'], p.get('km2', p.get('km')))
    open(base + '.prj', 'w').write(WGS84); open(base + '.cpg', 'w').write('UTF-8')
    r = shapefile.Reader(base, encoding='utf-8'); assert len(r) == len(feats), base   # lo escrito se lee de vuelta completo
    for f, s in zip(feats, r.shapes()):
        a, b = shape(f['geometry']), shape(s.__geo_interface__); assert abs(a.area - b.area) < 1e-9 + 1e-9 * a.area and abs(a.length - b.length) < 1e-9 * a.length, f['properties']['nombre']

def mapa(ruta, ents, titulo):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    col = plt.get_cmap('tab10'); fig, ax = plt.subplots(figsize=(9, 13))
    for i, (cat, _, f) in enumerate(ents):
        g = shape(f['geometry']); c = col(i % 10)
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'Polygon': ax.fill(*q.exterior.xy, color=c, alpha=0.35, lw=0)
            else: ax.plot(*q.xy, color=c, lw=1.6 if cat == 'trazados' else 1.0, ls='-' if cat == 'trazados' else '--')
        ax.plot([], [], color=c, lw=6 if cat == 'zonas' else 2, alpha=0.5 if cat == 'zonas' else 1, label=f['properties']['nombre'][:60])
    ax.set_aspect(1.35); ax.set_title(titulo); ax.legend(fontsize=7, loc='lower left', bbox_to_anchor=(1.02, 0)); ax.grid(alpha=0.3)
    fig.savefig(ruta, dpi=110, bbox_inches='tight'); plt.close(fig)

def readme(c, ents):
    L = ['# ' + c['titulo'], '', c['resumen'], '', 'Todo en WGS 84 (EPSG:4326), coordenadas en orden longitud, latitud. Cada entidad está en GeoJSON y en shapefile, '
         'sola y dentro de la colección de su categoría; `kml/` trae el KML completo, con sus carpetas y estilos.', '', '![Mapa de comprobación](comprobaciones/mapa.png)', '']
    for cat in ('trazados', 'limites', 'zonas'):
        fs = [(s, f) for k, s, f in ents if k == cat]
        if not fs: continue
        L += ['## ' + TITULOS[cat], '', 'Colección: `geojson/%s_%s.geojson` y `shp/%s_%s.*`.' % (c['prefijo'], cat, c['prefijo'], cat), '',
              '| Archivo (`geojson/%s/` y `shp/%s/`) | Entidad | Grupo | Medida |' % (cat, cat), '| --- | --- | --- | --- |']
        for s, f in fs:
            p = f['properties']; m = ('%s km²' % format(round(p['km2']), ',d').replace(',', '.')) if 'km2' in p else ('%s km' % format(round(p['km']), ',d').replace(',', '.'))
            L.append('| `%s` | %s | %s | %s |' % (s, p['nombre'], p.get('descripcion') or p['grupo'], m))
        L.append('')
    L += ['Las medidas son geodésicas sobre el elipsoide WGS 84 y se calculan de las geometrías de este repositorio; miden estos contornos, no son cifras oficiales. '
          'Los nombres dentro del KML llevan km² calculados antes con otro método y difieren en menos de 1 %.', '',
          '## Fuentes y método', '',
          '- `fuentes/` trae el KML original del autor con los trazados de partida.',
          '- `kml/%s.kml` es la versión trabajada: calcado de la cartografía del caso publicada en Wikimedia Commons, con las líneas ajustadas al relieve '
          '(divisoria de aguas para la posición chilena, altas cumbres para la argentina). Su carpeta «Calcado original del mapa Commons (respaldo)» conserva el calcado sin ajustar y no se exporta a GeoJSON ni a shapefile.' % c['prefijo'],
          '- Las áreas son el espacio entre la línea reclamada por cada parte y la línea del laudo.', '',
          'Las geometrías son una reconstrucción cartográfica y no tienen valor oficial.', '',
          '## Regenerar', '', '`scripts/armar_repo_conflicto.py` lee el KML y escribe todo lo demás, comprobando que cada shapefile se lea de vuelta igual. '
          'Sus rutas apuntan a la carpeta de trabajo original.', '', '## Licencia', '', 'Apache 2.0.', '']
    return '\n'.join(L)

if __name__ == '__main__':
    c = CASOS[sys.argv[1]]; D = c['destino']; ents = lee(c['kml'])
    for d in ('geojson', 'shp', 'kml', 'fuentes', 'comprobaciones', 'scripts'):   # solo se rehacen las carpetas generadas; .git y LICENSE quedan
        shutil.rmtree(os.path.join(D, d), ignore_errors=True); os.makedirs(os.path.join(D, d))
    for cat in sorted({k for k, _, _ in ents}):
        fs = [f for k, _, f in ents if k == cat]
        for d in ('geojson', 'shp'): os.makedirs(os.path.join(D, d, cat))
        json.dump({'type': 'FeatureCollection', 'features': fs}, open(os.path.join(D, 'geojson', '%s_%s.geojson' % (c['prefijo'], cat)), 'w', encoding='utf8'), ensure_ascii=False)
        escribe_shp(os.path.join(D, 'shp', '%s_%s' % (c['prefijo'], cat)), fs)
        for k, s, f in ents:
            if k == cat:
                json.dump({'type': 'FeatureCollection', 'features': [f]}, open(os.path.join(D, 'geojson', cat, s + '.geojson'), 'w', encoding='utf8'), ensure_ascii=False)
                escribe_shp(os.path.join(D, 'shp', cat, s), [f])
    shutil.copyfile(c['kml'], os.path.join(D, 'kml', c['prefijo'] + '.kml')); shutil.copyfile(c['fuente'], os.path.join(D, 'fuentes', os.path.basename(c['fuente'])))
    shutil.copyfile(os.path.abspath(__file__), os.path.join(D, 'scripts', 'armar_repo_conflicto.py'))
    json.dump([dict(f['properties'], categoria=k, archivo=s) for k, s, f in ents], open(os.path.join(D, 'comprobaciones', 'resumen.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    mapa(os.path.join(D, 'comprobaciones', 'mapa.png'), ents, c['titulo'])
    open(os.path.join(D, 'README.md'), 'w', encoding='utf8').write(readme(c, ents))
    for k, s, f in ents: print('%-9s %-62s %s' % (k, s, {x: v for x, v in f['properties'].items() if x in ('km', 'km2')}))
