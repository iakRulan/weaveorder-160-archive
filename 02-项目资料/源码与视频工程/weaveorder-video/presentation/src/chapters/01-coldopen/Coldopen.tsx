import "./Coldopen.css";

/**
 * 01 · coldopen — 排好了，却报不了
 * 5 steps：钩子 → 建议气泡 → 两张驳回 → 建议≠交付 → 六道关卡
 */
export default function Coldopen({ step }: { step: number }) {
  if (step === 0) {
    return (
      <div className="scene-pad co-root co-hook">
        <div className="kicker co-kicker">01 · 一句话</div>
        <h1 className="co-hook-line serif-cn">
          它排好了出差，
          <br />
          <span className="co-strike">却报不了</span>。
        </h1>
        <div className="co-hook-foot mono">2026 · 兴智杯 · 织序 WeaveOrder</div>
      </div>
    );
  }

  if (step === 1) {
    return (
      <div className="scene-pad co-root">
        <div className="co-chat-grid">
          <div className="co-ask">
            <div className="kicker">你</div>
            <p className="co-ask-text serif-cn">
              帮我安排 10 月 28 日上海到深圳的客户拜访，10-30 返回，预算 3000 元，偏好早班机。
            </p>
          </div>
          <div className="co-reply card">
            <div className="label-mono co-reply-head">assistant · 建议</div>
            <ul className="co-reply-list">
              <li>
                <span className="mono">去程</span>
                <span>MU5331 · 08:20 → 10:45</span>
              </li>
              <li>
                <span className="mono">返程</span>
                <span>MU5332 · 18:30 → 21:05</span>
              </li>
              <li>
                <span className="mono">酒店</span>
                <span>深圳南山智选 · 2 晚</span>
              </li>
              <li>
                <span className="mono">合计</span>
                <span className="co-em">¥2,960，预算内</span>
              </li>
            </ul>
            <div className="co-reply-note mono">看起来没问题。</div>
          </div>
        </div>
      </div>
    );
  }

  if (step === 2) {
    return (
      <div className="scene-pad co-root">
        <div className="co-chat-grid co-chat-grid--tight">
          <div className="co-ask co-ask--faded">
            <div className="kicker">你</div>
            <p className="co-ask-text serif-cn">
              帮我安排 10 月 28 日上海到深圳的客户拜访，10-30 返回，预算 3000 元。
            </p>
          </div>
          <div className="co-reply card co-reply--stamped">
            <div className="label-mono co-reply-head">assistant · 建议</div>
            <ul className="co-reply-list">
              <li>
                <span className="mono">去程</span>
                <span>MU5331 · 08:20</span>
              </li>
              <li>
                <span className="mono">酒店</span>
                <span>南山智选 · 2 晚</span>
              </li>
              <li>
                <span className="mono">合计</span>
                <span className="co-em">¥2,960</span>
              </li>
            </ul>
            <div className="co-stamps">
              <span className="co-stamp">报销 ✗</span>
              <span className="co-stamp">订票 ✗</span>
            </div>
          </div>
        </div>
        <div className="co-stamp-note mono">缺政策依据 · 缺审批记录 · 缺费用可追溯</div>
      </div>
    );
  }

  if (step === 3) {
    return (
      <div className="scene-pad co-root co-gap">
        <div className="co-gap-l">
          <div className="kicker">建议</div>
          <div className="co-gap-word serif-cn">一段</div>
          <div className="co-gap-sub mono">看起来对</div>
        </div>
        <div className="co-gap-mid">
          <div className="co-gap-sign serif-it">≠</div>
          <div className="co-gap-label mono">交付</div>
        </div>
        <div className="co-gap-r">
          <div className="kicker">交付</div>
          <div className="co-gap-word serif-cn co-em">一份</div>
          <div className="co-gap-sub mono">能报销、能订票、能审计</div>
        </div>
      </div>
    );
  }

  const gates = ["查政策", "比价格", "算预算", "核合规", "处理失败", "人工批准"];
  return (
    <div className="scene-pad co-root co-gates">
      <div className="co-gates-head">
        <div className="kicker">六道关卡</div>
        <h2 className="co-gates-h serif-cn">
          一关没过，<span className="co-em">方案重来</span>。
        </h2>
      </div>
      <ol className="co-gate-row">
        {gates.map((g, i) => (
          <li
            key={g}
            className={`co-gate ${i === gates.length - 1 ? "co-gate--hot" : ""}`}
            style={{ ["--i" as string]: i }}
          >
            <span className="co-gate-no mono">{String(i + 1).padStart(2, "0")}</span>
            <span className="co-gate-name serif-cn">{g}</span>
          </li>
        ))}
      </ol>
      <div className="co-gates-foot">
        <span className="co-gate-line" />
        <span className="label-mono">这六关，就是编排层要接的活</span>
      </div>
    </div>
  );
}
