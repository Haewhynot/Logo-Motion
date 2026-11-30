# The motion contract

The exporter can only photograph what it can **ask for**. The contract is the small set of things a page must offer so that `export_mp4.py` can ask "draw time `t`" and "give me the sound".

## Table of contents
- [Minimum](#minimum)
- [Full shape](#full-shape)
- [Rules for `render(t)`](#rules-for-rendert)
- [Rules for `audio()`](#rules-for-audio)
- [Converting an existing animation](#converting-an-existing-animation)
- [Legacy adapter (reference template)](#legacy-adapter-reference-template)

## Minimum

```js
window.__motion = {
  duration: 3000,                 // total length in milliseconds
  render: (tMs) => { /* draw the page as it looks at time tMs */ },
};
```

## Full shape

```js
window.__motion = {
  duration: 11900,                          // ms. Required.
  render: (tMs) => { ... },                 // synchronous, pure function of time. Required.
  staticRanges: [[9600, 10750]],            // optional: [from, to) ms where the picture does NOT change.
                                            // The exporter draws the first frame of such a range once and reuses it.
  audio: async (lengthMs) => ({             // optional: omit for a silent video.
    sampleRate: 44100,
    channels: [Float32Array, Float32Array]  // 1 or 2 channels, samples in -1..1, at least lengthMs long (shorter is zero-padded)
  }),
  prepare: async () => { ... },             // optional: wait for fonts / images before the first frame
};
```

A tiny complete example: `examples/minimal-contract/index.html` (a bouncing ball whose sound is generated from the same bounce times).

## Rules for `render(t)`

1. **Pure.** Same `t` in, same picture out, in any order. The exporter may call `render(9000)` and then `render(0)`.
2. **Synchronous.** It must have finished changing the DOM when it returns. No promises, no `await`, no `requestAnimationFrame`.
3. **No hidden clocks.** No `Date.now()`, `performance.now()`, `Math.random()` (use a seeded hash such as `Math.sin(i * 127.1) * 43758.5453 % 1`).
4. **No self-running animation.** The exporter freezes `requestAnimationFrame`. For a live preview in a normal browser tab, guard your loop: `if (!window.__EXPORTING__) { loop(); }`.
5. **Stateful physics is precomputed.** If a particle chases a moving target, simulate it at a fixed time step (for example 240 Hz) once at load into an array, then index that array by time.
6. **Time in milliseconds.** Never frames. 30, 60 and 90 fps must give the same motion.

## Rules for `audio()`

- Build the sound with an `OfflineAudioContext(channels, sampleRate * seconds, sampleRate)` and return the rendered buffer's channel data. A normal `AudioContext` runs in real time and cannot be exported.
- Use the **same constants** as the picture (impact times, positions, speeds). That is what keeps them in sync.
- Seed any noise so every render is identical.
- Leave headroom: peak around -1 dBFS (0.89 linear) after mixing; add a compressor if many voices overlap.
- It is called once with `lengthMs = duration + tail`. Return less and the exporter pads with silence.

## Converting an existing animation

| The page uses | Do this |
|---|---|
| `requestAnimationFrame(loop)` with `now` | Move the body of the loop into `render(t)`; derive everything from `t`. |
| CSS `@keyframes` / `transition` | Either recompute the same curve in JS inside `render(t)`, or drive them with the Web Animations API: `document.getAnimations().forEach(a => { a.pause(); a.currentTime = t; })` inside `render`. |
| GSAP / anime.js timelines | Pause the timeline and call `timeline.time(t / 1000)` inside `render`. |
| `Math.random()` | Replace with a seeded function of an index. |
| `setTimeout` choreography | Convert to a table of start times and compare with `t`. |
| `<canvas>` drawing | Redraw the entire canvas inside `render(t)`; do not accumulate state between calls. |
| Real-time `AudioContext` | Re-create the same sound graph inside an `OfflineAudioContext` in `audio()`. |

## Legacy adapter (reference template)

If `window.__motion` is missing, the exporter looks for the globals the reference template defines: `render`, `END`, `HOLD`, `OT`, `AU`. It then builds the contract itself:

- duration = `OT` (`END + HOLD`)
- `render(t)` = the page's `render`, clamped to `END` unless `--outro` is on
- static range = `[END + 300, OT]` (or `[END + 300, OT - 1150]` with `--outro`)
- audio = the page's own offline renders `AU.m` (main) and, with `--outro`, `AU.o` (outro) mixed at `OT - 1150` ms

New templates should expose `window.__motion` directly.
