import csv
import html
import json
from datetime import datetime, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
OUT = ROOT / "outputs"
ROUTE_JSON = WORK / "ridewithgps_route_53852010.json"


def load_route():
    data = json.loads(ROUTE_JSON.read_text(encoding="utf-8-sig"))
    points = data["track_points"]
    return data, points


def nearest_by_km(points, km):
    target = km * 1000.0
    return min(points, key=lambda p: abs(p.get("d", 0.0) - target))


def slice_coords(points, start_km, end_km):
    start_m = start_km * 1000.0
    end_m = end_km * 1000.0
    coords = [
        [p["x"], p["y"], p.get("e", 0)]
        for p in points
        if start_m <= p.get("d", 0.0) <= end_m
    ]
    if not coords:
        coords = [
            [nearest_by_km(points, start_km)["x"], nearest_by_km(points, start_km)["y"]],
            [nearest_by_km(points, end_km)["x"], nearest_by_km(points, end_km)["y"]],
        ]
    return coords


def hhmm(dt):
    return dt.strftime("%H:%M")


def time_from_speed(start, km, speed_kmh):
    return start + timedelta(hours=km / speed_kmh)


def front_loaded_time(start, km, finish):
    # 45 km/h to km60, then whatever speed is needed to hit the official 08:55 finish.
    route_km = 136.679
    split_km = 60.0
    early_speed = 45.0
    split_time = start + timedelta(hours=split_km / early_speed)
    late_speed = (route_km - split_km) / ((finish - split_time).total_seconds() / 3600)
    if km <= split_km:
        return start + timedelta(hours=km / early_speed)
    return split_time + timedelta(hours=(km - split_km) / late_speed)


def maps_dir(origin_lat, origin_lon, dest_lat, dest_lon, waypoints=None):
    base = (
        "https://www.google.com/maps/dir/?api=1"
        f"&origin={origin_lat:.6f},{origin_lon:.6f}"
        f"&destination={dest_lat:.6f},{dest_lon:.6f}"
        "&travelmode=driving"
    )
    if waypoints:
        encoded = "%7C".join(f"{lat:.6f},{lon:.6f}" for lat, lon in waypoints)
        base += f"&waypoints={encoded}"
    return base


def kml_escape(value):
    return html.escape(str(value), quote=True)


def line_kml(name, coords, props, style_id):
    coord_chunks = []
    for coord in coords:
        lon, lat = coord[:2]
        ele = coord[2] if len(coord) > 2 else 0
        coord_chunks.append(f"{lon},{lat},{ele}")
    coord_text = " ".join(coord_chunks)
    desc = "<br/>".join(f"{kml_escape(k)}: {kml_escape(v)}" for k, v in props.items())
    return f"""
    <Placemark>
      <name>{kml_escape(name)}</name>
      <styleUrl>#{style_id}</styleUrl>
      <description><![CDATA[{desc}]]></description>
      <LineString><tessellate>1</tessellate><coordinates>{coord_text}</coordinates></LineString>
    </Placemark>"""


