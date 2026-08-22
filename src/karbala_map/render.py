from __future__ import annotations

import json
import math
import time
from io import BytesIO
from pathlib import Path

import requests
import yaml
from PIL import Image, ImageDraw, ImageFont
from pyproj import Geod

TILE_SIZE = 256


def world_pixel(lon: float, lat: float, zoom: int) -> tuple[float, float]:
    """Convert WGS84 longitude/latitude to XYZ global pixel coordinates."""
    lat = max(-85.05112878, min(85.05112878, lat))
    scale = TILE_SIZE * (2**zoom)
    x = (lon + 180.0) / 360.0 * scale
    sin_lat = math.sin(math.radians(lat))
    y = (0.5 - math.log((1 + sin_lat) / (1 - sin_lat)) / (4 * math.pi)) * scale
    return x, y


def load_route(path: Path, origin: tuple[float, float], destination: tuple[float, float]):
    """Read modern geometry, or return a clearly identified concept line."""
    if not path.exists():
        middle = Geod(ellps="WGS84").npts(*origin, *destination, 127)
        return [origin, *middle, destination], True
    payload = json.loads(path.read_text(encoding="utf-8"))
    lines = []
    for feature in payload.get("features", []):
        geometry = feature.get("geometry") or {}
        if geometry.get("type") == "LineString":
            lines.append([tuple(point[:2]) for point in geometry["coordinates"]])
        elif geometry.get("type") == "MultiLineString":
            lines.extend([[tuple(point[:2]) for point in line] for line in geometry["coordinates"]])
    if not lines:
        raise ValueError(f"No LineString or MultiLineString found in {path}")
    return [point for line in lines for point in line], False


def fetch_tile(url: str, cache: Path, user_agent: str) -> Image.Image:
    if cache.exists():
        return Image.open(cache).convert("RGB")
    cache.parent.mkdir(parents=True, exist_ok=True)
    response = requests.get(url, headers={"User-Agent": user_agent}, timeout=30)
    response.raise_for_status()
    image = Image.open(BytesIO(response.content)).convert("RGB")
    image.save(cache, "PNG")
    time.sleep(0.12)
    return image


def font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    names = ["arialbd.ttf", "DejaVuSans-Bold.ttf"] if bold else ["arial.ttf", "DejaVuSans.ttf"]
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def dashed_line(draw: ImageDraw.ImageDraw, points, fill: str, width: int) -> None:
    """Draw alternating route segments; sufficient for the dense concept line."""
    for start, end in zip(points[::2], points[1::2]):
        draw.line([start, end], fill=fill, width=width)


def render_project(
    config_path: Path,
    output_path: Path | None = None,
    frame_override: dict | None = None,
    title_override: str | None = None,
) -> Path:
    config_path = config_path.resolve()
    root = config_path.parent.parent
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    frame = {**cfg["frame"], **(frame_override or {})}
    basemap, style = cfg["basemap"], cfg["style"]
    zoom = int(basemap["zoom"])
    left, top = world_pixel(frame["west"], frame["north"], zoom)
    right, bottom = world_pixel(frame["east"], frame["south"], zoom)
    tx0, ty0 = math.floor(left / TILE_SIZE), math.floor(top / TILE_SIZE)
    tx1, ty1 = math.floor(right / TILE_SIZE), math.floor(bottom / TILE_SIZE)
    mosaic = Image.new("RGB", ((tx1 - tx0 + 1) * TILE_SIZE, (ty1 - ty0 + 1) * TILE_SIZE))

    cache_root = root / basemap["cache_dir"]
    for tile_y in range(ty0, ty1 + 1):
        for tile_x in range(tx0, tx1 + 1):
            url = basemap["tile_url"].format(z=zoom, x=tile_x, y=tile_y)
            cache = cache_root / str(zoom) / str(tile_x) / f"{tile_y}.png"
            tile = fetch_tile(url, cache, basemap["user_agent"])
            mosaic.paste(tile, ((tile_x - tx0) * TILE_SIZE, (tile_y - ty0) * TILE_SIZE))

    crop = (round(left - tx0*TILE_SIZE), round(top - ty0*TILE_SIZE),
            round(right - tx0*TILE_SIZE), round(bottom - ty0*TILE_SIZE))
    map_image = mosaic.crop(crop)
    margin, target_width = int(frame["margin_px"]), int(frame["width_px"])
    map_height = round(target_width * map_image.height / map_image.width)
    map_image = map_image.resize((target_width, map_height), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (target_width + 2*margin, map_height + 2*margin), style["paper_color"])
    canvas.paste(map_image, (margin, margin))
    draw = ImageDraw.Draw(canvas)

    def canvas_point(point):
        px, py = world_pixel(*point, zoom)
        return (margin + (px-left)/(right-left)*target_width,
                margin + (py-top)/(bottom-top)*map_height)

    origin_cfg, destination_cfg = cfg["places"]["origin"], cfg["places"]["destination"]
    origin = (origin_cfg["longitude"], origin_cfg["latitude"])
    destination = (destination_cfg["longitude"], destination_cfg["latitude"])
    route, is_concept = load_route(root / cfg["route"]["path"], origin, destination)
    route_points = [canvas_point(point) for point in route]
    width = int(style["route_width_px"])
    route_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    route_draw = ImageDraw.Draw(route_layer)
    route_draw.line(route_points, fill=style["route_outline"], width=width + 10, joint="curve")
    if is_concept:
        dashed_line(route_draw, route_points, style["route_color"], width)
    else:
        route_draw.line(route_points, fill=style["route_color"], width=width, joint="curve")
    map_box = (margin, margin, margin + target_width, margin + map_height)
    clipped_route = route_layer.crop(map_box)
    canvas.paste(clipped_route, (margin, margin), clipped_route)
    draw = ImageDraw.Draw(canvas)

    for place, point in ((origin_cfg, origin), (destination_cfg, destination)):
        x, y = canvas_point(point)
        draw.ellipse((x-15, y-15, x+15, y+15), fill=style["marker_fill"],
                     outline=style["paper_color"], width=5)
        label_font = font(34, True)
        label_box = draw.textbbox((0, 0), place["name"], font=label_font, stroke_width=4)
        label_width = label_box[2] - label_box[0]
        label_x = x - label_width - 24 if x > canvas.width * 0.7 else x + 24
        draw.text((label_x, y-20), place["name"], font=label_font, fill=style["text_color"],
                  stroke_width=4, stroke_fill=style["paper_color"])

    title = title_override or cfg["project"]["title"]
    draw.text((margin, 50), title, font=font(54, True), fill=style["text_color"])
    note = "Concept line — modern route not yet supplied" if is_concept else "Modern route geometry"
    footer = f"{note}  ·  {basemap['attribution']}"
    draw.text((margin, margin+map_height+38), footer, font=font(24), fill=style["text_color"])
    output = output_path or root / "outputs/karbala_to_nadia_overview.png"
    output = output if output.is_absolute() else root / output
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output, "PNG", optimize=True)
    return output


def render_collection(config_path: Path) -> list[Path]:
    """Render the overview and every configured overlapping route detail."""
    config_path = config_path.resolve()
    root = config_path.parent.parent
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    outputs = []
    for profile in cfg["render_profiles"]:
        frame = {key: profile[key] for key in ("west", "south", "east", "north", "width_px")}
        output = root / "outputs" / f"{profile['name']}.png"
        outputs.append(render_project(config_path, output, frame, profile["title"]))
    return outputs
