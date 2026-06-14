from __future__ import annotations

import json
import math
import time
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
TILES = WORK / "osm_tiles"
ROUTE_JSON = WORK / "ridewithgps_route_53852010.json"

MOVES = [
    {
        "number": "-01",
        "title": "Move -01: 原ノ町駅 → ギークハウス小高",
        "start": (140.97035, 37.63879),
        "end": (140.99469, 37.56347),
        "start_label": "原ノ町",
        "end_label": "GH小高",
    },
    {
        "number": "00",
        "title": "Move 00: ギークハウス小高 → 天神岬スポーツ公園",
        "start": (140.99469, 37.56347),
        "end": (141.01052, 37.26930),
        "start_label": "GH小高",
        "end_label": "会場",
    },
    {
        "number": "01",
        "title": "Move 01: 楢葉スタートエリア → SP1 富岡",
        "start": (141.01052, 37.26930),
        "end": (141.01465, 37.34812),
        "start_label": "SP0",
        "end_label": "SP1",
    },
    {
        "number": "02",
        "title": "Move 02: SP1 富岡 → SP2 南相馬市馬事公苑",
        "start": (141.01465, 37.34812),
        "end": (140.93271, 37.59276),
        "start_label": "SP1",
        "end_label": "SP2",
    },
    {
        "number": "03",
        "title": "Move 03: SP2 南相馬市馬事公苑 → SP3 楢葉終盤",
        "start": (140.93271, 37.59276),
        "end": (141.01055, 37.26924),
        "start_label": "SP2",
        "end_label": "SP3",
    },
]


MOVE_TAG_PINS = {
    "-01": [
        {
            "coord": (140.9593573, 37.6433119),
            "code": "GS",
            "label": "原ノ町駅周辺GS",
            "color": (202, 86, 36),
            "side": "right",
        },
        {
            "coord": (141.0025427, 37.5632798),
            "code": "GS",
            "label": "小高・国道6号GS",
            "color": (202, 86, 36),
            "side": "right",
        },
    ],
    "00": [
        {
            "coord": (140.9908016, 37.5658225),
            "code": "CV",
            "label": "小高コンビニ",
            "color": (7, 21, 45),
            "side": "left",
        },
        {
            "coord": (140.9859551, 37.5646812),
            "code": "SM",
            "label": "小高スーパー",
            "color": (37, 130, 99),
            "side": "left",
        },
        {
            "coord": (140.9933694, 37.4960235),
            "code": "CV",
            "label": "浪江コンビニ",
            "color": (7, 21, 45),
            "side": "left",
        },
        {
            "coord": (140.9916477, 37.2826133),
            "code": "CV",
            "label": "楢葉コンビニ",
            "color": (7, 21, 45),
            "side": "left",
        },
    ],
    "02": [
        {
            "coord": (140.9448300, 37.6244360),
            "code": "CV",
            "label": "南相馬IC周辺",
            "color": (7, 21, 45),
            "side": "right",
        },
    ],
    "03": [
        {
            "coord": (140.9448300, 37.6244360),
            "code": "CV",
            "label": "南相馬IC周辺",
            "color": (7, 21, 45),
            "side": "right",
        },
        {
            "coord": (140.9916477, 37.2826133),
            "code": "CV",
            "label": "楢葉コンビニ",
            "color": (7, 21, 45),
            "side": "left",
        },
    ],
}


def urlopen_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "SwingbyGroundService/1.0"})
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.loads(res.read().decode("utf-8"))


def fetch_osrm_route(move: dict) -> list[tuple[float, float]]:
    start_lon, start_lat = move["start"]
    end_lon, end_lat = move["end"]
    cache = WORK / f"osrm_move_{move['number']}.geojson"
    if cache.exists():
        data = json.loads(cache.read_text(encoding="utf-8"))
    else:
        url = (
            "https://router.project-osrm.org/route/v1/driving/"
            f"{start_lon},{start_lat};{end_lon},{end_lat}"
            "?overview=full&geometries=geojson&alternatives=false&steps=false"
        )
        data = urlopen_json(url)
        cache.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        time.sleep(0.4)

    routes = data.get("routes") or []
    if not routes:
        return [move["start"], move["end"]]
    return [tuple(point) for point in routes[0]["geometry"]["coordinates"]]