def point_kml(feature, style_id="pointStyle"):
    lon, lat = feature["geometry"]["coordinates"][:2]
    props = feature["properties"]
    desc = "<br/>".join(f"{kml_escape(k)}: {kml_escape(v)}" for k, v in props.items())
    return f"""
    <Placemark>
      <name>{kml_escape(props.get("name", feature.get("id", "point")))}</name>
      <styleUrl>#{style_id}</styleUrl>
      <description><![CDATA[{desc}]]></description>
      <Point><coordinates>{lon},{lat},0</coordinates></Point>
    </Placemark>"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data, points = load_route()

    checkpoints = [
        ("START", "天神岬スポーツ公園 / 北田天満宮付近", 0.0),
        ("SP1", "富岡総合スポーツセンター付近", 11.0),
        ("S_CURVE_11_4", "国道6号接続前S字コーナー", 11.4),
        ("DENSHOKAN", "東日本大震災・原子力災害伝承館付近", 25.0),
        ("TURN_35_7", "右折直後上りポイント", 35.7),
        ("UNDERPASS_41_9", "国道6号アンダーパス", 41.9),
        ("SP2", "南相馬市馬事公苑付近", 57.0),
        ("R114", "114号合流関門", 70.0),
        ("AZERIA", "葛尾村復興交流館あぜりあ付近", 89.0),
        ("MIYAKOJI", "都路関門", 99.5),
        ("YAMANOKU_LINE", "県道35号山麓線入口推定", 117.0),
        ("OKUMA_TOWN", "大熊町役場関門", 121.0),
        ("NARAHA_KAMISHIGEOKA", "楢葉上繁岡関門", 130.4),
        ("SP3_TOHOKU_DENSHI", "東北電子楢葉工場付近", 134.0),
        ("AOZORA", "あおぞらこども園駐車場付近", 135.57),
        ("FINISH", "天神岬スポーツ公園フィニッシュ", 136.679),
    ]

    point_features = []
    for code, name, km in checkpoints:
        p = nearest_by_km(points, km)
        point_features.append({
            "type": "Feature",
            "id": code,
            "properties": {
                "name": name,
                "code": code,
                "route_km": round(p["d"] / 1000, 3),
                "elevation_m": p.get("e"),
                "source": "Ride with GPS route 53852010, nearest track point",
            },
            "geometry": {"type": "Point", "coordinates": [p["x"], p["y"]]},
        })

    extra_points = [
        ("P_AOZORA_GSI", "あおぞらこども園駐車場 住所検索点", 37.273209, 140.999359, "楢葉町公式応援ページ掲載。GSI住所検索は字レベル近似。"),
        ("P_TOHOKU_DENSHI_GSI", "東北電子楢葉工場 住所検索点", 37.284531, 140.993179, "楢葉町公式応援場所/駐車場。ただし駐車すると10:55頃まで出庫不可との公式注意あり。GSI住所検索は字レベル近似。"),
        ("OSM_BAJIKOEN", "南相馬市馬事公苑 OSM点", 37.5914095, 140.9315957, "OSM node 3698210530。ルートkm57から約160m。"),
        ("OSM_KITADA_TENMANGU", "北田天満宮 OSM点", 37.2676894, 141.0119821, "OSM place_of_worship。フィニッシュ近傍。"),
        ("OSM_TENJINMISAKI", "天神岬スポーツ公園 OSM点", 37.2672453, 141.0135195, "OSM park。公式スタート/フィニッシュ会場。"),
        ("IC_TOMIOKA", "常磐富岡IC", 37.3727753, 140.9664909, "Nominatim motorway_junction"),
        ("IC_MINAMISOMA", "南相馬IC", 37.6607281, 140.9205222, "Nominatim motorway_junction"),
        ("IC_HIRONO", "広野IC", 37.2355164, 140.9820889, "Nominatim motorway_junction"),
    ]
    for code, name, lat, lon, note in extra_points:
        point_features.append({
            "type": "Feature",
            "id": code,
            "properties": {"name": name, "code": code, "note": note, "source": "OSM/Nominatim or GSI address search"},
            "geometry": {"type": "Point", "coordinates": [lon, lat]},
        })

    regulation_segments = [
        ("REG_00_11", "天神岬スポーツ公園〜富岡町総合スポーツセンター関門", 0.0, 11.0, "05:15", "06:40", "全面通行止め"),
        ("REG_11_25", "富岡町総合スポーツセンター関門〜伝承館関門", 11.0, 25.0, "05:30", "07:10", "全面通行止め"),
        ("REG_25_57", "伝承館関門〜馬事公苑関門", 25.0, 57.0, "05:40", "08:30", "全面通行止め"),
        ("REG_57_70", "馬事公苑関門〜114号合流関門", 57.0, 70.0, "06:40", "08:40", "全面通行止め"),
        ("REG_70_89", "114号合流関門〜あぜりあ関門", 70.0, 89.0, "06:55", "09:30", "全面通行止め"),
        ("REG_89_99_5", "あぜりあ関門〜都路関門", 89.0, 99.5, "07:20", "09:40", "全面通行止め"),
        ("REG_99_5_117", "都路関門〜県道35号山麓線入口", 99.5, 117.0, "07:30", "10:40", "全面通行止め"),
        ("REG_117_130_4", "県道35号山麓線入口〜楢葉上繁岡関門", 117.0, 130.4, "08:00", "11:20", "全面通行止め"),
        ("REG_130_4_FINISH", "楢葉上繁岡関門〜天神岬スポーツ公園", 130.4, 136.679, "08:20", "10:55", "全面通行止め"),
    ]
    reg_features = []
    for code, name, start_km, end_km, start_time, end_time, closure in regulation_segments:
        reg_features.append({
            "type": "Feature",
            "id": code,
            "properties": {
                "name": name,
                "code": code,
                "start_km": start_km,
                "end_km": end_km,
                "regulation_start": start_time,
                "regulation_end": end_time,
                "closure_type": closure,
                "confidence": "official PDF times; geometry sliced from official Ride with GPS course by distance",
            },
            "geometry": {"type": "LineString", "coordinates": slice_coords(points, start_km, end_km)},
        })

    route_feature = {
        "type": "Feature",
        "id": "GF140_ROUTE",
        "properties": {
            "name": data["name"],
            "distance_m": data["distance"],
            "elevation_gain_m": data["elevation_gain"],
            "source": "https://ridewithgps.com/routes/53852010.json",
        },
        "geometry": {"type": "LineString", "coordinates": [[p["x"], p["y"], p.get("e", 0)] for p in points]},
    }

    geojson = {
        "type": "FeatureCollection",
        "name": "tour_de_fukushima_2026_rt1_support",
        "features": [route_feature] + reg_features + point_features,
    }
    (OUT / "tour_de_fukushima_2026_rt1_support.geojson").write_text(
        json.dumps(geojson, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    kml = f"""<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <name>Tour de Fukushima 2026 RT1 Support Plan</name>
    <Style id="routeStyle"><LineStyle><color>ff555555</color><width>3</width></LineStyle></Style>
    <Style id="regStyle"><LineStyle><color>ff0000cc</color><width>5</width></LineStyle></Style>
    <Style id="pointStyle"><IconStyle><scale>1.0</scale><Icon><href>http://maps.google.com/mapfiles/kml/paddle/wht-circle.png</href></Icon></IconStyle></Style>
    {line_kml(data["name"], route_feature["geometry"]["coordinates"], route_feature["properties"], "routeStyle")}
    {''.join(line_kml(f["properties"]["name"], f["geometry"]["coordinates"], f["properties"], "regStyle") for f in reg_features)}
    {''.join(point_kml(f) for f in point_features)}
  </Document>
