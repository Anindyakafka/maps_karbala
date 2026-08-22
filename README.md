# Karbala → Nadia: a route across a historical world map

A reproducible image-making project that draws a route from **Karbala, Iraq** to
**Nadia district, West Bengal, India** over the National Library of Scotland's
georeferenced Bartholomew world-map tiles.

The historical map is the visual ground. Route geometry must come from a modern
map/routing source and is stored locally before rendering, so every exported
image can be traced to the exact route data and settings that produced it.

## Status

The project now contains an OSRM/OpenStreetMap driving route acquired on
2026-08-22: 5,733 km and 42,795 geometry vertices. It is an automated modern
route and is marked `unreviewed` in its GeoJSON metadata; border crossings and
real-world accessibility must be checked before publication. If the route file
is absent, the renderer deliberately substitutes and labels a dashed geodesic
**concept line** rather than presenting it as a real route.

## Why Python

Python 3.11+ provides a compact, reproducible geospatial/image pipeline:

- Pillow composites XYZ tiles and exports high-resolution raster artwork.
- pyproj calculates geodesic lines and distances correctly.
- requests downloads and caches tiles.
- PyYAML keeps geography, visual style, and output settings out of the code.

A browser map (MapLibre/JavaScript) can be added later for interactive route
editing, but it is not required to generate print-quality still images.

## Repository layout

```text
config/project.yml          places, tile source, crop, style, and credits
data/metadata/README.md     notes about the supplied NLS WFS metadata
data/routes/                reviewed modern route GeoJSON files
data/tiles/                 downloaded tile cache (ignored by Git)
docs/PLAN.md                staged production plan and open decisions
outputs/                    generated photographs/artwork (ignored by Git)
src/karbala_map/            reusable renderer package
metadata_nls_*.geojson      original metadata export supplied with the project
```

## Quick start

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
karbala-map render
```

The first render downloads NLS tiles into `data/tiles/` and writes
`outputs/karbala_to_nadia_overview.png`. Internet access is therefore required
once; subsequent renders use the cache. Override defaults with, for example:

```powershell
karbala-map render --config config/project.yml --output outputs/test.png
```

Render the high-resolution complete corridor and all overlapping detail plates:

```powershell
karbala-map acquire-route
karbala-map render-all
```

## Supplying a modern route

Place a WGS84 GeoJSON `FeatureCollection` at
`data/routes/karbala_to_nadia.geojson`. It should contain one `LineString` or
`MultiLineString` feature and include provenance properties such as:

```json
{
  "mode": "road",
  "provider": "OpenStreetMap / selected routing engine",
  "retrieved_at": "YYYY-MM-DD",
  "review_status": "reviewed"
}
```

The exact mode matters. A modern road route, a rail route, and a historically
plausible migration or pilgrimage route are different claims and should be kept
as separate GeoJSON files and separate outputs. See [docs/PLAN.md](docs/PLAN.md).

## Coordinates currently used

- Karbala city: approximately `44.0249° E, 32.6160° N`
- Nadia endpoint: Krishnanagar, Nadia district, approximately
  `88.5014° E, 23.4009° N`

Krishnanagar is only a working proxy for “Nadia.” Change it in
`config/project.yml` when the intended town, village, shrine, or district point
is known.

## Map source and attribution

Historical tiles use the supplied XYZ template:

`https://mapseries-tilesets.s3.amazonaws.com/bartholomew-world/{z}/{x}/{y}.png`

The underlying collection is Bartholomew's *Times Survey Atlas of the World*
(1920), made available by the [National Library of Scotland](https://maps.nls.uk/international/).
Confirm the collection-specific reuse statement and final credit line before
publication. Do not send high-volume parallel requests; the renderer identifies
itself, caches every tile, and uses a conservative request rate.

## Reproducibility

Generated files and downloaded tiles are intentionally not versioned. Commit the
configuration, reviewed route GeoJSON, and provenance record instead. Record any
manual edits to route geometry in the GeoJSON properties or a companion note.

## License

Repository code is covered by [LICENSE](LICENSE). Historical map imagery and
modern route data retain their respective source licenses and attribution terms.
