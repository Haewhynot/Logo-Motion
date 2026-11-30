#!/usr/bin/env python3
"""
verify_mp4.py - sanity-check an exported MP4 before you publish it.

Checks (all heuristics, printed as OK / WARN / FAIL):
  * the file opens; video codec, resolution, fps, duration
  * audio stream present, same length as the video (A/V drift)
  * loudness (LUFS, EBU R128) and true peak (clipping risk)
  * a few decoded frames are not blank / identical to each other

Usage:
  python verify_mp4.py out.mp4
  python verify_mp4.py out.mp4 --expect-audio --expect-size 1080x1920 --expect-fps 60
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys


def ffmpeg_exe() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        sys.exit("ffmpeg not found (pip install imageio-ffmpeg, or install ffmpeg).")


def run(ff: str, args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run([ff, "-hide_banner", *args], capture_output=True)


def secs(h: str, m: str, s: str) -> float:
    return int(h) * 3600 + int(m) * 60 + float(s)


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify an exported MP4.")
    ap.add_argument("mp4")
    ap.add_argument("--expect-audio", action="store_true")
    ap.add_argument("--expect-size", help="WxH")
    ap.add_argument("--expect-fps", type=float)
    a = ap.parse_args()
    ff = ffmpeg_exe()
    bad = 0

    def report(level: str, msg: str) -> None:
        nonlocal bad
        if level == "FAIL":
            bad += 1
        print(f"  [{level:4}] {msg}")

    print(f"verify: {a.mp4}")
    info = run(ff, ["-i", a.mp4]).stderr.decode(errors="replace")
    if "Invalid data" in info or "No such file" in info:
        report("FAIL", "file does not open")
        return 1

    dur = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info)
    vid = re.search(r"Video: (\w+).*?, (\d+)x(\d+)", info)
    fps = re.search(r"([\d.]+) fps", info)
    aud = re.search(r"Audio: (\w+).*?, (\d+) Hz, (\w+)", info)
    if not vid:
        report("FAIL", "no video stream")
        return 1
    vdur = secs(*dur.groups()) if dur else 0.0
    w, h = int(vid.group(2)), int(vid.group(3))
    report("OK", f"video {vid.group(1)} {w}x{h} @ {fps.group(1) if fps else '?'} fps, {vdur:.2f} s")
    if a.expect_size and a.expect_size != f"{w}x{h}":
        report("FAIL", f"size {w}x{h} != expected {a.expect_size}")
    if a.expect_fps and fps and abs(float(fps.group(1)) - a.expect_fps) > 0.01:
        report("FAIL", f"fps {fps.group(1)} != expected {a.expect_fps}")
    if "yuv420p" not in info:
        report("WARN", "pixel format is not yuv420p: some players / phones / social apps may refuse it")

    # ---- audio ----
    if not aud:
        report("FAIL" if a.expect_audio else "WARN", "no audio stream")
    else:
        report("OK", f"audio {aud.group(1)} {aud.group(2)} Hz {aud.group(3)}")
        r = run(ff, ["-i", a.mp4, "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr.decode(errors="replace")
        tail = r[r.rfind("Summary:"):] if "Summary:" in r else ""
        lufs = re.search(r"I:\s+(-?[\d.]+) LUFS", tail)
        peak = re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail)
        lra = re.search(r"LRA:\s+([\d.]+) LU", tail)
        if lufs:
            L = float(lufs.group(1))
            note = "OK"
            msg = f"loudness {L:.1f} LUFS" + (f", range {lra.group(1)} LU" if lra else "")
            if L < -30:
                note, msg = "WARN", msg + "  (very quiet: check the master gain)"
            elif L > -9:
                note, msg = "WARN", msg + "  (very loud: may sound harsh / get turned down by platforms)"
            report(note, msg)
        if peak:
            P = float(peak.group(1))
            if P > -1.0:
                report("WARN", f"true peak {P:.1f} dBFS  (above -1 dBFS: clipping risk after AAC / platform re-encoding)")
            else:
                report("OK", f"true peak {P:.1f} dBFS")
        ad = re.findall(r"time=(\d+):(\d+):([\d.]+)", r)
        if ad and vdur:
            adur = secs(*ad[-1])
            if abs(adur - vdur) > 0.1:
                report("WARN", f"audio {adur:.2f} s vs video {vdur:.2f} s (A/V length differs by {abs(adur - vdur):.2f} s)")
            else:
                report("OK", "audio and video lengths match")

    # ---- decoded frames ----
    try:
        import numpy as np
    except ImportError:
        print("  [skip] numpy missing: frame checks skipped")
        return 1 if bad else 0
    means = []
    for frac in (0.02, 0.25, 0.5, 0.75, 0.97):
        t = max(0.0, vdur * frac)
        raw = run(ff, ["-ss", f"{t:.3f}", "-i", a.mp4, "-frames:v", "1", "-vf", "scale=96:96", "-pix_fmt", "gray",
                       "-f", "rawvideo", "-"]).stdout
        if len(raw) != 96 * 96:
            report("FAIL", f"could not decode a frame at {t:.2f}s")
            continue
        arr = np.frombuffer(raw, dtype=np.uint8).astype(float)
        means.append(arr)
        if arr.mean() < 3:
            report("WARN", f"frame at {t:.2f}s is almost black")
    if len(means) >= 2:
        diffs = [float(abs(means[i] - means[i + 1]).mean()) for i in range(len(means) - 1)]
        if max(diffs) < 0.5:
            report("FAIL", "sampled frames are all identical: the animation did not play")
        else:
            report("OK", f"frames differ over time (max change {max(diffs):.1f}/255)")
    print("result:", "problems found" if bad else "no blocking problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
