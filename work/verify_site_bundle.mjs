import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const root = path.resolve(__dirname, "..");
const sitePath = path.join(root, "dist", "site.html");
const externalUrl = process.argv[2] || "";
const verifyTarget = externalUrl || pathToFileURL(sitePath).href;
const isFileTarget = verifyTarget.startsWith("file:");
const reportPath = path.join(
  root,
  "work",
  externalUrl ? "site_bundle_remote_verify_report.json" : "site_bundle_verify_report.json",
);
const routes = ["main", "strategy", "move-m01", "move-00", "move-01", "move-02", "move-03"];

function candidateNodeRoots() {
  const roots = [];
  if (process.env.PLAYWRIGHT_NODE_ROOT) roots.push(process.env.PLAYWRIGHT_NODE_ROOT);
  roots.push(path.join(root, "node_modules"));
  roots.push(path.resolve(path.dirname(process.execPath), "..", "node_modules"));
  roots.push("C:/Users/tetra-admin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules");
  return [...new Set(roots)];
}

function findPlaywrightEntrypoint() {
  const directRequire = createRequire(import.meta.url);
  try {
    directRequire.resolve("playwright");
    return "playwright";
  } catch {
    // Continue to pnpm layout discovery.
  }

  for (const nodeModules of candidateNodeRoots()) {
    const pnpmRoot = path.join(nodeModules, ".pnpm");
    if (fs.existsSync(pnpmRoot)) {
      const matches = fs.readdirSync(pnpmRoot)
        .filter((name) => /^playwright@/.test(name))
        .sort()
        .reverse();
      for (const name of matches) {
        const entry = path.join(pnpmRoot, name, "node_modules", "playwright", "index.js");
        if (fs.existsSync(entry)) return entry;
      }
    }

    const direct = path.join(nodeModules, "playwright", "index.js");
    const directCore = path.join(nodeModules, "playwright-core");
    if (fs.existsSync(direct) && fs.existsSync(directCore)) return direct;
  }

  throw new Error("Could not locate Playwright. Set PLAYWRIGHT_NODE_ROOT to a node_modules directory.");
}

function loadPlaywright() {
  const entry = findPlaywrightEntrypoint();
  const require = createRequire(entry === "playwright" ? import.meta.url : pathToFileURL(entry).href);
  return entry === "playwright" ? require("playwright") : require(entry);
}

function chromeExecutablePath() {
  const candidates = [
    process.env.CHROME_PATH,
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
  ].filter(Boolean);
  return candidates.find((candidate) => fs.existsSync(candidate));
}

if (isFileTarget && !fs.existsSync(sitePath)) {
  throw new Error(`Missing ${sitePath}. Run work/build_site_bundle.py first.`);
}

const { chromium } = loadPlaywright();
const executablePath = chromeExecutablePath();
const browser = await chromium.launch({
  headless: true,
  ...(executablePath ? { executablePath } : {}),
});
const page = await browser.newPage({ viewport: { width: 1440, height: 980 } });

const consoleMessages = [];
const pageErrors = [];
const failedRequests = [];
page.on("console", (message) => {
  if (["error", "warning"].includes(message.type())) {
    consoleMessages.push({ type: message.type(), text: message.text() });
  }
});
page.on("pageerror", (error) => pageErrors.push(error.message));
page.on("requestfailed", (request) => {
  failedRequests.push({
    url: request.url(),
    type: request.resourceType(),
    failure: request.failure()?.errorText || "",
  });
});

const results = [];

for (const route of routes) {
  await page.goto(`${verifyTarget}#/${route}`, { waitUntil: "load", timeout: 60000 });
  await page.waitForTimeout(route === "main" || route === "strategy" ? 2200 : 500);
  const metrics = await page.evaluate(() => {
    const active = [...document.querySelectorAll("[data-tdf-bundle-page]")]
      .filter((section) => !section.hidden)
      .map((section) => section.dataset.tdfBundlePage);
    const current = document.querySelector("[data-tdf-bundle-page]:not([hidden])");
    const brokenImages = current
      ? [...current.querySelectorAll("img")]
        .filter((img) => (img.src && !img.complete) || (img.src && img.complete && img.naturalWidth === 0))
        .map((img) => img.alt || img.src.slice(0, 120))
      : [];
    const relativeRefs = [...document.querySelectorAll("[src], [href], [poster], [data-src]")]
      .flatMap((el) => ["src", "href", "poster", "data-src"]
        .map((attr) => ({ tag: el.tagName.toLowerCase(), attr, value: el.getAttribute(attr) }))
        .filter((item) => item.value))
      .filter(({ value }) => !/^(data:|https?:|#|mailto:|tel:|javascript:)/.test(value));
    const downloadButton = document.querySelector("[data-bundle-download]");
    const documentWidth = Math.max(document.documentElement.scrollWidth, document.body.scrollWidth);
    return {
      active,
      hash: location.hash,
      title: document.title,
      hasHorizontalOverflow: documentWidth > window.innerWidth + 1,
      googleMapIframeCount: document.querySelectorAll('iframe[src^="https://www.google.com/maps?output=embed"]').length,
      bundle3dFrames: [...document.querySelectorAll("[data-tdf-3d-frame]")].map((frame) => ({
        route: frame.closest("[data-tdf-bundle-page]")?.dataset.tdfBundlePage || "",
        loaded: frame.dataset.tdf3dLoaded === "true",
        search: frame.getAttribute("data-tdf-3d-search") || "",
        hasSrcdoc: (frame.getAttribute("srcdoc") || "").length > 1000,
      })),
      brokenImages,
      relativeRefs,
      downloadButtonPresent: !!downloadButton,
      downloadButtonHidden: !!downloadButton && downloadButton.hidden,
    };
  });
  results.push({ route, metrics });
}

await browser.close();

const relevantFailures = failedRequests.filter((item) => !item.url.startsWith("data:"));
const errors = consoleMessages.filter((item) => item.type === "error");
const warnings = consoleMessages.filter((item) => item.type === "warning");
const ok = errors.length === 0
  && warnings.length === 0
  && pageErrors.length === 0
  && relevantFailures.length === 0
  && results.every((result) => (
    result.metrics.active.length === 1
    && result.metrics.active[0] === result.route
    && !result.metrics.hasHorizontalOverflow
    && result.metrics.googleMapIframeCount === 0
    && result.metrics.relativeRefs.length === 0
    && result.metrics.brokenImages.length === 0
    && result.metrics.downloadButtonPresent
    && (isFileTarget ? result.metrics.downloadButtonHidden : !result.metrics.downloadButtonHidden)
  ));

const report = {
  ok,
  site: isFileTarget ? path.relative(root, sitePath).replaceAll("\\", "/") : verifyTarget,
  targetType: isFileTarget ? "file" : "remote",
  routes,
  errors,
  warnings,
  pageErrors,
  failedRequests: relevantFailures,
  results,
};

fs.writeFileSync(reportPath, `${JSON.stringify(report, null, 2)}\n`, "utf8");
console.log(JSON.stringify({
  ok,
  report: path.relative(root, reportPath).replaceAll("\\", "/"),
  errors: errors.length,
  warnings: warnings.length,
  pageErrors: pageErrors.length,
  failedRequests: relevantFailures.length,
}, null, 2));
process.exit(ok ? 0 : 1);
