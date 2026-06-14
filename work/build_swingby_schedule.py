import base64
from html import escape
import io
from pathlib import Path
import urllib.request

from PIL import Image, ImageChops, ImageOps


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
ASSET_CACHE = ROOT / "work" / "regulation_assets"
LOGO_SRC = ROOT / "work" / "swingby_icon_white_transparent.png"
HTML_OUT = OUT / "tour_de_fukushima_2026_swingby_schedule.html"
HTML_PUBLIC_OUT = OUT / "tour_de_fukushima_2026_swingby_schedule_public.html"


PUBLIC_REPLACEMENTS = [
    ("景ちゃん応援プロジェクト 実施スケジュール | Swingby Support Team", "Swingby応援プロジェクト 実施スケジュール | Swingby Support Team"),
    ("<strong>景ちゃん応援プロジェクト</strong>", "<strong>Swingby応援プロジェクト</strong>"),
    ("<h1>景ちゃん応援プロジェクト<br>実施スケジュール</h1>", "<h1>Swingby応援プロジェクト<br>実施スケジュール</h1>"),
    (
        "対象選手を景ちゃん1名に絞り、Swingbyチームで当日の応援移動を運用するための実施資料です。安全、規制順守、予定破綻の回避を優先し、RT1改の4回視認を基本方針とします。",
        "応援対象選手1名を安全に応援するための実施資料です。交通規制の順守と計画遅延の回避を優先し、4地点での応援を基本方針とします。",
    ),
    ("大会日 2026-06-14", "大会日 2026年6月14日"),
    ("採用案 RT1改", "基本ルート 4地点"),
    ("目標 4回視認", "目標 4回応援"),
    ("最終帰還 08:20前", "楢葉帰還 08:20目安"),
    ("<h2>Mission</h2>", "<h2>実施方針</h2>"),
    ("<h2>Schedule</h2>", "<h2>当日スケジュール</h2>"),
    ("<h2>Route Overview</h2>", "<h2>ルート概要</h2>"),
    ("<h2>Decision Points</h2>", "<h2>判断基準</h2>"),
    ("<h2>Traffic Regulations</h2>", "<h2>交通規制資料</h2>"),
    ("<h2>Checklist</h2>", "<h2>当日チェック</h2>"),
    ("<h2>Sources</h2>", "<h2>参照情報</h2>"),
    ("景ちゃんを見つけたら長居せず、次の合流点へ移る。", "対象選手を確認したら長居せず、次の合流点へ移る。"),
    (
        "この計画は、景ちゃんの通過確認と声掛けを最大化するためのチーム運用資料です。後続集団の観戦は目的に含めません。",
        "この計画は、対象選手の通過確認と声掛けを中心にした応援実施資料です。長時間の観戦より、安全な移動と次地点への余裕を優先します。",
    ),
    (
        "車移動は規制区間へ入らず、路上駐車や私有地への無断駐車をしない前提で組みます。迷った場合は、応援回数より安全と離脱しやすさを優先します。",
        "車移動は規制区間へ入らず、路上駐車や私有地への無断駐車をしない前提で組みます。迷った場合は、安全と離脱しやすさを優先します。",
    ),
    ('<div class="fact"><small>対象</small><strong>景ちゃん</strong></div>', '<div class="fact"><small>対象</small><strong>選手1名</strong></div>'),
    ("<div class=\"fact\"><small>基本方針</small><strong>RT1改</strong></div>", "<div class=\"fact\"><small>基本方針</small><strong>4地点</strong></div>"),
    ("<div class=\"fact\"><small>成立性</small><strong>4回視認</strong></div>", "<div class=\"fact\"><small>想定応援</small><strong>4回</strong></div>"),
    ("当日はこの順番を基本に動く。現地共有に使う地点名だけを表示。", "当日はこの順番を基本に動く。現地共有に必要な地点名だけを表示する。"),
    (
        "天神岬スポーツ公園の奥側へ入りすぎない。出走前の声掛け後、富岡方面へ抜けることを優先する。",
        "天神岬スポーツ公園周辺では、出走後に富岡方面へ抜けやすい位置を優先する。",
    ),
    ("迷ったら、会場に近い場所より離脱しやすい場所を選ぶ。", "迷った場合は、会場に近い場所より離脱しやすい場所を選ぶ。"),
    ("出走前に景ちゃんへ声掛け", "出走前に対象選手へ声掛け"),
    ("体調、服装、集団位置を確認。ここで1回として数える。", "服装や出走位置を確認。ここを1回目の応援地点とする。"),
    (
        "景ちゃんを確認したら撮影を粘らず撤収。ここが遅れると馬事公苑の成功率が下がる。",
        "対象選手を確認後、速やかに撤収する。ここが遅れると馬事公苑到着の余裕が小さくなる。",
    ),
    (
        "南相馬IC側から規制外で接近。景ちゃん確認後は山側を追わず、楢葉へ戻る。",
        "南相馬IC側から規制外で接近。対象選手確認後は追加地点へ向かわず、楢葉へ戻る。",
    ),
    (
        "あおぞらこども園駐車場側を第一候補にする。ここからは徒歩で終盤へ向かう。",
        "楢葉側で駐車可能な場所を確保し、ここからは徒歩で終盤へ向かう。",
    ),
    (
        "東北電子楢葉工場付近から徒歩観戦。フィニッシュ観戦は徒歩時間に余裕がある場合のみ。",
        "楢葉終盤は徒歩で観戦する。フィニッシュ付近は現地誘導と徒歩時間に余裕がある場合のみ。",
    ),
    ("判断ルールは時刻と状況で共有する。", "判断ルールは時刻を基準に共有する。"),
    ("馬事公苑で撤収できない場合、葛尾・都路方面は検討せず楢葉へ戻る。", "馬事公苑で撤収できない場合、葛尾・都路方面へは向かわず楢葉へ戻る。"),
    (
        "当日判断に必要な規制図を、資料内で確認できるようにまとめる。",
        "公式・自治体等が公表している規制図を、資料内で確認できるようにまとめる。",
    ),
    ("6月14日 05:15〜10:55、浜通り広域で時差式交通規制。RT1改の全体確認に使う。", "6月14日 05:15〜10:55、浜通り広域で時差式交通規制。移動計画の全体確認に使う。"),
    ("国道6号、県道254号、浜街道方面 05:50〜07:40頃。伝承館追加案の確認資料。", "国道6号、県道254号、浜街道方面 05:50〜07:40頃。双葉町内規制の確認資料。"),
    ("07:10〜09:40頃。山側へ追加移動しない判断の確認資料。", "07:10〜09:40頃。葛尾村内規制の確認資料。"),
    ("07:30〜11:00頃。都路方面を採用しない判断の確認資料。", "07:30〜11:00頃。田村市内規制の確認資料。"),
    ("5回以上の検証", "追加地点の検討結果"),
    ("候補名で整理し、不要な管理番号は表示しない。", "追加地点は時間差、規制、徒歩移動の余裕から判断する。"),
    ("時間差/道路下限", "時間差/移動目安"),
    ("判定", "結果"),
    ("採用しない", "不採用"),
    ("選手差 約18-19分 / 車下限 20.6分", "通過差 約18〜19分 / 車移動目安 20.6分"),
    ("伝承館→SP2 車下限 26.8分", "伝承館→SP2 車移動目安 26.8分"),
    ("選手差 約18分 / 車下限 12.2分", "通過差 約18分 / 車移動目安 12.2分"),
    ("SP3→FINISH分割", "SP3→フィニッシュ分割"),
    ("SP3→FINISH 約2.7km / 車下限 4.1分", "SP3→フィニッシュ 約2.7km / 車移動目安 4.1分"),
    ("時間だけなら可能性はあるが、57-70km区間の規制と競合する。", "時間上の余地はあるが、該当区間の規制と競合する。"),
    ("終盤規制内で車移動できず、徒歩でもトップ選手の残り時間に間に合いにくい。", "終盤規制内で車移動できず、徒歩移動だけでは残り時間に余裕がない。"),
    ("景ちゃんのウェア、バイク、ヘルメット色を写真で確認", "対象選手のウェア、バイク、ヘルメット色を写真で確認"),
    (
        "この資料はSwingbyチーム内の応援実施計画です。大会主催者、警察、自治体、現地スタッフの案内を必ず優先してください。",
        "この資料はSwingbyの応援実施用資料であり、大会公式案内ではありません。大会主催者、警察、自治体、現地スタッフの案内を必ず優先してください。",
    ),
]