</kml>
"""
    (OUT / "tour_de_fukushima_2026_rt1_support.kml").write_text(kml, encoding="utf-8")

    start = datetime(2026, 6, 14, 5, 45)
    finish = datetime(2026, 6, 14, 8, 55)
    official_avg = 136.679 / ((finish - start).total_seconds() / 3600)
    model_rows = []
    model_kms = [
        ("SP1", "富岡総合スポーツセンター付近", 11.0, "05:58-06:02"),
        ("伝承館", "伝承館付近", 25.0, "06:17-06:25"),
        ("SP2", "南相馬市馬事公苑付近", 57.0, "06:58-07:08"),
        ("114号", "114号合流", 70.0, "07:17-07:27"),
        ("あぜりあ", "葛尾あぜりあ付近", 89.0, "07:42-07:55"),
        ("都路", "都路関門", 99.5, "07:58-08:12"),
        ("楢葉上繁岡", "楢葉上繁岡関門", 130.4, "08:42-08:52"),
        ("SP3", "東北電子楢葉工場付近", 134.0, "08:47-08:57"),
        ("FINISH", "天神岬スポーツ公園", 136.679, "08:55前後"),
    ]
    for code, name, km, adopted in model_kms:
        p = nearest_by_km(points, km)
        model_rows.append({
            "code": code,
            "name": name,
            "route_km": round(p["d"] / 1000, 3),
            "lat": round(p["y"], 6),
            "lon": round(p["x"], 6),
            "constant_official_finish_model": hhmm(time_from_speed(start, p["d"] / 1000, official_avg)),
            "front_loaded_45kmh_to_km60_model": hhmm(front_loaded_time(start, p["d"] / 1000, finish)),
            "current_plan_window": adopted,
        })
    with (OUT / "tour_de_fukushima_2026_top_pass_model.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(model_rows[0].keys()))
        writer.writeheader()
        writer.writerows(model_rows)

    links = {
        "SP0_to_SP1": maps_dir(37.273209, 140.999359, 37.348120, 141.014650),
        "SP1_to_SP2_via_Joban": maps_dir(
            37.348120, 141.014650, 37.591410, 140.931596,
            waypoints=[(37.3727753, 140.9664909), (37.6607281, 140.9205222)],
        ),
        "SP2_to_Aozora_via_MinamisomaIC": maps_dir(
            37.591410, 140.931596, 37.273209, 140.999359,
            waypoints=[(37.6607281, 140.9205222)],
        ),
        "SP2_to_TohokuDenshi_via_MinamisomaIC": maps_dir(
            37.591410, 140.931596, 37.284531, 140.993179,
            waypoints=[(37.6607281, 140.9205222)],
        ),
    }

    report = f"""# Tour de Fukushima 2026 RT1検証メモ

