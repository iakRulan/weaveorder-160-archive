# Video Outline

> **主题**：`indigo-porcelain`（靛蓝瓷）—— 深靛蓝当墨、瓷白纸底，学术期刊气质
> **总时长**：约 5 分 00 秒（口播 1404 字 ÷ 4.69 字/秒，TTS 语速 1.06）
> **章节数**：8 章 / 52 步
> **叙事策略**：钩子（排好了却报不了）→ 对照（同一模型的两种做法）→ 机制（七角色 + 三级恢复）→ 真实运行 → 消融证据（高潮）→ 第二场景 + 开放协议 → 收束

---

## 1. coldopen — 排好了，却报不了（5 steps · ~25s）

**信息池**：
- 案例：真实目标「10 月 28 日上海到深圳，10 月 30 日返回，预算 3000 元，偏好早班机」—— 来源 article §1
- 清单：六道关卡 = 查政策 / 比价格 / 算预算 / 核合规 / 处理失败 / 人工批准 —— 来源 article §1
- 论断：任何一关没过，方案都得重来；六关就是编排层的职责 —— 来源 article §1

**开发计划**：

- step 1 (~3s) — 屏幕：单句反问「它排好了出差，却报不了。」
- step 2 (~5s) — 屏幕：模拟聊天建议气泡三行（航班 / 酒店 / 预算）；右侧小字「看起来没问题」
- step 3 (~5s) — 屏幕：同一气泡下压两条驳回线「报销 ✗」「订票 ✗」
- step 4 (~4s) — 屏幕：hero 短语「建议 ≠ 交付」；下方「六道关卡」标题
- step 5 (~11s) — 屏幕：六道关卡横排（查政策 / 比价格 / 算预算 / 核合规 / 处理失败 / 人工批准），末项下方标注「编排层」

口播节选：
> 它排好了出差，却报不了。
> 查政策，比价格，算预算。核合规，处理失败，等人批准。

---

## 2. ledger — 同一模型的两种做法（6 steps · ~36s）

**信息池**：
- 数字：单 Agent 49,781 tokens / 9 次调用 / 64.9s / ¥2,990 —— 来源 article §2（eval/results-live-intern.json T13）
- 数字：DAG 7,034 tokens / 7 步 / 50.3s / ¥2,960 —— 来源 article §2（T01）
- 比值：7.1× token 优势 —— 来源 article §2
- 论断：ReAct 把计划、执行、校验、恢复压进上下文，每步都为历史付费 —— 来源 article §2

**开发计划**：

- step 1 (~6s) — 屏幕：左右分栏标题「同一模型 / 同一任务 / 同一个预算」
- step 2 (~6s) — 屏幕：左栏 ReAct 标签 + 「9 次调用」计数 + 调用点竖列
- step 3 (~7s) — 屏幕：左栏数据块「49,781 tokens · 64.9s · ¥2,990」
- step 4 (~7s) — 屏幕：右栏 DAG 标签 + 「7 步」格子 + 「7,034 tokens · 50.3s」
- step 5 (~5s) — 屏幕：中间竖排标尺「7.1×」；两侧长条对比
- step 6 (~9s) — 屏幕：底部三行小字「计划先行 / 该验什么明确 / 上下文不重放」

口播节选：
> 单 Agent 让模型自己调工具，循环试错。九次调用。
> 织序先出计划，再按依赖执行。七步，七千零三十四个 token。

---

## 3. architecture — 七个角色与三级恢复（9 steps · ~54s）

**信息池**：
- 七角色：Intake / Planner / Critic / Executor / Verifier / Replanner / Narrator+Memory —— 来源 article §3
- 工具：9 个类型化工具（check_policy / search_flights / search_hotels / compute_trip_cost / draft_itinerary / policy_compliance / request_approval / get_travel_profile / save_travel_preference）—— 来源 article §3
- 工程：JSON Schema 校验/纠偏、超时、只读重试、写操作不重试、JSON 三层加固、风险等级 —— 来源 article §3
- 校验：预算 / 政策条款 / 费用明细逐项对账 —— 来源 article §3
- 恢复顺序：步骤内修复 → 预算优化器 → LLM Replanner（最多 2 轮）—— 来源 article §4
- 记忆：白名单键 / 置信度阈值 0.7 / 敏感信息过滤 —— 来源 article §4

