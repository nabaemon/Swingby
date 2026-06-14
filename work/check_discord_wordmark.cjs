const { chromium } = require("playwright");
const path = require("path");
const { pathToFileURL } = require("url");
(async()=>{
  const browser = await chromium.launch({executablePath:"C:/Program Files/Google/Chrome/Application/chrome.exe", headless:true});
  const page = await browser.newPage({viewport:{width:1402,height:914}});
  await page.goto(pathToFileURL(path.resolve("outputs/tour_de_fukushima_2026_swingby_schedule_navy_lime_ops.html")).href, {waitUntil:"load"});
  const data = await page.evaluate(()=>({
    heading: document.querySelector(".format-heading")?.innerText,
    invite: document.querySelector(".format-heading")?.getAttribute("href"),
    hasLogo: !!document.querySelector(".discord-icon svg"),
    wordmark: document.querySelector(".discord-wordmark")?.textContent?.trim(),
    overflow: document.documentElement.scrollWidth > window.innerWidth + 1,
  }));
  console.log(JSON.stringify(data, null, 2));
  await page.locator(".format-panel").screenshot({path:"work/navy_lime_ops_discord_wordmark_latest.png"});
  await browser.close();
})();
