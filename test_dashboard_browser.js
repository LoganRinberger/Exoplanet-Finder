/* Optional local browser checks: Node + Playwright + Chromium.
 * Run from this project directory: node test_dashboard_browser.js
 * Point LIVE_URL at a running local dashboard for the same checks via HTTP.
 */
const {chromium}=require('playwright');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,headless:true});
 try{
  const page=await browser.newPage({viewport:{width:1366,height:900}});
  const errors=[],external=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.route('**/*',route=>{const u=new URL(route.request().url());if(['http:','https:'].includes(u.protocol)&&!['localhost','127.0.0.1'].includes(u.hostname)){external.push(u.href);return route.abort();}return route.continue();});
  const live=process.env.LIVE_URL;
  await page.goto(live||pathToFileURL(path.resolve('examples/Exoplanet-Finder-Evidence-Guide.html')).href);
  await page.locator('#inspector .explain').waitFor({timeout:60000});
  await page.locator('#inspector .explain summary').click();
  assert.match(await page.locator('#inspector .explain').innerText(),/CNN shape score/);
  assert.match(await page.locator('#inspector .explain').innerText(),/not run/);
  console.log("PASS default CNN discovery, explanations, no hybrid claim");
  await page.locator('[data-precision-star="4757331"]').click();
  await page.waitForFunction(()=>document.querySelector('#inspector h3')?.textContent==="Likely false positive",{},{timeout:60000});
  await page.locator('#inspector .explain summary').click();
  assert.match(await page.locator('#inspector .explain').innerText(),/large alternating-depth difference/);
  assert.match(await page.locator('#inspector .explain').innerText(),/large shift warning/);
  console.log("PASS real eclipse precision evidence and warning");
  await page.locator('[data-precision-star="7120108"]').click();
  await page.waitForFunction(()=>document.querySelector('#inspector h3')?.textContent==="Needs further investigation",{},{timeout:60000});
  await page.locator('#inspector .explain summary').click();
  assert.match(await page.locator('#inspector .explain').innerText(),/no confident decision/);
  console.log("PASS real planet-like signal remains review");
  await page.locator('#mode-vet').click();
  await page.locator('[data-example="K01177.01"]').click();
  await page.waitForFunction(()=>document.querySelector('[data-label]')?.textContent?.includes('stellar eclipse'),{},{timeout:60000});
  await page.locator('#result .explain summary').click();
  assert.match(await page.locator('#result .explain').innerText(),/0\.635/);
  assert.match(await page.locator('#result .explain').innerText(),/stellar eclipse/);
  console.log("PASS known eclipse with independent archive label");
  await page.locator('#mode-guide').click();
  assert.equal(await page.locator('#guide-panel').isVisible(),true);
  assert.match(await page.locator('#guide-panel').innerText(),/FITS, KIC and KOI/);
  assert.match(await page.locator('#guide-panel').innerText(),/not a percentage probability/);
  for(const width of [390,320]){
   await page.setViewportSize({width,height:844});
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
   await page.locator('#mode-blind').click();
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
   await page.locator('#mode-guide').click();
  }
  console.log("PASS guide navigation and responsive discovery/guide at 390px and 320px");
  await page.locator('#mode-eval').click();
  assert.match(await page.locator('#eval-panel').innerText(),/7\/23 → 2\/23/);
  assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
  console.log("PASS unchanged benchmark, no JavaScript errors or external requests");
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
