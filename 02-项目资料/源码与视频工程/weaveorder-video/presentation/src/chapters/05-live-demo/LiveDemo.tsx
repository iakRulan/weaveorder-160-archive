import "./LiveDemo.css";

/**
 * 05 · live-demo — 真实操作录屏（产品控制台，Mock 模式 + Agent 真实模型）
 * 4 steps：输入并启动 → 审批并写 Trace → 交付报告 → 自主 Agent 真实运行
 * 录屏为产品控制台的真实交互；第 4 段为自主 Agent 连接真实模型运行。
 */
const CLIPS = [
  { src: "video/op-1-submit.mp4", label: "真实操作 01 · 输入目标并启动", note: "产品控制台 · Mock 模式 · 真实交互录制" },
  { src: "video/op-2b-trace.mp4", label: "真实操作 02 · 批准并写入 Trace", note: "审批卡 → 批准 → 运行完成 → Trace 事件" },
  { src: "video/op-3-report.mp4", label: "真实操作 03 · 交付报告", note: "Mock 演示报告 · 验收 80/100 · 数字可回查" },
  { src: "video/op-4-agent.mp4", label: "真实操作 04 · 自主 Agent", note: "真实模型 · 原生 Function Calling · 工具调用逐条可见" },
];

export default function LiveDemo({ step }: { step: number }) {
  const clip = CLIPS[Math.min(step, CLIPS.length - 1)];
  return (
    <div className="ld-root">
      <video
        key={clip.src}
        className="ld-video"
        src={`${import.meta.env.BASE_URL}${clip.src}`}
        autoPlay
        muted
        playsInline
        preload="auto"
      />
      <div className="ld-topbar">
        <span className="ld-kicker mono">05 · 真实操作</span>
        <span className="ld-rec mono">
          <span className="ld-rec-dot" /> REC
        </span>
      </div>
      <div className="ld-caption">
        <span className="ld-caption-label mono">{clip.label}</span>
        <span className="ld-caption-note">{clip.note}</span>
      </div>
    </div>
  );
}
