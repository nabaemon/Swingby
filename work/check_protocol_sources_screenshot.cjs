const { chromium } = require("playwright");
const path = require("path");
const { pathToFileURL } = require("url");
(async()=>{
  const browser = await chromium.launch({executablePath:"C:/Program Files/Google/Chrome/Application/chrome.exe", headless:true});
  const page = await browser.newPage({viewport:{width:1117,height:1032}});
  await page.goto(pathToFileURL(path.resolve("outputs/tour_de_fukushima_2026_swingby_schedule_navy_lime_ops.html")).href, {waitUntil:"load"});
  await page.evaluate(()=>document.querySelector(".protocol")?.scrollIntoView({block:"start"}));
  await page.screenshot({path:"work/navy_lime_ops_main_protocol_sources_latest.png", fullPage:false});
  await browser.close();
})();
