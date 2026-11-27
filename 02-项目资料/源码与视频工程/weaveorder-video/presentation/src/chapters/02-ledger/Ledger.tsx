import "./Ledger.css";

/**
 * 02 · ledger — 同一模型的两种做法
 * 6 steps：标题 → ReAct 9 次调用 → ReAct 数据 → DAG 7 步 → 7.1× → 三行结论
 */
const REACT_CALLS = ["查政策", "搜航班", "搜返程", "搜酒店", "算费用", "再算", "查政策", "比价", "审批"];

export default function Ledger({ step }: { step: number }) {
  const showLeft = step >= 1;
  const showLeftData = step >= 2;
  const showRight = step >= 3;
  const showRatio = step >= 4;

  return (
    <div className="scene-pad lg-root">
      <div className="lg-head">
        <div className="kicker">02 · 对照</div>
        <h2 className="lg-title serif-cn">
          同一个模型，<span className="lg-dim">同一个任务，</span>
          <span className="lg-em">同一个预算</span>
        </h2>
      </div>

      {step === 0 ? (
        <div className="lg-intro">
          <div className="lg-intro-row">
            <span className="label-mono">model</span>
            <span className="lg-intro-val serif-cn">书生 Intern-S2</span>
          </div>
          <div className="lg-intro-row">
            <span className="label-mono">task</span>
            <span className="lg-intro-val serif-cn">上海 → 深圳 · 2 晚 · 预算 3000</span>
          </div>
          <div className="lg-intro-row">
            <span className="label-mono">scope</span>
            <span className="lg-intro-val serif-cn">同一套工具 · 同一份确定性数据</span>
          </div>
        </div>
      ) : (
        <div className={`lg-grid ${showRatio ? "lg-grid--ratio" : ""}`}>
          <div className={`lg-col ${showLeft ? "is-on" : ""} ${step === 3 ? "is-dim" : ""}`}>
            <div className="lg-col-head">
              <span className="lg-tag">A</span>
              <span className="lg-col-name serif-cn">单 Agent</span>
              <span className="lg-col-sub mono">native function calling</span>
            </div>
            <div className="lg-calls">
              {REACT_CALLS.map((c, i) => (
                <span
                  key={`${c}-${i}`}
                  className={`lg-call mono ${showLeftData ? "is-past" : ""}`}
                  style={{ ["--i" as string]: i }}
                >
                  {String(i + 1).padStart(2, "0")} {c}
                </span>
              ))}
            </div>
            {showLeftData && (
              <div className="lg-data">
                <div className="lg-data-main">
                  <span className="hero-num lg-num">49,781</span>
                  <span className="lg-unit mono">tokens</span>
                </div>
                <div className="lg-data-row">
                  <span className="mono">64.9s</span>
                  <span className="mono">¥2,990</span>
                  <span className="mono lg-warn">无预审批</span>
                </div>
              </div>
            )}
          </div>

          <div className={`lg-col lg-col--right ${showRight ? "is-on" : ""}`}>
            <div className="lg-col-head">
              <span className="lg-tag lg-tag--accent">B</span>
              <span className="lg-col-name serif-cn">织序 DAG</span>
              <span className="lg-col-sub mono">plan first, then execute</span>
            </div>
            {showRight ? (
              <>
                <div className="lg-steps">
                  {Array.from({ length: 7 }).map((_, i) => (
                    <span key={i} className="lg-step" style={{ ["--i" as string]: i }}>
                      <span className="lg-step-no mono">{i + 1}</span>
                      <span className="lg-step-bar" />
                    </span>
                  ))}
                  <span className="lg-step-count mono">7/7</span>
                </div>
                <div className="lg-data">
                  <div className="lg-data-main">
                    <span className="hero-num lg-num lg-num--accent">7,034</span>
                    <span className="lg-unit mono">tokens</span>
                  </div>
                  <div className="lg-data-row">
                    <span className="mono">50.3s</span>
                    <span className="mono">¥2,960</span>
                    <span className="mono lg-ok">预算内</span>
                  </div>
                </div>
              </>
            ) : (
              <div className="lg-placeholder mono">等待对照</div>
            )}
          </div>

          {showRatio && (
            <div className="lg-ratio">
              <div className="lg-ratio-num hero-num">7.1<span className="lg-ratio-x">×</span></div>
              <div className="lg-ratio-label mono">token 用量</div>
            </div>
          )}
        </div>
      )}

      {step === 5 && (
        <div className="lg-foot">
          <div className="lg-foot-item">
            <span className="lg-foot-no mono">01</span>
            <span>计划先行</span>
          </div>
          <div className="lg-foot-item">
            <span className="lg-foot-no mono">02</span>
            <span>每一步该验什么、什么时候停，都是明确的</span>
          </div>
          <div className="lg-foot-item">
            <span className="lg-foot-no mono">03</span>
            <span>上下文也不用反复重放</span>
          </div>
        </div>
      )}
    </div>
  );
}
