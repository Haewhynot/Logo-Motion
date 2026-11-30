#!/usr/bin/env python3
"""Validate repo structure: SKILL.md frontmatter, referenced files, JSON manifests, Python syntax."""
from __future__ import annotations

import json
import py_compile
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors: list[str] = []
warnings: list[str] = []


def frontmatter(p: Path) -> dict[str, str]:
    txt = p.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", txt, re.S)
    if not m:
        errors.append(f"{p.relative_to(ROOT)}: missing YAML frontmatter")
        return {}
    out: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
if not skills:
    errors.append("no skills/*/SKILL.md found")
for sk in skills:
    d = sk.parent
    fm = frontmatter(sk)
    rel = sk.relative_to(ROOT)
    if fm.get("name") != d.name:
        errors.append(f"{rel}: frontmatter name {fm.get('name')!r} must equal folder name {d.name!r}")
    desc = fm.get("description", "")
    if len(desc) < 80:
        errors.append(f"{rel}: description is too short to trigger reliably ({len(desc)} chars)")
    if len(desc) > 1024:
        warnings.append(f"{rel}: description is {len(desc)} chars; some skill loaders cap it near 1024")
    n_lines = len(sk.read_text(encoding="utf-8").splitlines())
    if n_lines > 500:
        warnings.append(f"{rel}: {n_lines} lines (keep under 500, move detail to references/)")
    body = sk.read_text(encoding="utf-8")
    for ref in set(re.findall(r"`((?:references|scripts|assets)/[\w./-]+)`", body)):
        if not (d / ref).exists():
            errors.append(f"{rel}: references missing file {ref}")

plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
for key in ("name", "owner", "plugins"):
    if key not in market:
        errors.append(f"marketplace.json: missing required field {key}")
names = [p.get("name") for p in market.get("plugins", [])]
if plugin.get("name") not in names:
    errors.append("marketplace.json: plugin entry name must equal plugin.json name")
for p in market.get("plugins", []):
    if "name" not in p or "source" not in p:
        errors.append("marketplace.json: every plugin entry needs name and source")

for py in list(ROOT.glob("skills/*/scripts/*.py")) + list(ROOT.glob("tools/*.py")):
    try:
        py_compile.compile(str(py), doraise=True)
    except py_compile.PyCompileError as e:
        errors.append(f"{py.relative_to(ROOT)}: {e.msg}")

for w in warnings:
    print("WARN ", w)
for e in errors:
    print("ERROR", e)
print(f"{len(skills)} skills checked, {len(errors)} errors, {len(warnings)} warnings")
sys.exit(1 if errors else 0)
