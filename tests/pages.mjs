// Opens each web page in Chromium at desktop and phone width and checks that
// it loads without script errors, shows its key content and never scrolls sideways.
// Usage: node tests/pages.mjs
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';

// require() also finds a globally installed Playwright, which import does not.
const { chromium } = createRequire(import.meta.url)('playwright');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const url = (p) => pathToFileURL(path.join(root, p)).href;

const pages = [
  {
    file: 'index.html',
    check: async (page) => {
      expect(await page.locator('a.card').count() === 2, 'index has 2 cards');
      for (const href of ['web/marketing-plan.html', 'web/customer-dashboard.html']) {
        expect(await page.locator(`a[href="${href}"]`).count() === 1, `index links to ${href}`);
      }
    },
  },
  {
    file: 'web/marketing-plan.html',
    check: async (page) => {
      expect(await page.locator('section.step').count() === 8, 'plan has 8 steps');
      expect(await page.locator('a[href="../index.html"]').count() === 1, 'plan links back to index');
    },
  },
  {
    file: 'web/customer-dashboard.html',
    check: async (page) => {
      const lead = await page.locator('.cd-lead').first().innerText();
      expect(/200/.test(lead) && /120/.test(lead) && /80/.test(lead) && /40%/.test(lead), `dashboard summary: ${lead}`);
      expect(await page.locator('[data-draw="rows"] tr').count() === 200, 'dashboard lists 200 customers');
      expect(await page.locator('svg').count() >= 2, 'dashboard draws its charts');
      await page.selectOption('#plan-filter', 'Paid');
      expect(await page.locator('[data-draw="rows"] tr').count() === 80, 'Paid filter shows 80 rows');
    },
  },
];

let failures = 0;
function expect(ok, label) {
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${label}`);
  if (!ok) failures++;
}

const browser = await chromium.launch();
for (const { file, check } of pages) {
  for (const width of [1200, 400]) {
    const page = await browser.newPage({ viewport: { width, height: 900 } });
    const errors = [];
    page.on('pageerror', (e) => errors.push(e.message));
    // Fonts are decoration: skip them so a slow font host cannot fail the test.
    await page.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
    // Offline runs can point D3_FILE at a local copy of d3.min.js.
    if (process.env.D3_FILE) await page.route('**/d3.min.js', (r) => r.fulfill({ path: process.env.D3_FILE }));
    await page.goto(url(file), { waitUntil: 'load' });
    await page.waitForTimeout(300);
    console.log(`\n${file} @ ${width}px`);
    expect(errors.length === 0, `no script errors${errors.length ? ': ' + errors.join('; ') : ''}`);
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    expect(overflow <= 0, `no horizontal scroll (overflow ${overflow}px)`);
    await check(page);
    await page.close();
  }
}
await browser.close();

console.log(failures ? `\n${failures} check(s) failed` : '\nall page checks passed');
process.exit(failures ? 1 : 0);
