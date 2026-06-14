from __future__ import annotations

import base64
from html import escape
from pathlib import Path
from urllib.parse import quote

from build_swingby_schedule import make_logo_data_url, make_regulation_docs


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
WORK = ROOT / "work"

MAIN = OUT / "tour_de_fukushima_2026_swingby_schedule_public.html"
STRATEGY = OUT / "tour_de_fukushima_2026_ground_service_strategy.html"
MOVE_M01 = OUT / "tour_de_fukushima_2026_ground_service_move_m01.html"
MOVE_00 = OUT / "tour_de_fukushima_2026_ground_service_move_00.html"
MOVE_01 = OUT / "tour_de_fukushima_2026_ground_service_move_01.html"
MOVE_02 = OUT / "tour_de_fukushima_2026_ground_service_move_02.html"
MOVE_03 = OUT / "tour_de_fukushima_2026_ground_service_move_03.html"


PAGES = {
    "main": MAIN.name,
    "strategy": STRATEGY.name,
    "move_m01": MOVE_M01.name,
    "move_00": MOVE_00.name,
    "move_01": MOVE_01.name,
    "move_02": MOVE_02.name,
    "move_03": MOVE_03.name,
}


SPOTS = [
    {
        "id": "SP0",
        "time": "04:40-04:55",
        "place": "天神岬スポーツ公園周辺",
        "distance": "Start",
        "action": "出走前にパイロット 荒川景へ声掛け。服装、位置、コンディションを確認。",
        "cut": "05:05までに楢葉側を離脱できない場合、SP1を見送る。",
    },
    {
        "id": "SP1",
        "time": "05:58-06:02",
        "place": "富岡総合スポーツセンター付近",
        "distance": "11km",
        "action": "パイロットを確認したら速やかに撤収。撮影より離脱を優先。",
        "cut": "06:05までに離脱できない場合、SP2を見送る。",
    },
    {
        "id": "SP2",
        "time": "06:58-07:08",
        "place": "南相馬市馬事公苑付近",
        "distance": "57km",
        "action": "南相馬IC側から規制外で接近。確認後は山側へ向かわず楢葉へ戻る。",
        "cut": "07:12までに撤収できない場合、葛尾・都路方面へは向かわない。",
    },
    {
        "id": "SP3",
        "time": "08:45-08:55",
        "place": "楢葉終盤またはフィニッシュ付近",
        "distance": "終盤",
        "action": "車移動を終え、徒歩で終盤を観戦。フィニッシュは現地誘導と徒歩時間に余裕がある場合のみ。",
        "cut": "08:20までに楢葉側へ戻れない場合、フィニッシュ観戦を捨てる。",
    },
]


