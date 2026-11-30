# Sound design for logo animation (Web Audio, no samples)

Read this before writing any audio code. The core rule: **sound is a function of motion.** Every cue is computed from the same numbers that move the picture. That single rule fixes most "late / too loud / does not match" problems.

## Table of contents
1. [Principles](#1-principles)
2. [Sound map (template)](#2-sound-map-template)
3. [One key, one palette, one room](#3-one-key-one-palette-one-room)
4. [Signal chain](#4-signal-chain)
5. [Building blocks](#5-building-blocks)
6. [Deriving cues from physics](#6-deriving-cues-from-physics)
7. [Gain staging and loudness](#7-gain-staging-and-loudness)
8. [Which clock?](#8-which-clock)
9. [Failure modes seen in practice](#9-failure-modes-seen-in-practice)
10. [Procedure and listening checklist](#10-procedure-and-listening-checklist)

## 1. Principles

1. **Picture lock first.** Never score moving timings.
2. **Derive, do not eyeball.** Impact time, pan and loudness come from coordinates and speeds in the picture code.
3. **One material per kind of thing.** Ink = soft drops; guide lines = pencil; mark landing = paper + soft thud; stars = glass bars; letters = wooden bars. The ear learns the mapping in a second and the whole piece feels designed.
4. **One key.** All pitched sounds come from one scale, so any combination is consonant.
5. **Motion shapes the envelope.** A whoosh swells while the object accelerates and peaks at its top speed; its loudness curve has zero slope at both ends (no corners, no clicks).
6. **Leave space.** Not every frame needs a sound. Silence before the payoff makes the payoff louder.
7. **Deterministic.** Seed all noise. Two renders must be identical.

## 2. Sound map (template)

Times in seconds on the picture timeline.

| Visual event | Time | Cue |
|---|---|---|
| First dot swells (seed) | 0 - 0.35 | Sine glide up to the note, peak at the overshoot of `E.b` (0.348 s), then a soft wooden bar |
| Dots burst out | 0.6 | Low "plop" (pitch rises 80 to 147 Hz), one droplet per dot at `0.6 + 0.03*i`, stereo whoosh outward |
| Guide lines drawn | 0.8 - 1.5 | Pencil: two band-passed noise sweeps (about 2.0-2.7 kHz and 2.6-3.5 kHz) panned in opposite directions |
| Swirl | 1.7 - 2.6 | Rising filtered noise sweeping across the stereo field |
| Gather | 2.7 - 3.7 | Two noise sweeps converging on the centre |
| Background opens | 3.0 - 3.7 | Low-pass rumble opening up |
| Build-up | 1.7 - 4.65 | D chord riser: low-pass opening 400 to 4200 Hz while swelling |
| Blobs swell into the mark | 3.8 - 4.65 | Noise swell, front-loaded like the ease-out |
| Mark lands | 4.65 | Thud at 73 Hz (D), wooden bar, glass bar, pad chord; rebound thud at 4.846 s (when the squash spring first crosses zero) |
| Stars fall | 5.0 / 5.16 + fall time | Whoosh lasting exactly the free-fall time; a glass bar at every real bounce, pan = star X |
| Stars twinkle | 5.95 / 6.1 | Sine shimmer whose gain follows the twinkle formula; companion stars shimmer 60 ms after they appear |
| Icon glides up | 7.1 | Air whoosh peaking at the spring's top speed (+0.09 s); soft tick at the overshoot apex (+0.289 s) |
| Each letter | its start | Tiny pop when it inflates; a wooden bar on every real impact; wordmark louder than tagline; pitch = letter index |
| Last letter settles | computed | Glass chord and pad, timed from the last real impact |

## 3. One key, one palette, one room

D major pentatonic (D E F# A B): five notes that never clash, so overlapping cues always sound intentional.

```js
const PN = i => 146.83 * 2 ** ((12 * Math.floor(i / 5) + [0, 2, 4, 7, 9][i % 5]) / 12);   // i-th note, starting at D3
```

Low notes are always D (73.42 or 146.83 Hz), so thuds sit inside the chord instead of beating against it. Everything shares **one small reverb** (a synthesised impulse response), so the pieces feel like they happen in the same space.

## 4. Signal chain

```
voices -> bus(pan, send) -> master gain ---------------------------+
                         \-> send gain -> convolver (room) -> wet -+-> low-pass 11 kHz -> compressor -> destination
```

- `bus(pan, send)`: a stereo panner plus a reverb send per voice.
- Low-pass at 11 kHz removes hiss and harshness.
- Compressor (`threshold -20 dB, ratio 2.6, attack 6 ms, release 220 ms`): glues the voices and prevents pile-ups from clipping.
- After rendering, the master is **normalised so the peak is 0.89** (about -1 dBFS).

## 5. Building blocks

| Block | What it is | Typical use |
|---|---|---|
| `osc(dest, t, f, amp, tau, opts)` | Oscillator with a fast attack and an exponential decay (`tau`), optional pitch glide (`f0`, `gl`) | Drops, thuds, pads, shimmer |
| `nz(t, dur, opts)` | Seeded pink noise through a band-pass/low-pass whose frequency glides (`f0` to `f1`), shaped by a bell envelope, with pan sweep (`p0` to `p1`) | Whooshes, pencil, rumble |
| `bar(t, f, vel, pan, k)` | Mallet-struck bar: inharmonic partials (wood `[1, 3.99, 9.2]`, glass `[1, 2.756, 5.404]`), brighter when `vel` is higher, plus a soft tick | Letters, stars, landings |
| `drip(t, f, v, pan)` | Short pitch-falling sine | Ink droplets |
| `thump(t, v)` | 73 Hz body with a falling pitch + noise burst | Mark landing |
| `pad(t, notes, gain, attack, tau)` | Detuned pairs of oscillators | Chords under key moments |

Bell envelope: starts and ends with zero slope, peaks at fraction `a` of the sound. Put `a` where the motion is fastest.

```js
const env = (n, a) => Float32Array.from({ length: n }, (_, i) => {
  const k = i / (n - 1);
  return k < a ? Math.sin(1.5708 * k / a) ** 2 : Math.cos(1.5708 * (k - a) / (1 - a)) ** 2;
});
```

## 6. Deriving cues from physics

```js
// every real impact of a falling object: [[time s, speed], ...]
const hits = (H, u, re) => { /* same maths as drop() */ };

hits(G.H, G.u, G.re).forEach(([t, v], n) =>
  bar(G.s / 1000 + t,                         // time = release + flight time
      note,                                    // pitch from the letter index
      Math.min(1, v / 1000) * (n ? .58 : 1),   // louder when it hits harder, softer on later bounces
      pan));                                   // pan = (x - centre) / halfWidth, clamped to +-0.8
```

Pan from position: `Math.max(-.8, Math.min(.8, (x - CX) / 420))`. Never pan fully hard: it fatigues the ear on headphones.

Final cadence: compute the time the last letter really stops (`max(release + last impact)`), and strike the closing chord there. If you retime the picture, the chord moves with it.

## 7. Gain staging and loudness

- Set per-voice gains so that an average event sits around -18 dBFS and the biggest (landing) around -6 dBFS **before** the master normalise. Then rely on the compressor, not on turning everything down.
- Normalise the master peak to 0.89 once, at the end.
- Measure the exported MP4: `verify_mp4.py` reports integrated loudness (LUFS) and true peak. The reference template exports at about -13 LUFS integrated with a true peak near -1 dBFS (measured). Many platforms normalise around -14 LUFS; check the platform's current guidance.
- A logo sting is short; loudness range (LRA) may be large. That is fine; what matters is that the final hit is not quieter than a stray whoosh.
- Always listen on phone speakers: thuds below ~100 Hz vanish there, so the 146 Hz layer and the noise burst carry the landing.

## 8. Which clock?

- **Live page**: the picture follows the audio clock (`AudioContext.getOutputTimestamp`), not `performance.now()`, so what you see matches what leaves the speakers, including output latency. Start sound and picture together after a user click (autoplay policies).
- **Export**: no live clock at all. Audio is rendered offline for the whole duration; the exporter draws frame `i` at `t = i * 1000 / fps`. Both start at `t = 0`.

## 9. Failure modes seen in practice

The first sound pass on the demo logo had all three families below; each was fixed by the rule in the right column.

| Failure | Cause | Fix |
|---|---|---|
| **Timing**: hits arrive early or late, drift grows over the clip | Sound scheduled by hand or on a different clock; times copied once and never updated when the picture changed | Compute times from shared constants (`hits()`, `LIFT`, `SD`); render offline; picture locked before scoring; peak the swell at the real overshoot (`T0 = .348`) |
| **Volume**: some moments clip, others vanish; loudness differs per run | Voices stacked with no headroom; unseeded noise; no master stage | Gain budget, compressor, seeded noise, final normalise to 0.89, measure with `verify_mp4.py` |
| **Mismatch**: sounds exist but "do not belong" to the motion | A generic whoosh for everything; envelopes that ignore the motion's speed profile; random pitches | One material per kind of thing; bell envelope peaking at top speed; one musical key; louder = faster / harder |

Other classics: a click at the very end (hard cut of a tail: fade or extend with `--tail-ms`), harsh highs (low-pass the master), mud (too much reverb send on low notes: keep sends under 0.35 for bass), stereo too wide (clamp pan to +-0.8).

## 10. Procedure and listening checklist

1. List the visual events with their times (from the locked timeline).
2. For each, choose material, pitch (from the key), pan (from X), loudness rule (from speed or size).
3. Write them as code that reads the picture constants.
4. Export a 30 fps draft and listen: headphones, then phone speaker.
5. Check: first cue lands on the first visual event · each impact frame matches its sound · no cue is louder than the final landing · final chord rings out and fades without a click · silence exists somewhere on purpose.
6. Run `verify_mp4.py`: no FAIL; true peak under -1 dBFS.
