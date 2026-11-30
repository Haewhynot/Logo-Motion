# Troubleshooting

Find the symptom, read the cause, apply the fix. Sound problems have their own table in `sound-design.md` (section 9).

## Table of contents
- [Picture](#picture)
- [Timing and sync](#timing-and-sync)
- [Volume and tone](#volume-and-tone)
- [Export](#export)
- [Reference and process](#reference-and-process)

## Picture

| Symptom | Cause | Fix |
|---|---|---|
| Logo does not match the original | Hand-traced paths are slightly off | Overlay at 50 % and nudge anchor points; keep curves smooth with few points |
| Goo blobs never become a clean shape | Dots too small or too few to overlap inside the shape | Raise `R[d]` (flood radius) or move targets `L` / `Rr` closer together |
| Text overlaps the icon | `top` / `k` do not fit the new mark | Reposition with `word(txt, top, k, ...)`; check final snapshot |
| A letter throws `Cannot read properties of undefined` | Missing glyph in `GL` | Add the glyph (see `adaptation-map.md`) |
| Edges flicker between frames | Something non-deterministic in `render(t)` | Remove `Math.random()` / `Date.now()`; use seeded `rnd(i)` |
| Looks different in dark mode | `--dot` colour is read at load | Export with `--scheme light` or `dark` deliberately |

## Timing and sync

| Symptom | Cause | Fix |
|---|---|---|
| Sound is late or early in the exported MP4 | Cue times typed by hand and out of date | Derive from shared constants; update the typed ones listed in `adaptation-map.md` |
| Sound is late only in the live page | Output latency | The template follows the audio clock; do not "fix" by adding offsets |
| Drift grows over the clip | Fixed-rate assumptions (frame-based motion) | Use milliseconds everywhere; never count frames |
| Impact sound lands before the visible impact | Squash starts at contact; you timed the sound at release | Use `hits()` times, not release times |

## Volume and tone

| Symptom | Cause | Fix |
|---|---|---|
| `verify_mp4.py`: true peak above -1 dBFS | Voices stacked, normalise missing, AAC overshoot | Normalise to 0.89, add compressor, lower the biggest layer |
| Very quiet (below about -30 LUFS) | Gains too low or normalise skipped | Normalise; raise the landing layer |
| Thin on a phone | Bass below the speaker's range | Layer 146 Hz and a short noise burst over the 73 Hz thud |
| Harsh or hissy | Unfiltered noise or glass partials too loud | Low-pass the master (about 11 kHz), lower the glass `vel` |

## Export

| Symptom | Cause | Fix |
|---|---|---|
| `No window.__motion contract found` | Page lacks the contract or the template globals | Add the contract (`html-to-video/references/contract.md`) |
| `Executable doesn't exist` | Chromium not downloaded | `python -m playwright install chromium` |
| Video is a single frozen frame | `render(t)` ignores `t` or relies on `requestAnimationFrame` | Make it a pure function of `t` |
| Silent MP4 and a `[warning] audio render failed` | `audio()` threw or timed out | Run the page in a browser console and call `await __motion.audio(12000)`; fix the error shown |
| Buttons visible in the video | UI not hidden | Put `data-export-hide` on it |
| Choppy playback on phone | Very high fps or bitrate | Deliver 60 fps; keep `--crf` 14-18 |
| Very slow export | No static ranges, high fps | Add `staticRanges`; draft with `--fps 30 --x264-preset veryfast` |

## Reference and process

| Symptom | Cause | Fix |
|---|---|---|
| Result looks generic | No reference, or the reference was a sequence of cuts | Pick a continuous-motion reference and map it in your notes first |
| Endless revisions of sound | Scoring before the picture was final | Lock the picture, then score |
| The agent forgets earlier decisions | Long chat, decisions only in the conversation | Keep the locked timeline table and sound map in a file next to the HTML |