MOVES = [
    {
        "number": "-01",
        "key": "move_m01",
        "title": "原ノ町駅 → ギークハウス小高",
        "file": MOVE_M01,
        "window": "6/13 20:26-21:10",
        "map": {
            "origin_label": "原ノ町駅・駅前駐車場",
            "origin": "原ノ町駅, 福島県南相馬市",
            "destination_label": "ギークハウス小高（Google Maps登録名）",
            "destination": "ギークハウス小高",
            "summary": "ひたち21号の原ノ町20:26着を起点に、駅前駐車場のteTra社用車を回収し、Google Maps登録地点のギークハウス小高へ移動する前泊区間。",
        },
        "objective": "2026年6月13日（土）20:26、ひたち21号で原ノ町駅に到着した時点からGround Serviceを開始する。駅前駐車場のteTra社用車（ダイハツ アトレー）を回収し、Google Maps登録地点のギークハウス小高へ移動する。",
        "route": "20:26原ノ町駅着。20:30-20:45で4名合流、車両状態、燃料、荷室、翌朝の出発準備を確認する。20:45を目安に出庫し、約20-25分の移動で21:10までにギークハウス小高へ入る。",
        "cut": "21:10までにギークハウス小高へ到着できない場合、翌朝のMove 00に影響するため、給油・代替車・タクシー等の判断をその場で行う。",
        "attention": [
            "JR東日本公式時刻表では、ひたち21号が上野17:00発、原ノ町20:26着、仙台21:32着で設定されている。乗車前にえきねっとまたはJR公式で最終確認する。",
            "原ノ町駅20:26到着時点をGround Serviceの行動開始とし、4名全員の体調、荷物、翌朝担当を確認する。",
            "社用車はダイハツ アトレー。燃料、タイヤ、ライト、スマホ充電、ETC、駐車券の有無を前夜に確認する。",
        ],
        "maps": [],
        "next": "move_00",
    },
    {
        "number": "00",
        "key": "move_00",
        "title": "ギークハウス小高 → 天神岬スポーツ公園",
        "file": MOVE_00,
        "window": "6/14 03:10-04:40",
        "map": {
            "origin_label": "ギークハウス小高（Google Maps登録名）",
            "origin": "ギークハウス小高",
            "destination_label": "天神岬スポーツ公園周辺",
            "destination": "天神岬スポーツ公園, 福島県双葉郡楢葉町",
            "summary": "ギークハウス小高を03:10目安で出発し、途中で食料・飲料を調達して04:40のSP0準備に入る会場入り区間。",
        },
        "objective": "2026年6月14日（日）03:10にギークハウス小高を出発し、SP0の04:40-04:55に間に合うよう天神岬スポーツ公園周辺へ向かう。食料・飲料・氷・カフェイン等の購入はこの移動中に済ませる。",
        "route": "03:10出発。03:20-03:35を目安に小高、浪江、国道6号沿いの営業中コンビニで短時間の買い出しを行う。04:20までに楢葉側へ入り、04:40からSP0準備に移る。",
        "cut": "04:20までに会場周辺へ近づけない場合、買い出しを打ち切りSP0準備を優先する。05:05までに楢葉側を離脱できない見込みならSP1を見送る。",
        "attention": [
            "買い出しは4名分の朝食、飲料、補給食、ゴミ袋、ウェットティッシュ、カフェイン、予備の水を優先する。",
            "早朝はスーパーよりコンビニ優先。営業時間、駐車場、トイレ、混雑はGoogle Mapsの営業中表示で当日確認する。",
            "会場に近づくほど規制・混雑・駐車制約が増えるため、買い出しは小高から楢葉へ向かう途中の早い段階で済ませる。",
        ],
        "maps": ["overall", "naraha"],
        "prev": "move_m01",
        "next": "move_01",
        "supply": True,
    },
    {
        "number": "01",
        "key": "move_01",
        "title": "楢葉スタートエリア → SP1 富岡",
        "file": MOVE_01,
        "window": "6/14 04:55-05:58",
        "map": {
            "origin_label": "SP0 天神岬スポーツ公園周辺",
            "origin": "天神岬スポーツ公園, 福島県双葉郡楢葉町",
            "destination_label": "SP1 富岡総合スポーツセンター付近",
            "destination": "富岡総合スポーツセンター, 福島県双葉郡富岡町",
            "summary": "楢葉側から富岡方面へ規制外道路で移動する区間。",
        },
        "objective": "SP0後、富岡総合スポーツセンター付近でパイロット 荒川景を11km地点前後で確認する。",
        "route": "楢葉側を早めに離脱し、規制外道路から富岡方面へ移動する。会場深部に車を入れすぎない。",
        "cut": "05:05までに楢葉側を離脱できない場合、SP1を見送る。",
        "attention": [
            "天神岬スポーツ公園周辺は出走前後に人と車の動線が重なる。",
            "路上駐車、私有地への無断駐車、規制区間への進入はしない。",
            "富岡ではパイロット確認後、写真を粘らず即撤収する。",
        ],
        "maps": ["overall", "naraha", "tomioka"],
        "prev": "move_00",
        "next": "move_02",
    },
    {
        "number": "02",
        "key": "move_02",
        "title": "SP1 富岡 → SP2 南相馬市馬事公苑",
        "file": MOVE_02,
        "window": "6/14 06:02-06:58",
        "map": {
            "origin_label": "SP1 富岡総合スポーツセンター付近",
            "origin": "富岡総合スポーツセンター, 福島県双葉郡富岡町",
            "destination_label": "SP2 南相馬市馬事公苑付近",
            "destination": "南相馬市馬事公苑, 福島県南相馬市",
            "summary": "富岡から南相馬方面へ常磐道優先で移動する区間。",
        },
        "objective": "富岡でパイロット 荒川景を確認後、南相馬市馬事公苑付近で57km地点前後の通過を狙う。",
        "route": "常磐道を優先し、コース近接道路や規制区間を避けて南相馬IC側から接近する。",
        "cut": "06:05までに富岡を離脱できない場合、SP2を見送る。",
        "attention": [
            "伝承館25km地点を追加すると、駐車と徒歩移動を含める前から時間が不足する。",
            "大熊町・双葉町周辺は国道6号、県道、浜街道の時差規制が重なる。",
            "SP2は到着後の駐車、徒歩、撤収の余白を最優先する。",
        ],
        "maps": ["overall", "tomioka", "okuma", "futaba"],
        "prev": "move_01",
        "next": "move_03",
    },
    {
        "number": "03",
        "key": "move_03",
        "title": "SP2 南相馬市馬事公苑 → SP3 楢葉終盤",
        "file": MOVE_03,
        "window": "6/14 07:08-08:45",
        "map": {
            "origin_label": "SP2 南相馬市馬事公苑付近",
            "origin": "南相馬市馬事公苑, 福島県南相馬市",
            "destination_label": "SP3 楢葉終盤・フィニッシュ付近",
            "destination": "天神岬スポーツ公園, 福島県双葉郡楢葉町",
            "summary": "南相馬から楢葉側へ常磐道南下を優先する帰還区間。",
        },
        "objective": "馬事公苑付近でパイロット 荒川景を確認後、楢葉側へ戻って終盤またはフィニッシュ付近を徒歩で観戦する。",
        "route": "南相馬IC側から常磐道南下を優先し、08:20を目安に楢葉側で車移動を終了する。",
        "cut": "07:12までに撤収できない場合は楢葉へ直行。08:20までに戻れない場合はフィニッシュ観戦を捨てる。",
        "attention": [
            "葛尾・都路方面の追加観戦は山側規制と競合し、楢葉帰還の余裕を大きく削る。",
            "終盤の楢葉側は規制時間帯に入るため、車で追いかけず徒歩へ切り替える。",
            "現地スタッフ、警察、自治体の案内を最優先する。",
        ],
        "maps": ["overall", "naraha", "katsurao", "tamura"],
        "prev": "move_02",
    },
]


STRATEGY_ROWS = [
    ["SP1→伝承館", "富岡11kmの後に伝承館25kmを追加", "通過差 約18-19分 / 車移動目安 20.6分", "不採用", "駐車、徒歩、撤収を含める前から時間が不足する。"],
    ["SP0→伝承館→SP2", "富岡を見送って伝承館を見る", "伝承館→SP2 車移動目安 26.8分", "不採用", "成立しても総数は4回止まり。リスクだけが増える。"],
    ["SP2→114号", "馬事公苑57kmの後に70km付近を追加", "通過差 約18分 / 車移動目安 12.2分", "不採用", "時間上の余地はあるが、該当区間の規制と競合する。"],
    ["SP2→葛尾/都路", "山側で5回目を追加", "あぜりあ07:42-07:55 / 都路07:58-08:12", "不採用", "山側規制と競合し、楢葉帰還の余裕も小さくなる。"],
    ["SP3→フィニッシュ分割", "楢葉終盤とフィニッシュを別カウント", "SP3→フィニッシュ 約2.7km / 車移動目安 4.1分", "不採用", "終盤規制内で車移動できず、徒歩移動だけでは残り時間に余裕がない。"],
]


