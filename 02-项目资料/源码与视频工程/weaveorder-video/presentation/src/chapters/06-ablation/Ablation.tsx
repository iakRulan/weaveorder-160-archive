import "./Ablation.css";

/**
 * 05 · ablation — 拆掉校验层
 * 7 steps：问题 → 开关面板 → 5/5→1/5 → 超预算误报 → 注入未恢复
 *          → live 3/3→1/3 → 两层兜底的对照
 */
export default function Ablation({ step }: { step: number }) {
  return (
    <div className="scene-pad ab-root">
      <div className="ab-head">
        <div className="kicker">06 · 证据</div>
        <h2 className="ab-title serif-cn">
          拆掉一层，<span className="ab-em">会发生什么</span>
        </h2>
      </div>

      {step === 0 && (
        <div className="ab-question">
          <div className="ab-q-mark serif-it">?</div>
          <div className="ab-q-text serif-cn">这套东西，到底哪一层在起作用？</div>
          <div className="ab-q-sub mono">同一任务集 · 同一判定口径 · 只切一个开关</div>
        </div>
      )}

      {step === 1 && (
        <div className="ab-switch">
          <div className="ab-switch-card card">
            <div className="ab-switch-head">
              <span className="label-mono">RunOptions</span>
              <span className="ab-switch-note mono">5 条 mock + 12 次 live</span>
            </div>
            {[
              ["verify", "确定性校验 / 验收", false],
              ["replan", "失败重规划", true],
              ["parallel", "同层并行", true],
            ].map(([k, label, on], i) => (
              <div key={k as string} className={`ab-switch-row ${on ? "is-on" : "is-off"}`} style={{ ["--i" as string]: i }}>
                <span className="ab-switch-key mono">{k as string}</span>
                <span className="ab-switch-label">{label as string}</span>
                <span className="ab-toggle">
                  <span className="ab-toggle-knob" />
                </span>
                <span className="ab-switch-state mono">{on ? "ON" : "OFF"}</span>
              </div>
            ))}
          </div>
          <div className="ab-switch-foot mono">只关 verify，其余保持原样</div>
        </div>
      )}

      {step === 2 && (
        <div className="ab-result">
          <div className="ab-result-row">
            <span className="ab-result-label mono">ours</span>
            <div className="ab-cells">
              {Array.from({ length: 5 }).map((_, i) => (
                <span key={i} className="ab-cell is-pass" style={{ ["--i" as string]: i }}>
                  <span className="ab-cell-mark">✓</span>
                </span>
              ))}
            </div>
            <span className="ab-result-val mono">5/5</span>
          </div>
          <div className="ab-result-arrow mono">↓ verify OFF</div>
          <div className="ab-result-row">
            <span className="ab-result-label mono">w/o verifier</span>
            <div className="ab-cells">
              {Array.from({ length: 5 }).map((_, i) => (
                <span
                  key={i}
                  className={`ab-cell ${i === 0 ? "is-pass" : "is-fail"}`}
                  style={{ ["--i" as string]: i }}
                >
                  <span className="ab-cell-mark">{i === 0 ? "✓" : "✗"}</span>
                </span>
              ))}
            </div>
            <span className="ab-result-val ab-result-val--bad mono">1/5</span>
          </div>
        </div>
      )}

      {step === 3 && (
        <div className="ab-note">
          <div className="ab-note-k mono">失败模式 01 · 超预算</div>
          <div className="ab-note-big serif-cn">
            <span className="ab-note-num hero-num">¥2,960</span>
            <span className="ab-note-op">在</span>
            <span className="ab-note-num hero-num">¥2,000</span>
            <span className="ab-note-op">预算下</span>
          </div>
          <div className="ab-note-tail">被当成<span className="ab-em">成功</span>上报。</div>
        </div>
      )}

      {step === 4 && (
        <div className="ab-note">
          <div className="ab-note-k mono">失败模式 02 · 故障扩散</div>
          <div className="ab-note-big serif-cn">
            注入的故障，<span className="ab-em">两轮重规划</span>也没救回来。
          </div>
          <div className="ab-note-tail mono">先校验、再重规划的顺序，被这组对照反证</div>
        </div>
      )}

      {step === 5 && (
        <div className="ab-live">
          <div className="ab-live-head">
            <span className="label-mono">live 复测 · Intern-S2 × 12 次真实运行</span>
          </div>
          <div className="ab-live-row">
            <span className="ab-live-k">完整织序</span>
            <span className="ab-live-v hero-num">3/3</span>
          </div>
          <div className="ab-live-row">
            <span className="ab-live-k">w/o verifier</span>
            <span className="ab-live-v hero-num ab-live-v--bad">1/3</span>
          </div>
          <div className="ab-live-note mono">同一崩塌点，真实模型下复现</div>
        </div>
      )}

      {step === 6 && (
        <div className="ab-control">
          <div className="ab-control-head mono">对照组</div>
          <div className="ab-control-row">
            <span className="ab-control-k">serial-exec</span>
            <span className="ab-control-v mono">5/5</span>
            <span className="ab-control-note">结果正确，并行收益在计时里</span>
          </div>
          <div className="ab-control-row">
            <span className="ab-control-k">w/o-replanner</span>
            <span className="ab-control-v mono">5/5</span>
            <span className="ab-control-note">确定性修复覆盖了可放宽的故障</span>
          </div>
          <div className="ab-control-foot">
            能放宽的故障，<span className="ab-em">确定性修复</span>兜住；结构性的故障，才轮到<span className="ab-em">重规划</span>。两种故障，两层兜底。
          </div>
        </div>
      )}
    </div>
  );
}
