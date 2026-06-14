import { createRequire } from "node:module";
import path from "node:path";
import { pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const root = path.resolve(".");
const chromePath = "C:/Program Files/Google/Chrome/Application/chrome.exe";
const pages = [
  { slug: "main", file: "tour_de_fukushima_2026_swingby_schedule_navy_lime_ops.html", minRows: 9, requiresMission: true },
  { slug: "strategy", file: "tour_de_fukushima_2026_ground_service_strategy_navy_lime_ops.html", minRows: 5, requiresMission: false },
  { slug: "move_m01", file: "tour_de_fukushima_2026_ground_service_move_m01_navy_lime_ops.html", minRows: 3, requiresMission: false },
  { slug: "move_00", file: "tour_de_fukushima_2026_ground_service_move_00_navy_lime_ops.html", minRows: 3, requiresMission: false },
  { slug: "move_01", file: "tour_de_fukushima_2026_ground_service_move_01_navy_lime_ops.html", minRows: 3, requiresMission: false },
  { slug: "move_02", file: "tour_de_fukushima_2026_ground_service_move_02_navy_lime_ops.html", minRows: 3, requiresMission: false },
  { slug: "move_03", file: "tour_de_fukushima_2026_ground_service_move_03_navy_lime_ops.html", minRows: 3, requiresMission: false },
];

const viewports = [
  ["desktop", { width: 1440, height: 1100 }],
  ["tablet", { width: 820, height: 1100 }],
  ["mobile", { width: 390, height: 1000 }],
];

const browser = await chromium.launch({ executablePath: chromePath, headless: true });
const failures = [];
const results = [];

for (const spec of pages) {
  const url = pathToFileURL(path.join(root, "outputs", spec.file)).href;
  for (const [name, viewport] of viewports) {
    const page = await browser.newPage({ viewport });
    await page.goto(url, { waitUntil: "load" });
    await page.screenshot({
      path: path.join(root, "work", `navy_lime_ops_${spec.slug}_${name}.png`),
      fullPage: true,
    });
    const metrics = await page.evaluate(() => {
    const html = document.documentElement;
    const body = document.body;
    const text = body.innerText;
    const map = document.querySelector(".map-board img, .phase-map-card img");
    const topbar = document.querySelector(".topbar");
    const mapCard = document.querySelector(".phase-map-card, .map-board");
    const topbarRect = topbar ? topbar.getBoundingClientRect() : null;
    const mapCardRect = mapCard ? mapCard.getBoundingClientRect() : null;
    const styleText = [...document.querySelectorAll("style")]
      .map((node) => node.textContent || "")
      .join("\n")
      .toLowerCase();
    return {
      width: window.innerWidth,
      scrollWidth: html.scrollWidth,
      hasHorizontalOverflow: html.scrollWidth > window.innerWidth + 1,
      hasTitle: text.includes("Swingby Ground Service"),
      hasMission: text.includes("Mission") && text.includes("Rendezvous"),
      hasStrategy: text.includes("Strategy") || text.includes("Route Selection"),
      hasPhase: text.includes("Phase Summary") || text.includes("Operations Schedule"),
      hasSchedule: text.includes("Operations Schedule"),
      rowCount: document.querySelectorAll("tbody tr").length,
      hasMap: Boolean(map),
      mapLoaded: Boolean(map && map.complete && map.naturalWidth > 0),
      topbarBottom: topbarRect ? Math.round(topbarRect.bottom) : null,
      mapCardTop: mapCardRect ? Math.round(mapCardRect.top) : null,
      regImages: document.querySelectorAll(".reg-image-frame img").length,
      regImagesLoaded: [...document.querySelectorAll(".reg-image-frame img")].every((img) => img.complete && img.naturalWidth > 0),
      hasPurpleWord: styleText.includes("purple"),
      hasOldSelectedCopy: text.includes("SP0、SP1、SP2、SP3で視認"),
      hasNavy: styleText.includes("#07152d"),
      hasLime: styleText.includes("#b7f31d"),
    };
    });
    results.push({ page: spec.slug, viewport: name, metrics });
    const label = `${spec.slug}/${name}`;
    if (metrics.hasHorizontalOverflow) failures.push(`${label}: horizontal overflow`);
    if (!metrics.hasTitle) failures.push(`${label}: title missing`);
    if (spec.requiresMission && !metrics.hasMission) failures.push(`${label}: mission missing`);
    if (spec.slug === "strategy" && !metrics.hasStrategy) failures.push(`${label}: strategy heading missing`);
    if (spec.slug.startsWith("move_") && !metrics.hasPhase) failures.push(`${label}: phase summary missing`);
    if (metrics.rowCount < spec.minRows) failures.push(`${label}: expected table rows missing`);
    if (!metrics.mapLoaded) failures.push(`${label}: map image not loaded`);
    if (spec.slug.startsWith("move_") && metrics.mapCardTop !== null && metrics.topbarBottom !== null && metrics.mapCardTop < metrics.topbarBottom + 16) {
      failures.push(`${label}: move map overlaps sticky header`);
    }
    if (!metrics.regImagesLoaded) failures.push(`${label}: regulation image not loaded`);
    if (metrics.hasPurpleWord) failures.push(`${label}: purple token present`);
    if (metrics.hasOldSelectedCopy) failures.push(`${label}: old selected copy present`);
    if (!metrics.hasNavy || !metrics.hasLime) failures.push(`${label}: navy/lime tokens missing`);
    await page.close();
  }
}

await browser.close();
console.log(JSON.stringify({ ok: failures.length === 0, failures, results }, null, 2));
process.exitCode = failures.length ? 1 : 0;
