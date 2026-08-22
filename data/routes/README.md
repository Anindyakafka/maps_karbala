# Route data contract

The renderer looks for `karbala_to_nadia.geojson` in this directory. Use WGS84
longitude/latitude coordinates (`EPSG:4326`) and a GeoJSON `FeatureCollection`
containing a `LineString` or `MultiLineString`.

Recommended feature properties:

```json
{
  "name": "Karbala to Nadia",
  "mode": "road | rail | mixed | historical-hypothesis",
  "provider": "source or routing engine",
  "source_url": "https://…",
  "retrieved_at": "YYYY-MM-DD",
  "review_status": "unreviewed | reviewed",
  "manual_edits": "description or none",
  "notes": "border, ferry, uncertainty, or interpretation notes"
}
```

Do not rename an unreviewed automated route to imply historical fact. Separate
competing routes into separate files, then point `route.path` in the project
configuration at the selected version.
