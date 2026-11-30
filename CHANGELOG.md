# Changelog

All notable changes to this project are documented here. Format: [Keep a Changelog](https://keepachangelog.com/), versions follow [SemVer](https://semver.org/).

## [0.1.0] - 2026-11-29
### Added
- `logo-reveal` skill: end-to-end workflow (intake, reference analysis, vectorise, motion, picture lock, sound, QA, export) with a working reference template (`reference-reveal.html`).
- `html-to-video` skill: deterministic exporter (`export_mp4.py`) using headless Chromium + ffmpeg; auto-detects the reference template or any page that exposes the `window.__motion` contract.
- `verify_mp4.py`: stream info, loudness (LUFS), true peak, A/V length and blank-frame checks.
- `analyze_reference.py`: turns a reference video into a contact sheet, a motion-energy curve and burst timings (the cue points for sound).
- Docs: beginner glossary (EN/VI), prompt library, "how it was made" write-up, troubleshooting guide.
- Claude Code plugin manifest + marketplace manifest.

### Known gaps
- "Route B" (pure-Python re-implementation of an animation for machines without a browser) is documented in `skills/html-to-video/references/route-b-python-port.md` but no reference script is bundled yet.
