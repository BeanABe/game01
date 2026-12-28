// Author: Vu Le Minh
// Turns tools/drawings/*.svg into the pictures in public/assets/. Needs Google Chrome.
import { readdirSync, readFileSync } from 'node:fs';
import { chromium } from 'playwright-core';

const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage({ viewport: { width: 500, height: 480 } });
for (const file of readdirSync('tools/drawings')) {
  const svg = readFileSync(`tools/drawings/${file}`, 'utf8');
  await page.setContent(`<style>body{margin:0}svg{display:block}</style>${svg}`);
  await page.locator('body > svg').screenshot({ path: `public/assets/${file.replace('.svg', '.png')}`, omitBackground: true });
}
await browser.close();
