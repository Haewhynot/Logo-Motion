# How this was made

The first version of this workflow produced a logo animation (two rounded blocks with two stars, a 12-dot ink opening, bouncing letters, and a synthesised soundtrack). This page records what was done and what was learnt, so you can skip the mistakes.

## The inputs

1. The **logo image** (flat, two colours).
2. Optionally a **second image** whose style should be copied onto the logo.
3. At least one **reference video** with the logo-style motion and at least one with **text appearing**. They can come from anywhere; they are studied, never redistributed.

## The pipeline

| Stage | Tool | Result |
|---|---|---|
| Picture | Claude (Max plan, maximum effort) | One HTML + SVG + JavaScript file: vector logo, 12 ink dots, goo effect, mark, stars, bouncing letters |
| First sound pass | Claude | Web Audio soundtrack, with many problems (below) |
| Several repair rounds | Claude, with the author's feedback | Picture, timing, loudness and mismatch bugs fixed one family at a time |
| Second opinion on sound | Gemini (high-effort mode) | More sensible, more engaging sound effects; reviewed against the motion |
| Video export | Gemini | A skill that converts HTML/SVG/JS + Web Audio into a 60-90 fps MP4 with the sound kept |

Bringing in a second assistant helped: a fresh reviewer with a narrow brief ("review only the sound") tends to catch different things than the one that has been iterating for hours.

## What went wrong with the first sound pass

| Problem | What it sounded like | Root cause | Rule that fixed it |
|---|---|---|---|
| Timing | Hits late or early, drifting | Times typed by hand; picture changed later | Derive times from physics (`hits()`); lock the picture first |
| Volume | Some moments clipped, others vanished | No gain budget, no master stage | Gain staging, compressor, normalise, measure LUFS and peak |
| Mismatch | "Whoosh for everything" | Generic sounds, no link to motion | One material per kind of thing; envelope follows speed; one musical key |

## The original exporter and what changed here

The original `html-to-video` skill re-implemented the animation in Python: port the easing, springs and gravity, rasterise the SVG shapes with Pillow at 2x supersampling, emulate the goo filter with OpenCV, cache static intervals, write frames with `cv2.VideoWriter`, then splice an audio track into the MP4 by hand (box by box) because ffmpeg was not available in that sandbox. It works, but every new animation needs a new port.

This repository keeps that knowledge (see `skills/html-to-video/references/route-b-python-port.md` and `gotchas.md`) and adds a **general exporter**: drive a headless browser, ask the page to draw `t = frame * 1000 / fps` through a small contract, and let the page render its own audio offline. No port per animation, and the browser's own SVG filters are used as they are. Tested on the reference template: 60 fps, 1080x1080 MP4 with sound, loudness about -13 LUFS.

## Lessons in one list

1. Pick reference videos before building; measure them.
2. Vectorise the logo; never animate a raster.
3. Make `render(t)` a pure function of time.
4. Precompute stateful physics at a fixed step.
5. Lock the picture, then do sound.
6. Derive every sound from the picture's numbers.
7. One key, one palette, one room.
8. Measure loudness; do not trust your ears alone.
9. Export by rendering frames, never by screen recording.
10. Keep the timeline and the sound map in a file next to the code.

*Tóm tắt (VI):* Quy trình gồm ảnh logo, tuỳ chọn ảnh phong cách, ít nhất một video mẫu cho logo và một cho chữ. Một trợ lý AI dựng file HTML/SVG/JS, thêm âm thanh Web Audio, sửa lỗi nhiều vòng (lệch thời gian, sai âm lượng, âm thanh không hợp chuyển động); một trợ lý khác góp ý riêng phần âm thanh và thêm khâu xuất MP4 60-90 fps giữ nguyên tiếng. Repo này gom lại thành skill dùng được ngay và thay cách "viết lại animation bằng Python" bằng bộ xuất tổng quát qua trình duyệt ẩn.
