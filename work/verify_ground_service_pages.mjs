import { createRequire } from "node:module";
import path from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const root = process.cwd();
const chromePath = "C:/Program Files/Google/Chrome/Application/chrome.exe";
const pages = [
  { slug: "main", file: "tour_de_fukushima_2026_swingby_schedule_public.html", regCards: 0, mapCards: 0, overviewMaps: 1, requiresPilot: true },
  { slug: "strategy", file: "tour_de_fukushima_2026_ground_service_strategy.html", regCards: 0, mapCards: 0, overviewMaps: 1, requiresPilot: true },
  { slug: "move_m01", file: "tour_de_fukushima_2026_ground_service_move_m01.html", regCards: 1, mapCards: 1, overviewMaps: 0, requiresPilot: false },
  { slug: "move_00", file: "tour_de_fukushima_2026_ground_service_move_00.html", regCards: 2, mapCards: 1, overviewMaps: 0, requiresPilot: false },
  { slug: "move_01", file: "tour_de_fukushima_2026_ground_service_move_01.html", regCards: 3, mapCards: 1, overviewMaps: 0, requiresPilot: true },
  { slug: "move_02", file: "tour_de_fukushima_2026_ground_service_move_02.html", regCards: 4, mapCards: 1, overviewMaps: 0, requiresPilot: true },
  { slug: "move_03", file: "tour_de_fukushima_2026_ground_service_move_03.html", regCards: 4, mapCards: 1, overviewMaps: 0, requiresPilot: true },
];

const viewports = [
  { name: "desktop", width: 1440, height: 980 },
  { name: "tablet", width: 820, height: 1180 },
  { name: "mobile", width: 390, height: 844 },
];

const badTerms = [
  "Swingby応援プロジェクト",
  "応援対象選手",
  "対象選手",
  "景ちゃん",
  "RT1改",
  "JD1",
  "JD2",
  "JD3",
  "JD4",
  "NG1",
  "NG2",
  "NG3",
  "LG",
  "予定破綻",
  "道路下限",
  "伝承館追加案",
  "山側へ追加移動しない判断",
  "都路方面を採用しない判断",
  "Pilot 荒川景",
];

const browser = await chromium.launch({
  headless: true,
  executablePath: chromePath,
});

const results = [];
for (const target of pages) {
  const htmlPath = path.join(root, "outputs", target.file);
  const fileUrl = `file:///${htmlPath.replaceAll("\\", "/")}`;

  for (const viewport of viewports) {
    const page = await browser.newPage({ viewport });
    const errors = [];
    page.on("console", (message) => {
      if (message.type() === "error") errors.push(message.text());
    });
    page.on("pageerror", (error) => errors.push(error.message));

    await page.goto(fileUrl, { waitUntil: "load" });
    if (target.slug === "main" || viewport.name === "mobile") {
      await page.screenshot({
        path: path.join(root, "work", `ground_service_${target.slug}_${viewport.name}.png`),
        fullPage: true,
      });
    }

    const metrics = await page.evaluate((expected) => {
      const bodyText = document.body.innerText;
      const regImages = [...document.querySelectorAll("#regulations img")];
      const staticMapImages = [...document.querySelectorAll(".static-map img")];
      const overviewMapImages = [...document.querySelectorAll("img.overview-map")];
      const badDistance = bodyText.match(/(?<![A-Za-z])km\s*[0-9０-９]+(?:\.[0-9]+)?|km[0-9０-９]/g) || [];
      const docWidth = Math.max(document.documentElement.scrollWidth, document.body.scrollWidth);
      return {
        width: window.innerWidth,
        documentScrollWidth: docWidth,
        hasHorizontalOverflow: docWidth > window.innerWidth + 1,
        badTerms: expected.badTerms.filter((term) => bodyText.includes(term)),
        badDistance,
        pilotCount: (bodyText.match(/パイロット 荒川景/g) || []).length,
        requiresPilot: expected.requiresPilot,
        hasMainTitle: bodyText.includes("Swingby Ground Service in Tour de Fukushima 2026"),
        hasGroundServiceInfo:
          bodyText.includes("ロードレースにおけるGround Service") &&
          bodyText.includes("情報共有の要点"),
        sectionTitleSupplements: document.querySelectorAll(".section-title p").length,
        regulationCards: document.querySelectorAll("#regulations .reg-card").length,
        regulationImages: regImages.length,
        regulationImagesLoaded: regImages.every((image) => image.complete && image.naturalWidth > 300),
        expectedRegulationCards: expected.regCards,
        compactRegList: document.querySelectorAll("#regulations .reg-list.compact").length,
        mapCards: document.querySelectorAll(".map-card").length,
        expectedMapCards: expected.mapCards,
        overviewMaps: overviewMapImages.length,
        expectedOverviewMaps: expected.overviewMaps,
        overviewMapsLoaded: overviewMapImages.every((image) => image.complete && image.naturalWidth > 650),
        staticMapImages: staticMapImages.length,
        staticMapImagesLoaded: staticMapImages.every((image) => image.complete && image.naturalWidth > 600),
        googleMapEmbeds: document.querySelectorAll('iframe[src^="https://www.google.com/maps?output=embed"]').length,
        googleMapLinks: document.querySelectorAll('a[href^="https://www.google.com/maps/dir/?api=1"]').length,
      };
    }, { badTerms, regCards: target.regCards, mapCards: target.mapCards, overviewMaps: target.overviewMaps, requiresPilot: target.requiresPilot });

    results.push({ page: target.slug, viewport: viewport.name, metrics, errors });
    await page.close();
  }
}

await browser.close();

const failures = results.filter(({ metrics, errors }) =>
  errors.length ||
  metrics.hasHorizontalOverflow ||
  metrics.badTerms.length ||
  metrics.badDistance.length ||
  metrics.sectionTitleSupplements > 0 ||
  (metrics.requiresPilot && metrics.pilotCount < 1) ||
  metrics.regulationCards !== metrics.expectedRegulationCards ||
  metrics.mapCards !== metrics.expectedMapCards ||
  metrics.overviewMaps !== metrics.expectedOverviewMaps ||
  !metrics.overviewMapsLoaded ||
  (metrics.expectedMapCards > 0 && (metrics.staticMapImages < 1 || !metrics.staticMapImagesLoaded || metrics.googleMapEmbeds < 1 || metrics.googleMapLinks < 1 || metrics.compactRegList < 1)) ||
  !metrics.regulationImagesLoaded
);

console.log(JSON.stringify({ ok: failures.length === 0, failures, results }, null, 2));
