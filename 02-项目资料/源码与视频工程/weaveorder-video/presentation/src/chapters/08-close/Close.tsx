import "./Close.css";

/**
 * 07 · close — 收束
 * 4 steps：18 格结果矩阵 → 三行结果 → hero 句 → 落版
 */
export default function Close({ step }: { step: number }) {
  if (step === 0) {
    return (
      <div className="scene-pad cl-root cl-matrix-wrap">
        <div className="cl-head">
          <div className="kicker">08 · 结果</div>
          <h2 className="cl-title serif-cn">
            双场景，<span className="cl-em">全部通过</span>
          </h2>
        </div>
        <div className="cl-matrix">
          <div className="cl-group">
            <div className="cl-group-head">
              <span className="label-mono">差旅编排</span>
              <span className="mono cl-group-n">12</span>
            </div>
            <div className="cl-cells">
              {Array.from({ length: 12 }).map((_, i) => (
                <span key={i} className="cl-cell" style={{ ["--i" as string]: i }} />
              ))}
            </div>
          </div>
          <div className="cl-group">
            <div className="cl-group-head">
              <span className="label-mono">经营分析</span>
              <span className="mono cl-group-n">6</span>
            </div>
            <div className="cl-cells">
              {Array.from({ length: 6 }).map((_, i) => (
                <span key={i} className="cl-cell" style={{ ["--i" as string]: i + 12 }} />
              ))}
            </div>
          </div>
        </div>
        <div className="cl-matrix-foot mono">确定性回归 18/18 · live 复测 6/6 · 秒级复现</div>
      </div>
    );
  }

  if (step === 1) {
    return (
      <div className="scene-pad cl-root cl-results">
        <div className="cl-head">
          <div className="kicker">08 · 结果</div>
          <h2 className="cl-title serif-cn">还测了三件事</h2>
        </div>
        <div className="cl-result-list">
          <div className="cl-result">
            <span className="cl-result-k mono">token</span>
            <span className="hero-num cl-result-v">7.1×</span>
            <span className="cl-result-note">相对单 Agent 的优势</span>
          </div>
          <div className="cl-result">
            <span className="cl-result-k mono">deps</span>
            <span className="hero-num cl-result-v">0</span>
            <span className="cl-result-note">新增第三方依赖</span>
          </div>
          <div className="cl-result">
            <span className="cl-result-k mono">runtime</span>
            <span className="hero-num cl-result-v">3.9+</span>
            <span className="cl-result-note">Python 版本下限</span>
          </div>
        </div>
        <div className="cl-result-foot mono">7.1× token 优势 · 可复现</div>
      </div>
    );
  }

  if (step === 2) {
    return (
      <div className="scene-pad cl-root cl-hero">
        <div className="cl-hero-kicker kicker">所以，织序是什么</div>
        <div className="cl-hero-line serif-cn">
          <span>能执行</span>
          <span className="cl-hero-dot">·</span>
          <span>能校验</span>
          <span className="cl-hero-dot">·</span>
          <span className="cl-em">能审计</span>
        </div>
        <div className="cl-hero-sub">
          一句话进来，出去的是任务，不是建议。
        </div>
      </div>
    );
  }

  return (
    <div className="scene-pad cl-root cl-end">
      <div className="cl-end-mark mono">第三届兴智杯 · 大模型智能体关键能力技术创新赛</div>
      <div className="cl-end-title serif-cn">
        织序 <span className="cl-em">WeaveOrder</span>
      </div>
      <div className="cl-end-sub">把一句话，织成可执行、可审计的任务。</div>
      <div className="cl-end-rule" />
      <div className="cl-end-repo mono">github.com/iakRulan/weaveorder-agent</div>
      <div className="cl-end-foot mono">书生 Intern-S2 · TokenPlan · 2026</div>
    </div>
  );
}
