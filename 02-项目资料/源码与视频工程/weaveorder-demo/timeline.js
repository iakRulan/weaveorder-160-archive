// timeline.js — 织序 WeaveOrder 演示短片 · 唯一时间源（画面与配乐共用）
// 96 BPM · 180 拍 · 112.5s

export const BPM = 96;
export const BEAT = 60 / BPM; // 0.625s
export const BAR = BEAT * 4;
export const b = n => n * BEAT;
export const revealOn = (hit, dur, reveal = 0) => hit - reveal * dur;

export const DUR = b(180); // 112.5s

export const SHOTS = [
  { id: 'hook', t0: b(0), t1: b(16) },
  { id: 'problem', t0: b(16), t1: b(32) },
  { id: 'intro', t0: b(32), t1: b(44) },
  { id: 'run', t0: b(44), t1: b(72) },
  { id: 'approval', t0: b(72), t1: b(84) },
  { id: 'report', t0: b(84), t1: b(100) },
  { id: 'ablation', t0: b(100), t1: b(128) },
  { id: 'analysis', t0: b(128), t1: b(152) },
  { id: 'ecosystem', t0: b(152), t1: b(168) },
  { id: 'endcard', t0: b(168), t1: b(180) },
];

export const CUES = [
  { t: b(0.5), sfx: 'pop' },
  { t: b(8), sfx: 'whoosh' },
  // S2 六道关卡词卡
  ...[0, 1, 2, 3, 4, 5].map(i => ({ t: b(18) + i * b(2), sfx: 'tick' })),
  { t: b(32), sfx: 'whoosh' },
  { t: b(34), sfx: 'tick' },
  { t: b(35), sfx: 'tick' },
  { t: b(44), sfx: 'impact' },
  // S4 阶段耗时逐段
  ...[0, 1, 2, 3, 4].map(i => ({ t: b(50) + i * b(3), sfx: 'tick' })),
  { t: b(66), sfx: 'shimmer' },
  { t: b(72), sfx: 'pop' },
  { t: b(84), sfx: 'whoosh' },
  { t: b(94), sfx: 'shimmer' },
  { t: b(100), sfx: 'impact' },
  { t: b(108), sfx: 'impact' },
  { t: b(128), sfx: 'whoosh' },
  { t: b(134), sfx: 'tick' },
  { t: b(136), sfx: 'tick' },
  { t: b(138), sfx: 'tick' },
  { t: b(142), sfx: 'pop' },
  { t: b(152), sfx: 'whoosh' },
  ...[0, 1, 2].map(i => ({ t: b(155) + i * b(2.5), sfx: 'tick' })),
  { t: b(164), sfx: 'shimmer' },
  { t: b(168), sfx: 'impact' },
  { t: b(176), sfx: 'shimmer' },
];

// 刻意停留：落版
export const HOLDS = [[b(172), DUR]];
// 留呼吸的重拍：消融崩塌、收尾
export const DROPS = [b(100), b(168)];
