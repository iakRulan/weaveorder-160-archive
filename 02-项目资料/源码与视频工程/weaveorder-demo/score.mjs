// score.mjs — 织序演示配乐：D 小调五声 · 马林巴主旋律 + 轻 kick/hat + 低音持续音
// 方向（brief）：克制、确定性气质；impact 只在三个段落重拍（44/100/168），不做满屏冲击。
import { DUR, BPM, CUES, b } from './timeline.js';
export { DUR };

export default function score(S) {
  S.tempo(BPM);
  const drums = S.bus('drums', { gain: 0.8 });
  const bass = S.bus('bass', { gain: 0.62, duck: 0.5 });
  const music = S.bus('music', { gain: 0.42, reverb: 0.32, duck: 0.55, highpass: 180 });
  const sfx = S.bus('sfx', { gain: 0.75, reverb: 0.18 });

  const bars = Math.round(DUR / S.bar(1));
  // D 小调五声骨架：Dm9 → Bbmaj7 → Fmaj7 → Cadd9（避开 A 小调四踩俗套）
  const prog = [['D2', 'm9'], ['A#1', 'maj7'], ['F2', 'maj7'], ['C2', 'add9']];
  // 马林巴五声 Pool：D F G A C
  const PENT = [62, 65, 67, 69, 72, 74, 77, 79];

  // 每小节：垫 + 鼓 + 贝斯；密度随段落推进（前两小节薄，消融段(B处)以下沉，收尾回升）
  for (let bar = 0; bar < bars; bar++) {
    const [root, q] = prog[bar % prog.length], t = S.bar(bar);
    const barT = (t / S.bar(1)) | 0;
    const sec = barT * S.bar(1);
    const ablation = sec >= b(100) - 0.01 && sec < b(128);   // 消融段：抽掉 hat，低音更沉
    const end = sec >= b(168);
    const intro = bar < 2;
    music.add(S.pad(S.chord(S.midi(root) + 12, q), S.bar(1) * 0.98, { cutoff: intro ? 900 : 2100 }), t);
    for (let k = 0; k < 4; k++) {
      const bt = t + S.beat(k);
      const onBeat = k === 0 || k === 2;                     // 只踩 1/3 拍，别四踩
      if (!intro && onBeat) { drums.add(S.kick({ decay: 0.28 }), bt, { gain: ablation ? 0.75 : 0.6 }); S.duck(bt); }
      if (!ablation) drums.add(S.hat({ decay: 0.03 }), bt + S.beat(0.5), { gain: intro ? 0.22 : 0.42, pan: 0.2 });
      if (!intro) bass.add(S.bass(root, S.beat(0.5), { cutoff: ablation ? 380 : 500, sub: ablation ? 0.5 : 0.3 }), bt);
    }
    // 马林巴旋律：每小节 4 音，音从五声池按小节确定性挑选；消融段休止两小节再回落
    const rest = sec >= b(102) && sec < b(110);
    if (!rest) {
      for (let k = 0; k < 4; k++) {
        if (ablation && k % 2 === 1) continue;
        const idx = (bar * 3 + k * 5) % PENT.length;
        const oct = end && k === 3 ? 12 : 0;
        music.add(S.mallet(S.midi(PENT[idx]) + oct, S.beat(0.9), { material: 'marimba' }), t + S.beat(k) + (k === 2 ? S.beat(0.5) : 0), { gain: intro ? 0.4 : 0.55 });
      }
    }
  }
  // 两个大重拍前抬能量
  for (const hit of [b(100), b(168)]) sfx.add(S.riser(S.bar(1)), hit - S.bar(1), { gain: 0.45 });

  for (const c of CUES) {
    if (c.sfx === 'pop') sfx.add(S.pop('C6'), c.t, { gain: 0.55 });
    if (c.sfx === 'tick') sfx.add(S.tick(), c.t, { gain: 0.32, pan: Math.sin(c.t * 7) * 0.5 });
    if (c.sfx === 'whoosh') sfx.add(S.whoosh(0.6), c.t - 0.42, { gain: 0.65 });
    if (c.sfx === 'impact') { sfx.add(S.impact(), c.t, { gain: 0.85 }); drums.add(S.crash(), c.t, { gain: 0.3 }); S.duck(c.t, 1); }
    if (c.sfx === 'shimmer') sfx.add(S.shimmer(1.6), c.t, { gain: 0.45 });
  }
}
