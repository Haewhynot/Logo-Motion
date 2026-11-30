# Workflow: from flat logo to MP4 with sound

Eight stages. Every stage has a **deliverable** and a **gate**. If a gate fails, fix it before moving on: problems found late (especially in sound) are expensive.

## Table of contents
- [0. Intake](#0-intake)
- [1. Analyse references](#1-analyse-references)
- [2. Vectorise the logo](#2-vectorise-the-logo)
- [3. Build the picture](#3-build-the-picture)
- [4. Picture lock](#4-picture-lock)
- [5. Add sound](#5-add-sound)
- [6. QA](#6-qa)
- [7. Export and deliver](#7-export-and-deliver)
- [Definition of done](#definition-of-done)

## 0. Intake

Collect: logo image, 1+ reference video for the logo motion, 1+ for the text motion, optional style image, text and tagline, target formats, end state (hold or loop). Ask everything missing in one message.

- Deliverable: a 5-line brief (shapes, colours, text, formats, mood words).
- Gate: you can say what the logo *is made of* (for example "two rounded blocks and two four-point stars on a rounded square").

## 1. Analyse references

```bash
python scripts/analyze_reference.py logo_motion.mp4 --out ref_logo
python scripts/analyze_reference.py text_motion.mp4 --out ref_text --fps 60
```

Open `contact_sheet.jpg` and `report.md`. Write motion notes: what enters first, what shape language (round, sharp, liquid), the rhythm (slow build, burst, settle), how it ends. Details: `reference-analysis.md`.

- Deliverable: 5-8 lines of motion notes + 2-4 chosen burst times per reference.
- Gate: notes are concrete ("12 dots swirl for 0.9 s, then pull into two shapes and merge"), not vague ("smooth and nice").

## 2. Vectorise the logo

Rebuild the logo as SVG in a square `viewBox` (the template uses 0 0 1254 1254, centre 627,627).

1. Identify primitives: rounded rectangles, circles, Bezier blobs, polygons.
2. Write paths with `M L H V Q C A Z`. Prefer few anchor points; curves should look intentional.
3. Overlay on the original at 50 % opacity (screenshot your SVG, composite in any tool) and nudge until edges match.
4. Apply the style image if any: palette (hex), corner radius, stroke weight, flat vs textured.

- Deliverable: `logo.svg` or the `<path>` strings.
- Gate: overlay mismatch is under a few pixels at 1254 px, colours are exact hex values.

## 3. Build the picture

Copy `assets/reference-reveal.html`, then follow `adaptation-map.md` to swap the logo-specific parts. Keep the helpers (`cl`, `lp`, `E`, `spr`, `drop`, `rnd`) and the structure (`render`, precomputed physics table, `letters`, `stars`).

Work in small steps and look after each one:

```bash
python ../html-to-video/scripts/export_mp4.py logo.html --snapshots 0,800,1600,2400,3200,4000,5000,6500,8000,9800
```

Build act by act: (1) entrance, (2) transformation into the logo shape, (3) landing and flourishes, (4) text, (5) hold. Use `motion-recipes.md` for each effect.

- Deliverable: `logo.html` whose snapshots look right at every act.
- Gate: no overlapping text, no element leaving the stage unintentionally, final frame equals the static logo.

## 4. Picture lock

Stop changing times. Move every timing constant into one place near the top (for example `const TL = { seed: 0, burst: 600, guides: 800, ..., land: 4650, lift: 7100 }`) and derive both picture and sound from it. The reference template shares some constants (`LIFT`, `SD`, `SK`, physics) but types others by hand in `score()`; see `sound-design.md` for the list.

- Deliverable: locked timeline table (event, start ms, end ms).
- Gate: the user, or you after viewing the snapshots, confirms "picture is final".

## 5. Add sound

Read `sound-design.md` fully first. Build a **sound map**: one row per visual event, with the cue type, its time derived from the picture constants, pan, and loudness rule. Implement `score(ctx)` against an `OfflineAudioContext`.

- Deliverable: sound map + working `audio()`.
- Gate: each row of the map has a cue; no row is "by ear".

## 6. QA

1. Export a quick 30 fps draft, then run `verify_mp4.py`.
2. Listen with headphones **and** phone speaker: first hit on the first visual event? Louder than the platform's neighbouring content? Anything harsh?
3. Scrub the video: each impact frame should coincide with its sound (compare a still at the hit time with the waveform).
4. Run through `troubleshooting.md`.

- Gate: verify shows no FAIL, true peak under -1 dBFS, no clicks, every event audibly matches.

## 7. Export and deliver

```bash
python ../html-to-video/scripts/export_mp4.py logo.html -o logo-square-60fps.mp4 --fps 60 --crf 14
python ../html-to-video/scripts/export_mp4.py logo.html -o logo-reel-60fps.mp4 --preset vertical --fps 60
```

Deliver the HTML (editable source), the MP4s, and a note about what to tweak.

## Definition of done

- [ ] Source HTML is one self-contained file and works when double-clicked.
- [ ] `render(t)` is deterministic (two exports are byte-for-byte similar visually).
- [ ] MP4: right size, 60 or 90 fps, audio present, A/V lengths match, no UI, no cursor.
- [ ] Sound derived from the picture; loudness checked; ends without a click.
- [ ] No third-party footage or frames included in the delivered files.