作成日: 2026-06-11

## 結論

RT1は「4回応援を狙えるが、SP1→SP2とSP2→楢葉の余裕が小さい」案です。現時点で一番堅い観戦・駐車根拠は楢葉町公式のSP3周辺です。SP1とSP2は、公式に確認できる「規制外・公共駐車場・出庫制限なし」の候補がまだ弱く、最終確定前にGoogle Maps現地ピンと現地ルール確認が必要です。

## 公式確認事項

- GF140は天神岬スポーツ公園を05:45スタート、08:55フィニッシュ予想。
- 公式コースはRide with GPS route `53852010`。JSON距離は136.679km、獲得標高は2342m。
- 公式交通規制図では、6月14日はコース区間が時差式に全面通行止め。最後尾通過後に順次解除。
- 楢葉町公式は、浜街道側を05:15-06:30頃、県道244号・35号山麓線側を08:15-10:55頃の全面通行止めとしている。
- 富岡町公式は、往路を05:40-07:00頃、復路県道35号線を07:50-11:20頃としている。

## RT1地点

| ID | 地点 | 公式ルート座標 | 通過/接触目安 | 判定 |
|---|---|---:|---|---|
| SP0 | 楢葉側・出走前 | 37.269300, 141.010520 | 04:40-04:55 | 車は会場深部に入れず、05:05離脱前提 |
| SP1 | 富岡総合スポーツセンター付近 | 37.348120, 141.014650 | 05:58-06:02 | 駐車候補未確定。見たら即撤収 |
| SP2 | 南相馬市馬事公苑付近 | 37.592760, 140.932710 | 06:58-07:08 | 移動余裕が最小。駐車候補未確定 |
| SP3 | 東北電子楢葉工場〜あおぞらこども園 | 37.285付近〜37.273付近 | 08:45-08:55 | 公式応援場所あり。あおぞら側が安定 |

## 駐車候補評価

| 地点 | 候補 | 評価 |
|---|---|---|
| SP0 | 天神岬スポーツ公園 | 事前申込制/締切済、規制内。支援車の離脱地点には不向き |
| SP0 | 楢葉町総合グラウンド、岩沢海水浴場 | 公式スケジュール上の無料駐車場。ただし参加者向け扱いのため、支援者利用可否は要確認 |
| SP1 | 富岡総合スポーツセンター周辺 | 公式の応援者駐車場を確認できず。スポーツセンターやコース近接駐車は避ける |
| SP2 | 馬事公苑周辺 | OSM上でも直近の公共駐車場を確認できず。MF80スタート地でもあり、車で突っ込むのは不可 |
| SP3 | 東北電子楢葉工場 | 楢葉町公式の応援場所/駐車場。ただし駐車すると10:55頃まで出庫不可 |
| SP3 | あおぞらこども園駐車場 | 楢葉町公式の応援者駐車場。東北電子より離脱面で優先候補 |

