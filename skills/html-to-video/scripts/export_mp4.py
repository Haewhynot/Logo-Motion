#!/usr/bin/env python3
"""
export_mp4.py - turn an animated HTML / SVG / JS / Web Audio page into a
frame-accurate MP4 (H.264 + AAC) with its sound.

How it works (no screen recording, so no dropped frames or jitter):

  1. Headless Chromium opens the page with requestAnimationFrame frozen.
  2. For frame i the script sets time t = i * 1000 / FPS and calls the page's
     pure function render(t), then takes a screenshot.
  3. The sound is rendered OFFLINE by the page itself (OfflineAudioContext),
     read back as PCM and saved as a WAV.
  4. ffmpeg encodes the PNG frames + WAV into one MP4.

The page must expose a "motion contract" (see references/contract.md):

    window.__motion = {
      duration: 11900,                 // ms
      render:   (tMs) => { ... },      // synchronous, pure function of time
      staticRanges: [[9500, 10750]],   // optional: ms ranges where nothing changes (speeds up export)
      audio:   async (lengthMs) => ({ sampleRate, channels: [Float32Array, ...] }), // optional
    }

The reference template in skills/logo-reveal/assets/ is detected
automatically (legacy adapter), so it works without any edit.

Usage:
  python export_mp4.py page.html -o out.mp4                      # 1080x1080, 60 fps
  python export_mp4.py page.html -o reel.mp4 --preset vertical --fps 90
  python export_mp4.py page.html --snapshots 0,3000,6000,9000    # quick look, no video
"""
from __future__ import annotations

import argparse
import base64
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

PRESETS = {  # name: (width, height, stage size)
    "square": (1080, 1080, 1080),
    "vertical": (1080, 1920, 1080),   # 9:16 Reels / Shorts / TikTok, stage centred
    "landscape": (1920, 1080, 1080),  # 16:9, stage centred
    "square-4k": (2160, 2160, 2160),
}

FREEZE_JS = """
(() => {
  window.__EXPORTING__ = true;
  window.requestAnimationFrame = () => 0;   // the page must not animate on its own
  window.cancelAnimationFrame = () => {};
})();
"""

# Runs once after load. Builds window.__motion (from the contract or from the
# legacy reference template) and window.__pack (PCM -> base64 for transfer).
BOOT_JS = r"""
async (opts) => {
  await (document.fonts ? document.fonts.ready : Promise.resolve());
  let m = window.__motion;
  let mode = 'contract';
  if (!m) {
    const legacy = typeof render === 'function' && typeof END === 'number' &&
                   typeof HOLD === 'number' && typeof OT === 'number' &&
                   typeof AU !== 'undefined';
    if (!legacy) {
      return { error: 'No window.__motion contract found and the reference template globals ' +
                      '(render, END, HOLD, OT, AU) are missing. See references/contract.md.' };
    }
    mode = 'legacy-reference';
    loop = !!opts.outro;                       // page-level flag: play the "draw-back-in" outro?
    const waitAU = async () => {
      const t0 = performance.now();
      while (!(AU && AU.m && AU.o) && performance.now() - t0 < 180000)
        await new Promise(r => setTimeout(r, 100));
      if (!(AU && AU.m)) throw new Error('page audio did not finish rendering in 180 s');
    };
    m = {
      duration: OT,
      render: t => render(loop ? Math.min(t, OT) : Math.min(t, END)),
      staticRanges: loop ? [[END + 300, OT - 1150]] : [[END + 300, OT]],
      audio: async (lengthMs) => {
        await waitAU();
        const sr = AU.m.sampleRate, n = Math.ceil(sr * lengthMs / 1000);
        const ch = [new Float32Array(n), new Float32Array(n)];
        for (let c = 0; c < 2; c++) {
          const a = AU.m.getChannelData(c);
          ch[c].set(a.subarray(0, Math.min(n, a.length)));
        }
        if (loop) {                              // outro sound starts 1.15 s before the end
          const off = Math.round(sr * (OT - 1150) / 1000);
          for (let c = 0; c < 2; c++) {
            const a = AU.o.getChannelData(c);
            for (let i = 0; i < a.length && off + i < n; i++) ch[c][off + i] += a[i];
          }
        }
        return { sampleRate: sr, channels: ch };
      },
    };
    window.__motion = m;
  }
  if (m.prepare) await m.prepare();
  window.__pack = async (res) => {
    const ch = res.channels, n = ch[0].length, k = ch.length;
    const inter = new Int16Array(n * k);
    for (let i = 0; i < n; i++)
      for (let c = 0; c < k; c++) {
        const v = Math.max(-1, Math.min(1, ch[c][i]));
        inter[i * k + c] = Math.round(v * 32767);
      }
    const u8 = new Uint8Array(inter.buffer);
    let s = '';
    for (let i = 0; i < u8.length; i += 0x8000)
      s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
    return { sampleRate: res.sampleRate, channels: k, b64: btoa(s) };
  };
  return { mode, duration: m.duration, staticRanges: m.staticRanges || [], hasAudio: typeof m.audio === 'function' };
}
"""


