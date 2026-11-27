// 逐章逐 step 截屏：用于视觉验收（1920×1080 视口 → stage 自动缩放）
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
const require = createRequire('/Users/ryan/.zcode/skills/motion-showreel/scripts/');
const { chromium } = require('playwright');

const URL = process.env.PRESENTATION_URL || 'http://127.0.0.1:5175/';
const OUT = path.resolve('qa/steps');
fs.mkdirSync(OUT, { recursive: true });

// 章节 step 数（与 narrations.ts 一致）
const CHAPTERS = [
  ['coldopen', 5], ['ledger', 6], ['architecture', 9], ['run', 8],
  ['live-demo', 4], ['ablation', 7], ['second-scene', 9], ['close', 4],
];

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
await page.goto(URL, { waitUntil: 'domcontentloaded' });
await page.evaluate(() => localStorage.clear());
await page.reload({ waitUntil: 'domcontentloaded' });
await page.waitForTimeout(1200);

const shot = async (name) => {
  await page.screenshot({ path: path.join(OUT, name + '.png') });
  console.log('shot', name);
};

let global = 0;
for (const [id, n] of CHAPTERS) {
  for (let i = 0; i < n; i++) {
    await shot(`${String(global).padStart(2, '0')}-${id}-${i + 1}`);
    if (!(id === CHAPTERS.at(-1)[0] && i === n - 1)) {
      await page.keyboard.press('ArrowRight');
      await page.waitForTimeout(1400);
    }
    global++;
  }
}
await browser.close();
console.log('done', global, 'steps');
