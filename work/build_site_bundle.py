from __future__ import annotations

import html
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
DIST = ROOT / "dist"


@dataclass(frozen=True)
class Page:
    route: str
    file_name: str
    label: str


PAGES: tuple[Page, ...] = (
    Page("main", "tour_de_fukushima_2026_swingby_schedule_navy_lime_ops.html", "Main"),
    Page("strategy", "tour_de_fukushima_2026_ground_service_strategy_navy_lime_ops.html", "Strategy"),
    Page("move-m01", "tour_de_fukushima_2026_ground_service_move_m01_navy_lime_ops.html", "Move -01"),
    Page("move-00", "tour_de_fukushima_2026_ground_service_move_00_navy_lime_ops.html", "Move 00"),
    Page("move-01", "tour_de_fukushima_2026_ground_service_move_01_navy_lime_ops.html", "Move 01"),
    Page("move-02", "tour_de_fukushima_2026_ground_service_move_02_navy_lime_ops.html", "Move 02"),
    Page("move-03", "tour_de_fukushima_2026_ground_service_move_03_navy_lime_ops.html", "Move 03"),
)


HTML_ATTR_RE = re.compile(
    r"(?P<name>\b(?:src|href|poster|data-src)\b)\s*=\s*(?P<quote>['\"])(?P<value>.*?)(?P=quote)",
    re.IGNORECASE | re.DOTALL,
)
GENERIC_ATTR_RE = re.compile(
    r"(?P<name>[A-Za-z_:][-A-Za-z0-9_:.]*)\s*=\s*(?P<quote>['\"])(?P<value>.*?)(?P=quote)",
    re.IGNORECASE | re.DOTALL,
)
BODY_RE = re.compile(r"<body\b[^>]*>(?P<body>.*?)</body>", re.IGNORECASE | re.DOTALL)
TITLE_RE = re.compile(r"<title>(?P<title>.*?)</title>", re.IGNORECASE | re.DOTALL)
STYLE_RE = re.compile(r"<style\b[^>]*>(?P<style>.*?)</style>", re.IGNORECASE | re.DOTALL)
SCRIPT_RE = re.compile(r"<script\b(?P<attrs>[^>]*)>(?P<script>.*?)</script>", re.IGNORECASE | re.DOTALL)
IFRAME_RE = re.compile(r"<iframe\b(?P<attrs>[^>]*)>\s*</iframe>", re.IGNORECASE | re.DOTALL)
MAP_LIGHTBOX_RE = re.compile(
    r"\s*<div\s+class=(?P<quote>['\"])map-lightbox(?P=quote)\s+id=(?P<quote2>['\"])map-lightbox(?P=quote2)(?=[\s>/]).*?</div>\s*(?=<script\b)",
    re.IGNORECASE | re.DOTALL,
)
GMAPS_DETAILS_RE = re.compile(
    r"\s*<details\s+class=(?P<quote>['\"])gmaps-details(?P=quote)(?=[\s>/]).*?"
    r"<iframe\b[^>]*\bsrc=(?P<quote2>['\"])https://www\.google\.com/maps\?output=embed.*?(?P=quote2)[^>]*>\s*</iframe>\s*"
    r"</details>",
    re.IGNORECASE | re.DOTALL,
)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def first_match(pattern: re.Pattern[str], text: str, group: str, source: str) -> str:
    match = pattern.search(text)
    if not match:
        raise RuntimeError(f"Could not find {group} in {source}")
    return match.group(group)