def find_ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg  # pip install imageio-ffmpeg  (bundles a static ffmpeg)

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        sys.exit("ffmpeg not found. Install it (https://ffmpeg.org) or run: pip install imageio-ffmpeg")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Export an animated HTML page to MP4 (frame-accurate, with sound).")
    p.add_argument("html", help="path to the HTML file")
    p.add_argument("-o", "--out", help="output .mp4 (default: <html name>.mp4 next to the HTML)")
    p.add_argument("--fps", type=int, default=60, help="frames per second (60 or 90 are typical; default 60)")
    p.add_argument("--preset", choices=sorted(PRESETS), default="square", help="canvas layout (default square 1080x1080)")
    p.add_argument("--size", help="custom canvas WxH, e.g. 1440x2560 (overrides --preset)")
    p.add_argument("--stage", type=int, help="side of the square animation stage in px (default: from preset)")
    p.add_argument("--selector", default="svg", help="CSS selector of the stage element to resize (default: svg)")
    p.add_argument("--no-layout-css", action="store_true", help="do not inject layout CSS (hide UI, centre and resize the stage)")
    p.add_argument("--scheme", choices=["light", "dark"], default="light", help="prefers-color-scheme for the page (default light)")
    p.add_argument("--outro", action="store_true", help="reference template only: include the 'draw back in' loop outro")
    p.add_argument("--tail-ms", type=int, default=0, help="extra hold after the animation, in ms (lets reverb tails ring out)")
    p.add_argument("--no-audio", action="store_true", help="export a silent video")
    p.add_argument("--fade-ms", type=int, default=400, help="audio fade-out at the very end, in ms (default 400, 0 = off)")
    p.add_argument("--audio-bitrate", default="256k")
    p.add_argument("--crf", type=int, default=14, help="x264 quality, lower = better (default 14, visually lossless for flat graphics)")
    p.add_argument("--x264-preset", default="medium", help="x264 speed preset (ultrafast..veryslow)")
    p.add_argument("--snapshots", help="comma-separated times in ms: save PNG stills and exit (no video)")
    p.add_argument("--snapshot-dir", default="snapshots")
    p.add_argument("--wav-out", help="also keep the rendered audio as a WAV file")
    p.add_argument("--no-verify", action="store_true", help="skip the verify_mp4.py report at the end")
    return p.parse_args()


