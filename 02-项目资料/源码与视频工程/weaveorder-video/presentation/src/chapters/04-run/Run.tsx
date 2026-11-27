import "./Run.css";
import liveShot from "../../assets/live-console.png";
import reportShot from "../../assets/report.png";

/**
 * 04 · run — 一次真实运行
 * 8 steps：截图 → 阶段耗时 → 总时长 → 7/7 与费用 → 三格指标
 *          → 审批卡 → Trace 三行 → 报告与回查
 */
const STAGES = [
  { name: "解析", sec: "5.0", w: 16.9 },
  { name: "规划", sec: "29.5", w: 100 },
  { name: "审查", sec: "3.7", w: 12.5 },
  { name: "执行", sec: "1.1", w: 3.7 },
  { name: "验收", sec: "2.7", w: 9.2 },
  { name: "叙事", sec: "2.0", w: 6.8 },
  { name: "记忆", sec: "2.0", w: 6.8 },
];

export default function Run({ step }: { step: number }) {
  return (
    <div className="scene-pad rn-root">
      <div className="rn-head">
        <div className="kicker">04 · 真实运行</div>
        <div className="rn-head-row">
          <h2 className="rn-title serif-cn">
            没有 mock，<span className="rn-em">一次跑完</span>
          </h2>
          <span className="rn-runid mono">run 20261017-225051-438</span>
        </div>
      </div>

      {step === 0 && (
        <div className="rn-shot-wrap">
          <img className="rn-shot" src={liveShot} alt="织序控制台真实运行" />
          <div className="rn-shot-cap">
            <span className="dot-accent" />
            <span className="mono">Intern-S2 · TokenPlan · 浅色控制台 · 7/7 步完成</span>
          </div>
        </div>
      )}

      {step === 1 && (
        <div className="rn-split">
          <div className="rn-shot-side">
            <img className="rn-shot rn-shot--small" src={liveShot} alt="运行截图" />
          </div>
          <div className="rn-timing">
            <div className="label-mono">阶段耗时 · 秒</div>
            {STAGES.map((s, i) => (
              <div key={s.name} className="rn-bar" style={{ ["--i" as string]: i }}>
                <span className="rn-bar-name">{s.name}</span>
                <span className="rn-bar-track">
                  <span className="rn-bar-fill" style={{ width: `${s.w}%` }} />
                </span>
                <span className="rn-bar-sec mono">{s.sec}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {step === 2 && (
        <div className="rn-total">
          <div className="rn-total-main">
            <span className="hero-num rn-total-num">46.1</span>
            <span className="rn-total-unit mono">s</span>
          </div>
          <div className="rn-total-note">
            七段之和 46.0 秒<span className="rn-sep">·</span>调度 0.1 秒
          </div>
          <div className="rn-total-ticks">
            {STAGES.map((s, i) => (
              <span key={s.name} className="rn-tick" style={{ ["--i" as string]: i }}>
                <span className="rn-tick-dot" />
                <span className="mono">{s.name}</span>
              </span>
            ))}
          </div>
        </div>
      )}

      {step === 3 && (
        <div className="rn-big">
          <div className="rn-big-left">
            <div className="rn-big-label mono">steps</div>
            <div className="hero-num rn-big-num">7/7</div>
            <div className="rn-big-sub">全部成功 · 同层并行</div>
          </div>
          <div className="rn-big-divider" />
          <div className="rn-big-right">
            <div className="rn-big-label mono">total / budget</div>
            <div className="rn-big-cost">
              <span className="hero-num rn-big-num rn-em">¥2,960</span>
              <span className="rn-big-budget mono">/ ¥3,000</span>
            </div>
            <div className="rn-big-sub">剩余 ¥40 · 预算内</div>
          </div>
        </div>
      )}

      {step === 4 && (
        <div className="rn-stats">
          {[
            ["8,503", "tokens", "整条链路"],
            ["0", "次重规划", "一次通过"],
            ["7", "次工具调用", "全部有记录"],
          ].map(([n, l, sub], i) => (
            <div key={l} className="rn-stat" style={{ ["--i" as string]: i }}>
              <div className="hero-num rn-stat-num">{n}</div>
              <div className="rn-stat-label">{l}</div>
              <div className="rn-stat-sub mono">{sub}</div>
            </div>
          ))}
        </div>
      )}

      {step === 5 && (
        <div className="rn-approval">
          <div className="rn-approval-card card">
            <div className="rn-approval-head">
              <span className="rn-approval-badge mono">需要人工确认 · risk ≥ 2</span>
              <span className="rn-approval-time mono">before booking</span>
            </div>
            <div className="rn-approval-title serif-cn">提交预订：上海—深圳 往返 + 2 晚</div>
            <dl className="rn-approval-rows">
              <div>
                <dt className="mono">动作</dt>
                <dd>预订机票与酒店</dd>
              </div>
              <div>
                <dt className="mono">参数</dt>
                <dd>MU5331 / MU5332 · 南山智选 · 2 晚</dd>
              </div>
              <div>
                <dt className="mono">金额</dt>
                <dd className="rn-em">¥2,960 / 预算 ¥3,000</dd>
              </div>
              <div>
                <dt className="mono">风险等级</dt>
                <dd>risk 2 · 批准通过后才执行预订动作</dd>
              </div>
            </dl>
          </div>
          <div className="rn-approval-foot mono">执行前暂停 · 不是事后日志</div>
        </div>
      )}

      {step === 6 && (
        <div className="rn-trace">
          <div className="label-mono rn-trace-head">审批结果 → Trace</div>
          {[
            ["批准", "写入 approval_result · 继续执行", true],
            ["拒绝", "任务不崩 · 已完成行程保留", false],
            ["超时", "按拒绝处理 · 记录 timeout", false],
          ].map(([k, v, hot], i) => (
            <div key={k as string} className="rn-trace-row" style={{ ["--i" as string]: i }}>
              <span className={`rn-trace-key ${hot ? "is-hot" : ""}`}>{k}</span>
              <span className="rn-trace-arrow mono">→</span>
              <span className="rn-trace-val">{v}</span>
            </div>
          ))}
        </div>
      )}

      {step === 7 && (
        <div className="rn-report">
          <img className="rn-shot rn-shot--report" src={reportShot} alt="交付报告" />
          <div className="rn-report-side">
            <div className="rn-report-metric">
              <span className="rn-report-k mono">合规评分</span>
              <span className="hero-num rn-report-v">100</span>
              <span className="rn-report-max mono">/ 100</span>
            </div>
            <div className="rn-report-metric">
              <span className="rn-report-k mono">验收评分</span>
              <span className="hero-num rn-report-v">95</span>
              <span className="rn-report-max mono">/ 100</span>
            </div>
            <div className="rn-report-trace">
              <div className="label-mono">每个数字 → trace.jsonl</div>
              <div className="rn-report-line mono">
                ¥2,960 <span className="rn-report-arrow">←</span> compute_trip_cost
              </div>
              <div className="rn-report-line mono">
                100/100 <span className="rn-report-arrow">←</span> policy_compliance
              </div>
              <div className="rn-report-line mono">
                7/7 <span className="rn-report-arrow">←</span> step_end × 7
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