**开发计划**：

- step 1 (~4s) — 屏幕：「7 个角色」大字 + 七个空槽位
- step 2 (~6s) — 屏幕：Intake（硬约束）、Planner（任务图）两个角色标签
- step 3 (~5s) — 屏幕：Critic 角色标签 + 角标「缺审批 → 自动补」
- step 4 (~6s) — 屏幕：Executor 标签 + 三路并行分支（去程 / 返程 / 酒店）
- step 5 (~9s) — 屏幕：工具层 3×3 网格，九格里挂工具短名；角标「Schema 校验 / 只读重试 / 写操作不重试」
- step 6 (~6s) — 屏幕：Verifier 标签 + 三条对账项（预算 / 政策 / 明细）
- step 7 (~7s) — 屏幕：三段恢复阶梯：放宽过滤 → 预算组合 → 重规划（最多 2 轮）
- step 8 (~5s) — 屏幕：已完成步骤挂锁图标；未完成区标注「只改这里」
- step 9 (~7s) — 屏幕：底部两行小字「结构化任务关闭思考：分钟级 → 秒级」「记忆：白名单 / 置信度 0.7 / 敏感过滤」

口播节选：
> 织序有七个角色，每个只干一件事。
> 失败先放宽过滤条件，再优化预算组合，还不行才重规划，最多两轮。

---

## 4. run — 一次真实运行（8 steps · ~47s）

**信息池**：
- 运行：run 20261017-225051-438；解析 5.0s / 规划 29.5s / 审查 3.7s / 执行 1.1s / 验收 2.7s / 叙事 2.0s / 记忆 2.0s；合计 46.0s —— 来源 article §5（`../weaveorder/docs/assets/ui-v04/02-live-console.png`）
- 结果：7/7 步、¥2,960 / ¥3,000、8,503 tokens、0 重规划、7 次工具调用 —— 来源 article §5
- 报告：合规 100/100、验收 95/100 —— 来源 article §5（同 run 报告截图）
- 报告：合规 100/100、验收 95/100 —— 来源 article §5（docs/assets/ui-v04/03-report.png）
- 审批：动作 / 参数 / 金额 / 政策依据；批准与拒绝写 Trace，超时按拒绝 —— 来源 article §4
- 可审计：每个数字可回查 trace.jsonl —— 来源 article §5

**开发计划**：

- step 1 (~5s) — 屏幕：控制台截图卡片 + 标签「Intern-S2 · 非 mock」
- step 2 (~5s) — 屏幕：阶段耗时条五段（1.1 / 27.6 / 1.5 / 2.0 / 0.8 秒）
- step 3 (~4s) — 屏幕：总时长标注「46.1s · 含调度开销」
- step 4 (~5s) — 屏幕：「7/7」大数字 + 「¥2,960 / ¥3,000 · 余 ¥40」
- step 5 (~7s) — 屏幕：「7,143 tokens · 0 次重规划 · 9 次工具调用」三格
- step 6 (~7s) — 屏幕：审批卡（动作 / 参数 / 金额 / 政策依据四行）
- step 7 (~7s) — 屏幕：Trace 行两列：批准 → 写入；拒绝 → 任务不崩、超时按拒绝
- step 8 (~7s) — 屏幕：报告卡（合规 100 / 验收 95）+ 右侧 trace 竖列对应到工具调用

口播节选：
> 七个步骤全部成功。两千九百六，预算三千，还剩四十。
> 报告合规一百分，验收九十五分。

---

## 5. live-demo — 真实操作录屏（4 steps · ~35s）