def main() -> None:
    a = parse_args()
    html = Path(a.html).resolve()
    if not html.exists():
        sys.exit(f"File not found: {html}")
    out = Path(a.out) if a.out else html.with_suffix(".mp4")

    if a.size:
        W, H = (int(x) for x in a.size.lower().split("x"))
        S = a.stage or min(W, H)
    else:
        W, H, S = PRESETS[a.preset]
        S = a.stage or S
    if W % 2 or H % 2:
        sys.exit("Width and height must be even numbers (required by H.264 yuv420p).")

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Missing dependency: pip install playwright && python -m playwright install chromium")

    layout_css = "" if a.no_layout_css else f"""
      html,body{{margin:0!important;padding:0!important;width:100%!important;height:100%!important;overflow:hidden!important}}
      .bar,#hint,[data-export-hide],[data-ui]{{display:none!important}}
      body{{gap:0!important;justify-content:center!important;align-items:center!important}}
      {a.selector}{{width:{S}px!important;height:{S}px!important;max-width:none!important;max-height:none!important;flex:none!important}}
    """

    t_start = time.time()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=["--autoplay-policy=no-user-gesture-required",
                                           "--force-color-profile=srgb", "--disable-lcd-text"])
        ctx = browser.new_context(viewport={"width": W, "height": H}, device_scale_factor=1,
                                  color_scheme=a.scheme)
        ctx.add_init_script(FREEZE_JS)
        page = ctx.new_page()
        page.on("pageerror", lambda e: print(f"[page error] {e}", file=sys.stderr))
        page.on("console", lambda m: print(f"[page {m.type}] {m.text}", file=sys.stderr) if m.type == "error" else None)
        page.goto(html.as_uri(), wait_until="load")
        if layout_css:
            page.add_style_tag(content=layout_css)
        info = page.evaluate(BOOT_JS, {"outro": a.outro})
        if info.get("error"):
            browser.close()
            sys.exit(info["error"])

        duration = float(info["duration"])
        total_ms = duration + a.tail_ms
        frames = round(total_ms * a.fps / 1000)
        static = [tuple(r) for r in info["staticRanges"]]
        print(f"mode={info['mode']}  canvas={W}x{H}  stage={S}px  duration={duration/1000:.2f}s (+{a.tail_ms} ms tail)  "
              f"fps={a.fps}  frames={frames}  audio={'yes' if info['hasAudio'] and not a.no_audio else 'no'}")

        def shot(t_ms: float) -> bytes:
            page.evaluate("t => window.__motion.render(t)", min(t_ms, duration))
            return page.screenshot(type="png")

        # ---- quick look: a few stills, no video ----
        if a.snapshots:
            d = Path(a.snapshot_dir)
            d.mkdir(parents=True, exist_ok=True)
            for s in a.snapshots.split(","):
                t = float(s)
                (d / f"t_{int(t):06d}.png").write_bytes(shot(t))
                print(f"saved {d / f't_{int(t):06d}.png'}")
            browser.close()
            return

        # ---- audio (rendered by the page, offline) ----
        wav_path = None
        if info["hasAudio"] and not a.no_audio:
            print("rendering audio inside the page ...")
            try:
                res = page.evaluate("async ms => window.__pack(await window.__motion.audio(ms))", total_ms)
                pcm = base64.b64decode(res["b64"])
                frame_bytes = 2 * res["channels"]
                need = round(res["sampleRate"] * total_ms / 1000) * frame_bytes
                pcm = pcm[:need] + b"\x00" * max(0, need - len(pcm))  # trim / pad to the video length
                wav_path = Path(a.wav_out) if a.wav_out else Path(tempfile.mkdtemp()) / "audio.wav"
                with wave.open(str(wav_path), "wb") as w:
                    w.setnchannels(res["channels"]); w.setsampwidth(2); w.setframerate(res["sampleRate"])
                    w.writeframes(pcm)
            except Exception as e:  # keep going: a silent video is better than no video
                print(f"[warning] audio render failed ({e}); exporting silent video", file=sys.stderr)
                wav_path = None

        # ---- ffmpeg ----
        ffmpeg = find_ffmpeg()
        cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
               "-f", "image2pipe", "-framerate", str(a.fps), "-vcodec", "png", "-i", "-"]
        if wav_path:
            cmd += ["-i", str(wav_path)]
        cmd += ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                "-c:v", "libx264", "-preset", a.x264_preset, "-crf", str(a.crf), "-tune", "animation",
                "-r", str(a.fps), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-color_range", "tv", "-movflags", "+faststart"]
        if wav_path:
            af = ["aresample=48000"]
            if a.fade_ms > 0 and total_ms > a.fade_ms:
                af.append(f"afade=t=out:st={(total_ms - a.fade_ms) / 1000:.3f}:d={a.fade_ms / 1000:.3f}")
            cmd += ["-c:a", "aac", "-b:a", a.audio_bitrate, "-ac", "2", "-af", ",".join(af), "-t", f"{total_ms / 1000:.3f}"]
        cmd += [str(out)]
        log = tempfile.NamedTemporaryFile("w+b", suffix=".log", delete=False)
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=log)

        cache_png, cache_idx, next_report = None, -1, 0.0
        try:
            for i in range(frames):
                t = i * 1000.0 / a.fps
                ridx = next((k for k, (s0, s1) in enumerate(static) if s0 <= t < s1), -1)
                if ridx >= 0 and ridx == cache_idx and cache_png:
                    png = cache_png                       # nothing moves here: reuse the last still
                else:
                    png = shot(t)
                    cache_png, cache_idx = (png, ridx) if ridx >= 0 else (None, -1)
                proc.stdin.write(png)
                if i / frames >= next_report:
                    print(f"  {i / frames * 100:5.1f}%  frame {i}/{frames}", flush=True)
                    next_report += 0.1
            proc.stdin.close()
        except BrokenPipeError:
            pass
        rc = proc.wait()
        browser.close()
        if rc != 0:
            log.seek(0)
            sys.exit("ffmpeg failed:\n" + log.read().decode(errors="replace")[-2000:])

    print(f"done: {out}  ({out.stat().st_size / 1e6:.1f} MB, {time.time() - t_start:.0f}s)")
    if not a.no_verify:
        v = Path(__file__).with_name("verify_mp4.py")
        if v.exists():
            cmd = [sys.executable, str(v), str(out)]
            if wav_path:
                cmd.append("--expect-audio")
            subprocess.run(cmd, check=False)


if __name__ == "__main__":
    main()
