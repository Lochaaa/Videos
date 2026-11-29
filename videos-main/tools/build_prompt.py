#!/usr/bin/env python3
"""Assemble an image prompt from locked text blocks, verbatim.

Pulls the quoted ("> ") block under the first "## ... block" heading of the
style guide and of each character gita, so prompts never paraphrase them.
A gita with several looks: pass --char path/gita.md::A2 to take the block headed "## ... block A2: ...".

Usage:
  tools/build_prompt.py --style style/style-a-folk-storybook.md \
      --char films/mudhal-alvars/characters/poigai-alvar/gita.md \
      --scene "..." --composition "..." \
      --refs "Image 1: style reference only ..." \
      --avoid "..." > prompt.md
"""
import argparse
import re
import sys
from pathlib import Path


def quoted_block(path: Path, label: str | None = None) -> str:
    """The quoted block under the first '## ... block' heading, or, with label (e.g. 'A2'), under the heading
    '## ... block <label>: ...' (gitas with several looks, e.g. thirumangai-alvar A / A2 / B).
    A path written 'gita.md::A2' selects the block the same way."""
    path = Path(path)
    if label is None and "::" in str(path):
        path, label = Path(str(path).split("::")[0]), str(path).split("::")[1]
    text = path.read_text(encoding="utf-8")
    if label:
        pat = r"^## [^\n]*block " + re.escape(label) + r"\b[^\n]*\n(.*?)(?=^## |\Z)"
    else:
        pat = r"^## [^\n]*block[^\n]*\n(.*?)(?=^## |\Z)"
    m = re.search(pat, text, re.S | re.M | re.I)
    if not m:
        sys.exit(f"no '## ... block{' ' + label if label else ''}' section in {path}")
    lines = [l[2:] if l.startswith("> ") else l[1:] for l in m.group(1).splitlines() if l.startswith(">")]
    block = " ".join(l.strip() for l in lines).strip()
    if not block:
        sys.exit(f"empty block in {path}")
    return block


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", required=True)
    ap.add_argument("--cast", default="", help="shared cast-rules file (block pasted after STYLE)")
    ap.add_argument("--char", action="append", default=[])
    ap.add_argument("--scene", required=True)
    ap.add_argument("--composition", default="")
    ap.add_argument("--refs", default="")
    ap.add_argument("--avoid", default="")
    a = ap.parse_args()

    parts = [f"STYLE: {quoted_block(Path(a.style))}"]
    if a.cast:
        parts.append(f"CAST RULES: {quoted_block(Path(a.cast))}")
    for c in a.char:
        parts.append(f"CHARACTER: {quoted_block(Path(c))}")
    parts.append(f"SCENE: {a.scene}")
    if a.composition:
        parts.append(f"COMPOSITION: {a.composition}")
    if a.refs:
        parts.append(f"REFERENCE IMAGES: {a.refs}")
    if a.avoid:
        parts.append(f"AVOID: {a.avoid}")
    print("\n\n".join(parts))


if __name__ == "__main__":
    main()
