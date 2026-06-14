import base64
import io
import json
import math
import time
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
OUT = ROOT / "outputs"
TILES = WORK / "osm_tiles"
ROUTE_JSON = WORK / "ridewithgps_route_53852010.json"
OVERVIEW_MAP = WORK / "ground_service_overview_map.png"
HTML_OUT = OUT / "tour_de_fukushima_2026_3d_course_intro.html"
THREE_MODULE = OUT / "vendor" / "three.module.min.js"

# A loose Fukushima-prefecture extent used only for the 2D map plate under the
# 3D route. The route coordinates stay course-focused; this keeps the map edge
# away from the operating area.
FUKUSHIMA_MAP_LONLAT_BOUNDS = {
    "lonMin": 139.15,
    "latMin": 36.72,
    "lonMax": 141.08,
    "latMax": 37.99,
}


def load_points():
    data = json.loads(ROUTE_JSON.read_text(encoding="utf-8-sig"))
    points = data["track_points"]
    return data, points


def interpolate_time(km):
    start = datetime(2026, 6, 14, 5, 45)
    finish = datetime(2026, 6, 14, 8, 55)
    route_km = 136.679
    split_km = 60.0
    early_speed = 45.0
    split_time = start + timedelta(hours=split_km / early_speed)
    late_speed = (route_km - split_km) / ((finish - split_time).total_seconds() / 3600)
    if km <= split_km:
        t = start + timedelta(hours=km / early_speed)
    else:
        t = split_time + timedelta(hours=(km - split_km) / late_speed)
    return t.strftime("%H:%M")


def hm_to_min(text):
    h, m = text.split(":")
    return int(h) * 60 + int(m)


