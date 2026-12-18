// print_pdf.cjs: print a live article to PDF once its in-browser calculations have finished.
// Used by zenodo_deposit.py. Headless Chrome's --print-to-pdf prints before Web Worker jobs end, so the
// Your Pipeline pages came out half computed; this waits until no progress line or "Running..." placeholder is left.
// Usage: node scripts/print_pdf.cjs URL OUT.pdf   (Playwright from $PLAYWRIGHT_DIR, default ~/SurgeSpace-build/node_modules/playwright)
const path = require('path');
const { chromium } = require(process.env.PLAYWRIGHT_DIR || path.join(process.env.HOME, 'SurgeSpace-build/node_modules/playwright'));
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';

(async () => {
  const [url, out] = process.argv.slice(2);
  const browser = await chromium.launch({ executablePath: CHROME, headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 1100, height: 1400 } });
    await page.goto(url, { waitUntil: 'networkidle', timeout: 120000 });
    await page.waitForFunction(() => {
      const run = document.getElementById('ypRun');
      return (!run || run.hidden) && !document.querySelector('.yp-wait');
    }, null, { timeout: 300000, polling: 500 });
    await page.waitForTimeout(2000);
    await page.emulateMedia({ media: 'print' });
    await page.pdf({ path: out, format: 'A4', printBackground: true, margin: { top: '14mm', bottom: '14mm', left: '12mm', right: '12mm' } });
  } finally {
    await browser.close();
  }
})().catch(e => { console.error(String(e)); process.exit(1); });