REGULATION_DOCS = [
    {
        "slug": "overall",
        "title": "交通規制全体マップ",
        "publisher": "大会公式交通規制ページ",
        "summary": "6月14日 05:15〜10:55、浜通り広域で時差式交通規制。RT1改の全体確認に使う。",
        "image_url": "https://fukushima-cycle-series.jp/wp-content/uploads/2025/07/113fc5ccb4b3ed714102982152aa442b.jpg",
        "page_url": "https://fukushima-cycle-series.jp/event5cp/1654/",
    },
    {
        "slug": "naraha",
        "title": "楢葉町 交通規制マップ",
        "publisher": "楢葉町 / 大会公式交通規制ページ",
        "summary": "浜街道方面 05:15〜06:30頃、県道244号・県道35号山麓線方面 08:15〜10:55頃。",
        "image_url": "https://fukushima-cycle-series.jp/wp-content/uploads/2025/07/f77b6052c3f9f4062f5951de7270d3a3.jpg",
        "page_url": "https://www.town.naraha.lg.jp/cat426/009854.html",
        "file_url": "https://www.town.naraha.lg.jp/Files/2026/2604%E3%83%84%E3%83%BC%E3%83%AB%E3%83%89%E3%81%B5%E3%81%8F%E3%81%97%E3%81%BE%E3%83%9E%E3%83%83%E3%83%9708-%E6%A5%A2%E8%91%89%E7%94%BA_page-0001%2B%281%29.pdf",
    },
    {
        "slug": "tomioka",
        "title": "富岡町 交通規制情報",
        "publisher": "富岡町 / 大会公式交通規制ページ",
        "summary": "浜街道方面 05:40〜07:00頃、県道35号山麓線方面 07:50〜11:20頃。",
        "image_url": "https://fukushima-cycle-series.jp/wp-content/uploads/2025/07/e4b22181c5ec4815f3c866b53ed3be5a.jpg",
        "page_url": "https://www.tomioka-town.jp/soshiki/shogaigakushu/9715.html",
        "file_url": "https://www.tomioka-town.jp/uploaded/attachment/7914.pdf",
    },
    {
        "slug": "okuma",
        "title": "大熊町 交通規制マップ",
        "publisher": "大会公式交通規制ページ / 大熊町ほか",
        "summary": "国道6号方面 05:40〜07:00頃、国道288号・県道35号山麓線方面 07:50〜11:20頃。",
        "image_url": "https://fukushima-cycle-series.jp/wp-content/uploads/2025/07/25bfa857e4a8ca54baa91507c1174a33-1024x725.jpg",
        "page_url": "https://fukushima-cycle-series.jp/event5cp/1654/",
    },
    {
        "slug": "futaba",
        "title": "双葉町 交通規制マップ",
        "publisher": "大会公式交通規制ページ / 双葉町ほか",
        "summary": "国道6号、県道254号、浜街道方面 05:50〜07:40頃。伝承館追加案の確認資料。",
        "image_url": "https://fukushima-cycle-series.jp/wp-content/uploads/2025/07/7eef8f85c23444bcbc5802c0bafcd13b-725x1024.jpg",
        "page_url": "https://fukushima-cycle-series.jp/event5cp/1654/",
    },
    {
        "slug": "katsurao",
        "title": "葛尾村 交通規制マップ",
        "publisher": "大会公式交通規制ページ / 葛尾村ほか",
        "summary": "07:10〜09:40頃。山側へ追加移動しない判断の確認資料。",
        "image_url": "https://fukushima-cycle-series.jp/wp-content/uploads/2025/07/63463bded457f494f0a942076299ce24-1.jpg",
        "page_url": "https://fukushima-cycle-series.jp/event5cp/1654/",
    },
    {
        "slug": "tamura",
        "title": "田村市 交通規制マップ",
        "publisher": "大会公式交通規制ページ / 田村市ほか",
        "summary": "07:30〜11:00頃。都路方面を採用しない判断の確認資料。",
        "image_url": "https://fukushima-cycle-series.jp/wp-content/uploads/2025/07/4144a713038c08200313b2d83ee84625-1.jpg",
        "page_url": "https://fukushima-cycle-series.jp/event5cp/1654/",
    },
]


