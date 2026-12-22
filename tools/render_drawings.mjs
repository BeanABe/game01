// Author: Vu Le Minh
// Turns tools/drawings/*.svg into the pictures in public/assets/. Needs Google Chrome.
import { readdirSync, readFileSync } from 'node:fs';
import { chromium } from 'playwright-core';

const png = (name) => {
  const data = readFileSync(`public/assets/${name}.png`);
  return { url: `data:image/png;base64,${data.toString('base64')}`, w: data.readUInt32BE(16), h: data.readUInt32BE(20) };
};
const [alien, cat] = [png('alien'), png('cat')];
const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage({ viewport: { width: 500, height: 480 } });
for (const file of readdirSync('tools/drawings')) {
  const svg = readFileSync(`tools/drawings/${file}`, 'utf8')
    .replace('ALIEN', alien.url).replace('CATBOX', `0 0 ${cat.w} ${Math.round(cat.h * 0.8)}`)
    .replace('CATW', cat.w).replace('CATH', cat.h).replace('CAT"', `${cat.url}"`);
  await page.setContent(`<style>body{margin:0}svg{display:block}</style>${svg}`);
  await page.locator('body > svg').screenshot({ path: `public/assets/${file.replace('.svg', '.png')}`, omitBackground: true });
}
await browser.close();
