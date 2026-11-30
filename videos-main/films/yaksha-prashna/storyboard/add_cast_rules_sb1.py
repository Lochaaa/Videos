#!/usr/bin/env python3
"""Add the film's CAST RULES block (verbatim, from characters/_cast-rules.md) to the storyboard keyframe prompts
(prompts/*-key-sb1.md) of every shot that shows a Pandava, and extend AVOID. tools/build_storyboard_keyframes.py
does not paste cast rules; this film needs them (the fallen brothers' pose, no sectarian marks).
Run once, right after the build and BEFORE any prompt is sent (sent prompts are never edited). Idempotent.
"""
import re
import sys
from pathlib import Path

import yaml

FILM = Path(__file__).resolve().parent.parent
ROOT = FILM.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from build_prompt import quoted_block  # noqa: E402

PANDAVAS = {"yudhishthira", "bhima", "arjuna", "nakula", "sahadeva"}
RULES = quoted_block(FILM / "characters/_cast-rules.md")
AVOID_ADD = ("; any wound, blood, bruise, foam, grey or blue skin, or pain on the fallen brothers; sectarian forehead marks "
             "(namam, tripundra, lines); crowns or royal jewellery on the Pandavas; more than five Pandava brothers")
n = 0
for s in yaml.safe_load((FILM / "shots.yaml").read_text())["shots"]:
    ids = {re.match(r"\s*([a-z0-9-]+)", str(c)).group(1) for c in s.get("characters") or []}
    p = FILM / "prompts" / f"{s['id']}-key-sb1.md"
    if not (ids & PANDAVAS) or not p.exists():
        continue
    t = p.read_text()
    if "\n\nCAST RULES: " in t:
        continue
    t = t.replace("\n\nCHARACTER (", f"\n\nCAST RULES: {RULES}\n\nCHARACTER (", 1)
    t = re.sub(r"(\n\nAVOID: [^\n]*)", lambda m: m.group(1).rstrip(". ") + AVOID_ADD + ".", t, count=1)
    if ids & {"bhima", "arjuna", "yudhishthira", "nakula", "sahadeva"}:   # director notes 2026-11-29/30: warrior builds; the generic lean-body AVOID would fight their gitas
        t = t.replace("defined pectorals, six-pack abs or bodybuilder physiques",
                      "exaggerated bodybuilder physiques, bulging veins or shredded six-pack abs (Bhima powerfully built; Arjuna, Yudhishthira, Nakula and Sahadeva fit, lightly toned warriors)")
    p.write_text(t)
    n += 1
print(f"cast rules added to {n} prompts")
