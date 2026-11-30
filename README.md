<div align="center">

# MAKE-A-MOTION-COPY

**Animate your logo, with sound, from a flat image. No animation experience needed.**

Give an AI assistant your logo and a reference clip. Get back one editable HTML file and a 60 fps MP4 (square and vertical) with synthesised sound effects that match every movement.

![demo](docs/demo-brand.gif)

[Full demo with sound (MP4, 1.1 MB)](docs/demo-brand-60fps.mp4) · [Tiếng Việt](README.vi.md) · [Glossary](docs/GLOSSARY.md) · [Prompts](docs/PROMPTS.md)

![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)
![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-orange.svg)

</div>

---

## What is this?

Two **skills** (folders of instructions that an AI assistant loads when your request matches) plus a working example:

| Skill | Does |
|---|---|
| [`logo-reveal`](skills/logo-reveal/SKILL.md) | Builds the animation as **one HTML + SVG + JavaScript file**: studies your reference videos, vectorises the logo, writes the motion with real physics, and synthesises a soundtrack with the Web Audio API. |
| [`html-to-video`](skills/html-to-video/SKILL.md) | Exports any such page to a **frame-accurate MP4** (60 / 90 fps, 1080x1080 or 1080x1920) with its sound, plus a verifier for loudness, sync and blank frames. |

## Why it is different

- **Motion from evidence, not vibes.** `analyze_reference.py` turns a reference video into a contact sheet and a motion-energy curve, so "make it like this" becomes timings you can use.
- **Sound derived from the motion.** Impact times, stereo position and loudness are computed from the same physics as the picture, so sound cannot drift. This fixes the classic problems: late hits, uneven volume, sounds that do not match.
- **Deterministic export.** No screen recording. A headless browser draws frame `i` at `t = i / fps`, the page renders its own audio offline, ffmpeg joins them. Same result every run.
- **Made for beginners.** Plain-language glossary (English and Vietnamese), copy-paste prompts, a troubleshooting table of real bugs.

## How it works

```mermaid
flowchart LR
  A["Logo image<br/>+ reference videos<br/>+ style image (optional)"] --> B["logo-reveal skill"]
  B --> C["One HTML file<br/>SVG motion + Web Audio"]
  C --> D["html-to-video skill"]
  D --> E["MP4 60/90 fps<br/>square + vertical, with sound"]
  D --> F["verify_mp4.py<br/>loudness, peak, sync"]
```

## What to prepare

| You provide | Required | Notes |
|---|---|---|
| Logo (PNG / SVG) | yes | Flat shapes in 1-2 colours work best |
| Reference video for the logo's motion | yes, at least 1 | Any short, continuous motion you like; kept for study only |
| Reference video for the text appearing | yes, at least 1 | Can be the same clip |
| Style image | optional | Its palette / roundness / stroke weight is applied to your logo |
| Brand text, tagline | if any | Exact spelling |

## Quick start

### A. Claude Code (plugin)

```text
/plugin marketplace add Haewhynot/Logo-Motion
/plugin install logo-motion@logo-motion-marketplace
```

Then ask, with your files attached:

> Use the logo-reveal skill: animate my logo like the attached reference, with sound. Deliver square and vertical 60 fps MP4s.

### B. Another assistant, or manual use

Each skill is a plain folder: `SKILL.md` (instructions) + `references/` + `scripts/`. Clone the repo and give your assistant the folder, or paste `SKILL.md` into its instructions. In Claude.ai you can upload a skill folder as a custom skill (menu names change; see Anthropic's current documentation). Tools that do not understand skills can still follow the Markdown as a manual.

### C. Only the exporter (no AI)

```bash
git clone https://github.com/Haewhynot/Logo-Motion && cd Logo-Motion
pip install -r skills/html-to-video/scripts/requirements.txt
python -m playwright install chromium          # downloads a browser once (~150 MB)

# 1. smallest possible example: a bouncing ball with sound
python skills/html-to-video/scripts/export_mp4.py examples/minimal-contract/index.html -o ball.mp4

# 2. the full demo reveal, 60 fps, 1080x1080
python skills/html-to-video/scripts/export_mp4.py skills/logo-reveal/assets/reference-reveal.html -o demo.mp4 --fps 60

# 3. vertical 1080x1920 for Reels / Shorts / TikTok
python skills/html-to-video/scripts/export_mp4.py skills/logo-reveal/assets/reference-reveal.html -o demo-reel.mp4 --preset vertical
```

ffmpeg is required; if you do not have it, `pip install imageio-ffmpeg` is enough (the scripts find it automatically).

## Tested

Exporter, verifier and reference analyser were run end to end on **Linux (Ubuntu 24), Python 3.12, Playwright 1.63, Chromium 157, ffmpeg**: 30 and 60 fps exports of the reference template, the vertical and dark-mode presets, the `--outro` option, and the minimal example. Windows and macOS are expected to work (all paths and tools are cross-platform) but have **not** been tested yet; please open an issue with your result. The CI workflow in `.github/workflows` mirrors these commands but has not run on GitHub yet.

## Repository layout

```text
logo-motion/
├── .claude-plugin/            plugin.json, marketplace.json
├── skills/
│   ├── logo-reveal/
│   │   ├── SKILL.md
│   │   ├── references/        workflow, reference-analysis, adaptation-map, motion-recipes, sound-design, troubleshooting
│   │   ├── scripts/           analyze_reference.py
│   │   └── assets/            reference-reveal.html  (complete reference implementation)
│   └── html-to-video/
│       ├── SKILL.md
│       ├── references/        contract, gotchas, route-b-python-port
│       └── scripts/           export_mp4.py, verify_mp4.py
├── examples/                  demo-brand/ (notes + reference analysis), minimal-contract/ (60-line starter)
├── docs/                      GLOSSARY, PROMPTS, HOW-IT-WAS-MADE, demo.gif/mp4
└── tools/validate_repo.py     structure + frontmatter + syntax checks
```

## FAQ

**Do I need to know how to code?** No. You talk to the assistant; the skills carry the knowledge. The glossary explains every term.

**Why must I provide a reference video?** Without one, AI motion drifts to generic ease-in/ease-out. The reference gives measurable timing and character. It is used for study only; do not redistribute it.

**Can I use my own animation page instead of the template?** Yes, if it exposes `window.__motion` ([contract](skills/html-to-video/references/contract.md)). The minimal example is 60 lines.

**Is the sound real or recorded?** Synthesised in the page with Web Audio (oscillators, filtered noise, a small synthetic room). No samples, nothing to license.

**Does it work offline?** Yes, after the one-time Chromium download.

## Roadmap

- [ ] Bundled script for Route B (pure-Python renderer, no browser)
- [ ] The template exposes `window.__motion` natively and keeps all timings in one `TL` object
- [ ] More templates: line draw-on, glitch, liquid fill
- [ ] WebM / GIF / transparent export
- [ ] Windows and macOS test reports

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Never commit third-party footage; commit analysis numbers instead.

## Credits and license

Built from the demo logo-animation project: picture and first soundtrack iterated with Claude, sound review and the first video exporter with Gemini. The goo / metaball approach is a well-known SVG technique (blur + alpha threshold). MIT licensed, see [LICENSE](LICENSE).
