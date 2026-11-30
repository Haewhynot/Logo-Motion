#!/usr/bin/env python3
"""
analyze_reference.py - turn a reference animation video into numbers and pictures
that an AI agent (or a human) can read.

Why: you cannot "watch" a video in a prompt. This script gives you
  1. contact_sheet.jpg   - frames laid out in a grid with their timestamps in the report
  2. motion_energy.csv   - how much the picture changes every frame (0-100 %)
  3. report.md           - duration, fps, size, palette, ACTIVE / STILL phases,
                           motion bursts (peaks) and probable hard cuts, in milliseconds
  4. peak_frames/*.png   - the exact frames at the strongest bursts (impact moments)

Those timings are the raw material for matching the SOUND to the MOTION:
a burst at 1840 ms in the reference should become a whoosh/hit at ~1840 ms in yours.

Usage:
  python analyze_reference.py reference.mp4 --out ref_analysis
  python analyze_reference.py text_reveal.mp4 --out ref_text --fps 60 --peaks 8
Needs: ffmpeg (or `pip install imageio-ffmpeg`), numpy; Pillow is optional (palette).
"""
from __future__ import annotations

import argparse
import csv
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

SIDE = 128  # analysis resolution (px): small = fast, enough to see motion


def ffmpeg_exe() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        sys.exit("ffmpeg not found (install it, or: pip install imageio-ffmpeg)")


def probe(ff: str, path: str) -> dict:
    txt = subprocess.run([ff, "-hide_banner", "-i", path], capture_output=True).stderr.decode(errors="replace")
    d = re.search(r"Duration: (\d+):(\d+):([\d.]+)", txt)
    v = re.search(r"Video: (\w+).*?, (\d+)x(\d+)", txt)
    f = re.search(r"([\d.]+) fps", txt)
    if not (d and v):
        sys.exit("Could not read the video. Is it a valid file?")
    return {
        "duration": int(d.group(1)) * 3600 + int(d.group(2)) * 60 + float(d.group(3)),
        "codec": v.group(1), "w": int(v.group(2)), "h": int(v.group(3)),
        "fps": float(f.group(1)) if f else 0.0,
        "audio": "Audio:" in txt,
    }


def energy_curve(ff: str, path: str, fps: float) -> np.ndarray:
    raw = subprocess.run(
        [ff, "-hide_banner", "-loglevel", "error", "-i", path, "-vf",
         f"fps={fps},scale={SIDE}:{SIDE},format=gray", "-f", "rawvideo", "-"],
        capture_output=True).stdout
    n = len(raw) // (SIDE * SIDE)
    if n < 3:
        sys.exit("Video too short to analyse.")
    fr = np.frombuffer(raw[: n * SIDE * SIDE], dtype=np.uint8).reshape(n, SIDE, SIDE).astype(np.float32)
    e = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2)) / 255.0 * 100.0
    return np.concatenate([[0.0], e])  # e[i] = change between frame i-1 and i


def smooth(x: np.ndarray, k: int) -> np.ndarray:
    k = max(1, k)
    return np.convolve(x, np.ones(k) / k, mode="same")


def find_peaks(e: np.ndarray, fps: float, n: int, min_gap_ms: int = 200) -> list[tuple[float, float]]:
    s = smooth(e, max(1, round(fps * 0.05)))
    thr = float(s.mean() + 0.5 * s.std())
    cand = [i for i in range(1, len(s) - 1) if s[i] >= s[i - 1] and s[i] > s[i + 1] and s[i] > thr]
    cand.sort(key=lambda i: -s[i])
    picked: list[int] = []
    for i in cand:
        if all(abs(i - j) * 1000 / fps >= min_gap_ms for j in picked):
            picked.append(i)
        if len(picked) >= n:
            break
    return sorted((i * 1000 / fps, float(s[i])) for i in picked)


def phases(e: np.ndarray, fps: float) -> list[tuple[str, float, float]]:
    s = smooth(e, max(1, round(fps * 0.1)))
    thr = 0.08 * float(np.percentile(s, 95))
    out, state, start = [], s[0] > thr, 0
    for i in range(1, len(s)):
        cur = s[i] > thr
        if cur != state:
            out.append(("ACTIVE" if state else "STILL", start * 1000 / fps, i * 1000 / fps))
            state, start = cur, i
    out.append(("ACTIVE" if state else "STILL", start * 1000 / fps, len(s) * 1000 / fps))
    return [p for p in out if p[2] - p[1] >= 120]  # ignore blips shorter than 120 ms