def css() -> str:
    return """
    :root {
      --paper:#fff; --page:#f4f6f8; --ink:#17191d; --muted:#66707c; --line:#d9dee5;
      --soft:#eef2f5; --dark:#16191f; --accent:#147f96; --car:#d28a17; --warn:#b55b18;
      --ok:#258263; --danger:#b4403b; --note:#f9f3e9; --shadow:0 12px 28px rgba(20,24,31,.08);
    }
    *{box-sizing:border-box}
    html{scroll-behavior:smooth}
    body{margin:0;background:var(--page);color:var(--ink);font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;line-height:1.65;letter-spacing:0}
    a{color:#2459c7;text-decoration:none}
    a:hover{text-decoration:underline}
    .wrap{max-width:1120px;margin:0 auto;padding:0 18px}
    .topbar{position:sticky;top:0;z-index:20;background:rgba(255,255,255,.94);border-bottom:1px solid var(--line);backdrop-filter:blur(12px)}
    .topbar-inner{min-height:64px;display:flex;align-items:center;justify-content:space-between;gap:16px}
    .brand{display:flex;align-items:center;gap:12px;min-width:0;color:var(--ink);font-weight:840}
    .brand img{width:46px;height:46px;object-fit:contain;display:block}
    .brand small{display:block;color:var(--muted);font-size:12px;font-weight:780}
    .brand strong{display:block;font-size:15px;line-height:1.2}
    .nav{display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end}
    .btn{display:inline-flex;align-items:center;justify-content:center;min-height:38px;padding:7px 11px;border:1px solid var(--line);border-radius:6px;background:var(--paper);color:var(--ink);font-size:13px;font-weight:780;white-space:nowrap;box-shadow:0 2px 8px rgba(20,24,31,.05)}
    .btn.primary{background:var(--dark);border-color:var(--dark);color:#fff}
    .hero{background:var(--paper);border-bottom:1px solid var(--line)}
    .hero-grid{display:grid;grid-template-columns:minmax(0,.95fr) minmax(340px,1.05fr);gap:30px;align-items:center;min-height:500px;padding:44px 0 34px}
    .logo-panel{width:104px;height:104px;border:0;border-radius:0;background:transparent;display:grid;place-items:center;box-shadow:none;margin-bottom:22px}
    .logo-panel img{width:84px;height:84px;object-fit:contain}
    .eyebrow{margin:0 0 12px;color:var(--muted);font-size:13px;font-weight:820}
    h1{margin:0;font-size:39px;line-height:1.13;letter-spacing:0}
    h2{margin:0;font-size:27px;line-height:1.22;letter-spacing:0}
    h3{margin:0 0 8px;font-size:18px;line-height:1.3}
    .lead{margin:18px 0 0;color:#4f5965;font-size:16px;max-width:720px}
    .meta-strip{display:flex;flex-wrap:wrap;gap:8px;margin-top:24px}
    .pill{display:inline-flex;align-items:center;min-height:32px;padding:6px 10px;border:1px solid var(--line);border-radius:999px;background:#fbfcfd;color:#3d4651;font-size:13px;font-weight:780}
    .pill-link{background:#fff;color:#2459c7;border-color:#c8d6ec}
    .pill-link:hover{text-decoration:none;background:#f4f7fc;border-color:#adc2e4}
    .section{padding:44px 0;border-bottom:1px solid var(--line)}
    .section.alt{background:#fff}
    .section-title{margin-bottom:22px}
    .section-title p{display:none}
    .grid{display:grid;gap:14px}
    .cols-2{grid-template-columns:repeat(2,minmax(0,1fr))}
    .cols-3{grid-template-columns:repeat(3,minmax(0,1fr))}
    .cols-4{grid-template-columns:repeat(4,minmax(0,1fr))}
    .card{border:1px solid var(--line);border-radius:8px;background:#fff;padding:18px;box-shadow:0 8px 18px rgba(20,24,31,.05)}
    .card.soft{background:#fbfcfd}
    .card.note{background:var(--note);border-left:4px solid var(--warn)}
    .card.ok{background:#eef8f2;border-left:4px solid var(--ok)}
    .card.danger{background:#fff4f1;border-left:4px solid var(--danger)}
    .card p{margin:0;color:#4f5965;font-size:14px}
    .fact small{display:block;color:var(--muted);font-size:12px;font-weight:780}
    .fact strong{display:block;margin-top:3px;font-size:22px;line-height:1.15}
    .route-card{border:1px solid var(--line);border-radius:8px;background:#fff;overflow:hidden;box-shadow:var(--shadow)}
    .route-card svg{display:block;width:100%;height:auto}
    .route-card .overview-map{display:block;width:100%;height:auto}
    .map-card{border:1px solid var(--line);border-radius:8px;background:#fff;overflow:hidden;box-shadow:var(--shadow)}
    .static-map{background:#eef2f5;border-bottom:1px solid var(--line)}
    .static-map img{display:block;width:100%;height:auto}
    .map-frame{width:100%;height:360px;border:0;display:block;background:#eef2f5}
    .map-meta{padding:14px 16px;border-top:1px solid var(--line)}
    .map-meta h3{font-size:16px;margin-bottom:4px}
    .map-meta p{margin:0;color:#4f5965;font-size:13px}
    .map-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
    .gmaps-details{margin-top:12px;border:1px solid var(--line);border-radius:6px;overflow:hidden;background:#fbfcfd}
    .gmaps-details summary{cursor:pointer;padding:9px 11px;font-size:13px;font-weight:780;color:#3d4651}
    .gmaps-details .map-frame{height:300px;border-top:1px solid var(--line)}
    .legend{display:flex;flex-wrap:wrap;gap:8px;padding:14px 16px;border-top:1px solid var(--line);font-size:13px;font-weight:760;color:#46505d}
    .dot{width:9px;height:9px;border-radius:50%;display:inline-block;margin-right:6px;vertical-align:1px}
    .dot.rider{background:var(--accent)} .dot.car{background:var(--car)} .dot.walk{background:#a9b6c7}
    .timeline{display:grid;gap:12px}
    .stop{display:grid;grid-template-columns:96px minmax(0,1fr) minmax(170px,.32fr);gap:14px;align-items:stretch;border:1px solid var(--line);border-radius:8px;background:#fff;padding:14px;box-shadow:0 8px 18px rgba(20,24,31,.05)}
    .time{border-radius:6px;background:var(--dark);color:#fff;display:grid;place-items:center;text-align:center;min-height:76px;font-weight:860;line-height:1.12}
    .time span{display:block;margin-top:5px;color:rgba(255,255,255,.72);font-size:11px;font-weight:760}
    .tag{display:inline-flex;align-items:center;justify-content:center;min-width:46px;min-height:24px;margin-right:8px;border-radius:999px;color:#fff;background:var(--accent);font-size:12px;font-weight:840;vertical-align:1px}
    .tag.sp0{background:#5369b6}.tag.sp2{background:#258263}.tag.sp3{background:#b4403b}
    .stop-main p{margin:0;color:#505b68;font-size:14px}
    .note-line{border-left:4px solid var(--warn);background:var(--note);border-radius:6px;padding:10px 12px;color:#55360f;font-size:13px;font-weight:740}
    .table-wrap{overflow:hidden;border:1px solid var(--line);border-radius:8px;background:#fff;box-shadow:0 8px 18px rgba(20,24,31,.05)}
    table{width:100%;border-collapse:collapse;font-size:14px}
    th,td{padding:13px 14px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
    th{background:#eef2f5;color:#3b4653;font-size:12px;font-weight:820}
    tr:last-child td{border-bottom:0}
    .verdict{display:inline-flex;border-radius:999px;padding:4px 9px;background:#fff4f1;color:#8f2b20;font-size:12px;font-weight:820;white-space:nowrap}
    .reg-list{display:grid;gap:18px}
    .reg-list.compact{grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;align-items:start}
    .reg-card{border:1px solid var(--line);border-radius:8px;background:#fff;padding:16px;box-shadow:0 8px 18px rgba(20,24,31,.05)}
    .reg-card.compact{padding:10px;box-shadow:0 5px 12px rgba(20,24,31,.05)}
    .reg-card.compact h3{font-size:14px;line-height:1.35;margin-bottom:4px}
    .reg-head{display:flex;align-items:flex-start;justify-content:space-between;gap:14px;margin-bottom:8px}
    .reg-publisher{margin:0;color:var(--muted);font-size:12px;font-weight:800}
    .reg-summary{margin:0 0 12px;color:#4f5965;font-size:14px}
    .reg-card.compact .reg-publisher{font-size:10px}
    .reg-card.compact .reg-summary{font-size:11px;line-height:1.45;margin-bottom:8px}
    .reg-image-frame{overflow:hidden;border:1px solid var(--line);border-radius:6px;background:#eef2f5}
    .reg-image-frame img{display:block;width:100%;max-width:100%;height:auto}
    .reg-card.compact .reg-image-frame{aspect-ratio:4/5;background:#f7f9fb}
    .reg-card.compact .reg-image-frame img{height:100%;object-fit:contain}
    .reg-links{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
    .reg-card.compact .reg-links{gap:6px;margin-top:8px}
    .reg-card.compact .btn{min-height:30px;padding:5px 8px;font-size:11px;box-shadow:none}
    .sources{display:flex;gap:10px;flex-wrap:wrap}
    .disclaimer{margin-top:16px;color:var(--muted);font-size:13px}
    .bottom-nav{display:none;position:fixed;left:10px;right:10px;bottom:10px;z-index:30;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;padding:7px;border:1px solid var(--line);border-radius:8px;background:rgba(255,255,255,.96);backdrop-filter:blur(12px);box-shadow:0 12px 26px rgba(20,24,31,.14)}
    .bottom-nav .btn{min-width:0;padding:7px 4px;font-size:11px;box-shadow:none}
    @media(max-width:860px){
      .wrap{padding:0 14px}.topbar-inner{min-height:58px}.brand img{width:42px;height:42px}.brand strong{font-size:14px}.brand small{display:none}
      .hero-grid{grid-template-columns:1fr;min-height:0;gap:22px;padding:28px 0 24px}.logo-panel{width:86px;height:86px;margin-bottom:16px}.logo-panel img{width:70px;height:70px}
      h1{font-size:30px}.lead{font-size:15px}.section{padding:32px 0}.section-title{margin-bottom:16px}h2{font-size:23px}
      .cols-2,.cols-3,.cols-4{grid-template-columns:1fr}.stop{grid-template-columns:72px minmax(0,1fr);gap:12px}.note-line{grid-column:1/-1}.time{min-height:70px;font-size:14px}
    }
    @media(max-width:640px){.topbar .nav{display:none}.bottom-nav{display:grid}body{padding-bottom:112px}}
    @media(max-width:560px){
      .pill{font-size:12px;white-space:normal}.card{padding:15px}.stop-main h3{font-size:16px}.stop-main p{font-size:13px}
      .map-frame{height:300px}.reg-card{padding:12px}.reg-head{display:block}.reg-list.compact{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
      table,thead,tbody,tr,th,td{display:block}thead{display:none}tr{border-bottom:1px solid var(--line);padding:12px 14px}tr:last-child{border-bottom:0}td{border:0;padding:4px 0}td::before{content:attr(data-label);display:block;color:var(--muted);font-size:11px;font-weight:820}
    }
    @media print{.topbar,.bottom-nav{display:none}body{background:#fff;padding:0}.card,.stop,.route-card,.reg-card,.table-wrap{box-shadow:none}a{color:#000;text-decoration:underline}}
    """


