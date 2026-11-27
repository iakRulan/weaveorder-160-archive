// 录真实操作：三段独立会话（输入启动 / 审批批准 / 报告查看）
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
const require = createRequire('/Users/ryan/.zcode/skills/motion-showreel/scripts/');
const { chromium } = require('playwright');

const URL = 'http://127.0.0.1:8020/';
const OUT = path.resolve('/Users/ryan/Desktop/兴智杯/weaveorder-video/presentation/qa/product');
fs.mkdirSync(OUT, { recursive: true });
const GOAL = '帮我安排 2026-10-28 上海到深圳的客户拜访，10-30 返回，预算 3000 元，偏好早班机';

const browser = await chromium.launch();

async function session(name, fn) {
  const ctx = await browser.newContext({
    viewport: { width: 1920, height: 1080 },
    recordVideo: { dir: OUT, size: { width: 1920, height: 1080 } },
  });
  const page = await ctx.newPage();
  await page.goto(URL, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('#run-btn', { state: 'visible' });
  await page.waitForTimeout(1200);
  try { await fn(page); } catch (e) { console.error(name, e.message); }
  const video = page.video();
  await page.waitForTimeout(400);
  await ctx.close();
  if (video) {
    const saved = await video.path();
    fs.renameSync(saved, path.join(OUT, name + '.webm'));
    console.log('saved', name + '.webm');
  }
}

async function prepare(page) {
  await page.fill('#goal', '');
  await page.click('#goal');
  await page.keyboard.type(GOAL, { delay: 18 });
  // 勾选 Mock 演示（真实 UI 操作，保证演示稳定可复现）
  const mock = page.locator('#opt-mock');
  if (!(await mock.isChecked())) await mock.check({ force: true });
  // 关闭自动审批，让审批闸门真实出现
  const approval = page.locator('#opt-approval');
  if (await approval.isChecked()) await approval.uncheck({ force: true });
  await page.waitForTimeout(500);
}

// A：输入目标 → 开始编排 → 等待审批弹窗
await session('op-1-submit', async (page) => {
  await prepare(page);
  await page.click('#run-btn');
  await page.waitForSelector('#approval-approve', { state: 'visible', timeout: 30000 });
  await page.waitForTimeout(3200);
});

// B：启动 → 审批弹窗 → 点击批准 → 运行完成
await session('op-2-approve', async (page) => {
  await prepare(page);
  await page.click('#run-btn');
  await page.waitForSelector('#approval-approve', { state: 'visible', timeout: 30000 });
  await page.waitForTimeout(1800);
  await page.click('#approval-approve');
  await page.waitForFunction(() => {
    const s = document.querySelector('#run-status');
    return s && /成功|部分|警告|完成/.test(s.textContent || '');
  }, null, { timeout: 60000 }).catch(() => {});
  await page.waitForTimeout(2200);
});

// C：启动 → 完成 → 打开交付报告 → 滚动报告
await session('op-3-report', async (page) => {
  await prepare(page);
  const approval = page.locator('#opt-approval');
  if (!(await approval.isChecked())) await approval.check({ force: true }); // 自动审批，直达报告
  await page.click('#run-btn');
  await page.waitForFunction(() => {
    const s = document.querySelector('#run-status');
    return s && /成功|部分|警告|完成/.test(s.textContent || '');
  }, null, { timeout: 60000 }).catch(() => {});
  await page.waitForTimeout(1200);
  await page.click('.tab[data-tab="report"]');
  await page.waitForTimeout(1600);
  await page.mouse.wheel(0, 420);
  await page.waitForTimeout(1800);
  await page.mouse.wheel(0, 380);
  await page.waitForTimeout(1600);
});

await browser.close();
console.log('all sessions done');
