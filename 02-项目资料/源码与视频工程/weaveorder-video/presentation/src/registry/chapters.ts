import type { ChapterDef } from "./types";
import Coldopen from "../chapters/01-coldopen/Coldopen";
import Ledger from "../chapters/02-ledger/Ledger";
import Architecture from "../chapters/03-architecture/Architecture";
import Run from "../chapters/04-run/Run";
import LiveDemo from "../chapters/05-live-demo/LiveDemo";
import Ablation from "../chapters/06-ablation/Ablation";
import SecondScene from "../chapters/07-second-scene/SecondScene";
import Close from "../chapters/08-close/Close";
import { narrations as coldopenN } from "../chapters/01-coldopen/narrations";
import { narrations as ledgerN } from "../chapters/02-ledger/narrations";
import { narrations as architectureN } from "../chapters/03-architecture/narrations";
import { narrations as runN } from "../chapters/04-run/narrations";
import { narrations as liveDemoN } from "../chapters/05-live-demo/narrations";
import { narrations as ablationN } from "../chapters/06-ablation/narrations";
import { narrations as secondSceneN } from "../chapters/07-second-scene/narrations";
import { narrations as closeN } from "../chapters/08-close/narrations";

/**
 * Order = order of presentation.
 * Each chapter's narrations.length IS its step count.
 */
export const CHAPTERS: ChapterDef[] = [
  { id: "coldopen", title: "排好了，却报不了", narrations: coldopenN, Component: Coldopen },
  { id: "ledger", title: "同一模型的两种做法", narrations: ledgerN, Component: Ledger },
  { id: "architecture", title: "七个角色与三级恢复", narrations: architectureN, Component: Architecture },
  { id: "run", title: "一次真实运行", narrations: runN, Component: Run },
  { id: "live-demo", title: "真实操作录屏", narrations: liveDemoN, Component: LiveDemo },
  { id: "ablation", title: "拆掉校验层", narrations: ablationN, Component: Ablation },
  { id: "second-scene", title: "第二场景与开放协议", narrations: secondSceneN, Component: SecondScene },
  { id: "close", title: "收束", narrations: closeN, Component: Close },
];