def route_svg() -> str:
    return """<svg viewBox="0 0 1040 620" role="img" aria-label="パイロットコースとGround Serviceルート">
      <rect width="1040" height="620" fill="#fbfcfd"/>
      <path d="M810 58 C900 140 952 265 930 386 C912 484 851 550 768 584" fill="none" stroke="#c6dce5" stroke-width="18" stroke-linecap="round"/>
      <path d="M126 466 C180 392 248 342 326 314 S492 248 612 194 S818 122 902 178" fill="none" stroke="#d5f0f4" stroke-width="34" stroke-linecap="round"/>
      <path d="M126 466 C180 392 248 342 326 314 S492 248 612 194 S818 122 902 178" fill="none" stroke="#147f96" stroke-width="9" stroke-linecap="round"/>
      <path d="M130 468 C94 390 108 289 180 226 C248 166 337 143 420 132 S622 128 760 202 S920 352 878 486" fill="none" stroke="#f3d49b" stroke-width="24" stroke-linecap="round"/>
      <path d="M130 468 C94 390 108 289 180 226 C248 166 337 143 420 132 S622 128 760 202 S920 352 878 486" fill="none" stroke="#d28a17" stroke-width="8" stroke-linecap="round"/>
      <path d="M126 466 C248 512 384 524 522 500 S760 456 878 486" fill="none" stroke="#a9b6c7" stroke-width="9" stroke-linecap="round" stroke-dasharray="18 14"/>
      <g font-family="system-ui, -apple-system, Segoe UI, sans-serif" font-weight="850" text-anchor="middle">
        <circle cx="126" cy="466" r="34" fill="#5369b6"/><text x="126" y="460" font-size="19" fill="#fff">SP0</text><text x="126" y="482" font-size="12" fill="#fff">04:40</text>
        <circle cx="420" cy="132" r="34" fill="#147f96"/><text x="420" y="126" font-size="19" fill="#fff">SP1</text><text x="420" y="148" font-size="12" fill="#fff">05:58</text>
        <circle cx="902" cy="178" r="34" fill="#258263"/><text x="902" y="172" font-size="19" fill="#fff">SP2</text><text x="902" y="194" font-size="12" fill="#fff">06:58</text>
        <circle cx="878" cy="486" r="34" fill="#b4403b"/><text x="878" y="480" font-size="19" fill="#fff">SP3</text><text x="878" y="502" font-size="12" fill="#fff">08:45</text>
      </g>
      <g font-family="system-ui, -apple-system, Segoe UI, sans-serif" fill="#2f3742" font-weight="760" font-size="14">
        <text x="510" y="233">パイロットコース</text>
        <text x="478" y="105">Ground Service車両ルート</text>
        <text x="430" y="544">楢葉帰還後は徒歩へ切り替え</text>
      </g>
    </svg>"""


