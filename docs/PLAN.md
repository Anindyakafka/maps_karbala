# Production plan

## Intended outputs

1. **Overview plate** — the full Karbala–Nadia connection.
2. **Karbala detail** — the origin and first segment.
3. **Nadia detail** — the precise destination and final segment.
4. **Route chapters** — optional stops, borders, ports, or mode changes.
5. **Narrative plate** — dates and archival material after route research.

## Milestones

### 1. Confirm the geographic claim

- Decide whether “track” means modern road, modern rail, mixed transport, or a
  researched historical journey.
- Replace the Krishnanagar proxy with the exact Nadia endpoint.
- Decide whether the route represents physical travel or a visual connection.

### 2. Acquire and review modern geometry

- Export from a suitable modern routing engine or build a reviewed line from
  OpenStreetMap-derived data.
- Inspect borders and sea discontinuities; an engine may fail or detour.
- Store WGS84 GeoJSON in `data/routes/`, with provider, date, mode, review status,
  and manual edits recorded in its properties.
- Keep road, rail, mixed, and historical hypotheses in separate files.

### 3. Validate the historical basemap

- Confirm zoom levels, global coverage, Web Mercator alignment, and reuse terms.
- Inspect endpoint crops at final output size.
- Document any gap rather than stretching or inventing map content.

### 4. Establish art direction

- Compare line/color treatments over light and dark map areas.
- Define print dimensions and DPI.
- Add route halo, markers, labels, title, legend, and credits.
- Avoid implying precision beyond the route source or old map registration.

### 5. Render and quality-assure

- Render from cached tiles; check projection, clipping, attribution, and spelling.
- Export archival PNG/TIFF and smaller review JPEGs.
- Add a sidecar manifest with config hash, route hash, time, and versions.

## Architecture

```text
project.yml + reviewed route.geojson
              │
              ▼
      validate coordinates/provenance
              │
              ▼
      fetch/cache NLS XYZ tiles
              │
              ▼
      Web Mercator composite + crop
              │
              ▼
      route, markers, typography, credits
              │
              ▼
       PNG/TIFF + build manifest
```

## Decisions still needed

- Exact destination inside Nadia.
- Road, rail, mixed, or historical route.
- Screen, print, exhibition, or publication target.
- Visual tone and additional archival material.
