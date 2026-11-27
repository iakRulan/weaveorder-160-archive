import "./SecondScene.css";

/**
 * 06 · second-scene — 同一套引擎，换一组工具
 * 9 steps：换工具 → 流水线 → 数据集 → 两个数字 → 第三个数字与 6/6
 *          → 注入被拦截 → 校验关与诚实失败 → 三协议 → 协议细节
 */
export default function SecondScene({ step }: { step: number }) {
  return (
    <div className="scene-pad ss-root">
      <div className="ss-head">
        <div className="kicker">07 · 第二场景</div>
        <div className="ss-head-row">
          <h2 className="ss-title serif-cn">
            换一组工具，<span className="ss-em">引擎不变</span>
          </h2>
          <span className="ss-tag mono">经营分析 · Q3 销售</span>
        </div>
      </div>

      {step === 0 && (
        <div className="ss-swap">
          <div className="ss-swap-col">
            <div className="label-mono">差旅场景</div>
            {["check_policy", "search_flights", "search_hotels", "compute_trip_cost"].map((t, i) => (
              <div key={t} className="ss-tool is-old" style={{ ["--i" as string]: i }}>
                {t}
              </div>
            ))}
          </div>
          <div className="ss-swap-arrow mono">→</div>
          <div className="ss-swap-col">
            <div className="label-mono ss-em">分析场景</div>
            {["file_read", "sql_query", "report_render"].map((t, i) => (
              <div key={t} className="ss-tool is-new" style={{ ["--i" as string]: i }}>
                {t}
              </div>
            ))}
            <div className="ss-swap-note mono">Tool Registry · Trace · 校验 · 产物布局全部复用</div>
          </div>
        </div>
      )}

      {step === 1 && (
        <div className="ss-pipe">
          {[
            ["CSV", "48 行销售记录"],
            ["SQL", "sqlite3 · 只读 SELECT"],
            ["报告", "Markdown · 指标引用"],
          ].map(([k, v], i) => (
            <div key={k} className="ss-pipe-node" style={{ ["--i" as string]: i }}>
              <div className="ss-pipe-k serif-cn">{k}</div>
              <div className="ss-pipe-v mono">{v}</div>
            </div>
          ))}
          <div className="ss-pipe-rail" />
        </div>
      )}

      {step === 2 && (
        <div className="ss-data">
          <div className="ss-data-row">
            <span className="ss-data-k mono">rows</span>
            <span className="hero-num ss-data-v">48</span>
          </div>
          <div className="ss-data-row">
            <span className="ss-data-k mono">missing</span>
            <span className="hero-num ss-data-v">2</span>
            <span className="ss-data-note">只披露，不插补</span>
          </div>
          <div className="ss-data-row">
            <span className="ss-data-k mono">source</span>
            <span className="ss-data-path mono">data/sales_2026Q3.csv</span>
          </div>
        </div>
      )}

      {step === 3 && (
        <div className="ss-nums">
          <div className="ss-num">
            <div className="hero-num ss-num-v">−58.4%</div>
            <div className="ss-num-k">华东 · 数码 · 9 月环比</div>
          </div>
          <div className="ss-num">
            <div className="hero-num ss-num-v">−22.3%</div>
            <div className="ss-num-k">华东 · 整体 · 9 月环比</div>
          </div>
        </div>
      )}

      {step === 4 && (
        <div className="ss-nums ss-nums--three">
          <div className="ss-num ss-num--dim">
            <div className="hero-num ss-num-v">−58.4%</div>
            <div className="ss-num-k">华东 · 数码</div>
          </div>
          <div className="ss-num ss-num--dim">
            <div className="hero-num ss-num-v">−22.3%</div>
            <div className="ss-num-k">华东 · 整体</div>
          </div>
          <div className="ss-num">
            <div className="hero-num ss-num-v">−8.7%</div>
            <div className="ss-num-k">全国 · 整体</div>
          </div>
          <div className="ss-nums-badge">
            <span className="mono">评测 6/6</span>
            <span className="mono">标准答案独立重算</span>
          </div>
        </div>
      )}

      {step === 5 && (
        <div className="ss-inject">
          <div className="ss-inject-head">
            <span className="label-mono">注入 · 报告写错一个数</span>
            <span className="ss-inject-state ss-inject-state--blocked mono">verify ON</span>
          </div>
          <div className="ss-inject-body">
            <div className="ss-inject-num">
              <span className="hero-num">−29.2%</span>
              <span className="ss-inject-wrong mono">报告值</span>
            </div>
            <div className="ss-inject-vs mono">≠</div>
            <div className="ss-inject-num ss-inject-num--right">
              <span className="hero-num">−58.4%</span>
              <span className="ss-inject-wrong mono">数据源重算</span>
            </div>
          </div>
          <div className="ss-inject-verdict">已拦截，不会发布。</div>
        </div>
      )}

      {step === 6 && (
        <div className="ss-inject">
          <div className="ss-inject-head">
            <span className="label-mono">同一注入 · 校验关闭</span>
            <span className="ss-inject-state mono">verify OFF</span>
          </div>
          <div className="ss-inject-body">
            <div className="ss-inject-num">
              <span className="hero-num">−29.2%</span>
              <span className="ss-inject-wrong mono">错误数字</span>
            </div>
            <div className="ss-inject-vs mono">→</div>
            <div className="ss-inject-num ss-inject-num--right">
              <span className="ss-inject-published serif-cn">已发布</span>
              <span className="ss-inject-wrong mono">进入交付报告</span>
            </div>
          </div>
          <div className="ss-inject-verdict">
            −29.2% 进入交付报告；另一例：西北大区没有数据，
            <span className="ss-em">直接报失败，不编造</span>。
          </div>
        </div>
      )}

      {step === 7 && (
        <div className="ss-proto">
          {[
            ["MCP", "工具输出"],
            ["A2A", "智能体互通"],
            ["Skills", "技能包"],
          ].map(([k, v], i) => (
            <div key={k} className="ss-proto-card" style={{ ["--i" as string]: i }}>
              <span className="ss-proto-k mono">{k}</span>
              <span className="ss-proto-v serif-cn">{v}</span>
            </div>
          ))}
        </div>
      )}

      {step === 8 && (
        <div className="ss-proto-detail">
          <div className="ss-proto-line">
            <span className="mono ss-proto-key">MCP</span>
            <span>9 个类型化工具 · 三代协议版本协商 · stdio</span>
          </div>
          <div className="ss-proto-line">
            <span className="mono ss-proto-key">A2A</span>
            <span>AgentCard 发现 · message/send · SSE 流式 · 任务取消</span>
          </div>
          <div className="ss-proto-line">
            <span className="mono ss-proto-key">Skills</span>
            <span>agentskills.io 标准 · 3 个 SKILL.md · 注入提示词</span>
          </div>
          <div className="ss-proto-foot mono">全部手写实现 · 零新增第三方依赖 · Python 3.9+</div>
        </div>
      )}
    </div>
  );
}