def make_logo_data_url() -> str:
    image = Image.open(LOGO_SRC).convert("RGBA")
    bg = Image.new("RGBA", image.size, (255, 255, 255, 255))
    diff = ImageChops.difference(image, bg).convert("L")
    bbox = diff.point(lambda p: 255 if p > 18 else 0).getbbox()
    if bbox is None:
        cropped = image
    else:
        pad = 90
        left = max(0, bbox[0] - pad)
        top = max(0, bbox[1] - pad)
        right = min(image.width, bbox[2] + pad)
        bottom = min(image.height, bbox[3] + pad)
        cropped = image.crop((left, top, right, bottom))

    if cropped.width > 760:
        height = round(cropped.height * 760 / cropped.width)
        cropped = cropped.resize((760, height), Image.Resampling.LANCZOS)

    buffer = io.BytesIO()
    cropped.save(buffer, format="PNG", optimize=True)
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def fetch_binary(url: str) -> bytes:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def make_image_data_url(doc: dict[str, str]) -> str:
    ASSET_CACHE.mkdir(parents=True, exist_ok=True)
    cache_path = ASSET_CACHE / f"{doc['slug']}.jpg"
    if not cache_path.exists():
        raw = fetch_binary(doc["image_url"])
        image = Image.open(io.BytesIO(raw))
        image = ImageOps.exif_transpose(image).convert("RGB")
        max_side = 1400
        if max(image.size) > max_side:
            scale = max_side / max(image.size)
            image = image.resize(
                (round(image.width * scale), round(image.height * scale)),
                Image.Resampling.LANCZOS,
            )
        image.save(cache_path, format="JPEG", quality=88, optimize=True, progressive=True)

    encoded = base64.b64encode(cache_path.read_bytes()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


def make_regulation_docs() -> list[dict[str, str]]:
    docs = []
    for doc in REGULATION_DOCS:
        item = dict(doc)
        item["image_data"] = make_image_data_url(item)
        docs.append(item)
    return docs


def regulation_docs_html(docs: list[dict[str, str]]) -> str:
    cards = []
    for doc in docs:
        links = [
            f'<a class="btn" href="{escape(doc["page_url"])}" target="_blank" rel="noopener">発表ページ</a>'
        ]
        if doc.get("file_url"):
            links.append(
                f'<a class="btn" href="{escape(doc["file_url"])}" target="_blank" rel="noopener">原本PDF</a>'
            )
        cards.append(
            f"""
          <article class="reg-card">
            <div class="reg-head">
              <div>
                <p class="reg-publisher">{escape(doc["publisher"])}</p>
                <h3>{escape(doc["title"])}</h3>
              </div>
              <span class="reg-badge">規制図</span>
            </div>
            <p class="reg-summary">{escape(doc["summary"])}</p>
            <div class="reg-image-frame">
              <img src="{doc["image_data"]}" alt="{escape(doc["title"])}">
            </div>
            <div class="reg-links">{"".join(links)}</div>
          </article>"""
        )
    return "\n".join(cards)


def build_html() -> str:
    logo = make_logo_data_url()
    regulation_docs = make_regulation_docs()
    return f"""<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>景ちゃん応援プロジェクト 実施スケジュール | Swingby Support Team</title>
  <style>
    :root {{
      --paper: #ffffff;
      --page: #f5f6f7;
      --ink: #17191d;
      --muted: #66707c;
      --line: #d9dee5;
      --soft: #eef2f5;
      --rider: #147f96;
      --car: #d28a17;
      --sp0: #5369b6;
      --sp2: #258263;
      --sp3: #b4403b;
      --note: #f9f3e9;
      --danger-soft: #fff4f1;
      --ok-soft: #eef8f2;
      --shadow: 0 12px 28px rgba(20, 24, 31, .08);
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      color: var(--ink);
      background: var(--page);
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      line-height: 1.65;
      letter-spacing: 0;
    }}
    a {{ color: #2459c7; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .wrap {{ max-width: 1120px; margin: 0 auto; padding: 0 18px; }}
    .topbar {{
      position: sticky;
      top: 0;
      z-index: 20;
      background: rgba(255, 255, 255, .94);
      border-bottom: 1px solid var(--line);
      backdrop-filter: blur(12px);
    }}
    .topbar-inner {{
      min-height: 64px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
    }}
    .brand {{
      display: inline-flex;
      align-items: center;
      gap: 12px;
      min-width: 0;
      color: var(--ink);
      font-weight: 820;
    }}
    .brand img {{ width: 48px; height: 48px; object-fit: contain; display: block; }}
    .brand span {{ display: block; font-size: 14px; color: var(--muted); font-weight: 720; }}
    .brand strong {{ display: block; font-size: 17px; line-height: 1.15; }}
    .nav {{
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
      justify-content: flex-end;
    }}
    .btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 40px;
      padding: 8px 12px;
      border: 1px solid var(--line);
      border-radius: 6px;
      background: var(--paper);
      color: var(--ink);
      font-size: 13px;
      font-weight: 760;
      box-shadow: 0 2px 8px rgba(20, 24, 31, .05);
      cursor: pointer;
      white-space: nowrap;
    }}
    .btn.primary {{ background: #15171b; color: #fff; border-color: #15171b; }}
    .btn:hover {{ text-decoration: none; background: #f8fafc; }}
    .btn.primary:hover {{ background: #2c3138; }}
    .hero {{
      background: var(--paper);
      border-bottom: 1px solid var(--line);
    }}
    .hero-grid {{
      display: grid;
      grid-template-columns: minmax(0, .95fr) minmax(340px, 1.05fr);
      gap: 30px;
      align-items: center;
      min-height: 520px;
      padding: 44px 0 34px;
    }}
    .eyebrow {{
      margin: 0 0 14px;
      color: var(--muted);
      font-size: 13px;
      font-weight: 820;
    }}
    h1 {{
      margin: 0;
      font-size: 42px;
      line-height: 1.12;
      letter-spacing: 0;
    }}
    .lead {{
      margin: 18px 0 0;
      color: #4f5965;
      font-size: 16px;
      max-width: 680px;
    }}
    .meta-strip {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-top: 24px;
    }}
    .pill {{
      display: inline-flex;
      align-items: center;
      gap: 7px;
      min-height: 32px;
      padding: 6px 10px;
      border: 1px solid var(--line);
      border-radius: 999px;
      background: #fbfcfd;
      color: #3d4651;
      font-size: 13px;
      font-weight: 760;
      white-space: nowrap;
    }}
    .logo-panel {{
      width: 112px;
      height: 112px;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fff;
      display: grid;
      place-items: center;
      box-shadow: 0 8px 18px rgba(20, 24, 31, .07);
      margin-bottom: 22px;
    }}
    .logo-panel img {{ width: 92px; height: 92px; object-fit: contain; display: block; }}
    .hero-map {{
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fbfcfd;
      box-shadow: var(--shadow);
      overflow: hidden;
    }}
    .hero-map svg {{ display: block; width: 100%; height: auto; }}
    .section {{
      padding: 46px 0;
      border-bottom: 1px solid var(--line);
    }}
    .section.alt {{ background: #fff; }}
    .section-title {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) minmax(220px, .36fr);
      gap: 24px;
      align-items: end;
      margin-bottom: 22px;
    }}
    h2 {{
      margin: 0;
      font-size: 28px;
      line-height: 1.22;
      letter-spacing: 0;
    }}
    .section-title p {{
      margin: 0;
      color: var(--muted);
      font-size: 14px;
    }}
    .mission {{
      display: grid;
      grid-template-columns: 1.1fr .9fr;
      gap: 18px;
      align-items: stretch;
    }}
    .mission-copy {{
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fff;
      padding: 24px;
      box-shadow: var(--shadow);
    }}
    .mission-copy p {{ margin: 0 0 12px; }}
    .mission-copy p:last-child {{ margin-bottom: 0; }}
    .facts {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;
    }}
    .fact {{
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fff;
      padding: 16px;
    }}
    .fact small {{
      display: block;
      color: var(--muted);
      font-size: 12px;
      font-weight: 760;
    }}
    .fact strong {{
      display: block;
      margin-top: 4px;
      font-size: 22px;
      line-height: 1.15;
    }}
    .timeline {{
      display: grid;
      gap: 12px;
    }}
    .stop {{
      display: grid;
      grid-template-columns: 98px minmax(0, 1fr) minmax(170px, .36fr);
      gap: 16px;
      align-items: stretch;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fff;
      padding: 14px;
      box-shadow: 0 8px 18px rgba(20, 24, 31, .05);
    }}
    .time {{
      border-radius: 6px;
      background: #17191d;
      color: #fff;
      display: grid;
      place-items: center;
      text-align: center;
      min-height: 76px;
      font-weight: 860;
      line-height: 1.1;
    }}
    .time span {{
      display: block;
      margin-top: 6px;
      color: rgba(255,255,255,.72);
      font-size: 11px;
      font-weight: 760;
    }}
    .stop-main h3 {{
      margin: 0 0 8px;
      font-size: 18px;
      line-height: 1.25;
    }}
    .stop-main p {{
      margin: 0;
      color: #505b68;
      font-size: 14px;
    }}
    .tag {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-width: 46px;
      min-height: 24px;
      margin-right: 8px;
      border-radius: 999px;
      color: #fff;
      font-size: 12px;
      font-weight: 840;
      vertical-align: 1px;
    }}
    .sp0 {{ background: var(--sp0); }}
    .sp1 {{ background: var(--rider); }}
    .sp2 {{ background: var(--sp2); }}
    .sp3 {{ background: var(--sp3); }}
    .note {{
      border-left: 4px solid #c7751b;
      background: var(--note);
      border-radius: 6px;
      padding: 10px 12px;
      color: #55360f;
      font-size: 13px;
      font-weight: 740;
      align-self: center;
    }}
    .route-card {{
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fff;
      overflow: hidden;
      box-shadow: var(--shadow);
    }}
    .route-card svg {{ display: block; width: 100%; height: auto; }}
    .route-legend {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      padding: 14px 16px 16px;
      border-top: 1px solid var(--line);
      color: #46505d;
      font-size: 13px;
      font-weight: 760;
    }}
    .dot {{
      width: 9px;
      height: 9px;
      border-radius: 50%;
      display: inline-block;
      margin-right: 6px;
      vertical-align: 1px;
    }}
    .dot.rider {{ background: var(--rider); }}
    .dot.car {{ background: var(--car); }}
    .dot.walk {{ background: #a9b6c7; }}
    .decision-grid {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 12px;
    }}
    .decision {{
      border-left: 4px solid #c7751b;
      background: #fff;
      border-radius: 8px;
      padding: 16px;
      box-shadow: 0 8px 18px rgba(20, 24, 31, .05);
    }}
    .decision.ok {{ border-left-color: #258263; background: var(--ok-soft); }}
    .decision strong {{ display: block; font-size: 18px; line-height: 1.2; }}
    .decision p {{ margin: 8px 0 0; color: #4f5965; font-size: 14px; }}
    .reg-list {{
      display: grid;
      gap: 18px;
    }}
    .reg-card {{
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fff;
      padding: 16px;
      box-shadow: 0 8px 18px rgba(20, 24, 31, .05);
    }}
    .reg-head {{
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 14px;
      margin-bottom: 8px;
    }}
    .reg-head h3 {{
      margin: 2px 0 0;
      font-size: 18px;
      line-height: 1.24;
    }}
    .reg-publisher {{
      margin: 0;
      color: var(--muted);
      font-size: 12px;
      font-weight: 800;
    }}
    .reg-badge {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 28px;
      padding: 4px 9px;
      border-radius: 999px;
      background: #eef2f5;
      color: #3d4651;
      font-size: 12px;
      font-weight: 820;
      white-space: nowrap;
    }}
    .reg-summary {{
      margin: 0 0 12px;
      color: #4f5965;
      font-size: 14px;
    }}
    .reg-image-frame {{
      overflow: hidden;
      border: 1px solid var(--line);
      border-radius: 6px;
      background: #eef2f5;
    }}
    .reg-image-frame img {{
      display: block;
      width: 100%;
      max-width: 100%;
      height: auto;
    }}
    .reg-links {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-top: 12px;
    }}
    .table-wrap {{
      overflow: hidden;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fff;
      box-shadow: 0 8px 18px rgba(20, 24, 31, .05);
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }}
    th, td {{
      padding: 13px 14px;
      border-bottom: 1px solid var(--line);
      text-align: left;
      vertical-align: top;
    }}
    th {{
      background: #eef2f5;
      color: #3b4653;
      font-size: 12px;
      font-weight: 820;
    }}
    tr:last-child td {{ border-bottom: 0; }}
    .verdict {{
      display: inline-flex;
      border-radius: 999px;
      padding: 4px 9px;
      background: var(--danger-soft);
      color: #8f2b20;
      font-size: 12px;
      font-weight: 820;
      white-space: nowrap;
    }}
    .checklist {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 10px;
    }}
    .checklist label {{
      display: flex;
      gap: 10px;
      align-items: flex-start;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fff;
      padding: 14px;
      color: #404a55;
      font-size: 14px;
    }}
    .checklist input {{ margin-top: 5px; transform: scale(1.12); }}
    .sources {{
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      margin-top: 14px;
    }}
    .disclaimer {{
      margin-top: 18px;
      color: var(--muted);
      font-size: 13px;
    }}
    .bottom-nav {{
      display: none;
      position: fixed;
      left: 10px;
      right: 10px;
      bottom: 10px;
      z-index: 30;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 6px;
      padding: 7px;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: rgba(255,255,255,.96);
      backdrop-filter: blur(12px);
      box-shadow: 0 12px 26px rgba(20, 24, 31, .14);
    }}
    .bottom-nav .btn {{ min-width: 0; padding: 7px 6px; font-size: 12px; box-shadow: none; }}
    @media (max-width: 860px) {{
      .wrap {{ padding: 0 14px; }}
      .topbar-inner {{ min-height: 58px; }}
      .brand img {{ width: 42px; height: 42px; }}
      .brand strong {{ font-size: 15px; }}
      .brand span {{ display: none; }}
      .hero-grid {{ grid-template-columns: 1fr; min-height: 0; gap: 22px; padding: 28px 0 24px; }}
      .logo-panel {{ width: 86px; height: 86px; margin-bottom: 16px; }}
      .logo-panel img {{ width: 70px; height: 70px; }}
      h1 {{ font-size: 31px; }}
      .lead {{ font-size: 15px; }}
      .section {{ padding: 32px 0; }}
      .section-title {{ grid-template-columns: 1fr; gap: 8px; margin-bottom: 16px; }}
      h2 {{ font-size: 23px; }}
      .mission {{ grid-template-columns: 1fr; }}
      .facts {{ grid-template-columns: 1fr 1fr; }}
      .stop {{ grid-template-columns: 72px minmax(0, 1fr); gap: 12px; }}
      .time {{ min-height: 70px; font-size: 14px; }}
      .note {{ grid-column: 1 / -1; }}
      .decision-grid {{ grid-template-columns: 1fr; }}
      .checklist {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 640px) {{
      .topbar .nav {{ display: none; }}
      .bottom-nav {{ display: grid; }}
      body {{ padding-bottom: 72px; }}
    }}
    @media (max-width: 560px) {{
      .facts {{ grid-template-columns: 1fr; }}
      .meta-strip {{ gap: 6px; }}
      .pill {{ font-size: 12px; white-space: normal; }}
      .mission-copy {{ padding: 18px; }}
      .stop-main h3 {{ font-size: 16px; }}
      .stop-main p {{ font-size: 13px; }}
      .reg-card {{ padding: 12px; }}
      .reg-head {{ display: block; }}
      .reg-badge {{ margin-top: 8px; }}
      table, thead, tbody, tr, th, td {{ display: block; }}
      thead {{ display: none; }}
      tr {{ border-bottom: 1px solid var(--line); padding: 12px 14px; }}
      tr:last-child {{ border-bottom: 0; }}
      td {{ border: 0; padding: 4px 0; }}
      td::before {{
        content: attr(data-label);
        display: block;
        color: var(--muted);
        font-size: 11px;
        font-weight: 820;
      }}
    }}
    @media print {{
      .topbar, .bottom-nav {{ display: none; }}
      body {{ background: #fff; padding: 0; }}
      .hero, .section {{ border-bottom: 1px solid #ddd; }}
      .stop, .mission-copy, .fact, .route-card, .decision, .reg-card, .table-wrap {{ box-shadow: none; }}
      a {{ color: #000; text-decoration: underline; }}
    }}
  </style>
</head>
<body>
  <div class="topbar">
    <div class="wrap topbar-inner">
      <a class="brand" href="#top" aria-label="Swingby Support Team">
        <img src="{logo}" alt="Swingby">
        <span>Support Team</span>
        <strong>景ちゃん応援プロジェクト</strong>
      </a>
      <nav class="nav" aria-label="ページ内ナビゲーション">
        <a class="btn" href="#schedule">予定</a>
        <a class="btn" href="#route">地図</a>
        <a class="btn" href="#decision">判断</a>
        <a class="btn" href="#regulations">規制</a>
        <button class="btn" type="button" onclick="window.print()">印刷</button>
      </nav>
    </div>
  </div>

  <header class="hero" id="top">
    <div class="wrap hero-grid">
      <div>
        <div class="logo-panel"><img src="{logo}" alt="Swingby"></div>
        <p class="eyebrow">Tour de Fukushima 2026 GF140 / Swingby Support Team</p>
        <h1>景ちゃん応援プロジェクト<br>実施スケジュール</h1>
        <p class="lead">対象選手を景ちゃん1名に絞り、Swingbyチームで当日の応援移動を運用するための実施資料です。安全、規制順守、予定破綻の回避を優先し、RT1改の4回視認を基本方針とします。</p>
        <div class="meta-strip" aria-label="概要">
          <span class="pill">大会日 2026-06-14</span>
          <span class="pill">採用案 RT1改</span>
          <span class="pill">目標 4回視認</span>
          <span class="pill">最終帰還 08:20前</span>
        </div>
      </div>
      <div class="hero-map" aria-label="ルート概要">
        {route_svg()}
      </div>
    </div>
  </header>

  <main>
    <section class="section alt" id="mission">
      <div class="wrap">
        <div class="section-title">
          <h2>Mission</h2>
          <p>景ちゃんを見つけたら長居せず、次の合流点へ移る。</p>
        </div>
        <div class="mission">
          <div class="mission-copy">
            <p>この計画は、景ちゃんの通過確認と声掛けを最大化するためのチーム運用資料です。後続集団の観戦は目的に含めません。</p>
            <p>車移動は規制区間へ入らず、路上駐車や私有地への無断駐車をしない前提で組みます。迷った場合は、応援回数より安全と離脱しやすさを優先します。</p>
          </div>
          <div class="facts">
            <div class="fact"><small>対象</small><strong>景ちゃん</strong></div>
            <div class="fact"><small>運用</small><strong>普通車1台</strong></div>
            <div class="fact"><small>基本方針</small><strong>RT1改</strong></div>
            <div class="fact"><small>成立性</small><strong>4回視認</strong></div>
          </div>
        </div>
      </div>
    </section>

    <section class="section" id="schedule">
      <div class="wrap">
        <div class="section-title">
          <h2>Schedule</h2>
          <p>当日はこの順番を基本に動く。現地共有に使う地点名だけを表示。</p>
        </div>
        <div class="timeline">
          <article class="stop">
            <div class="time">04:20<span>準備</span></div>
            <div class="stop-main">
              <h3>楢葉側で離脱しやすい位置へ車を置く</h3>
              <p>天神岬スポーツ公園の奥側へ入りすぎない。出走前の声掛け後、富岡方面へ抜けることを優先する。</p>
            </div>
            <div class="note">迷ったら、会場に近い場所より離脱しやすい場所を選ぶ。</div>
          </article>
          <article class="stop">
            <div class="time">04:40<br>04:55<span>SP0</span></div>
            <div class="stop-main">
              <h3><span class="tag sp0">SP0</span>出走前に景ちゃんへ声掛け</h3>
              <p>体調、服装、集団位置を確認。ここで1回として数える。</p>
            </div>
            <div class="note">05:05までに楢葉側を離脱できる状態にする。</div>
          </article>
          <article class="stop">
            <div class="time">05:58<br>06:02<span>SP1</span></div>
            <div class="stop-main">
              <h3><span class="tag sp1">SP1</span>富岡総合スポーツセンター付近</h3>
              <p>景ちゃんを確認したら撮影を粘らず撤収。ここが遅れると馬事公苑の成功率が下がる。</p>
            </div>
            <div class="note">06:05離脱を目安にする。</div>
          </article>
          <article class="stop">
            <div class="time">06:58<br>07:08<span>SP2</span></div>
            <div class="stop-main">
              <h3><span class="tag sp2">SP2</span>南相馬市馬事公苑付近</h3>
              <p>南相馬IC側から規制外で接近。景ちゃん確認後は山側を追わず、楢葉へ戻る。</p>
            </div>
            <div class="note">07:12までに撤収する。</div>
          </article>
          <article class="stop">
            <div class="time">08:05<br>08:20<span>帰還</span></div>
            <div class="stop-main">
              <h3>楢葉側へ戻り、車移動を終了</h3>
              <p>あおぞらこども園駐車場側を第一候補にする。ここからは徒歩で終盤へ向かう。</p>
            </div>
            <div class="note">08:20以降は車で追加移動しない。</div>
          </article>
          <article class="stop">
            <div class="time">08:45<br>08:55<span>SP3</span></div>
            <div class="stop-main">
              <h3><span class="tag sp3">SP3</span>楢葉終盤またはフィニッシュ付近</h3>
              <p>東北電子楢葉工場付近から徒歩観戦。フィニッシュ観戦は徒歩時間に余裕がある場合のみ。</p>
            </div>
            <div class="note">終盤は現地誘導を優先する。</div>
          </article>
        </div>
      </div>
    </section>

    <section class="section alt" id="route">
      <div class="wrap">
        <div class="section-title">
          <h2>Route Overview</h2>
          <p>選手コースと応援車ルートを同時に見るための模式図。</p>
        </div>
        <div class="route-card">
          {route_svg()}
          <div class="route-legend">
            <span><i class="dot rider"></i>選手コース</span>
            <span><i class="dot car"></i>応援車ルート</span>
            <span><i class="dot walk"></i>車移動を終え、徒歩へ切り替える領域</span>
          </div>
        </div>
      </div>
    </section>

    <section class="section" id="decision">
      <div class="wrap">
        <div class="section-title">
          <h2>Decision Points</h2>
          <p>判断ルールは時刻と状況で共有する。</p>
        </div>
        <div class="decision-grid">
          <div class="decision"><strong>05:05</strong><p>楢葉側を離脱できない場合、富岡での観戦を見送る。</p></div>
          <div class="decision"><strong>06:05</strong><p>富岡を離脱できない場合、馬事公苑での観戦を見送る。</p></div>
          <div class="decision"><strong>07:12</strong><p>馬事公苑で撤収できない場合、葛尾・都路方面は検討せず楢葉へ戻る。</p></div>
          <div class="decision ok"><strong>08:20</strong><p>楢葉側に戻れたら車移動を終了し、徒歩観戦に切り替える。</p></div>
        </div>
      </div>
    </section>

    <section class="section alt" id="regulations">
      <div class="wrap">
        <div class="section-title">
          <h2>Traffic Regulations</h2>
          <p>当日判断に必要な規制図を、資料内で確認できるようにまとめる。</p>
        </div>
        <div class="reg-list">
{regulation_docs_html(regulation_docs)}
        </div>
      </div>
    </section>

    <section class="section" id="feasibility">
      <div class="wrap">
        <div class="section-title">
          <h2>5回以上の検証</h2>
          <p>候補名で整理し、不要な管理番号は表示しない。</p>
        </div>
        <div class="table-wrap">
          <table>
            <thead><tr><th>候補</th><th>狙い</th><th>時間差/道路下限</th><th>判定</th><th>理由</th></tr></thead>
            <tbody>
              <tr><td data-label="候補">SP1→伝承館</td><td data-label="狙い">富岡km11の後に伝承館km25を追加</td><td data-label="時間差">選手差 約18-19分 / 車下限 20.6分</td><td data-label="判定"><span class="verdict">採用しない</span></td><td data-label="理由">駐車、徒歩、撤収を含める前から時間が不足する。</td></tr>
              <tr><td data-label="候補">SP0→伝承館→SP2</td><td data-label="狙い">富岡を見送って伝承館を見る</td><td data-label="時間差">伝承館→SP2 車下限 26.8分</td><td data-label="判定"><span class="verdict">採用しない</span></td><td data-label="理由">成立しても総数は4回止まり。駐車・離脱リスクだけが増える。</td></tr>
              <tr><td data-label="候補">SP2→114号</td><td data-label="狙い">馬事公苑km57の後に114号km70を追加</td><td data-label="時間差">選手差 約18分 / 車下限 12.2分</td><td data-label="判定"><span class="verdict">採用しない</span></td><td data-label="理由">時間だけなら可能性はあるが、57-70km区間の規制と競合する。</td></tr>
              <tr><td data-label="候補">SP2→葛尾/都路</td><td data-label="狙い">山側で5回目を追加</td><td data-label="時間差">あぜりあ07:42-07:55 / 都路07:58-08:12</td><td data-label="判定"><span class="verdict">採用しない</span></td><td data-label="理由">山側規制と競合し、楢葉帰還の余裕も小さくなる。</td></tr>
              <tr><td data-label="候補">SP3→FINISH分割</td><td data-label="狙い">楢葉終盤とフィニッシュを別カウント</td><td data-label="時間差">SP3→FINISH 約2.7km / 車下限 4.1分</td><td data-label="判定"><span class="verdict">採用しない</span></td><td data-label="理由">終盤規制内で車移動できず、徒歩でもトップ選手の残り時間に間に合いにくい。</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="section" id="checklist">
      <div class="wrap">
        <div class="section-title">
          <h2>Checklist</h2>
          <p>当日朝に確認するもの。</p>
        </div>
        <div class="checklist">
          <label><input type="checkbox">景ちゃんのウェア、バイク、ヘルメット色を写真で確認</label>
          <label><input type="checkbox">富岡、馬事公苑、楢葉側の駐車候補を再確認</label>
          <label><input type="checkbox">公式交通規制図をスマートフォンに保存</label>
          <label><input type="checkbox">モバイルバッテリー、雨具、現金、飲料を準備</label>
        </div>
      </div>
    </section>

    <section class="section alt" id="sources">
      <div class="wrap">
        <div class="section-title">
          <h2>Sources</h2>
          <p>最終判断は公式情報と現地誘導を優先する。</p>
        </div>
        <div class="sources">
          <a class="btn" href="https://fukushima-cycle-series.jp/event5cp/395/" target="_blank" rel="noopener">公式タイムスケジュール</a>
          <a class="btn" href="https://fukushima-cycle-series.jp/event5cp/1654/" target="_blank" rel="noopener">公式交通規制</a>
          <a class="btn" href="https://www.town.naraha.lg.jp/cat426/009854.html" target="_blank" rel="noopener">楢葉町交通規制</a>
          <a class="btn" href="https://www.tomioka-town.jp/soshiki/shogaigakushu/9715.html" target="_blank" rel="noopener">富岡町交通規制</a>
          <a class="btn" href="./tour_de_fukushima_2026_3d_course_intro.html">3Dコース解説</a>
        </div>
        <p class="disclaimer">この資料はSwingbyチーム内の応援実施計画です。大会主催者、警察、自治体、現地スタッフの案内を必ず優先してください。</p>
      </div>
    </section>
  </main>

  <nav class="bottom-nav" aria-label="スマートフォン用ナビゲーション">
    <a class="btn primary" href="#schedule">予定</a>
    <a class="btn" href="#route">地図</a>
    <a class="btn" href="#regulations">規制</a>
    <button class="btn" type="button" onclick="window.print()">印刷</button>
  </nav>

  <script>
    document.querySelectorAll('.checklist input').forEach((input, index) => {{
      const key = `swingby-support-check-${{index}}`;
      input.checked = localStorage.getItem(key) === '1';
      input.addEventListener('change', () => localStorage.setItem(key, input.checked ? '1' : '0'));
    }});
  </script>
</body>
</html>
"""


def route_svg() -> str:
    return """<svg viewBox="0 0 1040 620" role="img" aria-label="選手コースと応援車ルート">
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
            <text x="510" y="233">選手コース</text>
            <text x="492" y="105">応援車ルート 常磐道優先</text>
            <text x="430" y="544">楢葉側へ戻った後は徒歩観戦</text>
          </g>
          <g fill="#e7edf3">
            <circle cx="224" cy="72" r="2"/><circle cx="250" cy="82" r="2"/><circle cx="286" cy="72" r="2"/>
            <circle cx="680" cy="530" r="2"/><circle cx="704" cy="548" r="2"/><circle cx="734" cy="532" r="2"/>
          </g>
        </svg>"""


def build_public_html() -> str:
    html = build_html()
    for before, after in PUBLIC_REPLACEMENTS:
        html = html.replace(before, after)
    return html.replace("景ちゃん", "対象選手")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    HTML_OUT.write_text(build_html(), encoding="utf-8")
    HTML_PUBLIC_OUT.write_text(build_public_html(), encoding="utf-8")
    print(HTML_OUT)
    print(HTML_PUBLIC_OUT)


if __name__ == "__main__":
    main()
