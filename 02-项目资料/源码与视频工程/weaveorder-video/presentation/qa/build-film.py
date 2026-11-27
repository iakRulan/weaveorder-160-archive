#!/usr/bin/env python3
"""把录屏（video-only）与按实测步时拼接的口播音轨合成最终 MP4。

- sync.json：录制时页面记录的每步音频 play() 时间戳（performance.now）
- 音轨：把 51 段 mp3 按实测间隔放置，避免逐级累积漂移
- 视频：从首段口播前 0.35s 开始裁，保证画面先于/同步于声音
"""
from __future__ import annotations

import json
import subprocess
import sys
import wave
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILM = ROOT / "qa" / "film"
RAW = FILM / "raw.webm"
SYNC = FILM / "sync.json"
AUDIO_DIR = ROOT / "public" / "audio"
OUT = ROOT / "out"
TMP = FILM / "tmp"
OUT.mkdir(parents=True, exist_ok=True)
TMP.mkdir(parents=True, exist_ok=True)
SR = 24000
PREROLL = 0.10
TAIL = 1.0


def die(msg: str) -> None:
    print("ERROR:", msg, file=sys.stderr)
    raise SystemExit(1)


def ffprobe_duration(path: Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)]
        ).strip()
    )


def decode_to_pcm(mp3: Path, wav: Path) -> tuple[array, int]:
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(mp3), "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", str(wav)],
        check=True,
    )
    with wave.open(str(wav), "rb") as w:
        frames = w.readframes(w.getnframes())
    pcm = array("h")
    pcm.frombytes(frames)
    return pcm, SR


def main() -> None:
    if not RAW.exists():
        die("raw.webm 不存在（先跑 qa/record-presentation.mjs）")
    sync = json.loads(SYNC.read_text())
    events = [e for e in sync.get("audio", []) if "/audio/" in (e.get("src") or "")]
    if len(events) < 40:
        die(f"只记录到 {len(events)} 段音频，录制可能中断")

    t0 = events[0]["t"]
    origin = events[0]["origin"]
    offsets = []
    for e in events:
        name = e["src"].split("/audio/")[-1].lstrip("/")
        offsets.append((name, (e["t"] - t0) / 1000.0))

    video_start = (origin + t0 - sync["ctxCreateWall"]) / 1000.0

    # 视频起点：自动检测启动遮罩（暗场）消失的第一帧，避免片头带出 Press SPACE
    from PIL import Image
    gate_dir = TMP / "gate"
    gate_dir.mkdir(exist_ok=True)
    for f in gate_dir.glob("*.png"):
        f.unlink()
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-t", "3", "-i", str(RAW), "-vf", "fps=20,scale=160:-1", str(gate_dir / "%03d.png")],
        check=True,
    )
    means = []
    for f in sorted(gate_dir.glob("*.png")):
        img = Image.open(f).convert("L")
        means.append(sum(img.getdata()) / (img.width * img.height))
    # 先找暗场遮罩（跳过页面加载前的空白），再找它消失的第一帧
    gate_at = next((i for i, m in enumerate(means) if i > 2 and m < 110), None)
    trim_start = max(0.0, video_start - 0.05)
    if gate_at is not None:
        end_at = next((i for i, m in enumerate(means) if i > gate_at and m > 150), None)
        if end_at is not None:
            trim_start = end_at / 20.0 + 0.03
    print(f"gate detected at {gate_at/20 if gate_at is not None else None}s, trim {trim_start:.2f}s")

    total = PREROLL
    placed = []
    for name, off in offsets:
        path = AUDIO_DIR / name
        if not path.exists():
            die(f"缺少音频 {path}")
        dur = ffprobe_duration(path)
        placed.append((path, off + PREROLL, dur))
        total = max(total, off + PREROLL + dur)
    total += TAIL

    # 混音（浮点累加，最后峰值归一）
    n = int(total * SR) + SR
    buf = [0.0] * n
    for path, off, _dur in placed:
        wav = TMP / (path.stem + "_" + path.parent.name + ".wav")
        pcm, _ = decode_to_pcm(path, wav)
        start = int(off * SR)
        for i, s in enumerate(pcm):
            idx = start + i
            if idx >= n:
                break
            buf[idx] += s / 32768.0
    peak = max(1e-9, max(abs(x) for x in buf))
    gain = 0.89 / peak

    mixed = TMP / "narration.wav"
    with wave.open(str(mixed), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        out = array("h", (int(max(-1.0, min(1.0, x * gain)) * 32767) for x in buf))
        w.writeframes(out.tobytes())

    final = OUT / "final.mp4"
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{trim_start:.3f}", "-i", str(RAW),
        "-i", str(mixed),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-shortest", "-movflags", "+faststart",
        str(final),
    ]
    subprocess.run(cmd, check=True)
    d = ffprobe_duration(final)
    print(f"sync: {len(events)} segments · video_start={video_start:.2f}s · trim={trim_start:.2f}s")
    print(f"final: {final} · {d:.1f}s · {final.stat().st_size/1e6:.1f} MB")


if __name__ == "__main__":
    main()
