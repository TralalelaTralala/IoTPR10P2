// Рендер макетів дашбордів у PNG (Playwright)
const { chromium } = require('C:/Users/tplin/AppData/Local/Temp/claude/0e6ea55511415d77/dcf24d40-3643-4e00-a99d-3ccb63d217cb/scratchpad/pw/node_modules/playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1400, height: 900 } });
  for (const n of ['executive', 'product', 'sales', 'customer_success']) {
    await p.goto('file:///' + path.resolve(__dirname, n + '.html').replace(/\\/g, '/'));
    await p.screenshot({ path: path.resolve(__dirname, n + '.png'), fullPage: true });
  }
  await b.close();
})();