def overview_map_data_url() -> str:
    data = base64.b64encode((WORK / "ground_service_overview_map.png").read_bytes()).decode("ascii")
    return f"data:image/png;base64,{data}"


def overview_map_image() -> str:
    return f'<img class="overview-map" src="{overview_map_data_url()}" alt="Ground Service全体ルート実地図">'


def google_directions_url(map_spec: dict[str, str]) -> str:
    origin = quote(map_spec["origin"], safe="")
    destination = quote(map_spec["destination"], safe="")
    return (
        "https://www.google.com/maps/dir/?api=1"
        f"&origin={origin}&destination={destination}&travelmode=driving"
    )


def google_embed_url(map_spec: dict[str, str]) -> str:
    origin = quote(map_spec["origin"], safe="")
    destination = quote(map_spec["destination"], safe="")
    return (
        "https://www.google.com/maps?output=embed&f=d"
        f"&saddr={origin}&daddr={destination}&dirflg=d"
    )


def google_search_url(query: str) -> str:
    return f"https://www.google.com/maps/search/?api=1&query={quote(query, safe='')}"


def move_tags_html(move: dict[str, object]) -> str:
    tag_groups: dict[str, list[tuple[str, str | None]]] = {
        "move_m01": [
            ("ひたち21号 20:26着", None),
            ("社用車回収", None),
            ("前泊移動", None),
            ("原ノ町駅周辺GS 営業中確認", google_search_url("原ノ町駅 周辺 ガソリンスタンド 営業中")),
            ("小高区・国道6号GS 営業中確認", google_search_url("南相馬市小高区 国道6号 ガソリンスタンド 営業中")),
            ("ギークハウス小高", google_search_url("ギークハウス小高")),
        ],
        "move_00": [
            ("03:10出発", None),
            ("早朝買い出し", None),
            ("会場入り", None),
            ("ギークハウス小高", google_search_url("ギークハウス小高")),
            ("小高区内コンビニ", google_search_url("小高駅 周辺 コンビニ 24時間")),
            ("浪江町・国道6号沿い", google_search_url("浪江町 国道6号 コンビニ 24時間")),
            ("楢葉町内コンビニ", google_search_url("楢葉町 コンビニ 24時間")),
            ("営業中スーパー確認", google_search_url("南相馬市小高区 スーパー 営業中")),
        ],
        "move_01": [
            ("短距離移動", None),
            ("一般道移動", None),
            ("即撤収", None),
        ],
        "move_02": [
            ("高速道路移動", None),
            ("常磐道優先", None),
            ("南相馬IC周辺コンビニ", google_search_url("南相馬IC 周辺 コンビニ")),
        ],
        "move_03": [
            ("高速道路移動", None),
            ("常磐道南下", None),
            ("南相馬IC周辺コンビニ", google_search_url("南相馬IC 周辺 コンビニ")),
            ("楢葉町内コンビニ", google_search_url("楢葉町 コンビニ 24時間")),
        ],
    }
    tags: list[tuple[str, str | None]] = [(f"移動枠 {move['window']}", None)]
    tags.extend(tag_groups.get(str(move["key"]), []))
    items = []
    for label, href in tags:
        if href:
            items.append(
                f'<a class="pill pill-link" href="{escape(href)}" target="_blank" rel="noopener">{escape(label)}</a>'
            )
        else:
            items.append(f'<span class="pill">{escape(label)}</span>')
    return "\n            ".join(items)


def phase_map_data_url(move: dict[str, object]) -> str:
    path = WORK / f"phase_map_move_{move['number']}.png"
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{data}"


def phase_map_card(move: dict[str, object]) -> str:
    map_spec = move["map"]
    directions_url = google_directions_url(map_spec)
    embed_url = google_embed_url(map_spec)
    map_image = phase_map_data_url(move)
    title = f"Move {move['number']} 移動コース"
    return f"""
        <div class="map-card">
          <div class="static-map"><img src="{map_image}" alt="{escape(title)} 実地図"></div>
          <div class="map-meta">
            <h3>{escape(title)}</h3>
            <p>{escape(map_spec['origin_label'])} → {escape(map_spec['destination_label'])}</p>
            <p>{escape(map_spec['summary'])} 地図画像はOpenStreetMapタイルとOSRM道路経路をもとに作成。Google Mapsの経路は当日の交通状況・規制で変わるため、公式規制と現地案内を優先します。</p>
            <div class="map-actions">
              <a class="btn primary" href="{escape(directions_url)}" target="_blank" rel="noopener">Google Mapsで開く</a>
            </div>
            <details class="gmaps-details">
              <summary>Google Maps埋め込みを表示</summary>
              <iframe class="map-frame" title="{escape(title)} Google Maps" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="{escape(embed_url)}"></iframe>
            </details>
          </div>
        </div>"""