**信息池**：
- 真实录屏：`presentation/public/video/op-1-submit.mp4` / `op-2-approve.mp4` / `op-3-report.mp4`（Playwright 录制产品控制台真实交互；**Mock 模式**，不调用模型）
- 审批卡字段：动作 / 参数 / 金额 / 政策依据 —— 来源 article §4
- Mock 报告指标：合规 100/100、验收 80/100（真实运行报告为 95/100）—— 来源录制画面

**开发计划**：

- step 1 (~8s) — 屏幕：全屏产品控制台录屏（输入目标 → 点击开始 → 审批弹窗出现）；角标「真实操作 01」
- step 2 (~8s) — 屏幕：审批卡 → 点击批准 → 运行完成 → Trace 标签与事件列表；角标「真实操作 02」
- step 3 (~10s) — 屏幕：交付报告录屏（指标 + 报告正文滚动）；角标「真实操作 03」
- step 4 (~10s) — 屏幕：自主 Agent 模式真实运行录屏（工具调用卡片 + 步骤进度）；角标「真实操作 04」

口播节选：
> 现在真的跑一遍。输入目标，选 Mock，点开始编排。它在预订之前停住了。

---

## 6. ablation — 拆掉校验层（7 steps · ~35s）

**信息池**：
- 对照：ours 5/5 vs w/o-verifier 1/5（mock，5 任务）—— 来源 article §6（eval/results-ablation-mock.md）
- 失败模式：¥2,960 在 ¥2,000 预算下被判 ok；注入故障扩散 —— 来源 article §6
- Live：3/3 vs 1/3（Intern-S2 × 12 次真实运行）—— 来源 article §6（eval/results-ablation-live.md）
- 反例：serial-exec 与 w/o-replanner 仍 5/5 —— 来源 article §6

**开发计划**：

- step 1 (~3s) — 屏幕：单句「哪一层在起作用？」
- step 2 (~7s) — 屏幕：开关面板，verify 为 OFF，其余为 ON；角标「5 条 mock + 12 次 live」
- step 3 (~3s) — 屏幕：结果行「5/5 → 1/5」
- step 4 (~5s) — 屏幕：红色注释「¥2,960 在 ¥2,000 预算下被判成功」
- step 5 (~4s) — 屏幕：红色注释「注入故障：2 轮重规划未恢复」
- step 6 (~4s) — 屏幕：live 行「3/3 → 1/3」
- step 7 (~10s) — 屏幕：灰色对照块「serial-exec 5/5 · w/o-replanner 5/5」+ 两行解释「修复管可放宽故障 / 重规划管结构性故障」

口播节选：
> 只关掉校验层，其余不动，再跑五条任务。加上 live 十二次真实运行。
> 五条全过，变成只有一条能过。

---

## 7. second-scene — 第二场景与开放协议（9 steps · ~56s）

**信息池**：
- 工具替换：file_read / sql_query（sqlite3，只读 SELECT）/ report_render —— 来源 article §7
- 数据：48 行、2 处缺失值；华东数码 -58.4% / 华东 -22.3% / 全国 -8.7% —— 来源 article §7（eval/results-analysis.md）
- 评测：6/6；黄金值独立重算 —— 来源 article §7
- 注入：-29.2% vs 重算 -58.4%；校验开拦截、关则发布 —— 来源 article §7（A05/A06）
- 诚实失败：西北大区不覆盖 —— 来源 article §7（A04）
- 协议：A2A（AgentCard / 流式 / 任务取消）、MCP（9 工具 / 三代版本协商）、Agent Skills（3 个 SKILL.md）—— 来源 article §8

**开发计划**：

