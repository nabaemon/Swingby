const { chromium } = require("playwright");
const path = require("path");
const { pathToFileURL } = require("url");
(async()=>{
  const browser = await chromium.launch({executablePath:"C:/Program Files/Google/Chrome/Application/chrome.exe", headless:true});
  const page = await browser.newPage({viewport:{width:1117,height:1032}});
  await page.goto(pathToFileURL(path.resolve("outputs/tour_de_fukushima_2026_swingby_schedule_navy_lime_ops.html")).href, {waitUntil:"load"});
  const data = await page.evaluate(()=>({
    formatText: document.querySelector(".format-panel")?.innerText,
    invite: document.querySelector(".format-heading")?.getAttribute("href"),
    hasLogo: !!document.querySelector(".discord-icon svg"),
    leftBorder: getComputedStyle(document.querySelector(".format-box")).borderLeftColor,
    sourceGroups: [...document.querySelectorAll(".source-group h3")].map(h=>h.textContent.trim()),
    oldLabelInside: !!document.querySelector(".format-box .format-label"),
  }));
  console.log(JSON.stringify(data, null, 2));
  await page.screenshot({path:"work/navy_lime_ops_main_sources_discord_latest.png", fullPage:false});
  await browser.close();
})();