def page_shell(title: str, body: str, active: str = "main") -> str:
    logo = make_logo_data_url()
    nav = [
        ("Main", PAGES["main"]),
        ("Strategy", PAGES["strategy"]),
        ("Move -01", PAGES["move_m01"]),
        ("Move 00", PAGES["move_00"]),
        ("Move 01", PAGES["move_01"]),
        ("Move 02", PAGES["move_02"]),
        ("Move 03", PAGES["move_03"]),
    ]
    nav_html = "".join(
        f'<a class="btn{" primary" if href == PAGES.get(active, "") else ""}" href="{href}">{label}</a>'
        for label, href in nav
    )
    bottom = [
        ("Main", PAGES["main"]),
        ("M-01", PAGES["move_m01"]),
        ("M00", PAGES["move_00"]),
        ("Move 01", PAGES["move_01"]),
        ("Move 02", PAGES["move_02"]),
        ("Move 03", PAGES["move_03"]),
    ]
    bottom_html = "".join(
        f'<a class="btn{" primary" if href == PAGES.get(active, "") else ""}" href="{href}">{label}</a>'
        for label, href in bottom
    )
    return f"""<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} | Swingby</title>
  <style>{css()}</style>
</head>
<body>
  <div class="topbar">
    <div class="wrap topbar-inner">
      <a class="brand" href="{PAGES['main']}" aria-label="Swingby Ground Service">
        <img src="{logo}" alt="Swingby">
        <span><small>Tour de Fukushima 2026 GF140</small><strong>Swingby Ground Service</strong></span>
      </a>
      <nav class="nav" aria-label="ページ移動">{nav_html}</nav>
    </div>
  </div>
  {body}
  <nav class="bottom-nav" aria-label="スマートフォン用ナビゲーション">{bottom_html}</nav>
</body>
</html>
"""


def public_reg_summary(summary: str) -> str:
    replacements = {
        "RT1改の全体確認に使う。": "Ground Serviceの全体確認に使う。",
        "伝承館追加案の確認資料。": "双葉町内規制の確認資料。",
        "山側へ追加移動しない判断の確認資料。": "葛尾村内規制の確認資料。",
        "都路方面を採用しない判断の確認資料。": "田村市内規制の確認資料。",
    }
    for old, new in replacements.items():
        summary = summary.replace(old, new)
    return summary


def reg_cards(slugs: list[str]) -> str:
    if not slugs:
        return """
        <article class="reg-card compact">
          <div class="reg-head">
            <div>
              <p class="reg-publisher">Ground Service Note</p>
              <h3>当該フェーズの大会規制図なし</h3>
            </div>
          </div>
          <p class="reg-summary">前泊移動は大会当日の交通規制時間外として扱う。ただし駅前駐車場、社宅周辺、夜間移動の安全確認を優先する。</p>
        </article>"""
    docs = {doc["slug"]: doc for doc in make_regulation_docs()}
    cards = []
    for slug in slugs:
        doc = docs[slug]
        summary = public_reg_summary(doc["summary"])
        links = [f'<a class="btn" href="{escape(doc["page_url"])}" target="_blank" rel="noopener">発表ページ</a>']
        if doc.get("file_url"):
            links.append(f'<a class="btn" href="{escape(doc["file_url"])}" target="_blank" rel="noopener">原本PDF</a>')
        cards.append(f"""
        <article class="reg-card compact">
          <div class="reg-head">
            <div>
              <p class="reg-publisher">{escape(doc["publisher"])}</p>
              <h3>{escape(doc["title"])}</h3>
            </div>
          </div>
          <p class="reg-summary">{escape(summary)}</p>
          <div class="reg-image-frame"><img src="{doc["image_data"]}" alt="{escape(doc["title"])}"></div>
          <div class="reg-links">{''.join(links)}</div>
        </article>""")
    return "\n".join(cards)


def supply_section(move: dict[str, object]) -> str:
    if not move.get("supply"):
        return ""
    candidates = [
        ("小高区内コンビニ", "小高駅 周辺 コンビニ 24時間"),
        ("浪江町・国道6号沿い", "浪江町 国道6号 コンビニ 24時間"),
        ("大熊町・双葉町方面", "大熊町 双葉町 国道6号 コンビニ"),
        ("楢葉町内コンビニ", "楢葉町 コンビニ 24時間"),
        ("営業中スーパー確認", "南相馬市小高区 スーパー 営業中"),
    ]
    cards = "".join(
        f"""
          <div class="card">
            <h3>{escape(label)}</h3>
            <p>当日朝にGoogle Mapsで営業中表示、駐車場、トイレ、所要時間を確認する。</p>
            <div class="map-actions"><a class="btn" href="{escape(google_search_url(query))}" target="_blank" rel="noopener">Google Mapsで探す</a></div>
          </div>"""
        for label, query in candidates
    )
    return f"""
    <section class="section alt">
      <div class="wrap">
        <div class="section-title"><h2>早朝買い出し候補</h2></div>
        <div class="grid cols-3">{cards}</div>
        <div class="card note" style="margin-top:14px">
          <h3>購入優先リスト</h3>
          <p>4名分の朝食、飲料、水、補給食、カフェイン、氷、ゴミ袋、ウェットティッシュを優先。04:20までに会場周辺へ近づけない場合は買い出しを打ち切る。</p>
        </div>
      </div>
    </section>"""


def sources_html() -> str:
    return """
      <section class="section alt" id="sources">
        <div class="wrap">
          <div class="section-title"><h2>参照情報</h2></div>
          <div class="sources">
            <a class="btn" href="https://fukushima-cycle-series.jp/event5cp/397/" target="_blank" rel="noopener">参加者ガイド</a>
            <a class="btn" href="https://fukushima-cycle-series.jp/event5cp/395/" target="_blank" rel="noopener">公式タイムスケジュール</a>
            <a class="btn" href="https://fukushima-cycle-series.jp/event5cp/1654/" target="_blank" rel="noopener">公式交通規制</a>
            <a class="btn" href="https://ridewithgps.com/routes/53852010" target="_blank" rel="noopener">Ride with GPS</a>
            <a class="btn" href="https://timetables.jreast.co.jp/2606/timetable/tt0204/0204071.html" target="_blank" rel="noopener">JR東日本 上野駅時刻表</a>
            <a class="btn" href="https://www.town.naraha.lg.jp/cat426/009854.html" target="_blank" rel="noopener">楢葉町交通規制</a>
            <a class="btn" href="https://www.tomioka-town.jp/soshiki/shogaigakushu/9715.html" target="_blank" rel="noopener">富岡町交通規制</a>
          </div>
          <p class="disclaimer">この資料はSwingby Ground Service用の非公式実施資料です。大会主催者、警察、自治体、現地スタッフの案内を必ず優先してください。</p>
        </div>
      </section>
    """