## 車移動時間

Google Mapsの実交通値はこの環境では直接取得できなかったため、OSRM道路網で無渋滞下限を確認しました。

| 区間 | OSRM目安 | 運用上の見込み |
|---|---:|---|
| SP0候補地 → SP1 | 約9分 | 駐車/徒歩込み15-20分 |
| SP1 → 常磐富岡IC → 南相馬IC → SP2 | 分解合計 約54分、通し経由では約80分 | 実運用は60分前後を見たい |
| SP2 → 南相馬IC → 楢葉側 | 約71-73分 | 07:10離脱なら08:20前後でかなり薄い |
| SP2 → 楢葉側 直接 | 約45-47分 | 規制/コース近接のため採用不可寄り |

Google Maps再確認リンク:

- [SP0候補地→SP1]({links["SP0_to_SP1"]})
- [SP1→SP2 常磐道経由]({links["SP1_to_SP2_via_Joban"]})
- [SP2→あおぞらこども園 南相馬IC経由]({links["SP2_to_Aozora_via_MinamisomaIC"]})
- [SP2→東北電子 南相馬IC経由]({links["SP2_to_TohokuDenshi_via_MinamisomaIC"]})

## 通過時刻モデル

公式フィニッシュ予想08:55に合わせた一定速モデルと、前半60kmを45km/hで入る前半高速モデルを併用しました。SP2は07:01-07:04中心、SP3は08:51前後が中心です。現在のSP2窓06:58-07:08は妥当ですが、支援車到着もほぼ同じ時刻になるため、SP1撤収が06:02を超えると危険です。

詳細CSV: `tour_de_fukushima_2026_top_pass_model.csv`

## 5回応援可能性

5回応援は現時点では非推奨です。

- 富岡→伝承館は選手側の時間差が約18-20分しかなく、車側は規制区間を避ける必要がある。
- 馬事公苑→葛尾/都路は規制時間帯と正面衝突する。
- SP3通過後にフィニッシュを別カウントする案は、東北電子付近からフィニッシュまでの残り時間が数分しかなく徒歩移動が間に合いにくい。

## 当日運用の修正提案

- JD2は「06:05までにSP1離脱できない場合、SP2を捨てる」に前倒しした方が安全。
- JD3は「SP2到着が07:00を超える場合、見られれば見るが、07:12撤収を絶対上限」にする。
- JD4は「07:12を超えたら、楢葉はあおぞらこども園固定」にする。
- SP3は東北電子に駐車しない。出庫不能リスクが明記されているため、あおぞらこども園側を第一候補にする。

## 出力ファイル

- `tour_de_fukushima_2026_rt1_support.geojson`: 公式ルート、規制区間、RT1地点、主要IC。
- `tour_de_fukushima_2026_rt1_support.kml`: Google Earth / My Maps読み込み用。
- `tour_de_fukushima_2026_top_pass_model.csv`: トップ通過時刻モデル。

## 主な参照元

- 公式コース紹介: https://fukushima-cycle-series.jp/event5cp/394/
- 公式タイムスケジュール: https://fukushima-cycle-series.jp/event5cp/395/
- 参加者ガイド: https://fukushima-cycle-series.jp/event5cp/397/
- 公式交通規制: https://fukushima-cycle-series.jp/event5cp/1654/
- 交通規制全体PDF: https://www.fipo.or.jp/lore/lore_cms/wp-content/uploads/2026/05/260428%E3%83%84%E3%83%BC%E3%83%AB%E3%83%89%E3%81%B5%E3%81%8F%E3%81%97%E3%81%BEMAP-%E4%BA%A4%E9%80%9A%E8%A6%8F%E5%88%B6%E5%85%A8%E4%BD%93MAP_A4-1.pdf
- 楢葉町交通規制: https://www.town.naraha.lg.jp/cat426/009854.html
- 楢葉町応援場所/駐車場: https://www.town.naraha.lg.jp/cat426/009856.html
- 富岡町交通規制: https://www.tomioka-town.jp/soshiki/shogaigakushu/9715.html
"""
    (OUT / "tour_de_fukushima_2026_rt1_review.md").write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