def lonlat_to_tile(lon: float, lat: float, zoom: int) -> tuple[float, float]:
    lat_rad = math.radians(lat)
    n = 2.0**zoom
    x = (lon + 180.0) / 360.0 * n
    y = (1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n
    return x, y


def nearest(points, km):
    target = km * 1000
    return min(points, key=lambda p: abs(p.get("d", 0) - target))


def load_osrm_coords(number: str) -> list[tuple[float, float]]:
    path = WORK / f"osrm_move_{number}.geojson"
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    try:
        coords = data["routes"][0]["geometry"]["coordinates"]
    except (KeyError, IndexError, TypeError):
        return []
    return [(float(lon), float(lat)) for lon, lat in coords]


def make_route_payload(points):
    # Keep the camera path light enough for mobile while preserving corners.
    sampled = []
    last_m = -9999
    for p in points:
        d = p.get("d", 0)
        if d - last_m >= 180 or p is points[0] or p is points[-1]:
            sampled.append(p)
            last_m = d
    if sampled[-1] is not points[-1]:
        sampled.append(points[-1])

    center_lat = sum(p["y"] for p in sampled) / len(sampled)
    center_lon = sum(p["x"] for p in sampled) / len(sampled)
    lat_scale = 111.32
    lon_scale = 111.32 * math.cos(math.radians(center_lat))
    axis_flip = True

    def to_scene_xy(lon, lat):
        sign = -1 if axis_flip else 1
        return (
            sign * (lon - center_lon) * lon_scale,
            sign * (lat - center_lat) * lat_scale,
        )

    route = []
    for p in sampled:
        km = p.get("d", 0) / 1000
        route.append(
            (x := to_scene_xy(p["x"], p["y"])) and
            {
                "km": round(km, 3),
                "x": round(x[0], 4),
                "z": round(x[1], 4),
                "e": round(p.get("e", 0), 1),
                "time": interpolate_time(km),
            }
        )

    chapters = [
        ("SP0", "SP0 天神岬", 0.0, "#f04c78"),
        ("SP1", "SP1 富岡 11km", 11.0, "#13b5c7"),
        ("伝承館", "伝承館 25km", 25.0, "#f2c14e"),
        ("SP2", "SP2 馬事公苑 57km", 57.0, "#6dd56d"),
        ("114号", "114号合流 70km", 70.0, "#ff8a3d"),
        ("あぜりあ", "葛尾あぜりあ 89km", 89.0, "#b66cff"),
        ("都路", "都路 99.5km", 99.5, "#8dc6ff"),
        ("上繁岡", "楢葉上繁岡 130km", 130.4, "#ffcf5a"),
        ("SP3", "SP3 楢葉終盤", 134.0, "#ff5b5b"),
        ("FINISH", "天神岬 FINISH", 136.679, "#f04c78"),
    ]
    chapter_payload = []
    for code, label, km, color in chapters:
        p = nearest(points, km)
        actual_km = p.get("d", 0) / 1000
        chapter_payload.append(
            (x := to_scene_xy(p["x"], p["y"])) and
            {
                "code": code,
                "label": label,
                "km": round(actual_km, 3),
                "x": round(x[0], 4),
                "z": round(x[1], 4),
                "e": round(p.get("e", 0), 1),
                "time": interpolate_time(actual_km),
                "color": color,
            }
        )

    def to_xy(lon, lat):
        x, z = to_scene_xy(lon, lat)
        return {
            "x": round(x, 4),
            "z": round(z, 4),
        }

    support_route = []
    support_index = {}

    def simplify_coords(coords, min_km=0.22):
        if len(coords) <= 2:
            return coords
        simplified = [coords[0]]
        last_lon, last_lat = coords[0]
        for lon, lat in coords[1:-1]:
            dx = (lon - last_lon) * lon_scale
            dz = (lat - last_lat) * lat_scale
            if math.hypot(dx, dz) >= min_km:
                simplified.append((lon, lat))
                last_lon, last_lat = lon, lat
        simplified.append(coords[-1])
        return simplified

    def add_support_point(lon, lat, code=None, label=None):
        xy = to_xy(lon, lat)
        if support_route:
            prev = support_route[-1]
            if math.hypot(xy["x"] - prev["x"], xy["z"] - prev["z"]) < 0.035:
                if code:
                    support_index[code] = len(support_route) - 1
                return
        idx = len(support_route)
        support_route.append(
            {
                "code": code or f"GS{idx:03d}",
                "label": label or "Ground Service route",
                "lon": lon,
                "lat": lat,
                "x": xy["x"],
                "z": xy["z"],
            }
        )
        if code:
            support_index[code] = idx

    def append_support_segment(number, start_code, start_label, end_code, end_label, fallback):
        coords = load_osrm_coords(number) or fallback
        segment = simplify_coords(coords)
        for i, (lon, lat) in enumerate(segment):
            if i == 0:
                add_support_point(lon, lat, start_code, start_label)
            elif i == len(segment) - 1:
                add_support_point(lon, lat, end_code, end_label)
            else:
                add_support_point(lon, lat)

    append_support_segment(
        "01",
        "SP0",
        "SP0 楢葉",
        "SP1",
        "SP1 富岡",
        [(141.01052, 37.26930), (141.01465, 37.34812)],
    )
    append_support_segment(
        "02",
        "SP1",
        "SP1 富岡",
        "SP2",
        "SP2 馬事公苑",
        [(141.01465, 37.34812), (140.93271, 37.59276)],
    )
    append_support_segment(
        "03",
        "SP2",
        "SP2 馬事公苑",
        "SP3",
        "SP3 楢葉終盤",
        [(140.93271, 37.59276), (141.01055, 37.26924)],
    )

    support_stops = [
        ("SP0", "SP0 楢葉", "04:40-05:05", 0.0, "#f04c78"),
        ("SP1", "SP1 富岡", "05:58-06:05", 11.0, "#13b5c7"),
        ("SP2", "SP2 馬事公苑", "06:58-07:12", 57.0, "#6dd56d"),
        ("SP3", "SP3 楢葉終盤", "08:45-08:55", 134.0, "#ff5b5b"),
    ]
    support_stop_payload = []
    for code, label, window, rider_km, color in support_stops:
        p = support_route[support_index[code]]
        support_stop_payload.append(
            {
                "code": code,
                "label": label,
                "window": window,
                "riderKm": rider_km,
                "routeIndex": support_index[code],
                "x": p["x"],
                "z": p["z"],
                "color": color,
            }
        )

    support_legs = [
        ("SP0", "SP1", "05:05", "05:45", "富岡へ移動"),
        ("SP1", "SP2", "06:05", "06:58", "馬事公苑へ移動"),
        ("SP2", "SP3", "07:12", "08:20", "楢葉へ戻る"),
    ]
    support_leg_payload = [
        {
            "from": start,
            "to": end,
            "fromIndex": support_index[start],
            "toIndex": support_index[end],
            "depart": depart,
            "arrive": arrive,
            "departMin": hm_to_min(depart),
            "arriveMin": hm_to_min(arrive),
            "label": label,
        }
        for start, end, depart, arrive, label in support_legs
    ]

    elev = [p["e"] for p in sampled]
    lon_min = FUKUSHIMA_MAP_LONLAT_BOUNDS["lonMin"]
    lon_max = FUKUSHIMA_MAP_LONLAT_BOUNDS["lonMax"]
    lat_min = FUKUSHIMA_MAP_LONLAT_BOUNDS["latMin"]
    lat_max = FUKUSHIMA_MAP_LONLAT_BOUNDS["latMax"]
    bx0, bz0 = to_scene_xy(lon_min, lat_min)
    bx1, bz1 = to_scene_xy(lon_max, lat_max)
    map_bounds = {
        "minX": round(min(bx0, bx1), 4),
        "maxX": round(max(bx0, bx1), 4),
        "minZ": round(min(bz0, bz1), 4),
        "maxZ": round(max(bz0, bz1), 4),
    }
    return {
        "name": "Tour de Fukushima 2026 GF140",
        "distanceKm": 136.679,
        "raceStartMin": hm_to_min("05:45"),
        "raceFinishMin": hm_to_min("08:55"),
        "center": {"lat": center_lat, "lon": center_lon},
        "axisFlip": axis_flip,
        "bounds": {
            "minX": min(p["x"] for p in route),
            "maxX": max(p["x"] for p in route),
            "minZ": min(p["z"] for p in route),
            "maxZ": max(p["z"] for p in route),
            "minE": min(elev),
            "maxE": max(elev),
        },
        "mapBounds": map_bounds,
        "route": route,
        "chapters": chapter_payload,
        "supportRoute": support_route,
        "supportStops": support_stop_payload,
        "supportLegs": support_leg_payload,
    }


def cached_tile_available(zoom: int, x: int, y: int) -> bool:
    return (TILES / str(zoom) / str(x) / f"{y}.png").exists()


def fetch_tile(zoom: int, x: int, y: int) -> Image.Image | None:
    path = TILES / str(zoom) / str(x) / f"{y}.png"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        url = f"https://tile.openstreetmap.org/{zoom}/{x}/{y}.png"
        req = urllib.request.Request(url, headers={"User-Agent": "SwingbyGroundService/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=30) as res:
                path.write_bytes(res.read())
            time.sleep(0.12)
        except OSError:
            return None
    return Image.open(path).convert("RGB")


def choose_cached_zoom(lon_min: float, lat_min: float, lon_max: float, lat_max: float) -> int:
    for zoom in range(13, 9, -1):
        x_a, y_s = lonlat_to_tile(lon_min, lat_min, zoom)
        x_b, y_n = lonlat_to_tile(lon_max, lat_max, zoom)
        xs = range(math.floor(min(x_a, x_b)), math.floor(max(x_a, x_b)) + 1)
        ys = range(math.floor(min(y_n, y_s)), math.floor(max(y_n, y_s)) + 1)
        if all(cached_tile_available(zoom, x, y) for x in xs for y in ys):
            return zoom
    return 10


def render_aligned_map_texture(payload: dict) -> bytes:
    center_lat = payload["center"]["lat"]
    center_lon = payload["center"]["lon"]
    lat_scale = 111.32
    lon_scale = 111.32 * math.cos(math.radians(center_lat))
    map_bounds = payload.get("mapBounds", payload["bounds"])
    min_x = map_bounds["minX"]
    max_x = map_bounds["maxX"]
    min_z = map_bounds["minZ"]
    max_z = map_bounds["maxZ"]
    axis_flip = bool(payload.get("axisFlip"))

    def lon_from_x(x):
        return center_lon - x / lon_scale if axis_flip else center_lon + x / lon_scale

    def lat_from_z(z):
        return center_lat - z / lat_scale if axis_flip else center_lat + z / lat_scale

    lon_a = lon_from_x(min_x)
    lon_b = lon_from_x(max_x)
    lat_a = lat_from_z(min_z)
    lat_b = lat_from_z(max_z)
    lon_min = min(lon_a, lon_b)
    lon_max = max(lon_a, lon_b)
    lat_min = min(lat_a, lat_b)
    lat_max = max(lat_a, lat_b)

    zoom = choose_cached_zoom(lon_min, lat_min, lon_max, lat_max)
    x_left, y_bottom = lonlat_to_tile(lon_min, lat_min, zoom)
    x_right, y_top = lonlat_to_tile(lon_max, lat_max, zoom)
    tile_x0 = math.floor(min(x_left, x_right))
    tile_x1 = math.floor(max(x_left, x_right))
    tile_y0 = math.floor(min(y_top, y_bottom))
    tile_y1 = math.floor(max(y_top, y_bottom))

    mosaic = Image.new("RGB", ((tile_x1 - tile_x0 + 1) * 256, (tile_y1 - tile_y0 + 1) * 256), "#dcecf2")
    for tx in range(tile_x0, tile_x1 + 1):
        for ty in range(tile_y0, tile_y1 + 1):
            tile = fetch_tile(zoom, tx, ty)
            if tile:
                mosaic.paste(tile, ((tx - tile_x0) * 256, (ty - tile_y0) * 256))

    plane_ratio = (max_x - min_x) / (max_z - min_z)
    height = 1500
    width = max(900, round(height * plane_ratio))
    out = Image.new("RGB", (width, height), "#dcecf2")
    pixels = out.load()
    src = mosaic.load()
    src_w, src_h = mosaic.size

    for py in range(height):
        # Image top is geographic north so it matches the visible map convention.
        z = max_z - (py + 0.5) / height * (max_z - min_z)
        lat = lat_from_z(z)
        for px in range(width):
            x = min_x + (px + 0.5) / width * (max_x - min_x)
            lon = lon_from_x(x)
            tile_x, tile_y = lonlat_to_tile(lon, lat, zoom)
            sx = int(round(tile_x * 256 - tile_x0 * 256))
            sy = int(round(tile_y * 256 - tile_y0 * 256))
            sx = max(0, min(src_w - 1, sx))
            sy = max(0, min(src_h - 1, sy))
            pixels[px, py] = src[sx, sy]

    draw = ImageDraw.Draw(out, "RGBA")

    def to_px(point: dict) -> tuple[int, int]:
        px = int(round((point["x"] - min_x) / (max_x - min_x) * width))
        py = int(round((max_z - point["z"]) / (max_z - min_z) * height))
        return px, py

    def draw_route(points: list[dict], outline: tuple[int, int, int, int], line: tuple[int, int, int, int], outline_width: int, line_width: int):
        if len(points) < 2:
            return
        coords = [to_px(point) for point in points]
        draw.line(coords, fill=outline, width=outline_width, joint="curve")
        draw.line(coords, fill=line, width=line_width, joint="curve")

    draw_route(payload["route"], (255, 255, 255, 230), (20, 111, 141, 245), 18, 10)
    draw_route(payload["supportRoute"], (9, 17, 30, 175), (183, 122, 31, 230), 16, 8)

    debug_path = WORK / "3d_aligned_map_texture.png"
    out.save(debug_path, "PNG", optimize=True)
    buffer = io.BytesIO()
    out.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()


def build_html(payload):
    route_data = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    three_data_url = "data:text/javascript;base64," + base64.b64encode(THREE_MODULE.read_bytes()).decode("ascii")
    overview_map_data_url = "data:image/png;base64," + base64.b64encode(render_aligned_map_texture(payload)).decode("ascii")
    template = """<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="icon" href="data:,">
  <title>Tour de Fukushima 2026 GF140 3D Course Intro</title>
  <style>
    :root {{
      --ink: #f7f4ea;
      --muted: rgba(247,244,234,.72);
      --panel: rgba(6, 24, 42, .76);
      --panel2: rgba(19, 49, 76, .84);
      --line: rgba(255,255,255,.22);
      --accent: #f2c14e;
      --teal: #13b5c7;
      --green: #65c66f;
      --red: #ff5b5b;
      --sea: #8fcfe3;
    }}
    * {{ box-sizing: border-box; }}
    html, body {{ width: 100%; height: 100%; margin: 0; overflow: hidden; }}
    body {{
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      color: var(--ink);
      background: #dcecf2;
      letter-spacing: 0;
      overscroll-behavior: none;
    }}
    #stage {{
      position: fixed;
      inset: 0;
      overflow: hidden;
      background: #dcecf2;
      touch-action: none;
      cursor: grab;
    }}
    #stage.dragging {{ cursor: grabbing; }}
    canvas {{ display: block; width: 100%; height: 100%; touch-action: none; }}
    .hud {{
      position: fixed;
      top: 14px;
      right: 14px;
      z-index: 10;
      display: block;
      pointer-events: none;
    }}
    .title {{
      min-width: 0;
      padding: 14px 16px;
      border: 1px solid var(--line);
      background: var(--panel);
      backdrop-filter: blur(12px);
      border-radius: 8px;
    }}
    .title .series {{
      font-size: clamp(20px, 3vw, 42px);
      line-height: 1.05;
      font-weight: 850;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .title .sub {{
      margin-top: 5px;
      color: var(--muted);
      font-size: clamp(12px, 1.4vw, 15px);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .legend {{
      margin-top: 8px;
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      color: var(--muted);
      font-size: 11px;
      font-weight: 800;
      line-height: 1;
    }}
    .legend span {{
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 5px 7px;
      border: 1px solid var(--line);
      border-radius: 999px;
      background: rgba(255,255,255,.06);
    }}
    .view-switch {{
      margin-top: 10px;
      display: inline-flex;
      flex-wrap: wrap;
      gap: 6px;
      pointer-events: auto;
    }}
    .view-switch button {{
      height: 32px;
      padding: 0 10px;
      font-size: 12px;
      background: rgba(255,255,255,.10);
      border-color: rgba(255,255,255,.24);
    }}
    .dot {{
      width: 9px;
      height: 9px;
      border-radius: 99px;
      display: inline-block;
      flex: 0 0 auto;
    }}
    .dot.rider {{ background: #13b5c7; }}
    .dot.car {{ background: #ffb238; }}
    .dot.ng {{ background: #ff5b5b; }}
    .scorebug {{
      min-width: 218px;
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      border: 1px solid var(--line);
      background: rgba(6, 24, 42, .76);
      backdrop-filter: blur(12px);
      border-radius: 7px;
      overflow: hidden;
    }}
    .scorebug div {{
      padding: 8px 10px;
      border-left: 1px solid var(--line);
      text-align: right;
    }}
    .scorebug div:first-child {{ border-left: 0; }}
    .scorebug span {{
      display: block;
      color: var(--muted);
      font-size: 10px;
      line-height: 1;
    }}
    .scorebug strong {{
      display: block;
      margin-top: 4px;
      font-size: 15px;
      line-height: 1;
    }}
    .lower {{
      position: fixed;
      left: 18px;
      right: 18px;
      bottom: 82px;
      z-index: 10;
      display: grid;
      grid-template-columns: minmax(0, 1fr) 246px;
      gap: 12px;
      align-items: end;
      pointer-events: none;
    }}
    .caption {{
      border-left: 6px solid var(--accent);
      background: rgba(9,10,8,.76);
      backdrop-filter: blur(12px);
      padding: 11px 13px;
      border-radius: 8px;
      min-width: 0;
    }}
    .caption .place {{
      font-size: clamp(19px, 2.4vw, 31px);
      line-height: 1.02;
      font-weight: 900;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .caption .line {{
      margin-top: 7px;
      color: var(--muted);
      font-size: clamp(11px, 1.15vw, 13px);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .caption .status {{
      margin-top: 9px;
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      color: rgba(247,244,234,.86);
      font-size: 11px;
      font-weight: 800;
      line-height: 1.2;
    }}
    .profile {{
      height: 78px;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: rgba(246,242,224,.9);
      overflow: hidden;
    }}
    .profile svg {{ width: 100%; height: 100%; display: block; }}
    .decor-elevation {{
      display: none;
    }}
    .decor-elevation svg {{
      width: 100%;
      height: 100%;
      display: block;
      overflow: visible;
    }}
    .decor-elevation-grid {{
      stroke: rgba(238, 249, 255, .14);
      stroke-width: 1;
    }}
    .decor-elevation-fill {{
      fill: url(#decorElevationFill);
      opacity: .48;
    }}
    .decor-elevation-shadow {{
      fill: none;
      stroke: rgba(39, 116, 134, .28);
      stroke-width: 7;
      stroke-linecap: round;
      stroke-linejoin: round;
    }}
    .decor-elevation-line {{
      fill: none;
      stroke: rgba(235, 250, 255, .76);
      stroke-width: 3;
      stroke-linecap: round;
      stroke-linejoin: round;
    }}
    .decor-elevation-dot {{
      fill: rgba(158, 255, 227, .72);
      stroke: rgba(247, 253, 255, .82);
      stroke-width: 1.5;
      filter: drop-shadow(0 0 8px rgba(80, 214, 230, .34));
    }}
    .controls {{
      position: fixed;
      left: 18px;
      right: 18px;
      bottom: 18px;
      z-index: 12;
      display: grid;
      grid-template-columns: auto auto minmax(160px, 1fr) auto;
      gap: 10px;
      align-items: center;
      padding: 10px;
      border: 1px solid var(--line);
      background: rgba(13,15,13,.82);
      backdrop-filter: blur(12px);
      border-radius: 8px;
    }}
    button {{
      height: 42px;
      border: 1px solid rgba(255,255,255,.2);
      background: rgba(255,255,255,.08);
      color: var(--ink);
      border-radius: 6px;
      padding: 0 12px;
      font: inherit;
      font-weight: 750;
      cursor: pointer;
      white-space: nowrap;
    }}
    button:hover, button.active {{ background: rgba(242,193,78,.22); border-color: rgba(242,193,78,.65); }}
    .segmented {{ display: flex; gap: 6px; }}
    input[type=range] {{
      width: 100%;
      accent-color: var(--accent);
    }}
    .chapters {{
      display: flex;
      gap: 6px;
      overflow: auto;
      scrollbar-width: none;
    }}
    .chapters::-webkit-scrollbar {{ display: none; }}
    .chapters button {{
      min-width: 62px;
      padding: 0 10px;
    }}
    .loader {{
      position: fixed;
      inset: 0;
      z-index: 30;
      display: grid;
      place-items: center;
      background: #dcecf2;
      color: var(--ink);
      font-weight: 800;
    }}
    .loader.done {{ display: none; }}
    .ui-toggle,
    .fullscreen-toggle {{
      position: fixed;
      top: 18px;
      z-index: 22;
      width: 44px;
      padding: 0;
      display: grid;
      place-items: center;
      background: rgba(13,15,13,.86);
      backdrop-filter: blur(12px);
    }}
    .ui-toggle {{
      left: 18px;
    }}
    .fullscreen-toggle {{
      left: 70px;
    }}
    .fullscreen-icon {{
      position: relative;
      width: 18px;
      height: 18px;
      display: block;
    }}
    .fullscreen-icon::before,
    .fullscreen-icon::after {{
      content: "";
      position: absolute;
      inset: 0;
      background:
        linear-gradient(var(--ink), var(--ink)) left top / 7px 2px no-repeat,
        linear-gradient(var(--ink), var(--ink)) left top / 2px 7px no-repeat,
        linear-gradient(var(--ink), var(--ink)) right top / 7px 2px no-repeat,
        linear-gradient(var(--ink), var(--ink)) right top / 2px 7px no-repeat,
        linear-gradient(var(--ink), var(--ink)) left bottom / 7px 2px no-repeat,
        linear-gradient(var(--ink), var(--ink)) left bottom / 2px 7px no-repeat,
        linear-gradient(var(--ink), var(--ink)) right bottom / 7px 2px no-repeat,
        linear-gradient(var(--ink), var(--ink)) right bottom / 2px 7px no-repeat;
    }}
    .fullscreen-icon::after {{
      display: none;
      transform: scale(.62);
      opacity: .7;
    }}
    body.is-fullscreen .fullscreen-icon::after {{
      display: block;
    }}
    body.ui-min .lower,
    body.ui-min .controls {{
      opacity: 0;
      transform: translateY(18px);
      pointer-events: none;
    }}
    .lower,
    .controls {{
      transition: opacity .18s ease, transform .18s ease;
    }}
    body.embed-main .lower,
    body.embed-main .controls,
    body.embed-main .title,
    body.embed-main .legend,
    body.embed-main .view-switch,
    body.embed-main .ui-toggle,
    body.embed-main .fullscreen-toggle {{
      display: none !important;
    }}
    body.embed-main .hud {{
      top: 12px;
      right: 12px;
    }}
    body.embed-main .scorebug {{
      min-width: 206px;
      box-shadow: 0 10px 24px rgba(6, 24, 42, .18);
    }}
    body.embed-main .decor-elevation {{
      position: fixed;
      top: clamp(92px, 11vw, 142px);
      right: clamp(18px, 4vw, 60px);
      z-index: 9;
      display: block;
      width: min(31vw, 440px);
      height: clamp(96px, 9vw, 138px);
      opacity: .68;
      pointer-events: none;
      mix-blend-mode: screen;
      filter: drop-shadow(0 18px 28px rgba(20, 76, 94, .2));
    }}
    @media (max-width: 900px) {{
      .hud {{
        top: 10px;
        right: 10px;
      }}
      .ui-toggle,
      .fullscreen-toggle {{
        top: 10px;
        width: 42px;
      }}
      .ui-toggle {{ left: 10px; }}
      .fullscreen-toggle {{ left: 58px; }}
      .title {{ padding: 10px 12px; }}
      .title .series {{ font-size: 21px; }}
      .title .sub {{ font-size: 11px; }}
      .legend {{ margin-top: 7px; gap: 5px; font-size: 10px; }}
      .legend span {{ padding: 4px 6px; }}
      .view-switch {{ margin-top: 8px; }}
      .view-switch button {{ height: 34px; font-size: 11px; }}
      .scorebug {{ min-width: min(235px, calc(100vw - 80px)); }}
      .scorebug div {{ padding: 8px 7px; text-align: center; }}
      .scorebug strong {{ font-size: 14px; }}
      body.embed-main .decor-elevation {{
        top: 92px;
        right: 14px;
        width: min(58vw, 340px);
        height: 86px;
        opacity: .5;
      }}
      .lower {{
        left: 10px;
        right: 10px;
        bottom: 178px;
        grid-template-columns: 1fr;
      }}
      .caption {{ padding: 10px 11px; }}
      .caption .place {{ font-size: 22px; }}
      .caption .status {{ font-size: 11px; gap: 6px; }}
      .profile {{ height: 52px; }}
      .controls {{
        left: 10px;
        right: 10px;
        bottom: 10px;
        grid-template-columns: auto minmax(0, 1fr);
        gap: 8px;
      }}
      .segmented {{ grid-column: 1 / -1; order: 3; }}
      .chapters {{ grid-column: 1 / -1; order: 4; }}
      #timeline {{ order: 2; }}
      #play {{ order: 1; min-width: 48px; }}
      .title .sub, .caption .line {{ white-space: normal; }}
      button {{ height: 44px; }}
    }}
  </style>
</head>
<body>
  <div id="stage" aria-label="3D course"></div>
  <div class="decor-elevation" aria-hidden="true">
    <svg viewBox="0 0 420 130" preserveAspectRatio="none" focusable="false">
      <defs>
        <linearGradient id="decorElevationFill" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stop-color="#dffaff" stop-opacity=".38"/>
          <stop offset=".58" stop-color="#8edce6" stop-opacity=".2"/>
          <stop offset="1" stop-color="#15324d" stop-opacity=".02"/>
        </linearGradient>
      </defs>
      <path class="decor-elevation-grid" d="M18 98H402M18 70H402M18 42H402"/>
      <path class="decor-elevation-fill" d="M18 98 C54 100 86 99 114 94 C146 88 164 74 190 56 C212 38 232 28 250 44 C266 58 276 36 292 48 C312 66 320 32 340 43 C364 66 382 84 402 94 L402 112 L18 112 Z"/>
      <path class="decor-elevation-shadow" d="M18 98 C54 100 86 99 114 94 C146 88 164 74 190 56 C212 38 232 28 250 44 C266 58 276 36 292 48 C312 66 320 32 340 43 C364 66 382 84 402 94"/>
      <path class="decor-elevation-line" d="M18 98 C54 100 86 99 114 94 C146 88 164 74 190 56 C212 38 232 28 250 44 C266 58 276 36 292 48 C312 66 320 32 340 43 C364 66 382 84 402 94"/>
      <circle class="decor-elevation-dot" id="decorElevationMarker" cx="18" cy="98" r="5"/>
    </svg>
  </div>
  <button class="ui-toggle" id="uiToggle" title="UI表示切替">☰</button>
  <button class="fullscreen-toggle" id="fullscreenToggle" type="button" title="全画面表示" aria-label="全画面表示">
    <span class="fullscreen-icon" aria-hidden="true"></span>
  </button>
  <div class="loader" id="loader">LOADING</div>
  <div class="hud">
    <div class="scorebug">
      <div><span>KM</span><strong id="km">0.0</strong></div>
      <div><span>TIME</span><strong id="time">05:45</strong></div>
      <div><span>ALT</span><strong id="alt">35m</strong></div>
    </div>
  </div>
  <div class="lower">
    <div class="caption">
      <div class="place" id="place">SP0 天神岬</div>
      <div class="line" id="caption">浜街道を北上し、富岡から南相馬へ。60km以降は阿武隈の起伏へ入る。</div>
      <div class="status">
        <span><i class="dot rider"></i><span id="riderStatus">選手 05:45 / 0.0km</span></span>
        <span><i class="dot car"></i><span id="carStatus">応援車 SP1待機</span></span>
        <span><i class="dot ng"></i><span id="riskStatus">5回案は非推奨</span></span>
      </div>
    </div>
    <div class="profile" id="profile"></div>
  </div>
  <div class="controls">
    <button id="play" title="再生/一時停止">Ⅱ</button>
    <div class="segmented">
      <button data-mode="car" class="active">車基準</button>
      <button data-mode="pilot">パイロット基準</button>
      <button data-mode="overview">広域</button>
    </div>
    <input id="timeline" type="range" min="0" max="1000" value="0" aria-label="timeline">
    <div class="chapters" id="chapters"></div>
  </div>
  <script type="module">
    import * as THREE from __THREE_MODULE_DATA_URL__;

    const COURSE = __ROUTE_DATA__;
    const MAP_TEXTURE_URL = __MAP_TEXTURE_DATA_URL__;
    const stage = document.getElementById('stage');
    const loader = document.getElementById('loader');
    const kmEl = document.getElementById('km');
    const timeEl = document.getElementById('time');
    const altEl = document.getElementById('alt');
    const placeEl = document.getElementById('place');
    const captionEl = document.getElementById('caption');
    const timeline = document.getElementById('timeline');
    const playBtn = document.getElementById('play');
    const uiToggle = document.getElementById('uiToggle');
    const fullscreenToggle = document.getElementById('fullscreenToggle');
    const chaptersEl = document.getElementById('chapters');
    const profileEl = document.getElementById('profile');
    const decorElevationMarker = document.getElementById('decorElevationMarker');
    const riderStatusEl = document.getElementById('riderStatus');
    const carStatusEl = document.getElementById('carStatus');
    const riskStatusEl = document.getElementById('riskStatus');
    const urlParams = new URLSearchParams(window.location.search);
    const embedMode = urlParams.get('embed') || '';
    const requestedView = urlParams.get('view') || '';
    const viewModes = new Set(['car', 'pilot', 'overview']);
    if (embedMode) document.body.classList.add(`embed-${embedMode}`);

    let progress = 0;
    let playing = true;
    const isMobileView = window.matchMedia('(max-width: 780px)').matches;
    let cameraMode = viewModes.has(requestedView) ? requestedView : (isMobileView ? 'overview' : 'car');
    let lastFrame = performance.now();
    const speed = 0.020;
    const mapRouteY = 0.20;
    const routeGroundY = mapRouteY + 0.02;
    const supportRouteY = mapRouteY + 0.06;
    const verticalExaggeration = 10;
    const elevationBase = COURSE.bounds.minE ?? 0;
    const elevationTop = COURSE.bounds.maxE ?? elevationBase;
    const elevationSpanY = Math.max(0.1, ((elevationTop - elevationBase) / 1000) * verticalExaggeration);
    function routeYFromElevation(e) {
      return routeGroundY + ((Number(e) - elevationBase) / 1000) * verticalExaggeration;
    }
    const routeGround = COURSE.route.map(p => new THREE.Vector3(p.x, routeGroundY, p.z));
    const route = COURSE.route.map(p => new THREE.Vector3(p.x, routeYFromElevation(p.e), p.z));
    const routeMeta = COURSE.route;
    const routeKmMax = COURSE.distanceKm;
    const defaultZoom = () => window.matchMedia('(max-width: 780px)').matches ? 1.32 : 1.0;
    let manualZoom = defaultZoom();
    let manualYaw = 0;
    let manualPitch = 0;
    const manualPan = new THREE.Vector3();
    const courseCenter = new THREE.Vector3(
      (COURSE.bounds.minX + COURSE.bounds.maxX) / 2,
      routeGroundY + elevationSpanY * 0.34,
      (COURSE.bounds.minZ + COURSE.bounds.maxZ) / 2
    );
    const worldUp = new THREE.Vector3(0, 1, 0);

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0xdcecf2);
    scene.fog = null;

    const camera = new THREE.PerspectiveCamera(48, window.innerWidth / window.innerHeight, 0.1, 400);
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.shadowMap.enabled = true;
    stage.appendChild(renderer.domElement);

    const root = new THREE.Group();
    root.rotation.y = 0;
    scene.add(root);

    const hemi = new THREE.HemisphereLight(0xe9f4ff, 0x31412e, 2.2);
    scene.add(hemi);
    const sun = new THREE.DirectionalLight(0xfff1c2, 3.4);
    sun.position.set(-18, 34, -20);
    sun.castShadow = true;
    scene.add(sun);

    function smoothstep(edge0, edge1, x) {
      const t = Math.max(0, Math.min(1, (x - edge0) / (edge1 - edge0)));
      return t * t * (3 - 2 * t);
    }

    function terrainHeight(x, z) {
      const west = smoothstep(COURSE.bounds.maxX - 4, COURSE.bounds.minX - 2, x);
      const coastalLow = smoothstep(COURSE.bounds.maxX - 4, COURSE.bounds.maxX + 2, x);
      const ridges = Math.sin(x * 0.52 + z * 0.18) * 0.16 + Math.cos(z * 0.38) * 0.11;
      const mountains = west * west * 1.6;
      return -0.42 + ridges + mountains - coastalLow * 0.22;
    }

    let supportRoute = [];
    let supportDistances = [];

    function prepareSupportRoute() {
      supportRoute = COURSE.supportRoute.map(p => new THREE.Vector3(p.x, supportRouteY, p.z));
      supportDistances = [0];
      for (let i = 1; i < supportRoute.length; i++) {
        supportDistances.push(supportDistances[i - 1] + supportRoute[i].distanceTo(supportRoute[i - 1]));
      }
    }

    function supportDistanceAtIndex(index) {
      return supportDistances[Math.max(0, Math.min(index, supportDistances.length - 1))] || 0;
    }

    function supportAtDistance(distance) {
      if (supportRoute.length === 0) return new THREE.Vector3();
      if (distance <= 0) return supportRoute[0].clone();
      const maxDistance = supportDistances[supportDistances.length - 1];
      if (distance >= maxDistance) return supportRoute[supportRoute.length - 1].clone();
      let i = 0;
      while (i < supportDistances.length - 2 && supportDistances[i + 1] < distance) i++;
      const span = Math.max(0.001, supportDistances[i + 1] - supportDistances[i]);
      const f = (distance - supportDistances[i]) / span;
      return supportRoute[i].clone().lerp(supportRoute[i + 1], Math.max(0, Math.min(1, f)));
    }

    function timeToMin(text) {
      const [h, m] = text.split(':').map(Number);
      return h * 60 + m;
    }

    function buildMapBase(minX, maxX, minZ, maxZ, width, depth) {
      const texture = new THREE.TextureLoader().load(MAP_TEXTURE_URL);
      texture.colorSpace = THREE.SRGBColorSpace;
      texture.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
      texture.wrapS = THREE.ClampToEdgeWrapping;
      texture.wrapT = THREE.ClampToEdgeWrapping;
      texture.flipY = true;
      const geometry = new THREE.BufferGeometry();
      geometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array([
        minX, 0.02, minZ,
        maxX, 0.02, minZ,
        maxX, 0.02, maxZ,
        minX, 0.02, maxZ
      ]), 3));
      geometry.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([
        0, 0,
        1, 0,
        1, 1,
        0, 1
      ]), 2));
      geometry.setIndex([0, 2, 1, 0, 3, 2]);
      geometry.computeVertexNormals();
      const plane = new THREE.Mesh(
        geometry,
        new THREE.MeshBasicMaterial({
          map: texture,
          transparent: false,
          opacity: 1,
          side: THREE.DoubleSide,
          depthWrite: true,
        })
      );
      plane.renderOrder = 1;
      root.add(plane);
    }

    function buildTerrain() {
      const mapBounds = COURSE.mapBounds || {
        minX: COURSE.bounds.minX - 5,
        maxX: COURSE.bounds.maxX + 6,
        minZ: COURSE.bounds.minZ - 5,
        maxZ: COURSE.bounds.maxZ + 5
      };
      const minX = mapBounds.minX;
      const maxX = mapBounds.maxX;
      const minZ = mapBounds.minZ;
      const maxZ = mapBounds.maxZ;
      const width = maxX - minX;
      const depth = maxZ - minZ;
      buildMapBase(minX, maxX, minZ, maxZ, width, depth);
    }

    function makeTube(points, color, radius = 0.055, opacity = 1) {
      const curve = new THREE.CatmullRomCurve3(points, false, 'catmullrom', 0.08);
      const geo = new THREE.TubeGeometry(curve, Math.max(24, points.length * 2), radius, 9, false);
      const mat = new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.18, roughness: 0.45, metalness: 0.08, transparent: opacity < 1, opacity });
      const mesh = new THREE.Mesh(geo, mat);
      mesh.castShadow = true;
      return mesh;
    }

    function buildRoute() {
      const projectionHalo = makeTube(routeGround, 0xffffff, 0.08, 0.62);
      projectionHalo.material.depthWrite = false;
      projectionHalo.renderOrder = 4;
      root.add(projectionHalo);
      const projectionCore = makeTube(routeGround, 0x176f8d, 0.045, 0.72);
      projectionCore.material.depthWrite = false;
      projectionCore.renderOrder = 5;
      root.add(projectionCore);
      root.add(makeTube(route, 0xffffff, 0.115, 0.88));
      root.add(makeTube(route, 0x176f8d, 0.066, 0.98));
      buildElevationGuides();
    }

    function buildElevationGuides() {
      const guideMat = new THREE.LineBasicMaterial({ color: 0xf5fbff, transparent: true, opacity: 0.24 });
      COURSE.chapters.filter(ch => ch.code.startsWith('SP') || ch.code === '伝承館' || ch.code === '114号' || ch.code === 'あぜりあ').forEach(ch => {
        const top = sampleAt(ch.km / routeKmMax).pos;
        const bottom = new THREE.Vector3(top.x, routeGroundY + 0.08, top.z);
        const guide = new THREE.Line(new THREE.BufferGeometry().setFromPoints([bottom, top]), guideMat);
        guide.renderOrder = 6;
        root.add(guide);
      });
    }

    function buildSupportRoute() {
      if (supportRoute.length < 2) return;
      root.add(makeTube(supportRoute, 0x120d05, 0.105, 0.48));
      root.add(makeTube(supportRoute, 0xffb238, 0.058, 0.92));
      const ringGeo = new THREE.TorusGeometry(0.54, 0.045, 8, 38);
      COURSE.supportStops.forEach(stop => {
        const p = supportRoute[stop.routeIndex];
        if (!p) return;
        const color = new THREE.Color(stop.color);
        const mat = new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.35, roughness: 0.45 });
        const ring = new THREE.Mesh(ringGeo, mat);
        ring.rotation.x = Math.PI / 2;
        ring.position.copy(p).add(new THREE.Vector3(0, 0.04, 0));
        root.add(ring);
      });
    }

    function makeLabel(text, colorHex) {
      const canvas = document.createElement('canvas');
      const ctx = canvas.getContext('2d');
      const scale = 2;
      canvas.width = 420 * scale;
      canvas.height = 96 * scale;
      ctx.scale(scale, scale);
      ctx.font = '800 30px system-ui, -apple-system, Segoe UI, sans-serif';
      const w = Math.min(390, Math.max(96, ctx.measureText(text).width + 34));
      ctx.fillStyle = 'rgba(8,10,8,.82)';
      roundRect(ctx, 8, 16, w, 48, 8);
      ctx.fill();
      ctx.strokeStyle = colorHex;
      ctx.lineWidth = 3;
      ctx.stroke();
      ctx.fillStyle = '#fff8e8';
      ctx.fillText(text, 24, 50);
      const texture = new THREE.CanvasTexture(canvas);
      texture.colorSpace = THREE.SRGBColorSpace;
      const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: texture, transparent: true, depthTest: false }));
      sprite.scale.set(w / 42, 96 / 42, 1);
      return sprite;
    }

    function roundRect(ctx, x, y, w, h, r) {
      ctx.beginPath();
      ctx.moveTo(x + r, y);
      ctx.arcTo(x + w, y, x + w, y + h, r);
      ctx.arcTo(x + w, y + h, x, y + h, r);
      ctx.arcTo(x, y + h, x, y, r);
      ctx.arcTo(x, y, x + w, y, r);
      ctx.closePath();
    }

    const chapterLabels = [];

    function buildMarkers() {
      const pinGeo = new THREE.CylinderGeometry(0.08, 0.08, 1.3, 12);
      const capGeo = new THREE.SphereGeometry(0.34, 24, 16);
      COURSE.chapters.forEach((ch, idx) => {
        const color = new THREE.Color(ch.color);
        const y = routeYFromElevation(ch.e);
        const mat = new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.25, roughness: 0.34 });
        const pin = new THREE.Mesh(pinGeo, mat);
        pin.position.set(ch.x, y + 0.65, ch.z);
        pin.castShadow = true;
        root.add(pin);
        const cap = new THREE.Mesh(capGeo, mat);
        cap.position.set(ch.x, y + 1.35, ch.z);
        cap.castShadow = true;
        root.add(cap);
        if (ch.code.startsWith('SP') || ch.code === '伝承館' || ch.code === '114号' || ch.code === 'あぜりあ') {
          const label = makeLabel(ch.label, ch.color);
          label.position.set(ch.x, y + 2.3, ch.z);
          if (ch.code === 'SP3') label.position.x += 2.4;
          root.add(label);
          chapterLabels.push({ sprite: label, km: ch.km });
        }
      });
    }

    const marker = new THREE.Group();
    const markerMat = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xf2c14e, emissiveIntensity: 0.9, roughness: 0.2 });
    marker.add(new THREE.Mesh(new THREE.SphereGeometry(0.34, 32, 18), markerMat));
    const arrow = new THREE.Mesh(new THREE.ConeGeometry(0.24, 0.72, 24), new THREE.MeshStandardMaterial({ color: 0xf2c14e, emissive: 0xf2c14e, emissiveIntensity: 0.45 }));
    arrow.rotation.x = Math.PI / 2;
    arrow.position.z = 0.45;
    marker.add(arrow);
    root.add(marker);

    const carMarker = new THREE.Group();
    const carMat = new THREE.MeshStandardMaterial({ color: 0xffb238, emissive: 0xff7a1a, emissiveIntensity: 0.45, roughness: 0.28 });
    const carBody = new THREE.Mesh(new THREE.BoxGeometry(0.72, 0.30, 1.0), carMat);
    carBody.position.y = 0.25;
    carMarker.add(carBody);
    const carTop = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.24, 0.48), new THREE.MeshStandardMaterial({ color: 0xfff2b8, emissive: 0xffb238, emissiveIntensity: 0.35, roughness: 0.2 }));
    carTop.position.set(0, 0.52, -0.05);
    carMarker.add(carTop);
    const carArrow = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.56, 20), new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xffb238, emissiveIntensity: 0.4 }));
    carArrow.rotation.x = Math.PI / 2;
    carArrow.position.z = 0.78;
    carMarker.add(carArrow);
    root.add(carMarker);

    const meetLine = new THREE.Line(
      new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3()]),
      new THREE.LineBasicMaterial({ color: 0xfff2b8, transparent: true, opacity: 0.85 })
    );
    meetLine.visible = false;
    root.add(meetLine);

    function buildProfile() {
      const w = 290, h = 100;
      const minE = COURSE.bounds.minE;
      const maxE = COURSE.bounds.maxE;
      const pts = routeMeta.map(p => {
        const x = (p.km / routeKmMax) * (w - 24) + 12;
        const y = h - 18 - ((p.e - minE) / (maxE - minE)) * (h - 35);
        return `${x.toFixed(1)},${y.toFixed(1)}`;
      }).join(' ');
      profileEl.innerHTML = `
        <svg viewBox="0 0 ${w} ${h}" role="img" aria-label="elevation profile">
          <rect width="${w}" height="${h}" fill="#f1eddc"/>
          <path d="M 12 ${h - 18} L ${pts.replaceAll(' ', ' L ')} L ${w - 12} ${h - 18} Z" fill="rgba(101,198,111,.23)"/>
          <polyline points="${pts}" fill="none" stroke="#2d5a35" stroke-width="3" stroke-linecap="round"/>
          <line id="profile-marker" x1="12" y1="10" x2="12" y2="${h - 12}" stroke="#ff5b5b" stroke-width="3"/>
          <text x="12" y="15" fill="#333" font-size="11" font-weight="800">ELEVATION</text>
          <text x="${w - 12}" y="${h - 8}" text-anchor="end" fill="#333" font-size="11" font-weight="800">137km</text>
        </svg>`;
    }

    function makeChapterButtons() {
      const displayCodes = new Map([
        ['SP0', 'SP0'],
        ['SP1', 'SP1'],
        ['SP2', 'SP2'],
        ['SP3', 'SP3'],
      ]);
      COURSE.chapters.filter(ch => displayCodes.has(ch.code)).forEach(ch => {
        const btn = document.createElement('button');
        btn.textContent = displayCodes.get(ch.code);
        btn.style.borderColor = ch.color;
        btn.addEventListener('click', () => {
          progress = Math.max(0, Math.min(1, ch.km / routeKmMax));
          playing = false;
          playBtn.textContent = '▶';
          updateScene(0);
        });
        chaptersEl.appendChild(btn);
      });
    }

    function sampleAt(t) {
      const targetKm = t * routeKmMax;
      let i = 0;
      while (i < routeMeta.length - 2 && routeMeta[i + 1].km < targetKm) i++;
      const a = routeMeta[i], b = routeMeta[Math.min(i + 1, routeMeta.length - 1)];
      const va = route[i], vb = route[Math.min(i + 1, route.length - 1)];
      const f = (targetKm - a.km) / Math.max(0.001, b.km - a.km);
      return {
        pos: va.clone().lerp(vb, Math.max(0, Math.min(1, f))),
        meta: {
          km: a.km + (b.km - a.km) * f,
          e: a.e + (b.e - a.e) * f,
          time: f < 0.5 ? a.time : b.time,
        },
        index: i,
      };
    }

    function sampleSupport(currentMin) {
      const legs = COURSE.supportLegs;
      if (!legs.length || !supportRoute.length) {
        return { pos: new THREE.Vector3(), distance: 0, status: '応援車', active: false };
      }
      const first = legs[0];
      if (currentMin < first.departMin) {
        const distance = supportDistanceAtIndex(first.fromIndex);
        return { pos: supportAtDistance(distance), distance, status: 'SP0待機', active: false };
      }
      for (const leg of legs) {
        const fromDistance = supportDistanceAtIndex(leg.fromIndex);
        const toDistance = supportDistanceAtIndex(leg.toIndex);
        if (currentMin >= leg.departMin && currentMin <= leg.arriveMin) {
          const f = (currentMin - leg.departMin) / Math.max(1, leg.arriveMin - leg.departMin);
          const distance = fromDistance + (toDistance - fromDistance) * Math.max(0, Math.min(1, f));
          return { pos: supportAtDistance(distance), distance, status: leg.label, active: true };
        }
        if (currentMin < leg.departMin) {
          const distance = fromDistance;
          const stop = COURSE.supportStops.find(s => s.routeIndex === leg.fromIndex);
          return { pos: supportAtDistance(distance), distance, status: `${stop ? stop.label : '応援車'}待機`, active: false };
        }
      }
      const last = legs[legs.length - 1];
      const distance = supportDistanceAtIndex(last.toIndex);
      return { pos: supportAtDistance(distance), distance, status: 'SP3待機', active: false };
    }

    function activeChapter(km) {
      let current = COURSE.chapters[0];
      for (const ch of COURSE.chapters) {
        if (km >= ch.km - 1.5) current = ch;
      }
      return current;
    }

    function chapterCaption(ch, km) {
      if (ch.code === 'SP0') return 'RT1改は4回ランデブーを採用。5回以上は時間差と規制で成立性が落ちる。';
      if (ch.code === 'SP1') return '富岡11km。伝承館追加は選手差18-19分に対し車下限20.6分で不可。06:05離脱。';
      if (ch.code === '伝承館') return '5回候補。SP1後の追加は不可。SP1を捨てても総数4回止まりで不採用。';
      if (ch.code === 'SP2') return '南相馬・馬事公苑。ここを見たら山側追加を切り、07:12上限で楢葉へ戻る。';
      if (ch.code === '114号') return '5回候補だが57-70km規制帯。時間だけでなく規制違反リスクで切る。';
      if (ch.code === 'あぜりあ') return '葛尾方面は規制帯と重なる。楢葉帰還率を落とすため車1台運用では不採用。';
      if (ch.code === '都路') return '後半の起伏区間。トップ集団も人数を減らしやすい。';
      if (ch.code === '上繁岡') return '楢葉上繁岡から終盤へ。08:20以降は終盤規制に注意。';
      if (ch.code === 'SP3') return '楢葉終盤。あおぞらこども園側に車を置き、徒歩で見るのが安定。';
      return 'フィニッシュ。SP3から分割して別カウントするには残り時間が短すぎる。';
    }

    function riskCaption(ch) {
      if (ch.code === 'SP1') return '5回NG: 伝承館追加は下限20.6分';
      if (ch.code === '伝承館') return '5回NG: SP1を捨てても4回止まり';
      if (ch.code === 'SP2') return '5回NG: 山側追加は規制衝突';
      if (ch.code === '114号' || ch.code === 'あぜりあ' || ch.code === '都路') return '5回NG: 規制区間へ入らない';
      if (ch.code === 'SP3' || ch.code === 'FINISH') return '5回NG: 終盤とフィニッシュ分割不可';
      return '5回案は非推奨 / RT1改4回';
    }

    const desiredCam = new THREE.Vector3();
    const desiredTarget = new THREE.Vector3();
    const lookTarget = new THREE.Vector3();

    function updateCamera(dt, pilotPos, pilotAhead, km, carPos, carAhead) {
      const anchor = cameraMode === 'car' ? carPos : pilotPos;
      const zoom = Math.max(0.52, Math.min(3.6, manualZoom));
      const pitchLift = Math.max(-0.75, Math.min(0.95, manualPitch));
      if (cameraMode === 'car' || cameraMode === 'pilot') {
        const centerTarget = courseCenter.clone().add(new THREE.Vector3(0, cameraMode === 'car' ? 0.8 : 1.0, 0));
        const centerToAnchor = anchor.clone().sub(courseCenter);
        centerToAnchor.y = 0;
        if (centerToAnchor.lengthSq() < 0.001) {
          const fallbackAhead = (cameraMode === 'car' ? carAhead : pilotAhead).clone().sub(anchor);
          fallbackAhead.y = 0;
          centerToAnchor.copy(fallbackAhead.lengthSq() > 0.001 ? fallbackAhead : new THREE.Vector3(0, 0, 1));
        }
        centerToAnchor.normalize();
        const back = (cameraMode === 'car' ? 9.8 : 8.6) + elevationSpanY * 0.16;
        const lift = (cameraMode === 'car' ? 8.4 : 7.8) + elevationSpanY * 0.76;
        desiredCam.copy(anchor)
          .addScaledVector(centerToAnchor, back * zoom)
          .addScaledVector(worldUp, (lift + pitchLift * (4.4 + elevationSpanY * 0.08)) * zoom);
        desiredTarget.copy(centerTarget);
      } else {
        const radius = (6.2 + elevationSpanY * 0.22) * zoom;
        desiredCam.set(courseCenter.x + Math.sin(manualYaw) * radius, (52 + elevationSpanY * 0.75 + pitchLift * 13) * zoom, courseCenter.z + Math.cos(manualYaw) * radius);
        desiredTarget.copy(courseCenter);
      }
      desiredCam.add(manualPan);
      desiredTarget.add(manualPan);
      const amt = 1 - Math.pow(0.0008, Math.min(dt, 0.08));
      camera.position.lerp(desiredCam, amt);
      lookTarget.lerp(desiredTarget, amt);
      camera.lookAt(lookTarget);
    }

    function updateScene(dt) {
      const sample = sampleAt(progress);
      const ahead = sampleAt(Math.min(1, progress + 0.012)).pos;
      marker.position.copy(sample.pos).add(new THREE.Vector3(0, 0.55, 0));
      const dir = ahead.clone().sub(sample.pos);
      if (dir.length() > 0.001) {
        marker.rotation.y = Math.atan2(dir.x, dir.z);
      }
      const currentMin = timeToMin(sample.meta.time);
      const car = sampleSupport(currentMin);
      carMarker.position.copy(car.pos).add(new THREE.Vector3(0, 0.18, 0));
      const carAhead = supportAtDistance(car.distance + 0.36);
      const carDir = carAhead.clone().sub(car.pos);
      if (carDir.length() > 0.001) {
        carMarker.rotation.y = Math.atan2(carDir.x, carDir.z);
      }
      updateCamera(dt, sample.pos, ahead, sample.meta.km, car.pos, carAhead);
      const ch = activeChapter(sample.meta.km);
      chapterLabels.forEach(item => {
        item.sprite.visible = cameraMode === 'overview' || Math.abs(item.km - sample.meta.km) < 24;
      });
      const carGap = Math.hypot(sample.pos.x - car.pos.x, sample.pos.z - car.pos.z);
      meetLine.visible = carGap < 4.8;
      if (meetLine.visible) {
        meetLine.geometry.setFromPoints([
          sample.pos.clone().add(new THREE.Vector3(0, 0.55, 0)),
          car.pos.clone().add(new THREE.Vector3(0, 0.75, 0)),
        ]);
      }
      kmEl.textContent = sample.meta.km.toFixed(1);
      timeEl.textContent = sample.meta.time;
      altEl.textContent = `${Math.round(sample.meta.e)}m`;
      placeEl.textContent = ch.label;
      captionEl.textContent = chapterCaption(ch, sample.meta.km);
      riderStatusEl.textContent = `選手 ${sample.meta.time} / ${sample.meta.km.toFixed(1)}km`;
      carStatusEl.textContent = `応援車 ${car.status}${meetLine.visible ? ' / 合流圏' : ''}`;
      riskStatusEl.textContent = riskCaption(ch);
      timeline.value = Math.round(progress * 1000);
      const line = profileEl.querySelector('#profile-marker');
      if (line) {
        const x = 12 + progress * 266;
        line.setAttribute('x1', x.toFixed(1));
        line.setAttribute('x2', x.toFixed(1));
      }
      if (decorElevationMarker) {
        const x = 18 + progress * 384;
        decorElevationMarker.setAttribute('cx', x.toFixed(1));
      }
    }

    function animate(now) {
      const dt = Math.min(0.08, (now - lastFrame) / 1000);
      lastFrame = now;
      if (playing) {
        progress += dt * speed;
        if (progress > 1) progress = 0;
      }
      updateScene(dt);
      renderer.render(scene, camera);
      requestAnimationFrame(animate);
    }

    function resize() {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      renderer.setSize(window.innerWidth, window.innerHeight);
    }

    function syncModeButtons() {
      document.querySelectorAll('[data-mode]').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.mode === cameraMode);
      });
    }

    function resetManualCamera() {
      manualZoom = defaultZoom();
      manualYaw = 0;
      manualPitch = 0;
      manualPan.set(0, 0, 0);
    }

    function clamp(value, min, max) {
      return Math.max(min, Math.min(max, value));
    }

    const pointers = new Map();
    let pinchStartDistance = 0;
    let pinchStartZoom = manualZoom;
    let lastTap = 0;
    const upAxis = new THREE.Vector3(0, 1, 0);

    function relayPageScroll(deltaY) {
      if (!Number.isFinite(deltaY) || Math.abs(deltaY) < 0.5) return;
      if (window.parent && window.parent !== window) {
        window.parent.postMessage({ type: 'tdf-3d-scroll', deltaY }, '*');
      }
    }

    function dragModeFor(event) {
      if (event.pointerType === 'mouse') {
        if (event.button === 1) return 'rotate';
        if (event.button === 0) return 'pan';
        return 'none';
      }
      return 'pan';
    }

    function applyPanDelta(dx, dy) {
      const forward = new THREE.Vector3();
      camera.getWorldDirection(forward);
      forward.y = 0;
      if (forward.lengthSq() < 0.001) forward.set(0, 0, -1);
      forward.normalize();
      const right = new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 0);
      right.y = 0;
      if (right.lengthSq() < 0.001) right.crossVectors(forward, upAxis);
      right.normalize();
      const screenUp = new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 1);
      screenUp.y = 0;
      if (screenUp.lengthSq() < 0.001) screenUp.copy(forward).multiplyScalar(-1);
      screenUp.normalize();
      const scale = (cameraMode === 'overview' ? 0.026 : 0.018) * manualZoom;
      manualPan.addScaledVector(right, -dx * scale);
      manualPan.addScaledVector(screenUp, dy * scale);
      if (manualPan.length() > 28) manualPan.setLength(28);
    }

    function pointerDistance() {
      const pts = Array.from(pointers.values());
      if (pts.length < 2) return 0;
      const dx = pts[0].x - pts[1].x;
      const dy = pts[0].y - pts[1].y;
      return Math.hypot(dx, dy);
    }

    function beginPinch() {
      pinchStartDistance = Math.max(1, pointerDistance());
      pinchStartZoom = manualZoom;
    }

    stage.addEventListener('pointerdown', event => {
      const mode = dragModeFor(event);
      if (mode === 'none') return;
      event.preventDefault();
      stage.setPointerCapture(event.pointerId);
      stage.classList.add('dragging');
      pointers.set(event.pointerId, {
        x: event.clientX,
        y: event.clientY,
        mode,
        type: event.pointerType,
        totalX: 0,
        totalY: 0,
        scrolling: false
      });
      const now = performance.now();
      if (pointers.size === 1 && now - lastTap < 280) {
        resetManualCamera();
      }
      lastTap = now;
      if (pointers.size === 2) beginPinch();
    });

    stage.addEventListener('pointermove', event => {
      const point = pointers.get(event.pointerId);
      if (!point) return;
      const dx = event.clientX - point.x;
      const dy = event.clientY - point.y;
      point.x = event.clientX;
      point.y = event.clientY;
      point.totalX += dx;
      point.totalY += dy;
      if (pointers.size === 2) {
        const distance = Math.max(1, pointerDistance());
        manualZoom = clamp(pinchStartZoom * pinchStartDistance / distance, 0.52, 3.6);
      } else if (pointers.size === 1) {
        if (point.mode === 'rotate') {
          manualYaw -= dx * 0.006;
          manualPitch = clamp(manualPitch + dy * 0.004, -0.75, 0.95);
        } else {
          if (point.type === 'touch') {
            const absX = Math.abs(point.totalX);
            const absY = Math.abs(point.totalY);
            if (!point.scrolling && absY > 18 && absY > absX * 1.15) {
              point.scrolling = true;
            }
            if (point.scrolling) {
              relayPageScroll(-dy * 1.25);
              return;
            }
          }
          applyPanDelta(dx, dy);
        }
      }
    });

    function endPointer(event) {
      pointers.delete(event.pointerId);
      if (!pointers.size) stage.classList.remove('dragging');
      if (pointers.size === 2) beginPinch();
    }

    stage.addEventListener('pointerup', endPointer);
    stage.addEventListener('pointercancel', endPointer);
    stage.addEventListener('auxclick', event => event.preventDefault());
    stage.addEventListener('contextmenu', event => event.preventDefault());
    stage.addEventListener('wheel', event => {
      event.preventDefault();
      if (!(event.ctrlKey || event.shiftKey || event.altKey || event.metaKey)) {
        relayPageScroll(event.deltaY);
        return;
      }
      manualZoom = clamp(manualZoom * (1 + event.deltaY * 0.0012), 0.52, 3.6);
    }, { passive: false });

    buildTerrain();
    prepareSupportRoute();
    buildRoute();
    buildSupportRoute();
    buildMarkers();
    buildProfile();
    makeChapterButtons();
    syncModeButtons();
    updateScene(0.016);
    renderer.render(scene, camera);
    loader.classList.add('done');
    requestAnimationFrame(animate);

    playBtn.addEventListener('click', () => {
      playing = !playing;
      playBtn.textContent = playing ? 'Ⅱ' : '▶';
    });
    timeline.addEventListener('input', () => {
      progress = Number(timeline.value) / 1000;
      playing = false;
      playBtn.textContent = '▶';
      updateScene(0.016);
    });
    uiToggle.addEventListener('click', () => {
      document.body.classList.toggle('ui-min');
    });
    function updateFullscreenState() {
      const active = document.fullscreenElement === document.documentElement || document.fullscreenElement === document.body;
      document.body.classList.toggle('is-fullscreen', active);
      fullscreenToggle.setAttribute('aria-label', active ? '全画面表示を解除' : '全画面表示');
      fullscreenToggle.setAttribute('title', active ? '全画面表示を解除' : '全画面表示');
    }
    fullscreenToggle.addEventListener('click', async () => {
      try {
        if (document.fullscreenElement) {
          await document.exitFullscreen();
        } else {
          await document.documentElement.requestFullscreen();
        }
      } catch (error) {
        console.warn('Fullscreen request failed', error);
      }
      updateFullscreenState();
    });
    document.addEventListener('fullscreenchange', updateFullscreenState);
    document.querySelectorAll('[data-mode]').forEach(btn => {
      btn.addEventListener('click', () => {
        cameraMode = btn.dataset.mode;
        syncModeButtons();
      });
    });
    window.addEventListener('resize', resize);
  </script>
</body>
</html>
"""
    template = template.replace("{{", "{").replace("}}", "}")
    return (
        template
        .replace("__THREE_MODULE_DATA_URL__", json.dumps(three_data_url))
        .replace("__MAP_TEXTURE_DATA_URL__", json.dumps(overview_map_data_url))
        .replace("__ROUTE_DATA__", route_data)
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    _, points = load_points()
    payload = make_route_payload(points)
    HTML_OUT.write_text(build_html(payload), encoding="utf-8")


if __name__ == "__main__":
    main()
