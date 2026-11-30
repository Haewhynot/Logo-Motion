# Demo brand (neutral example)

The bundled reference template uses a made-up mark so the repo contains no real brand: two rounded blocks and two sparkles on a navy rounded square, the wordmark `FLUX` and the tagline `Fear never`.

| File | What it is |
|---|---|
| `../../skills/logo-reveal/assets/reference-reveal.html` | The complete, working animation (source) |
| `../../docs/demo-brand-60fps.mp4` | Exported result: 1080x1080, 60 fps, with sound |
| `../../docs/demo-brand.gif` | Small silent preview used in the README |
| `reference-analysis.md` | Numbers from the reference clip that inspired the first act (the footage is not included) |

## What the animation does (about 12 s)

0.0-3.7 s twelve ink dots appear, swirl on guide circles and gather · 3.7-5.2 s they flood into the two blocks · 5.0-6.5 s two stars fall in, bounce and twinkle · 7.1 s the icon glides up · 7.5-9.3 s `FLUX` and `Fear never` spill out of a pile and bounce onto their baseline · then a hold (optionally an outro that draws everything back in).

## Reproduce it

```bash
pip install -r skills/html-to-video/scripts/requirements.txt
python -m playwright install chromium
python skills/html-to-video/scripts/export_mp4.py skills/logo-reveal/assets/reference-reveal.html -o demo.mp4 --fps 60
python skills/html-to-video/scripts/export_mp4.py skills/logo-reveal/assets/reference-reveal.html -o demo-reel.mp4 --preset vertical --fps 60
```

## Make your own with an AI assistant

Install the skills, attach **your** logo and a reference video, and paste the "Start a project" prompt from `docs/PROMPTS.md`. Your logo stays on your machine and in your own files; nothing in this repo needs it.