def main_page() -> str:
    logo = make_logo_data_url()
    spot_cards = "".join(f"""
          <article class="stop">
            <div class="time">{spot['time'].replace('-', '<br>')}<span>{spot['id']}</span></div>
            <div class="stop-main">
              <h3><span class="tag {'sp0' if spot['id']=='SP0' else 'sp2' if spot['id']=='SP2' else 'sp3' if spot['id']=='SP3' else ''}">{spot['id']}</span>{spot['place']} / {spot['distance']}</h3>
              <p>{spot['action']}</p>
            </div>
            <div class="note-line">{spot['cut']}</div>
          </article>""" for spot in SPOTS)
    phase_cards = "".join(f"""
          <article class="stop">
            <div class="time">{escape(move['window']).replace('-', '<br>')}<span>Move {escape(move['number'])}</span></div>
            <div class="stop-main">
              <h3>{escape(move['title'])}</h3>
              <p>{escape(move['objective'])}</p>
            </div>
            <div class="note-line">{escape(move['cut'])}</div>
          </article>""" for move in MOVES[:2])
    body = f"""
  <header class="hero">
    <div class="wrap hero-grid">
      <div>
        <div class="logo-panel"><img src="{logo}" alt="Swingby"></div>
        <p class="eyebrow">Tour de Fukushima 2026 GF140 / MEN 19-34</p>
        <h1>Swingby Ground Service<br>in Tour de Fukushima 2026</h1>
        <p class="lead">パイロット 荒川景を対象に、当日の視認、声援、状況共有を行うためのGround Service計画です。競技や交通規制を妨げず、4地点での接触機会を最大化します。</p>
        <div class="meta-strip">
          <span class="pill">大会日 2026年6月14日</span>
          <span class="pill">パイロット 荒川景</span>
          <span class="pill">Ground Service 4名体制</span>
          <span class="pill">前日 原ノ町駅スタート</span>
          <span class="pill">GF140 136.7km</span>
          <span class="pill">獲得標高 +2342m</span>
        </div>
      </div>
      <div class="route-card">
        {overview_map_image()}
        <div class="legend">
          <span><i class="dot rider"></i>パイロットコース</span>
          <span><i class="dot car"></i>Ground Service車両</span>
          <span><i class="dot walk"></i>前泊移動</span>
        </div>
      </div>
    </div>
  </header>

  <main>
    <section class="section alt">
      <div class="wrap">
        <div class="section-title"><h2>大会と出場権</h2></div>
        <div class="grid cols-4">
          <div class="card fact"><small>種目</small><strong>GF140</strong><p>グランフォンドふくしま140</p></div>
          <div class="card fact"><small>コース</small><strong>136.7km</strong><p>Ride with GPS route 53852010</p></div>
          <div class="card fact"><small>標高</small><strong>+2342m</strong><p>楢葉町発着のハードコース</p></div>
          <div class="card fact"><small>スタート</small><strong>05:45</strong><p>天神岬スポーツ公園</p></div>
        </div>
        <div class="grid cols-2" style="margin-top:14px">
          <div class="card ok">
            <h3>世界選手権出場権の条件</h3>
            <p>UCI GFWS予選大会として、各クラスの当日出走者数上位25%に入った選手へ、ニセコ開催のチャンピオンシップス参加資格が付与されます。25%が3名未満の場合は上位3名の完走者までが対象です。端数は切り上げです。</p>
          </div>
          <div class="card">
            <h3>コース上の重要地点</h3>
            <p>公式参加者ガイドでは、GF140に84.6km地点の葛尾KOM、99.7km地点の田村都路SPRINTが設定されています。Ground Serviceはこの山側区間へ追走せず、楢葉帰還を優先します。</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-title"><h2>Mission</h2></div>
        <div class="grid cols-3">
          <div class="card"><h3>Rendezvous</h3><p>パイロット 荒川景をSP0〜SP3で確認し、短く声を掛ける。確認後は次の行動へ移る。</p></div>
          <div class="card"><h3>状況共有</h3><p>通過時刻、位置、集団内ポジション、見た目の状態をチーム内へ短文で共有する。</p></div>
          <div class="card"><h3>次行動判断</h3><p>各地点の確認結果と時刻をもとに、次地点へ向かうか、切り捨てるかを即判断する。</p></div>
        </div>
        <div class="card ok" style="margin-top:14px">
          <h3>共有フォーマット</h3>
          <p>地点ID、時刻、パイロット確認、集団位置、見た目の状態、次アクションの順で送る。例: SP2 07:03確認、集団前方、表情安定、07:12撤収、次は楢葉直行。</p>
        </div>
      </div>
    </section>

    <section class="section alt">
      <div class="wrap">
        <div class="section-title"><h2>Success Criteria</h2></div>
        <div class="grid cols-4">
          <div class="card fact"><small>Primary</small><strong>4回</strong><p>SP0、SP1、SP2、SP3でランデブー</p></div>
          <div class="card fact"><small>Finish</small><strong>条件付き</strong><p>08:20までに楢葉帰還できた場合のみ</p></div>
          <div class="card fact"><small>Share</small><strong>即共有</strong><p>各地点の通過時刻と状態をチームへ共有</p></div>
          <div class="card fact"><small>Abort</small><strong>即判断</strong><p>切り捨て条件を超えた地点は追わない</p></div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-title"><h2>Service Timeline</h2></div>
        <div class="timeline">{phase_cards}{spot_cards}</div>
      </div>
    </section>

    <section class="section alt">
      <div class="wrap">
        <div class="section-title"><h2>Detailed Pages</h2></div>
        <div class="grid cols-3">
          <a class="card soft" href="{PAGES['strategy']}"><h3>Strategy</h3><p>選定理由、条件分岐、不採用案の理由。</p></a>
          <a class="card soft" href="{PAGES['move_m01']}"><h3>Move -01</h3><p>原ノ町駅到着、社用車回収、小高前泊へ。</p></a>
          <a class="card soft" href="{PAGES['move_00']}"><h3>Move 00</h3><p>小高から会場へ。早朝の買い出しもここで行う。</p></a>
          <a class="card soft" href="{PAGES['move_01']}"><h3>Move 01</h3><p>楢葉スタートエリアから富岡へ。</p></a>
          <a class="card soft" href="{PAGES['move_02']}"><h3>Move 02</h3><p>富岡から南相馬市馬事公苑へ。</p></a>
          <a class="card soft" href="{PAGES['move_03']}"><h3>Move 03</h3><p>馬事公苑から楢葉終盤へ。</p></a>
        </div>
      </div>
    </section>
    {sources_html()}
  </main>
"""
    return page_shell("Swingby Ground Service in Tour de Fukushima 2026", body, "main")


