const { chromium } = require("playwright");
const path = require("path");
const { pathToFileURL } = require("url");
(async()=>{
  const browser = await chromium.launch({executablePath:"C:/Program Files/Google/Chrome/Application/chrome.exe", headless:true});
  const page = await browser.newPage({viewport:{width:1117,height:1032}});
  await page.goto(pathToFileURL(path.resolve("outputs/tour_de_fukushima_2026_swingby_schedule_navy_lime_ops.html")).href, {waitUntil:"load"});
  await page.locator(".protocol").screenshot({path:"work/navy_lime_ops_main_protocol_element_latest.png"});
  await page.locator(".source-groups").screenshot({path:"work/navy_lime_ops_main_sources_element_latest.png"});
  await browser.close();
})();
