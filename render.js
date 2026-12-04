// HTML -> PNG 렌더러. 사용: node render.js jobs.json
// jobs.json: [{"html": "path.html", "out": "path.png", "transparent": false}, ...]
const { chromium } = require('playwright');
const fs = require('fs');

(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  for (const j of jobs) {
    page.removeAllListeners('pageerror'); page.on('pageerror', e => { console.error('page error:', j.html, e.message); process.exitCode = 1; });
    await page.setContent(fs.readFileSync(j.html, 'utf8'), { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: j.out, omitBackground: !!j.transparent });
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
