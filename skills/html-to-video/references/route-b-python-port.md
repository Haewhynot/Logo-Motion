# Route B: pure-Python re-implementation (advanced fallback)

> Status: **concept and checklist only.** No reference script is bundled yet (see CHANGELOG, "Known gaps"). Contributions welcome. Use Route A unless you really cannot run a browser.

## When it makes sense
- Locked-down machine: no headless Chromium allowed.
- You want a fully custom renderer (for example to composite the animation over footage in the same pass).

## Steps

1. **Read the source page** and extract: viewBox, total duration, palette, shapes, filter definitions, easing curves, timing constants.
2. **Port time and physics exactly.** Frame time `t_ms = frame * 1000 / FPS`. Re-implement the easing helpers (`clamp-and-lerp`, cubic in/out, back overshoot), damped springs and gravity/bounce kinematics as pure functions. For coupled systems (a particle chasing a target, trailing droplets) precompute a state table at a fixed 240 Hz step into a NumPy array and look it up by time.
3. **Parse SVG path data** (`M L H V Q C A Z`, absolute and relative) into dense vertex arrays.
4. **Rasterise with supersampling**: draw on a 2x Pillow buffer, downsample with bilinear filtering for anti-aliased masks. Round-capped strokes: draw a filled disk of radius `stroke/2` at every sampled vertex.
5. **Emulate SVG filters**: `feGaussianBlur` then an alpha-threshold `feColorMatrix` (the goo effect) with `cv2.GaussianBlur` + a per-pixel alpha curve; `clipPath` and `mask` as alpha compositing in NumPy.
6. **Cache static intervals** (settled holds, blank outros) so they are drawn once.
7. **Write video** with `cv2.VideoWriter` (mp4v) to a temporary video-only file, or pipe raw frames into ffmpeg if available.
8. **Add audio**:
   - With ffmpeg: write a 16-bit stereo WAV and mux `-c:v copy -c:a aac`.
   - Without ffmpeg: append an audio track to the MP4 by hand (below).
9. **Verify** with `verify_mp4.py` (needs ffmpeg) or re-open with `cv2.VideoCapture`: `isOpened()`, fps, frame count, size, and decode frames at the start, mid-motion, hold and outro.

## Hand-muxing PCM audio into an MP4 (no ffmpeg)

An MP4 is a tree of "boxes": `ftyp`, `moov` (index and tracks), `mdat` (the media bytes). To add a PCM (`sowt`, little-endian 16-bit) audio track:

- keep the original `ftyp` untouched;
- append your audio `trak` inside `moov` and your raw PCM to the end of `mdat`;
- bump `mvhd.next_track_ID`;
- recompute **all** `stco` chunk offsets, video and audio, relative to the final `mdat` position (adding a `trak` makes `moov` bigger, which pushes `mdat` further into the file and invalidates the old offsets);
- check whether `moov` / `mdat` use a 32-bit or a 64-bit (`size == 1`) header before rewriting lengths.

Typical failures: a corrupted box header after splicing `moov`, stale `stco` offsets (video plays but audio is garbage or missing), and mismatched sample counts (audio shorter than video). If you have the choice, `pip install imageio-ffmpeg` is far easier: it bundles an ffmpeg binary, no system install needed.
