import { createRequire } from "node:module";
import path from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const root = process.cwd();
const targetHtml = process.env.TARGET_HTML || "tour_de_fukushima_2026_swingby_schedule.html";
const screenshotPrefix = process.env.SCREENSHOT_PREFIX || "swingby_schedule";
const htmlPath = path.join(root, "outputs", targetHtml);
const fileUrl = `file:///${htmlPath.replaceAll("\\", "/")}`;
const chromePath = "C:/Program Files/Google/Chrome/Application/chrome.exe";

const viewports = [
  { name: "desktop", width: 1440, height: 980 },
  { name: "tablet", width: 820, height: 1180 },
  { name: "mobile", width: 390, height: 844 },
];

const browser = await chromium.launch({
  headless: true,
  executablePath: chromePath,
});

const results = [];
for (const viewport of viewports) {
  const page = await browser.newPage({ viewport });
  const errors = [];
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(message.text());
  });
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto(fileUrl, { waitUntil: "load" });
  await page.screenshot({
    path: path.join(root, "work", `${screenshotPrefix}_${viewport.name}.png`),
    fullPage: true,
  });

  results.push({
    viewport: viewport.name,
    metrics: await page.evaluate(() => {
      const bodyText = document.body.innerText;
      const regImages = [...document.querySelectorAll("#regulations img")];
      const unwantedIds = ["JD1", "JD2", "JD3", "JD4", "NG1", "NG2", "NG3", "LG0", "LG1", "LG2", "景ちゃん", "予定破綻", "RT1改", "道路下限"];
      return {
        width: window.innerWidth,
        documentScrollWidth: document.documentElement.scrollWidth,
        bodyScrollWidth: document.body.scrollWidth,
        hasHorizontalOverflow:
          document.documentElement.scrollWidth > window.innerWidth + 1 ||
          document.body.scrollWidth > window.innerWidth + 1,
        regulationCards: document.querySelectorAll("#regulations .reg-card").length,
        regulationImages: regImages.length,
        regulationImagesLoaded: regImages.every((image) => image.complete && image.naturalWidth > 300),
        hasRegulationNav: Boolean(document.querySelector('a[href="#regulations"]')),
        unwantedVisibleIds: unwantedIds.filter((id) => bodyText.includes(id)),
        hasMojibake: /[縺譎逋閭螳]/.test(bodyText),
      };
    }),
    errors,
  });
  await page.close();
}

await browser.close();
console.log(JSON.stringify(results, null, 2));
