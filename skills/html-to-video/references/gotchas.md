# Gotchas

Lessons from real exports. Each one cost somebody an hour.

## Table of contents
- [Picture](#picture)
- [Sound](#sound)
- [File and player compatibility](#file-and-player-compatibility)
- [Speed](#speed)
- [Platform specs](#platform-specs)

## Picture

- **Stroke gaps at sharp bends** (Route B / hand-rasterised lines): a polyline with round caps drawn segment by segment leaves tiny notches at acute angles. Draw a filled circle of radius `strokeWidth / 2` at every vertex (a disk swept along the path). Browsers do this for you in Route A.
- **Blurry edges**: screenshot at device scale factor 1 with the exact canvas size; do not let the browser scale the stage. The exporter sets `--stage` to the real pixel size via CSS.
- **SVG filters differ between engines.** Goo/metaball (`feGaussianBlur` + `feColorMatrix` alpha threshold), masks and clip paths render correctly in Chromium; re-implementations in other engines need care. Another reason to prefer Route A.
- **UI in the frame**: buttons, hints and cursors. The exporter hides `.bar`, `#hint`, `[data-export-hide]`, `[data-ui]`. Add `data-export-hide` to your own controls.
- **Dark / light**: pages that use `prefers-color-scheme` follow `--scheme`. Colours read once at load (for example a JS variable) are fixed at load time, so choose the scheme before exporting.
- **Fonts**: a font that loads late renders as a fallback in early frames. Use `prepare: async () => document.fonts.ready`, or draw text as paths.

## Sound

- **Real-time `AudioContext` cannot be exported.** Use `OfflineAudioContext`; it renders faster than real time and is deterministic.
- **Seed the noise.** Unseeded `Math.random()` noise makes every export different.
- **Clipping after the mix**: many voices stack. Normalise the master (the template scales the peak to 0.89) and glue with a compressor. Then check `verify_mp4.py`: AAC encoding can overshoot by a fraction of a dB, so keep the true peak under about -1 dBFS.
- **Click at the very end**: a hard cut of a decaying tail clicks. The exporter fades the last 400 ms (`--fade-ms`); or extend the video with `--tail-ms`.
- **A/V offset in the live page** comes from output latency; the exporter has no such offset because both streams share the same time origin (t = 0).

## File and player compatibility

- **Even width and height** are required by H.264 `yuv420p`.
- **Colour tags**: untagged HD video is treated as BT.709 by most players but converted with BT.601 by naive encoders, which shifts browns and creams. The exporter converts with the BT.709 matrix and writes the tags. If you re-encode with ffmpeg yourself, keep `-vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv`.
- **`-movflags +faststart`** moves the index to the front so the video starts playing before it is fully downloaded.
- **Muxing audio without ffmpeg (Route B)**: see `route-b-python-port.md`.

## Speed

- Rendering time is roughly `frames x 20-60 ms`. A 12 s clip at 60 fps is about 700 frames.
- **Static ranges** are the biggest saving: settled holds and blank outros are drawn once.
- While iterating use `--fps 30 --x264-preset veryfast --crf 20`; switch to 60/90 fps and `--crf 14` for the final.
- Do not run several exports in parallel on a small machine; each one launches a browser.

## Platform specs

Social platforms change their recommended resolution, frame rate, loudness targets and length limits. This repo's defaults (H.264, AAC, 1080 px wide, 60 fps, about -14 LUFS) are widely accepted, but check the platform's own current documentation before a campaign instead of trusting any list, including this one.
