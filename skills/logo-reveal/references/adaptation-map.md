# Adapting `assets/reference-reveal.html` to a new logo

The template is a working reference, not a framework. Copy it, then change **only** the logo-specific parts below. Everything else (easing, spring, drop physics, goo, sound engine) is reusable as is. Search the file for the identifiers in the left column.

## Table of contents
- [Map of identifiers](#map-of-identifiers)
- [Step by step](#step-by-step)
- [Timeline constants](#timeline-constants)
- [Adding or changing letters](#adding-or-changing-letters)
- [Things that are typed by hand in the sound](#things-that-are-typed-by-hand-in-the-sound)
- [Keep the export contract](#keep-the-export-contract)

## Map of identifiers

| Identifier | What it controls | Change for a new logo? |
|---|---|---|
| `viewBox="0 0 1254 1254"`, `CX`, `CY` (627) | Stage size and centre | Keep, so the exporter presets and all coordinates stay valid. |
| `<rect x=157 y=157 width=940 height=940 rx=210 fill=#5E4636>` (in `#ic`) and `<clipPath id="sq">` | The rounded-square "app icon" plate | Change colour, radius or shape. Keep the same geometry in the `sq` clip so stars are cropped to it. |
| `<path id="pl">`, `<path id="pr">` | The two cream shapes (the main logo mark) | **Replace** with your logo shapes. They are used three times: crisp fill (`#cr`), clip for the goo (`#sh`), and as the goo's destination. |
| `ST = [[x, y, r], ...]` | Centre and radius of each star; `star()` draws a 4-point star path | Replace with your accent elements, or remove stars (also remove `SD`, `SK`, `MN`, `stars()`, and the star bits in `score()`). |
| `fill="#F3EFE6"` / `CR=[243,239,230]` | Foreground cream | Your foreground colour, in both forms (hex and RGB array). |
| `--dot`, `--bg`, `--mut` CSS variables | Dot / text colour, page background, tagline colour per light/dark scheme | Your palette. |
| `ring` | 12 dots: 9 outer (`r1` 255 to `r2` 150), 3 inner (`r1` 90 to `r2` 70), start angles | Keep 12, or change the count everywhere it appears (`12`, `Array(12)`, `D` table stride, `fol`). |
| `L`, `Rr` | Final resting spots of the dots: 6 on the left shape, 6 on the right | Place 6 per shape so they cover its area; with a different split, adapt the left/right partition in the lines that build `left` and `right`. |
| `R[d]` (185 / 175), `A[d]` (40) | Dot radius when flooding the shape; radius mid-way | Larger shapes need larger `R`. Goo plus the `sh` clip fills the shape cleanly if the dots overlap. |
| `GL` | Glyph table for the wordmark and tagline | Add glyphs for new letters (see below). |
| `word('FLUX', 991, 1.05, 25, 57, 0, $('#wm'), 975, 540, .5, LIFT+380, 110)` | Wordmark | Your text, size and position (arguments explained below). |
| `word('Fear never', 1159.4, .4, 19, 43, 52, $('#tg'), 1134, 300, .33, LIFT+800, 70)` | Tagline | Your tagline, or delete the line. |
| `aria-label` on the `<svg>` | Screen-reader description | Describe your logo. |
| `<title>`, button labels | Page text (Vietnamese in the template) | Translate if you like. |

## Step by step

1. Copy `assets/reference-reveal.html` to `logo.html`. Open it in a browser and watch the original once (click to enable sound).
2. Replace the two page paths `pl` / `pr` with your shapes (same `viewBox`). Re-run snapshots; the final frame should show your logo.
3. Replace colours (CSS variables, `#5E4636` plate, `#F3EFE6` and `CR`).
4. Retarget the dots: edit `L` and `Rr` so the 12 dots end inside your shapes; adjust `R` if the goo does not fill them.
5. Replace or remove stars.
6. Replace the wordmark and tagline text; add glyphs if needed; adjust `top` and `k` so text sits under the mark.
7. Re-time if needed (see below), then lock the picture and adapt the sound.

## `word()` arguments

`word(txt, top, k, sw, gap, sg, grp, py, u0, re, s0, ds)`

| Arg | Meaning |
|---|---|
| `txt` | The string. Spaces are allowed (use `sg`). |
| `top` | Y (stage units) of the glyph tops in the final position. |
| `k` | Scale: a glyph box is 100 units tall, so height = `100 * k`. |
| `sw` | Stroke width in glyph units (before scale). |
| `gap` | Space between glyphs in glyph units. |
| `sg` | Width of a space in glyph units. |
| `grp` | The SVG group to add into (`#wm` or `#tg`). |
| `py` | Y of the "pile" where letters spawn; the drop height is the distance from there to the final position. |
| `u0` | Upward toss speed at the start (units/s); each letter gets 70-130 % of it. |
| `re` | Restitution: share of energy kept per bounce (0.33 tagline, 0.5 wordmark). |
| `s0` | Start time in ms of the outermost letters. |
| `ds` | Extra delay per step towards the centre (outer letters first, centre last). |

## Timeline constants

| Constant | Meaning |
|---|---|
| `END`, `HOLD`, `OT` | Active animation length (9300), final hold (2600), total (`OT = END + HOLD`). |
| `LIFT`, `DY`, `SC` | When the icon glides up (7100 ms), by how much (-143), and its final scale (0.92). |
| `GR` | Gravity in stage units per second squared (4600). Higher = snappier drops. |
| `SD = [[release ms, drop height], ...]`, `SK` | Star release times and heights; start of each twinkle. |
| numbers in `leader()` | Dot phases: birth 600 + 30 ms per dot, swirl 1700-2600, gather 2700-3500 (+20 ms per dot). |
| numbers in `render()` | Mask opens 3000-3700; clip to the mark from 3750; flood 3800-4800; crisp mark fades in 4850-5150; landing at 4650. |

If you change any of these, the sound must follow (next section).

## Adding or changing letters

`GL` maps a character to `[advance width, path]`, drawn in a box **100 units tall**, origin top-left, with round-capped monoline strokes. Capitals span y 0-100; lowercase x-height starts at y 32.

```js
// Add "M": width 80
M: [80, 'M0 100V0L40 60L80 0V100'],
// Add "o" (already there): a circle made of two arcs
o: [68, 'M68 66A34 34 0 1 0 0 66A34 34 0 1 0 68 66'],
```

Draw the glyph with an SVG path (M L H V Q C A). Test it at the end of the timeline. If a glyph is missing, `word()` throws (the template does not silently skip).

## Things that are typed by hand in the sound

Inside `score()` several times mirror picture timing instead of reading a shared constant. When you change the picture, update these:

`T0 = .348` (peak of the seed overshoot), `0.6` (burst), `.8` (guide lines), `1.7`, `2.7`, `3`, `3.8` (swirl, gather, background, blobs), `4.65` and `4.846` (mark landing and its rebound), the notes chosen for the pad chords, the star twinkle curve `Math.exp(-3.2*s) * Math.sin(11.3*s)` (must match the picture's `tw`), and the outro offset of 1150 ms (in `outro()` and `letters()`, not in `score()`). `LIFT`, `SD`, `SK`, `ST`, `GLY`, `hits()` and `drop()` are shared, so they follow automatically.

Best practice for your own file: put every one of these into one `TL` object and use it in both `render()` and `score()`.

## Keep the export contract

The template relies on the exporter's legacy adapter, which needs these globals: `render`, `END`, `HOLD`, `OT`, `AU` (and `score` to fill `AU`). Keep them, **or** add at the end of your script:

```js
window.__motion = { duration: OT, render: t => render(Math.min(t, END)), staticRanges: [[END + 300, OT]],
  audio: async ms => { /* return {sampleRate, channels} */ } };
```

See `../../html-to-video/references/contract.md`.
