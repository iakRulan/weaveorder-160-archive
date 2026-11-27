import "./Architecture.css";

/**
 * 03 · architecture — 七个角色与三级恢复
 * 9 steps：角色槽 → Intake/Planner → Critic → Executor 并行 → 工具网格
 *          → Verifier 对账 → 恢复阶梯 → 锁定已完成 → 思考/记忆
 */
const ROLES = [
  { name: "Intake", note: "硬约束" },
  { name: "Planner", note: "任务图" },
  { name: "Critic", note: "预审" },
  { name: "Executor", note: "并行" },
  { name: "Verifier", note: "对账" },
  { name: "Replanner", note: "只改未完成" },
  { name: "Narrator · Memory", note: "报告 / 偏好" },
];
const TOOLS = [
  "查政策", "搜航班", "搜酒店",
  "算费用", "生成行程", "合规检查",
  "请求审批", "读偏好", "存偏好",
];
const CHECKS = ["预算", "政策条款", "费用明细"];

export default function Architecture({ step }: { step: number }) {
  return (
    <div className="scene-pad ar-root">
      <div className="ar-head">
        <div className="kicker">03 · 机制</div>
        <div className="ar-head-row">
          <h2 className="ar-title serif-cn">
            七个角色，<span className="ar-em">一条任务图</span>
          </h2>
        </div>
      </div>

      <div className="ar-rail">
        {ROLES.map((r, i) => (
          <div
            key={r.name}
            className={`ar-chip is-filled ${
              (step === 1 && (i === 0 || i === 1)) ||
              (step === 2 && i === 2) ||
              (step === 3 && i === 3) ||
              (step === 5 && i === 4) ||
              (step === 6 && i === 5)
                ? "is-active"
                : ""
            }`}
          >
            <span className="ar-chip-no mono">{String(i + 1).padStart(2, "0")}</span>
            <span className="ar-chip-name">{r.name}</span>
            <span className="ar-chip-note mono">{r.note}</span>
          </div>
        ))}
      </div>

      <div className="ar-stage">
        {step === 2 && (
          <div className="ar-panel ar-panel--center">
            <div className="ar-badge">缺审批步骤 → 自动补</div>
            <div className="ar-panel-text">
              计划进入执行前，先被审查一遍。
              <br />
              <span className="ar-em">结构问题在执行前修掉。</span>
            </div>
          </div>
        )}

        {step === 3 && (
          <div className="ar-parallel">
            <div className="ar-parallel-src mono">同层无依赖 → 并行</div>
            <div className="ar-branches">
              {["去程航班", "返程航班", "酒店"].map((b, i) => (
                <div key={b} className="ar-branch" style={{ ["--i" as string]: i }}>
                  <span className="ar-branch-line" />
                  <span className="ar-branch-box">{b}</span>
                </div>
              ))}
            </div>
            <div className="ar-parallel-dst mono">汇合到费用计算</div>
          </div>
        )}

        {step === 4 && (
          <div className="ar-tools">
            <div className="ar-tools-head">
              <span className="label-mono">Tool registry · 9 个类型化工具</span>
              <span className="ar-tools-tags mono">Schema 校验 · 只读重试 · 写操作不重试</span>
            </div>
            <div className="ar-tool-grid">
              {TOOLS.map((t, i) => (
                <div
                  key={t}
                  className="ar-tool"
                  style={{ ["--i" as string]: i }}
                >
                  <span className="ar-tool-no mono">{String(i + 1).padStart(2, "0")}</span>
                  <span className="ar-tool-name">{t}</span>
                </div>
              ))}
            </div>
            <div className="ar-tools-foot mono">
              JSON 输出三层加固 · 超时与风险等级在注册表统一声明
            </div>
          </div>
        )}

        {step === 5 && (
          <div className="ar-checks">
            <div className="label-mono ar-checks-head">Verifier · 确定性规则，不靠模型自觉</div>
            {CHECKS.map((c, i) => (
              <div key={c} className="ar-check" style={{ ["--i" as string]: i }}>
                <span className="ar-check-mark">✓</span>
                <span className="ar-check-name">{c}</span>
                <span className="ar-check-rule mono">逐项对账</span>
              </div>
            ))}
          </div>
        )}

        {step === 6 && (
          <div className="ar-ladder">
            <div className="label-mono ar-ladder-head">失败以后</div>
            {[
              ["1", "放宽过严过滤条件"],
              ["2", "预算组合优化"],
              ["3", "LLM 重规划 · 最多 2 轮"],
            ].map(([n, label], i) => (
              <div key={n} className="ar-rung" style={{ ["--i" as string]: i }}>
                <span className="ar-rung-no mono">{n}</span>
                <span className="ar-rung-label">{label}</span>
                <span className="ar-rung-bar" />
              </div>
            ))}
          </div>
        )}

        {step === 7 && (
          <div className="ar-lock">
            <div className="ar-lock-row">
              {["s1", "s2", "s3", "s4", "s5"].map((s, i) => (
                <div key={s} className="ar-lock-cell is-done" style={{ ["--i" as string]: i }}>
                  <span className="ar-lock-icon">▣</span>
                  <span className="mono">{s}</span>
                </div>
              ))}
              <div className="ar-lock-cell is-open">
                <span className="ar-lock-icon">▢</span>
                <span className="mono">s6</span>
              </div>
            </div>
            <div className="ar-lock-note">
              已完成的事实<span className="ar-em">不许改</span>；重规划只改未完成的部分。
            </div>
          </div>
        )}

        {step === 8 && (
          <div className="ar-notes">
            <div className="ar-note">
              <span className="ar-note-k mono">thinking</span>
              <span className="ar-note-v">
                结构化任务关闭思考：<span className="ar-em">分钟级 → 秒级</span>
              </span>
            </div>
            <div className="ar-note">
              <span className="ar-note-k mono">memory</span>
              <span className="ar-note-v">白名单键 · 置信度阈值 0.7 · 敏感信息过滤</span>
            </div>
            <div className="ar-note">
              <span className="ar-note-k mono">approval</span>
              <span className="ar-note-v">risk ≥ 2 在引擎层暂停，批准 / 拒绝 / 超时都写入 Trace</span>
            </div>
          </div>
        )}

        {step === 0 && (
          <div className="ar-start">
            <div className="ar-start-line serif-cn">每个角色只干一件事。</div>
            <div className="ar-start-sub mono">输入输出都是结构化数据</div>
          </div>
        )}
        {step === 1 && (
          <div className="ar-start">
            <div className="ar-start-line serif-cn">
              <span className="ar-em">Intake</span> 先锁硬约束，
              <br />
              <span className="ar-em">Planner</span> 把目标排成任务图。
            </div>
            <div className="ar-start-sub mono">日期 / 城市 / 预算由规则先解析；模型只补软偏好</div>
          </div>
        )}
      </div>
    </div>
  );
}
