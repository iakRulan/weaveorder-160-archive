// 复现 determinism 的 A/B 差异：dump 两帧并标出差异区域
import { createRequire } from 'node:module';
import fs from 'node:fs';
import { createServer } from 'node:http';
import { readFileSync, existsSync } from 'node:fs';
import path from 'node:path';
const require = createRequire('/Users/ryan/.zcode/skills/motion-showreel/scripts/');
const { chromium } = require('playwright');

const proj = path.resolve(process.argv[2] || 'weaveorder-demo');
const T = 12.375;
const types = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.wav': 'audio/wav', '.mjs': 'text/javascript' };
const server = createServer((req, res) => {
  let p = req.url.split('?')[0].replace(/^\//, '');
  let f = path.join(proj, p === '' ? 'index.html' : p);
  if (!existsSync(f)) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' });
  res.end(readFileSync(f));
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const port = server.address().port;

const browser = await chromium.launch();
async function makePage() {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await page.goto(`http://127.0.0.1:${port}/index.html?w=1920&h=1080&render=1`);
  await page.waitForFunction(() => window.READY === true, null, { timeout: 60000 });
  await page.evaluate(() => document.fonts.ready);
  return page;
}
const A = await makePage();
const grab = async (page, t) => { await page.evaluate(t2 => window.render(t2), t); return await page.screenshot({ type: 'png', clip: { x: 0, y: 0, width: 1920, height: 1080 } }); };
const a = await grab(A, T);
const B = await makePage();
await B.evaluate(t2 => window.render(t2), (T * 0.61 + 0.17) % 112.5);
const b = await grab(B, T);
const outDir = path.join(proj, 'qa');
fs.writeFileSync(path.join(outDir, 'diff_a.png'), a); fs.writeFileSync(path.join(outDir, 'diff_b.png'), b);
// 差异图
const cmp = await B.evaluate(async ([x, y]) => {
  const load = s => new Promise(r => { const im = new Image(); im.onload = () => r(im); im.src = 'data:image/png;base64,' + s; });
  const [A2, B2] = await Promise.all([load(x), load(y)]);
  const c = document.createElement('canvas'); c.width = A2.width; c.height = A2.height;
  const g = c.getContext('2d', { willReadFrequently: true });
  g.drawImage(A2, 0, 0); const pa = g.getImageData(0, 0, c.width, c.height).data;
  g.clearRect(0, 0, c.width, c.height); g.drawImage(B2, 0, 0); const pb = g.getImageData(0, 0, c.width, c.height).data;
  const out = g.createImageData(c.width, c.height);
  let n = 0; const boxes = [];
  for (let i = 0; i < pa.length; i += 4) {
    const d = Math.max(Math.abs(pa[i] - pb[i]), Math.abs(pa[i + 1] - pb[i + 1]), Math.abs(pa[i + 2] - pb[i + 2]));
    if (d > 24) {
      n++;
      out.data[i] = 255; out.data[i + 1] = 0; out.data[i + 2] = 0; out.data[i + 3] = 255;
    } else { out.data[i + 3] = 255; }
  }
  return { pct: n / (pa.length / 4), diff: c.toDataURL() };
}, [a.toString('base64'), b.toString('base64')]);
fs.writeFileSync(path.join(outDir, 'diff_mask.png'), Buffer.from(cmp.diff.split(',')[1], 'base64'));
console.log('diff pct:', (cmp.pct * 100).toFixed(3) + '%', '-> qa/diff_a.png, qa/diff_b.png, qa/diff_mask.png');
await browser.close(); server.close();
