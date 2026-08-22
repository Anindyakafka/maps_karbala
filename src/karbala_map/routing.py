from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import requests

OSRM_URL = "https://router.project-osrm.org/route/v1/driving/{coordinates}"


def acquire_driving_route(config_path: Path) -> Path:
    """Fetch and preserve an OSRM/OpenStreetMap driving route as GeoJSON."""
    import yaml

    config_path = config_path.resolve()
    root = config_path.parent.parent
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    origin, destination = cfg["places"]["origin"], cfg["places"]["destination"]
    coordinates = (
        f"{origin['longitude']},{origin['latitude']};"
        f"{destination['longitude']},{destination['latitude']}"
    )
    url = OSRM_URL.format(coordinates=coordinates)
    response = requests.get(
        url,
        params={"overview": "full", "geometries": "geojson", "steps": "false"},
        headers={"User-Agent": cfg["basemap"]["user_agent"]},
        timeout=180,
    )
    response.raise_for_status()
    result = response.json()
    if result.get("code") != "Ok" or not result.get("routes"):
        raise RuntimeError(f"Routing failed: {result.get('code', 'unknown response')}")
    route = result["routes"][0]
    retrieved = datetime.now(timezone.utc).isoformat()
    geojson = {
        "type": "FeatureCollection",
        "features": [{
            "type": "Feature",
            "properties": {
                "name": f"{origin['name']} to {destination['name']}",
                "mode": "driving",
                "provider": "OSRM public routing service / OpenStreetMap data",
                "source_url": response.url,
                "retrieved_at": retrieved,
                "review_status": "unreviewed",
                "distance_m": route["distance"],
                "duration_s": route["duration"],
                "manual_edits": "none",
            },
            "geometry": route["geometry"],
        }],
    }
    output = root / cfg["route"]["path"]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(geojson, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return output