def strategy_page() -> str:
    rows = "".join(
        f"<tr><td data-label='候補'>{escape(row[0])}</td><td data-label='狙い'>{escape(row[1])}</td><td data-label='時間差/移動目安'>{escape(row[2])}</td><td data-label='結果'><span class='verdict'>{escape(row[3])}</span></td><td data-label='理由'>{escape(row[4])}</td></tr>"
        for row in STRATEGY_ROWS
    )
    body = f"""
  <main>
    <section class="hero">
      <div class="wrap hero-grid">
        <div>
          <p class="eyebrow">Strategy / Route Selection</p>
          <h1>戦略ページ</h1>
          <p class="lead">4回視認を成立させるため、車1台・Ground Service 4名・規制順守の条件で採用ルートと不採用案を整理します。</p>
          <div class="meta-strip">
            <span class="pill">パイロット 荒川景</span>
            <span class="pill">採用: SP0→SP1→SP2→SP3</span>
            <span class="pill">追加地点は不採用</span>
          </div>
        </div>
        <div class="route-card">{overview_map_image()}</div>
      </div>
    </section>

    <section class="section alt">
      <div class="wrap">
        <div class="section-title"><h2>前提条件</h2></div>
        <div class="grid cols-3">
          <div class="card"><h3>対象</h3><p>パイロット 荒川景のみ。後続集団の観戦は目的に含めない。</p></div>
          <div class="card"><h3>移動手段</h3><p>teTra社用車のダイハツ アトレー1台。Ground Serviceは4名体制。</p></div>
          <div class="card"><h3>安全線</h3><p>規制区間への進入、路上駐車、私有地への無断駐車をしない。</p></div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-title"><h2>採用理由</h2></div>
        <div class="grid cols-2">
          <div class="card ok"><h3>富岡→馬事公苑が成立しやすい</h3><p>SP1確認後、常磐道を優先して南相馬IC側へ回る構成なら、コース近接道路を避けながらSP2に向かえる。</p></div>
          <div class="card ok"><h3>馬事公苑→楢葉帰還を残す</h3><p>SP2後に山側へ向かわず楢葉へ戻ることで、終盤またはフィニッシュ付近への徒歩観戦余地を残す。</p></div>
          <div class="card"><h3>トップ層だけを追う</h3><p>パイロット確認後に即撤収する前提で成立する。後続集団を待つと次地点の成功率が落ちる。</p></div>
          <div class="card"><h3>切り捨て条件が明確</h3><p>05:05、06:05、07:12、08:20の各時刻で次の行動を決め、迷いを減らす。</p></div>
        </div>
      </div>
    </section>

    <section class="section alt">
      <div class="wrap">
        <div class="section-title"><h2>条件分岐</h2></div>
        <div class="grid cols-4">
          <div class="card note"><h3>05:05</h3><p>楢葉側を離脱できない場合、SP1を見送る。</p></div>
          <div class="card note"><h3>06:05</h3><p>富岡を離脱できない場合、SP2を見送る。</p></div>
          <div class="card note"><h3>07:12</h3><p>馬事公苑で撤収できない場合、葛尾・都路方面へは向かわない。</p></div>
          <div class="card ok"><h3>08:20</h3><p>楢葉側に戻れたら車移動を終了し、徒歩観戦へ切り替える。</p></div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-title"><h2>不採用案</h2></div>
        <div class="table-wrap">
          <table>
            <thead><tr><th>候補</th><th>狙い</th><th>時間差/移動目安</th><th>結果</th><th>理由</th></tr></thead>
            <tbody>{rows}</tbody>
          </table>
        </div>
      </div>
    </section>
    {sources_html()}
  </main>
"""
    return page_shell("Strategy - Swingby Ground Service", body, "strategy")


def move_page(move: dict[str, object]) -> str:
    links = []
    if move.get("prev"):
        links.append(f'<a class="btn" href="{PAGES[move["prev"]]}">前の移動</a>')
    if move.get("next"):
        links.append(f'<a class="btn primary" href="{PAGES[move["next"]]}">次の移動</a>')
    links_html = "".join(links) or f'<a class="btn primary" href="{PAGES["main"]}">Mainへ戻る</a>'
    attention = "".join(f"<li>{escape(item)}</li>" for item in move["attention"])
    tags_html = move_tags_html(move)
    supply_html = supply_section(move)
    body = f"""
  <main>
    <section class="hero">
      <div class="wrap hero-grid">
        <div>
          <p class="eyebrow">Move {move['number']} / Ground Service Phase</p>
          <h1>{escape(move['title'])}</h1>
          <p class="lead">{escape(move['objective'])}</p>
          <div class="meta-strip">
            {tags_html}
          </div>
        </div>
        {phase_map_card(move)}
      </div>
    </section>

    <section class="section alt">
      <div class="wrap">
        <div class="section-title"><h2>実施要点</h2></div>
        <div class="grid cols-3">
          <div class="card"><h3>ルート方針</h3><p>{escape(move['route'])}</p></div>
          <div class="card danger"><h3>切り捨て条件</h3><p>{escape(move['cut'])}</p></div>
          <div class="card note"><h3>注意点</h3><p>現地誘導、警察、自治体の案内を最優先する。判断に迷ったら安全側へ倒す。</p></div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-title"><h2>フェーズ別注意点</h2></div>
        <div class="card">
          <ul>{attention}</ul>
        </div>
      </div>
    </section>
    {supply_html}

    <section class="section alt" id="regulations">
      <div class="wrap">
        <div class="section-title"><h2>規制マップ集約</h2></div>
        <div class="reg-list compact">{reg_cards(move['maps'])}</div>
        <div class="sources" style="margin-top:16px">{links_html}<a class="btn" href="{PAGES['strategy']}">Strategy</a><a class="btn" href="{PAGES['main']}">Main</a></div>
      </div>
    </section>
    {sources_html()}
  </main>
"""
    return page_shell(f"Move {move['number']} - Swingby Ground Service", body, move["key"])


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    MAIN.write_text(main_page(), encoding="utf-8")
    STRATEGY.write_text(strategy_page(), encoding="utf-8")
    for move in MOVES:
        move["file"].write_text(move_page(move), encoding="utf-8")
    for path in [MAIN, STRATEGY, MOVE_M01, MOVE_00, MOVE_01, MOVE_02, MOVE_03]:
        print(path)


if __name__ == "__main__":
    main()