def lonlat_to_tile(lon: float, lat: float, zoom: int) -> tuple[float, float]:
    lat_rad = math.radians(lat)
    n = 2.0**zoom
    x = (lon + 180.0) / 360.0 * n
    y = (1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n
    return x, y


def choose_zoom(
    coords: list[tuple[float, float]],
    width: int,
    height: int,
    width_ratio: float = 0.72,
    height_ratio: float = 0.64,
) -> int:
    for zoom in range(13, 7, -1):
        xs, ys = zip(*(lonlat_to_tile(lon, lat, zoom) for lon, lat in coords))
        route_w = (max(xs) - min(xs)) * 256
        route_h = (max(ys) - min(ys)) * 256
        if route_w <= width * width_ratio and route_h <= height * height_ratio:
            return zoom
    return 8


def fetch_tile(zoom: int, x: int, y: int) -> Image.Image:
    path = TILES / str(zoom) / str(x) / f"{y}.png"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        url = f"https://tile.openstreetmap.org/{zoom}/{x}/{y}.png"
        req = urllib.request.Request(url, headers={"User-Agent": "SwingbyGroundService/1.0"})
        with urllib.request.urlopen(req, timeout=30) as res:
            path.write_bytes(res.read())
        time.sleep(0.12)
    return Image.open(path).convert("RGB")


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/YuGothB.ttc" if bold else "C:/Windows/Fonts/YuGothM.ttc",
        "C:/Windows/Fonts/meiryob.ttc" if bold else "C:/Windows/Fonts/meiryo.ttc",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def draw_marker(draw: ImageDraw.ImageDraw, xy: tuple[float, float], label: str, fill: tuple[int, int, int]) -> None:
    x, y = xy
    r = 17
    draw.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline="white", width=4)
    draw.text((x, y - 1), label, font=font(13, True), fill="white", anchor="mm")


def draw_callout_marker(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    code: str,
    label: str,
    fill: tuple[int, int, int],
    side: str = "right",
) -> None:
    x, y = xy
    r = 18
    draw.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline="white", width=4)
    draw.text((x, y - 1), code, font=font(12, True), fill="white", anchor="mm")

    label_font = font(13, True)
    text_bbox = draw.textbbox((0, 0), label, font=label_font)
    text_w = text_bbox[2] - text_bbox[0]
    text_h = text_bbox[3] - text_bbox[1]
    pad_x, pad_y = 8, 5
    if side == "left":
        box = (x - r - text_w - pad_x * 2 - 8, y - text_h / 2 - pad_y, x - r - 8, y + text_h / 2 + pad_y)
    else:
        box = (x + r + 8, y - text_h / 2 - pad_y, x + r + text_w + pad_x * 2 + 8, y + text_h / 2 + pad_y)
    draw.rounded_rectangle(box, radius=8, fill=(255, 255, 255, 232), outline=(210, 218, 226, 240), width=1)
    draw.text((box[0] + pad_x, y), label, font=label_font, fill=(39, 46, 56), anchor="lm")


def draw_tag_pin(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    code: str,
    label: str,
    fill: tuple[int, int, int],
    side: str = "right",
) -> None:
    x, y = xy
    r = 14
    draw.rounded_rectangle((x - r, y - r, x + r, y + r), radius=7, fill=fill, outline="white", width=3)
    draw.text((x, y - 1), code, font=font(9, True), fill="white", anchor="mm")

    label_font = font(12, True)
    text_bbox = draw.textbbox((0, 0), label, font=label_font)
    text_w = text_bbox[2] - text_bbox[0]
    text_h = text_bbox[3] - text_bbox[1]
    pad_x, pad_y = 7, 4
    if side == "left":
        box = (x - r - text_w - pad_x * 2 - 7, y - text_h / 2 - pad_y, x - r - 7, y + text_h / 2 + pad_y)
    else:
        box = (x + r + 7, y - text_h / 2 - pad_y, x + r + text_w + pad_x * 2 + 7, y + text_h / 2 + pad_y)
    draw.rounded_rectangle(box, radius=7, fill=(255, 255, 255, 232), outline=(210, 218, 226, 240), width=1)
    draw.text((box[0] + pad_x, y), label, font=label_font, fill=(39, 46, 56), anchor="lm")


def draw_route(draw: ImageDraw.ImageDraw, points: list[tuple[float, float]], color: tuple[int, int, int, int], width: int) -> None:
    if len(points) < 2:
        return
    draw.line(points, fill=(255, 255, 255, 232), width=width + 5, joint="curve")
    draw.line(points, fill=color, width=width, joint="curve")


def draw_fitted_title(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, max_width: int) -> None:
    for size in (21, 19, 17, 15):
        title_font = font(size, True)
        bbox = draw.textbbox((0, 0), text, font=title_font)
        if bbox[2] - bbox[0] <= max_width:
            draw.text(xy, text, font=title_font, fill=(23, 25, 29))
            return
    title_font = font(15, True)
    clipped = text
    while clipped and draw.textbbox((0, 0), clipped + "...", font=title_font)[2] > max_width:
        clipped = clipped[:-1]
    draw.text(xy, clipped + "...", font=title_font, fill=(23, 25, 29))


