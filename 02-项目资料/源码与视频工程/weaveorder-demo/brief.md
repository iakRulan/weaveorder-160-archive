# brief.md — 织序 WeaveOrder 产品演示短片

```yaml
Reel Read:
  format: 产品宣传短片（UI/数据驱动，参加比赛提交的演示视频，≤5min、≥720P）
  benchmark: >
    Linear / Raycast 式产品发布短片 —— 学：大留白、真实数据大字、精确卡点、克制的镜头运动；
    Apple 发布会段落转场 —— 学：一个段落只讲一件事。不学：3D 场景、人物、渐变发光、
    复杂机位（那个流派的产品是拟物/炫技，本片的产品气质是"可审计、确定性"）。
  structure: >
    候选 A 线性段落（问题→方法→证据→场景二→收尾）；
    候选 B 以消融崩塌（5/5→1/5）为全片高潮的中轴结构；
    候选 C "一根线织成 DAG"的连续长镜头。
    选 A 为骨架 + B 为高潮：比赛评委需要按评分维度找到证据（完整性/实用性/技术难度），
    线性段落对评委最友好；消融崩塌是本项目最独有的证据，放在第二幕末做记忆点。
  style: >
    项目自有视觉系统（已定风格，case A）：纸面浅底 #FAFAF6、墨色 #111827、
    薄荷绿强调 #0F766E/#14B8A6、警示红 #B91C1C；中文衬线大标题（Songti SC）×
    无衬线正文（PingFang SC）× 等宽数据（Menlo）——与产品 UI 和技术报告一脉相承。
    改造点：在纸面上加极淡的"织线"网格纹理（WeaveOrder=织序），线是转场母题。
  signals: >
    ① 衬线中文大标题 + 薄荷绿强调词（从 UI 继承，翻掉"深底大字"俗套）；
    ② 真实数据等宽大字滚动（全部来自评测产物，禁编造）；
    ③ "织线"母题：一句话的字符抽出线 → 织成 DAG 节点连线（signature）。
  takeaway: "编排层的每一个组件都有可测量的贡献——把一句话织成可执行、可审计的任务。"
  hook: 0-1s 一句真实用户目标逐字打出，字符下缘抽出织线
  signature: 62-80s 消融崩塌（ours 5/5 → w/o-verifier 1/5，绿崩红）+ 织线回收成"18/18"
  palette: { paper: "#FAFAF6", ink: "#111827", muted: "#5B6B82", line: "#DFE6EF",
             mint: "#0F766E", mint2: "#14B8A6", red: "#B91C1C", amber: "#B45309" }
  type: { display: "600 Songti SC（衬线，中文大标题）", body: "PingFang SC",
          mono: "Menlo（数字/代码）" }
  motion: 干净水平展开 + 数据滚动 + 卡点切换；镜头运动只有缓推（Ken Burns ≤6%）和横移
  camera: 单机位，段落内缓推，段落间硬切对拍
  texture: 纸面 + 6% 透明度织线网格；截图装在圆角边框卡里，带轻投影
  sound: 第 1 档合成，96 BPM；马林巴五声旋律 + 轻 kick/hat + 低音持续音；
         impact 只在三个段落重拍（44/100/168 拍），不做满屏冲击
  forbidden: [紫蓝渐变, 发光标题, 深色满底, 居中大字慢淡入, 每拍 impact,
              任何未经评测产物支持的数字, 术语堆砌超过一屏]
facts: # 全部数字的出处，逐项可查
  - "解析 1.1s / 规划 27.6s / 审查 1.5s / 执行 2.0s / 验收 0.8s · 7/7 步 · ¥2,960 / ¥3,000 · 7,143 tokens"
    → docs/assets/ui-v04/02-live-console.png（Intern-S2 真实运行 20261018-092343）
  - "合规评分 100/100 · 验收评分 95/100" → docs/assets/ui-v04/03-report.png
  - "消融 mock ours 5/5 vs w/o-verifier 1/5；live(Intern-S2×12) 3/3 vs 1/3" → eval/results-ablation-mock.md, results-ablation-live.md
  - "分析场景 -58.4% / -22.3% / -8.7%；注入拦截 -29.2%≠-58.4%" → eval/results-analysis.md
  - "18/18 双场景回归 · live 6/6 · 0 新增依赖 · 7,034 vs 49,781 tokens(7.1×)" → eval/results-mock.md, results-analysis.md, results-live-intern.json
  - "A2A / MCP / Agent Skills" → a2a_server.py / mcp_server.py / core/skills.py（三大开放标准，手写实现）
credits: 截图与数字均来自本项目真实运行；字体使用 macOS 系统字体（Songti SC / PingFang SC / Menlo），无外部素材
```

## 节拍网格与分镜（96 BPM · 180 拍 · 112.5s · 1920×1080@30fps）

| 拍号 | 秒 | 画面 | 运动 | 声音 |
|---|---|---|---|---|
| 0–16 | 0–10 | S1 Hook：真实目标逐字打出，字符抽线织成 mini-DAG | 打字 + 线条生长 | pop + 织线 tick |
| 16–32 | 10–20 | S2 问题：建议 ≠ 交付；六道关卡词卡逐拍钉上 | 词卡 spring 钉入 | tick×6 |
| 32–44 | 20–27.5 | S3 定位：织序 WeaveOrder + 七角色管线图 | 管线逐节点亮起 | whoosh + impact |
| 44–72 | 27.5–45 | S4 差旅真实运行：live-console 截图缓推 + 阶段耗时条逐段生长 + 7/7 · ¥2,960 大字 | Ken Burns + 计数滚动 | impact(44) + tick×5 |
| 72–84 | 45–52.5 | S5 审批闸门：风险卡（预订 ¥2,960 · risk≥2）暂停 → 已批准写入 Trace | 卡片落下停拍 | impact(72) 轻 |
| 84–100 | 52.5–62.5 | S6 报告可审计：report 截图 + 合规 100 · 验收 95 · 每个数字可回查 | 缓推 + 数字弹入 | shimmer |
| 100–128 | 62.5–80 | S7 消融高潮：5/5 绿格崩成 1/5 红格；live 3/3→1/3；"校验层是唯一崩塌点" | 格子崩塌 + 红色脉冲 | impact(100) + 低音下沉 |
| 128–152 | 80–95 | S8 第二场景：-58.4/-22.3/-8.7 滚动；注入对照：拦截 vs 发布 -29.2% | 数字滚动 + 红绿对照 | impact(128) 轻 |
| 152–168 | 95–105 | S9 生态：A2A·MCP·Agent Skills 三卡 + 18/18 · 6/6 live · 0 依赖 · 7.1× | 三卡滑入 + 织线回收成环 | whoosh + tick×3 |
| 168–180 | 105–112.5 | S10 落版：织序 WeaveOrder + slogan + 仓库地址 | 定格（HOLD） | shimmer 收尾 |
