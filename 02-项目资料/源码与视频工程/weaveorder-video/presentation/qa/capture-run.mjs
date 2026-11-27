// 跑一次全新 live 运行，并截取「同一次 run」的控制台与报告
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
const require = createRequire('/Users/ryan/.zcode/skills/motion-showreel/scripts/');
const { chromium } = require('playwright');

const URL = 'http://127.0.0.1:8020/';
const GOAL = '帮我安排 2026-10-28 上海到深圳的客户拜访，10-30 返回，预算 3000 元，偏好早班机';
const OUT = path.resolve('/Users/ryan/Desktop/兴智杯/weaveorder-video/presentation');

const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
await p.goto(URL, { waitUntil: 'domcontentloaded' });
await p.waitForSelector('#run-btn');
await p.waitForTimeout(800);

await p.fill('#goal', '');
await p.click('#goal');
await p.keyboard.type(GOAL, { delay: 6 });
const mock = p.locator('#opt-mock');
if (await mock.isChecked()) await mock.uncheck({ force: true });
const approval = p.locator('#opt-approval');
if (!(await approval.isChecked())) await approval.check({ force: true });
await p.waitForTimeout(300);

await p.click('#run-btn');
console.log('run started');
await p.waitForFunction(() => {
  const s = document.querySelector('#run-status');
  return s && /成功|警告|部分|失败|异常/.test(s.textContent || '');
}, null, { timeout: 240000 });
await p.waitForTimeout(2000);
await p.screenshot({ path: path.join(OUT, 'src/assets/live-console.png') });
console.log('console shot');

const runId = await p.evaluate(async () => {
  const r = await fetch('/api/runs').then(x => x.json());
  const runs = r.runs || r.items || r;
  return Array.isArray(runs) && runs.length ? (runs[0].run_id || runs[0].id) : null;
});
console.log('run id', runId);

await p.click('.tab[data-tab="report"]');
await p.waitForTimeout(1800);
await p.screenshot({ path: path.join(OUT, 'src/assets/report.png') });
console.log('report shot');

const detail = await p.evaluate(async (id) => {
  if (!id) return null;
  const r = await fetch('/api/runs/' + id).then(x => x.json());
  return r;
}, runId);
fs.writeFileSync(path.join(OUT, 'qa/live-run.json'), JSON.stringify({ runId, detail }, null, 2));
if (detail) {
  const m = detail.metrics || {};
  console.log('status', detail.status, '| total', (detail.facts || {}).total, '| tokens', (m.llm || {}).total_tokens,
    '| tool_calls', m.tool_calls, '| replans', m.replans, '| verifier', (detail.verifier || {}).score);
  console.log('stages', (m.stages || []).map(s => s.name + ':' + s.duration_ms).join(' '));
}
await b.close();
