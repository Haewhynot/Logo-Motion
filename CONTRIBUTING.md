# Contributing

Thanks for helping beginners make better logo animations. The most useful contributions:

1. **New reference templates** in `skills/logo-reveal/assets/` (different logo shapes, different motion language). Keep each one a single self-contained HTML file that exposes `window.__motion` (see `skills/html-to-video/references/contract.md`).
2. **Sound recipes** that are derived from the motion (physics / easing), not hand-timed.
3. **Troubleshooting entries**: a symptom, its real cause, and the fix. Real bugs you hit are the best content.
4. **Translations** of `README.md` and `docs/GLOSSARY.md`.

## Ground rules
- **Do not commit third-party videos, frames or logos** you do not own. Commit analysis numbers, not the footage. `.gitignore` already excludes `reference/`.
- A template must be deterministic: no `Date.now()`, no unseeded `Math.random()`, no CSS animations that `render(t)` does not control.
- Scripts must run on Windows, macOS and Linux and print clear errors (a beginner will be the one reading them).
- Run `python tools/validate_repo.py` before opening a pull request.
- Keep each `SKILL.md` under 500 lines; put detail in `references/`.

## Reporting a bug
Use the issue template. Include: OS, Python version, the exact command, and the last 20 lines of output.