def palette(ff: str, path: str, t: float, k: int = 5) -> list[str]:
    try:
        from PIL import Image
    except ImportError:
        return []
    raw = subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1",
                          "-vf", "scale=96:96", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    if len(raw) != 96 * 96 * 3:
        return []
    im = Image.frombytes("RGB", (96, 96), raw).quantize(colors=k)
    pal = im.getpalette()[: 3 * k]
    counts = sorted(im.getcolors(), reverse=True)
    return ["#%02X%02X%02X" % tuple(pal[3 * i: 3 * i + 3]) for _, i in counts]


def main() -> None:
    ap = argparse.ArgumentParser(description="Analyse a reference animation video.")
    ap.add_argument("video")
    ap.add_argument("--out", default="ref_analysis")
    ap.add_argument("--fps", type=float, default=30, help="analysis sampling rate (default 30; use 60 for fast snappy motion)")
    ap.add_argument("--peaks", type=int, default=6, help="how many motion bursts to report and extract (default 6)")
    ap.add_argument("--cols", type=int, default=6, help="contact-sheet columns")
    ap.add_argument("--sheet-frames", type=int, default=24, help="approx. frames on the contact sheet")
    a = ap.parse_args()

    ff = ffmpeg_exe()
    out = Path(a.out)
    (out / "peak_frames").mkdir(parents=True, exist_ok=True)
    info = probe(ff, a.video)
    dur = info["duration"]

    e = energy_curve(ff, a.video, a.fps)
    with open(out / "motion_energy.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["t_ms", "energy_pct"])
        for i, v in enumerate(e):
            w.writerow([round(i * 1000 / a.fps), round(float(v), 4)])

    peaks = find_peaks(e, a.fps, a.peaks)
    med = float(np.median(e[e > 0])) if (e > 0).any() else 0.0
    cuts = [(i * 1000 / a.fps, float(v)) for i, v in enumerate(e) if v > max(20.0, 8 * med)]
    ph = phases(e, a.fps)

    # contact sheet
    sheet_fps = a.sheet_frames / max(dur, 0.1)
    rows = math.ceil(a.sheet_frames / a.cols)
    subprocess.run([ff, "-y", "-hide_banner", "-loglevel", "error", "-i", a.video, "-vf",
                    f"fps={sheet_fps:.4f},scale=240:-2,tile={a.cols}x{rows}", "-frames:v", "1", "-q:v", "3",
                    str(out / "contact_sheet.jpg")])
    # exact frames at the strongest bursts
    for t_ms, _ in peaks:
        subprocess.run([ff, "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{t_ms / 1000:.3f}", "-i", a.video,
                        "-frames:v", "1", str(out / "peak_frames" / f"t_{int(t_ms):06d}.png")])

    pal = palette(ff, a.video, dur * 0.6)
    L = [f"# Reference analysis: {Path(a.video).name}", "",
         f"- duration **{dur:.2f} s**, {info['w']}x{info['h']}, {info['fps']:.2f} fps, codec {info['codec']}, "
         f"audio {'yes' if info['audio'] else 'no'}",
         f"- analysed at {a.fps:g} samples/s ({1000 / a.fps:.0f} ms resolution)"]
    if pal:
        L.append(f"- dominant colours (frame at 60 %): {', '.join(pal)}")
    L += ["", "## Phases (when something moves)", "", "| phase | from ms | to ms | length ms |", "|---|---|---|---|"]
    L += [f"| {n} | {s:.0f} | {t:.0f} | {t - s:.0f} |" for n, s, t in ph]
    L += ["", "## Motion bursts (use these as sound / impact cues)", "", "| # | time ms | strength (% change) |", "|---|---|---|"]
    L += [f"| {i + 1} | {t:.0f} | {v:.2f} |" for i, (t, v) in enumerate(peaks)]
    if cuts:
        L += ["", "## Probable hard cuts (scene changes: do NOT copy these as motion)", ""]
        L += [f"- {t:.0f} ms (change {v:.0f} %)" for t, v in cuts[:12]]
    L += ["", "## How to use this", "",
          "1. Open `contact_sheet.jpg` and describe the motion in words: what enters, how it moves, how it ends.",
          "2. Pick 2-4 bursts that you want to imitate. Note their times relative to the start of the motion.",
          "3. In your own animation, put the matching sound cue at that same relative time (see sound-design.md).",
          "4. A reference that is mostly one hard cut after another is a poor motion reference: pick another."]
    (out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    print(f"\nfiles written to {out.resolve()}")


if __name__ == "__main__":
    main()