- step 1 (~4s) — 屏幕：引擎外框不变，工具抽屉换成三个新工具名
- step 2 (~7s) — 屏幕：三步流水线 CSV → SQL → 报告；SQL 行标注「只读 SELECT」
- step 3 (~6s) — 屏幕：数据集标注「48 行 · 2 处缺失值 · 只披露不插补」
- step 4 (~7s) — 屏幕：两个数字「-58.4%（华东数码）」「-22.3%（华东整体）」
- step 5 (~6s) — 屏幕：第三个数字「-8.7%（全国）」+ 角标「评测 6/6 · 标准答案独立重算」
- step 6 (~6s) — 屏幕：注入面板「报告写 -29.2%」+ 红框「已拦截，不发布」
- step 7 (~6s) — 屏幕：同一面板「校验关」+ 印章「错误数字已发布」；下方「西北大区 → 直接失败」
- step 8 (~7s) — 屏幕：三协议标签 A2A / MCP / Skills 挂在引擎外沿
- step 9 (~7s) — 屏幕：协议细节两行「MCP：三代版本协商」「A2A：卡片发现 / 流式 / 任务取消」

口播节选：
> 华东数码九月环比跌百分之五十八点四。华东整体跌百分之二十二点三。
> 校验一关，错数字就发出去了。

---

## 8. close — 收束（4 steps · ~29s）

**信息池**：
- 结果：Mock 18 项（差旅 12 + 分析 6）全过 —— 来源 article §9（eval/results-mock.md、results-analysis.md）
- Live：6 项全过（Intern-S2 2 + Qwen 4）—— 来源 article §9
- 优势：7.1× token；0 新增依赖；Python 3.9+ —— 来源 article §2 / §8
- 仓库：github.com/iakRulan/weaveorder-agent —— 来源 article §9

**开发计划**：

- step 1 (~7s) — 屏幕：18 格结果矩阵全绿；分组标注「差旅 12 / 分析 6」
- step 2 (~8s) — 屏幕：三行结果「live 6/6」「0 新增依赖」「Python 3.9+」
- step 3 (~6s) — 屏幕：hero 句「能执行 · 能校验 · 能审计」
- step 4 (~8s) — 屏幕：落版仓库地址 + 项目名「织序 WeaveOrder」

口播节选：
> Mock 回归十八项，差旅十二，分析六。live 再测六项，全过。
> 代码、评测、技术文档都在 GitHub，搜 weaveorder-agent。

---

## 素材清单

### 1. coldopen
- ✓ 目标句与六关清单 —— article §1
- ⚠️ 聊天建议气泡 —— 自制

### 2. ledger
- ✓ 对比数字 —— eval/results-live-intern.json（T01 / T13）
- ⚠️ 双栏对比图 —— 自制

### 3. architecture
- ⚠️ 七角色管线 / 工具网格 / 恢复阶梯 —— 自制
- ✓ 工具名与恢复顺序 —— article §3 / §4

### 4. run
- ✓ 控制台截图 —— `../weaveorder/docs/assets/ui-v04/02-live-console.png`（run 20261017-225051-438）
- ✓ 同 run 报告截图 —— `../weaveorder/docs/assets/ui-v04/03-report.png`
- ⚠️ 审批卡 / Trace 列 —— 自制（字段：动作 / 参数 / 金额 / risk 2）

### 5. live-demo
- ✓ 提交录屏 —— `presentation/public/video/op-1-submit.mp4`（已就位；Mock 模式）
- ✓ 审批录屏 —— `presentation/public/video/op-2-approve.mp4`（已就位；Mock 模式）
- ✓ 报告录屏 —— `presentation/public/video/op-3-report.mp4`（已就位；Mock 报告 100/80）
- ⚠️ 角标 / 说明条 —— 自制

### 6. ablation
- ✓ 消融数据 —— eval/results-ablation-mock.md / results-ablation-live.md
- ⚠️ 开关面板 / 结果格 —— 自制

### 7. second-scene
- ✓ 分析数据 —— eval/results-analysis.md
- ⚠️ 流水线 / 注入面板 / 协议标签 —— 自制

### 8. close
- ✓ 18/18 与仓库地址 —— article §9
- ⚠️ 结果矩阵 —— 自制
