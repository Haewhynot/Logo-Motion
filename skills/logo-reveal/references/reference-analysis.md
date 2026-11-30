# Studying reference videos and style images

You cannot learn motion from a sentence like "make it smooth". You learn it by measuring a real example. This stage turns a reference video into evidence.

## Table of contents
- [Choosing a reference](#choosing-a-reference)
- [Reading the report](#reading-the-report)
- [From observation to implementation](#from-observation-to-implementation)
- [Style image](#style-image)
- [Worked example: the demo reference](#worked-example-the-demo-reference)
- [Legal and ethical note](#legal-and-ethical-note)

## Choosing a reference

Good: 5-12 s, one continuous motion (no cuts), flat graphics, a clear beginning, middle and settle. Bad: fast edits, camera moves, photos, heavy 3D. Use **two** if you can: one for the logo shape's motion, one for the text.

## Reading the report

`analyze_reference.py` writes four things:

| Output | Tells you |
|---|---|
| `contact_sheet.jpg` | The sequence of poses. Describe it in words, left to right. |
| `report.md` phases | ACTIVE / STILL stretches: the rhythm (how long it builds, how long it rests). |
| `report.md` bursts | Times of the strongest changes: where impacts and accents are. |
| `peak_frames/` | The exact frame at each burst: what is happening at the accent. |
| `motion_energy.csv` | The raw curve (percent of the picture that changed per sample). Plot it if you like. |

Hard cuts show up as huge single-sample spikes and are listed separately: they are edits, not motion; do not imitate them.

## From observation to implementation

| You observe | You implement |
|---|---|
| Things start small and grow with a slight overshoot | back-ease `E.b` (see `motion-recipes.md`) |
| Elements chase a target and wobble before settling | damped spring, precomputed at 240 Hz |
| Blobs merge like liquid | SVG goo filter: blur + alpha threshold |
| Elements stretch when fast and squash when they stop | squash/stretch from velocity and impact |
| Things fall and bounce with energy loss | `drop()` with restitution 0.3-0.5 |
| Staggered arrival, outer first | per-element start = base + distance-from-centre x step |
| A beat of stillness before the payoff | a STILL phase of 300-600 ms before the key moment |
| Hits land on the accent | one sound cue per burst, timed from the same constant |

Write the mapping as notes before coding: "burst at 1333 ms = dots gather: swell + whoosh; STILL 1700-3167 ms = swirl".

## Style image

A second image is a *style donor*: copy its look onto your logo's shapes, not its content.

Extract and write down: palette (hex values, background vs foreground), corner radius relative to size, line weight, flat or textured, density of detail. Then apply it by editing the vector (colours, radius, stroke width). Do not run pixel filters: the logo must stay vector so it can move.

## Worked example: the demo reference

The first act of the demo animation mirrors a reference clip of **12 black dots on circular guide lines that swirl and melt into each other like ink, then collapse back to one dot** (8.5 s, 720x900, 30 fps; not included in this repo). Analysing that clip gives:

- Phases: short build-up (0.5-1.7 s), long still pause (1.7-3.2 s) while guide circles are visible, a brief accent (3.2-3.4 s), a long calm (3.4-5.7 s), then swirling activity (5.7-8.1 s).
- Bursts near 1.3 s, 3.3 s, 6.4 s and 7.8 s.
- Look: near-white background, near-black dots, hairline grey guides.

What the template shares with it: 12 dots (9 on the outer ring, 3 inside), two guide circles and a crosshair, the goo effect, the swirl then gather rhythm. What it changes: the dots gather into the **two blocks of the logo mark** instead of returning to a point, and then stars drop in and the text spills out with its own physics.

## Legal and ethical note

References teach timing, rhythm and physics. They are not material to copy. Do not ship the reference video, its frames, or a near-identical recreation of someone else's identity. The repo's `.gitignore` excludes `reference/` for this reason: commit your analysis numbers, not the footage.
