# CHECKPOINT

## 2026-11-24 · 兴智杯答辩 PPT

- 架构/决策：在官方模板副本上做结构复制（add_slide 复制第 7 页双图版式），用 python-pptx 按形状名填字、贴真实截图、写备注；未改模板源（SHA d7fc97a5…不变），未改 weaveorder/ 代码与资料。
- 原型图来源：ui-v04/04-dag.png（运行 20261017-225051-438，控制台+任务图两处裁切）、op-2-approve.mp4 第 3 秒（Mock 审批画面）、ui-v03/04-trace.png（同一运行 Trace，#21–#28）、ui-v04/03-report.png（报告卡）。
- 核心文件：
  - 织序答辩材料/织序WeaveOrder-兴智杯答辩.pptx
  - 织序答辩材料/织序WeaveOrder-答辩口稿与备答.md
  - 织序答辩材料/.review/slides-text.md（不交付）
  - 构建脚本/裁图仅在会话临时目录（不交付）
- 环境变量：未读取 .env / .key；未调用在线模型；未发布或部署。
- 技术债/待核：字体为微软雅黑，需在目标放映机确认；第 6 页 Trace 截图为 v0.3 深色界面（与 v0.4 浅色界面混用，已在页脚标注）；Trace 截图文字较小，靠旁注放大关键信息。

## 2026-11-24 · 多端实测版

- 决策：沿用上一轮生成器（content2.py 覆盖 content.py；make_v2.py 派生 build2.py / export_md2.py），只替换变化页；截图来自 织序答辩材料/多端实测/01、03、04、05（运行 B）。
- 运行边界：A 20261124-233504-575 书生生成计划（created_by=llm，含超时重试），无小程序审批；B 20261124-234138-696 规则回退，小程序页面逻辑经 Node 宿主适配的真实 HTTP 联调确认（Trace #51–52）。
- 已知：第 6 页报告卡截图为原图的半透明灰底状态；公网仍为旧版、GitHub 未推送。

## 2026-11-25 · 网页最终版审批卡

- 架构：工具结果 → core/brief.build_brief（纯函数，复用 compute_trip_cost 和 policy.RULES）→ ①approval_brief 事件（审批前） ②facts.approval_brief（结束时补入审批记录） ③report.md 的“审批概览”段 ④网页 #brief-card。四处读取同一份数据。
- 决策：路线、日期、预算是硬约束，不满足时标为“需变更申请”，不能作为合规方案批准；超预算只能按例外批准，前端要求填写理由。供应商未返回的字段记为“待核”，不计入已核验项。最低费用候选 = 同批各类最低价之和，不重新查询。“退回修改”和“拒绝”复用既有 approve API（approved=false），通过备注前缀区分。
- 核心文件：weaveorder/core/brief.py、core/engine.py（_build_brief/_final_brief）、core/report.py、app/server.py（活动运行返回 approval_brief）、app/static/index.html（renderBrief/submitBriefDecision/runScenario）、scripts/replay_evidence.py、eval/test_brief.py、docs/网页最终版演示与复现.md
- 新增运行目录：weaveorder/runs/evidence-fallback-20261124-234138-696、evidence-intern-plan-20261124-233504-575（由原归档重放生成，原证据未改）
- 环境：未读取 .env；测试使用临时目录的虚拟环境和 WEAVE_RUNS_DIR；eval/results-* 与 memory/ 已恢复为原版
- 技术债：对照只有两行（尚无“预算内且无标注的最低组合”）；退回修改不触发自动重规划；LLM 生成的叙述段仍可能写“合规 100”；report.md 和 trace.jsonl 要到运行结束后才能下载

## 2026-11-25（第 2 轮）· 审批规则后端化与证据入库

- 决策规则：`core/brief.check_decision` 是唯一的决策规则。ApprovalGate.resolve 在锁内依次做 pending 检查、规则校验、写入和 set；/approve 先全部校验再写入，违规返回 422，重复提交返回 409 或 404。审批卡结论由 `compute_verdict` 计算：路线或日期无法核验时记为 incomplete，审批卡生成失败时用 failed_brief，也记为 incomplete。
- 自动审批：mode=auto 是评测模拟，`allow_exception=False`（网页使用）时遇到 over_budget 会转人工；blocked 结论任何时候都不会被自动放行。审批记录区分人工、评测模拟和本地接口模拟（channel 字段）。
- 事实统一：Narrator 只拿到审批卡的结论、核验范围和审批标签；`narrative_conflicts` 一旦命中，就改用 `narrative_from_brief`，并写入 narrative_guard 事件。draft_itinerary 和 report 的标题改为“目的地/事由”分开写，合规措辞改为核验范围。intake 的 `_strip_purpose` 和“X 出发”识别修复了事由被当成城市的问题。
- 证据：weaveorder/evidence/<原 run_id>/ 为原始文件（sha256 与来源一致）；scripts/replay_evidence.py 把它们转换成 runs/evidence-*（只读，read_only=true，trace 原样复制）；scripts/demo_server.py 和 scripts/start_demo.sh 是新解压后的启动入口。
- 环境：未读取 .env，未发起在线运行；测试使用临时目录的虚拟环境和临时运行目录；eval/results-* 与 memory/ 已恢复为原版。
- 技术债：Agent 模式没有审批卡；小程序不传 decision 字段；对照只有两行；退回后不会自动重规划。