def load_rider_route() -> list[tuple[float, float]]:
    data = json.loads(ROUTE_JSON.read_text(encoding="utf-8-sig"))
    return [(float(point["x"]), float(point["y"])) for point in data["track_points"]]


def render_overview_map() -> Path:
    width, height = 720, 1080
    rider_coords = load_rider_route()
    support_segments = [(move, fetch_osrm_route(move)) for move in MOVES]
    all_support_coords = [point for _, coords in support_segments for point in coords]
    coords_for_bounds = rider_coords + all_support_coords
    zoom = choose_zoom(coords_for_bounds, width, height, 0.72, 0.72)

    tile_coords = [lonlat_to_tile(lon, lat, zoom) for lon, lat in coords_for_bounds]
    min_x, max_x = min(x for x, _ in tile_coords), max(x for x, _ in tile_coords)
    min_y, max_y = min(y for _, y in tile_coords), max(y for _, y in tile_coords)
    center_x = (min_x + max_x) / 2
    center_y = (min_y + max_y) / 2
    left_px = center_x * 256 - width / 2
    top_px = center_y * 256 - height / 2

    x0, x1 = math.floor(left_px / 256), math.floor((left_px + width) / 256)
    y0, y1 = math.floor(top_px / 256), math.floor((top_px + height) / 256)
    canvas = Image.new("RGB", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256), "#eef2f5")

    for tx in range(x0, x1 + 1):
        for ty in range(y0, y1 + 1):
            canvas.paste(fetch_tile(zoom, tx, ty), ((tx - x0) * 256, (ty - y0) * 256))

    crop_left = int(left_px - x0 * 256)
    crop_top = int(top_px - y0 * 256)
    img = canvas.crop((crop_left, crop_top, crop_left + width, crop_top + height)).convert("RGBA")
    draw = ImageDraw.Draw(img)

    def to_px(lon: float, lat: float) -> tuple[float, float]:
        tx, ty = lonlat_to_tile(lon, lat, zoom)
        return tx * 256 - left_px, ty * 256 - top_px

    rider_px = [to_px(lon, lat) for lon, lat in rider_coords]
    draw_route(draw, rider_px, (20, 127, 150, 245), 6)

    pre_move_numbers = {"-01", "00"}
    for move, coords in support_segments:
        route_px = [to_px(lon, lat) for lon, lat in coords]
        if move["number"] in pre_move_numbers:
            draw_route(draw, route_px, (120, 132, 148, 230), 5)
        else:
            draw_route(draw, route_px, (210, 138, 23, 244), 6)

    markers = [
        ("-01", "原ノ町駅", MOVES[0]["start"], (120, 132, 148), "right"),
        ("00", "GH小高", MOVES[0]["end"], (120, 132, 148), "right"),
        ("SP0", "天神岬", MOVES[1]["end"], (83, 105, 182), "right"),
        ("SP1", "富岡", MOVES[2]["end"], (20, 127, 150), "right"),
        ("SP2", "南相馬", MOVES[3]["end"], (37, 130, 99), "left"),
        ("SP3", "楢葉終盤", MOVES[4]["end"], (180, 64, 59), "left"),
    ]
    for code, label, coord, color, side in markers:
        draw_callout_marker(draw, to_px(*coord), code, label, color, side)

    overlay = Image.new("RGBA", (width, 112), (255, 255, 255, 230))
    img.alpha_composite(overlay, (0, 0))
    draw.text((20, 18), "Ground Service 全体ルート", font=font(23, True), fill=(23, 25, 29))
    draw.text((20, 50), "選手コース、前泊移動、当日車両移動を実地図上に重ねた概観", font=font(14), fill=(79, 89, 101))
    legend = [("パイロットコース", (20, 127, 150)), ("車両移動", (210, 138, 23)), ("前泊移動", (120, 132, 148))]
    legend_x = 20
    legend_y = 84
    legend_font = font(12, True)
    for label, color in legend:
        draw.rounded_rectangle((legend_x, legend_y + 4, legend_x + 28, legend_y + 11), radius=4, fill=color)
        draw.text((legend_x + 38, legend_y + 7), label, font=legend_font, fill=(39, 46, 56), anchor="lm")
        text_bbox = draw.textbbox((0, 0), label, font=legend_font)
        legend_x += 38 + (text_bbox[2] - text_bbox[0]) + 24

    draw.rectangle((width - 304, height - 34, width - 12, height - 10), fill=(255, 255, 255, 218))
    draw.text((width - 294, height - 29), "© OpenStreetMap contributors / Route: OSRM", font=font(11), fill=(79, 89, 101))

    out = WORK / "ground_service_overview_map.png"
    img.convert("RGB").save(out, "PNG", optimize=True)
    return out