def dedupe_preserve_order(values: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for value in values:
        if value in seen:
            continue
        seen.add(value)
        out.append(value)
    return out


def route_for_file(value: str) -> str | None:
    clean = value.split("#", 1)[0].split("?", 1)[0].lstrip("./")
    for page in PAGES:
        if clean == page.file_name:
            return f"#/{page.route}"
    return None


def rewrite_known_links(fragment: str) -> str:
    def replace_attr(match: re.Match[str]) -> str:
        name = match.group("name")
        quote = match.group("quote")
        value = html.unescape(match.group("value"))
        route = route_for_file(value)
        if route is None:
            return match.group(0)
        return f"{name}={quote}{route}{quote}"

    return HTML_ATTR_RE.sub(replace_attr, fragment)


def parse_attrs(attr_text: str) -> dict[str, str]:
    attrs: dict[str, str] = {}
    for match in GENERIC_ATTR_RE.finditer(attr_text):
        attrs[match.group("name").lower()] = html.unescape(match.group("value"))
    for bare in re.findall(r"\s([A-Za-z_:][-A-Za-z0-9_:.]*)\b(?!\s*=)", attr_text):
        attrs.setdefault(bare.lower(), "")
    return attrs


def replace_iframes(fragment: str) -> tuple[str, list[dict[str, str]]]:
    replaced: list[dict[str, str]] = []

    def repl(match: re.Match[str]) -> str:
        attrs = parse_attrs(match.group("attrs"))
        src = attrs.get("src", "")
        title = attrs.get("title", "Embedded content")
        class_name = attrs.get("class", "")
        if src.startswith("tour_de_fukushima_2026_3d_course_intro.html"):
            query = ""
            if "?" in src:
                query = "?" + src.split("?", 1)[1]
            replaced.append({"type": "3d", "src": src})
            return (
                f'<iframe class="{html.escape(class_name, quote=True)}" '
                f'title="{html.escape(title, quote=True)}" '
                f'loading="lazy" allowfullscreen '
                f'data-tdf-3d-frame data-tdf-3d-search="{html.escape(query, quote=True)}"></iframe>'
            )
        if src.startswith("https://www.google.com/maps?output=embed"):
            replaced.append({"type": "google-map-iframe", "src": src})
            return (
                '<div class="bundle-offline-map-note" role="note">'
                "Google Maps埋め込みはオフライン配布版では読み込みません。"
                "このページ内の静的地図を参照し、オンライン時は「Google Mapsで開く」を使用してください。"
                "</div>"
            )
        return match.group(0)

    return IFRAME_RE.sub(repl, fragment), replaced


def remove_google_map_details(fragment: str) -> tuple[str, int]:
    count = 0

    def repl(_: re.Match[str]) -> str:
        nonlocal count
        count += 1
        return (
            '\n<div class="bundle-offline-map-note" role="note">'
            "Google Maps埋め込みはオフライン配布版では読み込みません。"
            "このページ内の静的地図を参照し、オンライン時は「Google Mapsで開く」を使用してください。"
            "</div>"
        )

    return GMAPS_DETAILS_RE.sub(repl, fragment), count


def extract_lightbox(body: str) -> tuple[str | None, str]:
    match = MAP_LIGHTBOX_RE.search(body)
    if not match:
        return None, body
    return match.group(0).strip(), MAP_LIGHTBOX_RE.sub("", body)


def patch_3d_html(text: str) -> str:
    original = "const urlParams = new URLSearchParams(window.location.search);"
    replacement = """const bundleSearch = (() => {
      try {
        return (window.frameElement && window.frameElement.getAttribute('data-tdf-3d-search')) || window.location.search;
      } catch (error) {
        return window.location.search;
      }
    })();
    const urlParams = new URLSearchParams(bundleSearch);"""
    if original not in text:
        raise RuntimeError("Could not patch 3D URLSearchParams initialization")
    return text.replace(original, replacement, 1)


def json_script_payload(value: str) -> str:
    return json.dumps(value, ensure_ascii=False).replace("</", "<\\/")


def is_external_dependency(tag: str, attr: str, value: str) -> bool:
    lower_tag = tag.lower()
    lower_attr = attr.lower()
    if not value.startswith(("http://", "https://", "//")):
        return False
    if lower_tag == "a" and lower_attr == "href":
        return False
    return True


def collect_refs(final_html: str) -> tuple[list[dict[str, str]], list[str], list[str], list[str]]:
    tag_attr_re = re.compile(
        r"<(?P<tag>[A-Za-z0-9:-]+)\b[^>]*?\s(?P<attr>src|href|poster|data-src)\s*=\s*(?P<quote>['\"])(?P<value>.*?)(?P=quote)",
        re.IGNORECASE | re.DOTALL,
    )
    external_dependencies: list[dict[str, str]] = []
    external_links: list[str] = []
    relative_refs: list[str] = []
    embedded_assets: list[str] = []
    for match in tag_attr_re.finditer(final_html):
        tag = match.group("tag")
        attr = match.group("attr")
        value = html.unescape(match.group("value")).strip()
        if not value:
            continue
        if value.startswith("data:"):
            embedded_assets.append(f"{tag}[{attr}]")
            continue
        if value.startswith(("http://", "https://", "//")):
            if is_external_dependency(tag, attr, value):
                external_dependencies.append({"tag": tag, "attr": attr, "value": value})
            elif tag.lower() == "a" and attr.lower() == "href":
                external_links.append(value)
            continue
        if value.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue
        relative_refs.append(value)

    js_external_patterns = sorted(
        set(
            match.group(0)
            for match in re.finditer(
                r"(?:fetch|import)\s*\(\s*['\"]https?://[^'\"]+['\"]|from\s+['\"]https?://[^'\"]+['\"]",
                final_html,
            )
        )
    )
    for value in js_external_patterns:
        external_dependencies.append({"tag": "script-text", "attr": "code", "value": value})

    return (
        external_dependencies,
        sorted(set(external_links)),
        sorted(set(relative_refs)),
        embedded_assets,
    )


def build() -> dict[str, object]:
    source_html: dict[str, str] = {page.file_name: read_text(OUT / page.file_name) for page in PAGES}
    first_page = PAGES[0]
    common_styles = dedupe_preserve_order(
        style for text in source_html.values() for style in STYLE_RE.findall(text)
    )
    common_scripts = dedupe_preserve_order(
        match.group("script") for text in source_html.values() for match in SCRIPT_RE.finditer(text)
    )
    if len(common_styles) != 1:
        raise RuntimeError(f"Expected one shared Navy/Lime CSS block, found {len(common_styles)} unique blocks")
    if len(common_scripts) != 1:
        raise RuntimeError(f"Expected one shared Navy/Lime JS block, found {len(common_scripts)} unique blocks")

    titles = {
        page.route: html.unescape(first_match(TITLE_RE, source_html[page.file_name], "title", page.file_name)).strip()
        for page in PAGES
    }

    global_lightbox: str | None = None
    replaced_iframes: list[dict[str, str]] = []
    removed_google_map_details = 0
    sections: list[str] = []
    for page in PAGES:
        body = first_match(BODY_RE, source_html[page.file_name], "body", page.file_name)
        lightbox, body = extract_lightbox(body)
        if lightbox and global_lightbox is None:
            global_lightbox = lightbox
        body = SCRIPT_RE.sub("", body)
        body = rewrite_known_links(body)
        body, details_count = remove_google_map_details(body)
        removed_google_map_details += details_count
        body, iframe_replacements = replace_iframes(body)
        replaced_iframes.extend({"route": page.route, **item} for item in iframe_replacements)
        hidden = "" if page.route == "main" else " hidden"
        active = " is-active" if page.route == "main" else ""
        sections.append(
            f'<section class="bundle-page{active}" data-tdf-bundle-page="{page.route}"{hidden}>'
            f"{body}\n</section>"
        )

    if global_lightbox is None:
        raise RuntimeError("Could not extract shared map lightbox")

    three_html = patch_3d_html(read_text(OUT / "tour_de_fukushima_2026_3d_course_intro.html"))
    bundle_css = """
    .bundle-page[hidden],
    .bundle-page:not(.is-active) {
      display: none !important;
    }
    .bundle-download {
      position: fixed;
      right: 14px;
      bottom: calc(72px + env(safe-area-inset-bottom));
      z-index: 9999;
      min-width: 124px;
      height: 42px;
      border: 1px solid rgba(204, 255, 73, .38);
      border-radius: 8px;
      background: rgba(6, 18, 30, .9);
      color: #ecffb0;
      box-shadow: 0 14px 34px rgba(0, 0, 0, .28);
      font: 800 12px/1 system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      letter-spacing: 0;
      cursor: pointer;
      backdrop-filter: blur(10px);
    }
    .bundle-download[hidden] {
      display: none !important;
    }
    .bundle-download:hover,
    .bundle-download:focus-visible {
      border-color: rgba(204, 255, 73, .72);
      outline: none;
    }
    .bundle-offline-map-note {
      margin-top: 12px;
      border: 1px solid rgba(204, 255, 73, .24);
      border-radius: 8px;
      background: rgba(204, 255, 73, .08);
      color: #dbe8ee;
      padding: 11px 12px;
      font-size: 12px;
      line-height: 1.7;
    }
    @media (max-width: 720px) {
      .bundle-download {
        right: 10px;
        bottom: calc(58px + env(safe-area-inset-bottom));
        min-width: 88px;
        height: 38px;
        font-size: 11px;
      }
    }
    """
    bundle_js = f"""
    (() => {{
      const validRoutes = new Set({json.dumps([page.route for page in PAGES])});
      const titles = {json.dumps(titles, ensure_ascii=False)};
      const defaultRoute = "main";
      const canOfferDownload = window.location.protocol === "http:" || window.location.protocol === "https:";
      let lastRoute = null;
      let cached3dHtml = null;

      const routeFromHash = () => {{
        const match = window.location.hash.match(/^#\\/([^/?#]+)/);
        if (!match || !validRoutes.has(match[1])) return defaultRoute;
        return match[1];
      }};

      const get3dHtml = () => {{
        if (cached3dHtml !== null) return cached3dHtml;
        const source = document.getElementById("tdf-3d-html-json");
        if (!source) {{
          cached3dHtml = "";
          return cached3dHtml;
        }}
        try {{
          cached3dHtml = JSON.parse(source.textContent || '""');
        }} catch (error) {{
          console.error("3D HTML payload could not be parsed", error);
          cached3dHtml = "";
        }}
        return cached3dHtml;
      }};

      const load3dFrames = (scope) => {{
        const html = get3dHtml();
        if (!html) return;
        scope.querySelectorAll("[data-tdf-3d-frame]").forEach((frame) => {{
          if (frame.dataset.tdf3dLoaded === "true") return;
          frame.srcdoc = html;
          frame.dataset.tdf3dLoaded = "true";
        }});
      }};

      const syncRoute = (scrollToTop) => {{
        const route = routeFromHash();
        document.querySelectorAll("[data-tdf-bundle-page]").forEach((section) => {{
          const active = section.dataset.tdfBundlePage === route;
          section.classList.toggle("is-active", active);
          section.hidden = !active;
          if (active) load3dFrames(section);
        }});
        document.documentElement.dataset.tdfCurrentRoute = route;
        document.title = titles[route] || titles[defaultRoute] || document.title;
        document.querySelectorAll(".bundle-download").forEach((button) => {{
          button.hidden = !canOfferDownload;
          button.dataset.route = route;
        }});
        if (scrollToTop && lastRoute !== route) window.scrollTo({{ top: 0, left: 0, behavior: "auto" }});
        lastRoute = route;
      }};

      const downloadSelf = async () => {{
        const url = new URL(window.location.href);
        url.hash = "";
        const link = document.createElement("a");
        link.download = "tour_de_fukushima_2026_offline_site.html";
        try {{
          if (window.location.protocol === "http:" || window.location.protocol === "https:") {{
            const response = await fetch(url.href, {{ cache: "no-store" }});
            if (!response.ok) throw new Error(`HTTP ${{response.status}}`);
            const blob = await response.blob();
            const objectUrl = URL.createObjectURL(blob);
            link.href = objectUrl;
            document.body.appendChild(link);
            link.click();
            link.remove();
            window.setTimeout(() => URL.revokeObjectURL(objectUrl), 30000);
            return;
          }}
        }} catch (error) {{
          console.warn("Falling back to direct self download link", error);
        }}
        link.href = url.href;
        document.body.appendChild(link);
        link.click();
        link.remove();
      }};

      document.addEventListener("click", (event) => {{
        const downloadButton = event.target.closest("[data-bundle-download]");
        if (!downloadButton) return;
        event.preventDefault();
        downloadSelf();
      }});

      window.addEventListener("hashchange", () => syncRoute(true));
      if (!window.location.hash || !validRoutes.has(routeFromHash())) {{
        history.replaceState(null, "", "#/" + defaultRoute);
      }}
      syncRoute(false);
    }})();
    """

    final_html = f"""<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="dark">
  <title>{html.escape(titles['main'])}</title>
  <link rel="icon" href="data:,">
  <style>
{common_styles[0]}
{bundle_css}
  </style>
</head>
<body>
  <button class="bundle-download" type="button" data-bundle-download aria-label="オフライン版をダウンロード" title="オフライン版をダウンロード">保存</button>
{chr(10).join(sections)}
{global_lightbox}
  <script type="application/json" id="tdf-3d-html-json">{json_script_payload(three_html)}</script>
  <script>
{bundle_js}
  </script>
  <script>
{common_scripts[0]}
  </script>
</body>
</html>
"""

    DIST.mkdir(parents=True, exist_ok=True)
    site_path = DIST / "site.html"
    site_path.write_text(final_html, encoding="utf-8", newline="\n")
    size_bytes = site_path.stat().st_size
    external_dependencies, external_links, relative_refs, embedded_assets = collect_refs(final_html)

    report: dict[str, object] = {
        "output": str(site_path.relative_to(ROOT)).replace("\\", "/"),
        "size_bytes": size_bytes,
        "size_mb": round(size_bytes / 1024 / 1024, 3),
        "routes": {page.route: f"dist/site.html#/{page.route}" for page in PAGES},
        "source_pages": [f"outputs/{page.file_name}" for page in PAGES],
        "embedded_3d_source": "outputs/tour_de_fukushima_2026_3d_course_intro.html",
        "embedded_asset_tag_count": len(embedded_assets),
        "embedded_asset_tag_kinds": sorted(set(embedded_assets)),
        "unembedded_assets": [],
        "replaced_iframes": replaced_iframes,
        "removed_google_map_iframe_details": removed_google_map_details,
        "external_dependencies": external_dependencies,
        "external_links": external_links,
        "relative_references": relative_refs,
    }
    (DIST / "build_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return report


if __name__ == "__main__":
    result = build()
    print(json.dumps({"output": result["output"], "size_bytes": result["size_bytes"], "size_mb": result["size_mb"]}, ensure_ascii=False))
