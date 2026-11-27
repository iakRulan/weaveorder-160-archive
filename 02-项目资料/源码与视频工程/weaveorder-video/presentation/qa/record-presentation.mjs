// 录整片：auto 模式自动播放 + 记录每步音频开始时间（用于精确对齐音轨）
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
const require = createRequire('/Users/ryan/.zcode/skills/motion-showreel/scripts/');
const { chromium } = require('playwright');

const URL = process.env.PRESENTATION_URL || 'http://localhost:5175/?auto=1';
const OUT = path.resolve('qa/film');
fs.mkdirSync(OUT, { recursive: true });
const EXPECT = Number(process.env.EXPECT_STEPS || 51);

const browser = await chromium.launch({
  args: ['--autoplay-policy=no-user-gesture-required'],
});
const ctxCreateWall = Date.now();
const ctx = await browser.newContext({
  viewport: { width: 1920, height: 1080 },
  recordVideo: { dir: OUT, size: { width: 1920, height: 1080 } },
});
await ctx.addInitScript(() => {
  window.__audioLog = [];
  const orig = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function () {
    try {
      window.__audioLog.push({
        src: this.currentSrc || this.src || '',
        t: performance.now(),
        origin: performance.timeOrigin,
      });
    } catch (e) { /* ignore */ }
    return orig.apply(this, arguments);
  };
});

const page = await ctx.newPage();
page.on('console', (m) => { if (m.type() === 'error') console.error('[page]', m.text().slice(0, 200)); });
await page.goto(URL, { waitUntil: 'domcontentloaded' });
await page.waitForSelector('.auto-gate, [class*="gate"]', { timeout: 8000 }).catch(() => {});
// 预热首段音频，避免第一次 play() 在缓存未命中时被拒
await page.evaluate(async () => {
  try { await fetch('/audio/coldopen/1.mp3', { cache: 'force-cache' }); } catch (e) {}
  await new Promise(r => setTimeout(r, 200));
});
await page.waitForTimeout(500);
// 用真实鼠标点击遮罩（比键盘 Space 更可靠地获得媒体播放手势）
const gate = await page.$('.auto-gate');
if (gate) await gate.click(); else await page.keyboard.press('Space');
await page.waitForTimeout(400);
const first = await page.evaluate(() => (window.__audioLog || []).length);
console.log('first audio event present:', first > 0);
console.log('started at', new Date().toISOString());

let lastCount = 0, idle = 0;
for (let i = 0; i < 420; i++) {
  await page.waitForTimeout(1000);
  const n = await page.evaluate(() => (window.__audioLog || []).length);
  if (n === lastCount) idle++; else idle = 0;
  lastCount = n;
  if (i % 15 === 0) console.log('audio events:', n, '/', EXPECT, 'idle', idle);
  if (n >= EXPECT - 1 && idle >= 8) break; // 末段播完后再留 8s
}

const log = await page.evaluate(() => ({
  audio: window.__audioLog || [],
  timeOrigin: performance.timeOrigin,
  now: performance.now(),
  cursor: (() => { try { return localStorage.getItem('presentation-cursor-v6'); } catch { return null; } })(),
}));
fs.writeFileSync(path.join(OUT, 'sync.json'), JSON.stringify({ ctxCreateWall, ...log, ctxCloseWall: Date.now() }, null, 2));
console.log('audio events total:', log.audio.length);

const video = page.video();
await page.waitForTimeout(600);
await ctx.close();
await browser.close();
if (video) {
  const p = await video.path();
  fs.renameSync(p, path.join(OUT, 'raw.webm'));
  console.log('video saved:', path.join(OUT, 'raw.webm'));
}