def render_map(move: dict) -> Path:
    width, height = 720, 960
    coords = fetch_osrm_route(move)
    tag_pins = MOVE_TAG_PINS.get(move["number"], [])
    coords_for_bounds = coords + [move["start"], move["end"]] + [pin["coord"] for pin in tag_pins]
    zoom = choose_zoom(coords_for_bounds, width, height, 0.72, 0.74)
    tile_coords = [lonlat_to_tile(lon, lat, zoom) for lon, lat in coords_for_bounds]
    min_x, max_x = min(x for x, _ in tile_coords), max(x for x, _ in tile_coords)
    min_y, max_y = min(y for _, y in tile_coords), max(y for _, y in tile_coords)
    center_x = (min_x + max_x) / 2
    center_y = (min_y + max_y) / 2
    left_px = center_x * 256 - width / 2
    top_px = center_y * 256 - height / 2

    x0, x1 = math.floor(left_px / 256), math.floor((left_px + width) / 256)
    y0, y1 = math.floor(top_px / 256), math.floor((top_px + height) / 256)
    canvas = Image.new("RGB", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256), "#eef2f5")

    for tx in range(x0, x1 + 1):
        for ty in range(y0, y1 + 1):
            canvas.paste(fetch_tile(zoom, tx, ty), ((tx - x0) * 256, (ty - y0) * 256))

    crop_left = int(left_px - x0 * 256)
    crop_top = int(top_px - y0 * 256)
    img = canvas.crop((crop_left, crop_top, crop_left + width, crop_top + height)).convert("RGBA")
    draw = ImageDraw.Draw(img)

    def to_px(lon: float, lat: float) -> tuple[float, float]:
        tx, ty = lonlat_to_tile(lon, lat, zoom)
        return tx * 256 - left_px, ty * 256 - top_px

    route_px = [to_px(lon, lat) for lon, lat in coords]
    if len(route_px) > 1:
        draw.line(route_px, fill=(255, 255, 255, 230), width=12, joint="curve")
        draw.line(route_px, fill=(210, 138, 23, 245), width=7, joint="curve")

    for pin in tag_pins:
        draw_tag_pin(
            draw,
            to_px(*pin["coord"]),
            pin["code"],
            pin["label"],
            pin["color"],
            pin.get("side", "right"),
        )

    draw_marker(draw, to_px(*move["start"]), move["start_label"], (20, 127, 150))
    draw_marker(draw, to_px(*move["end"]), move["end_label"], (180, 64, 59))

    overlay = Image.new("RGBA", (width, 70), (255, 255, 255, 224))
    img.alpha_composite(overlay, (0, 0))
    draw_fitted_title(draw, (20, 17), move["title"], width - 40)
    draw.text((20, 47), f"OpenStreetMap + OSRM road route / zoom {zoom}", font=font(13), fill=(79, 89, 101))
    if tag_pins:
        draw.rounded_rectangle((20, 76, 346, 105), radius=9, fill=(255, 255, 255, 224), outline=(210, 218, 226, 220))
        legend_x = 32
        for code, label, color in [("GS", "給油", (202, 86, 36)), ("CV", "コンビニ", (7, 21, 45)), ("SM", "スーパー", (37, 130, 99))]:
            if any(pin["code"] == code for pin in tag_pins):
                draw.rounded_rectangle((legend_x, 83, legend_x + 24, 101), radius=5, fill=color)
                draw.text((legend_x + 12, 92), code, font=font(8, True), fill="white", anchor="mm")
                draw.text((legend_x + 31, 92), label, font=font(11, True), fill=(39, 46, 56), anchor="lm")
                text_bbox = draw.textbbox((0, 0), label, font=font(11, True))
                legend_x += 31 + (text_bbox[2] - text_bbox[0]) + 16
    draw.rectangle((width - 304, height - 34, width - 12, height - 10), fill=(255, 255, 255, 218))
    draw.text((width - 294, height - 29), "© OpenStreetMap contributors / Route: OSRM", font=font(11), fill=(79, 89, 101))

    out = WORK / f"phase_map_move_{move['number']}.png"
    img.convert("RGB").save(out, "PNG", optimize=True)
    return out


def main() -> None:
    print(render_overview_map())
    for move in MOVES:
        print(render_map(move))


if __name__ == "__main__":
    main()
