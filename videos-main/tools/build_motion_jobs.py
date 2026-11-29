#!/usr/bin/env python3
"""Build image-to-video (motion) prompts and a manifest for keyframe_ok shots (Seedance / Wan 3.0 on Higgsfield).

Each prompt = the Style C motion line + the camera instruction + the shot's action (Start/End turned into
"It begins"/"It ends") + the film's motion rules (identity and marks held, dark room, unlit lamp, formless
presence, no morphing). Start frame = keyframe.approved; end frame = keyframe.end when present.

Usage: tools/build_motion_jobs.py <film> <tag> <shot-id or scene prefix ...> [--skip ID,ID]
Writes prompts/<shot>-motion-<tag>.md (refuses to overwrite) and prints a JSON manifest:
  [{id, start, end, duration, gen_duration, prompt_file, prompt}]
"""
import json
import math
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ALVARS = {"poigai-alvar", "bhoothathalvar", "peyalvar"}
STYLE = ("Hand-drawn 2D animated feature shot painted in ink and watercolour: brush-ink outlines that thicken and thin, flat "
         "transparent watercolour washes, hard-edged light and shadow shapes; paper grain and the painted paper edges of the frame "
         "stay exactly as painted.")
MOVES = ("push-in", "push in", "pull-back", "pull back", "pull-out", "pull out", "crane", "pan", "truck", "follow", "rising", "tilt", "dolly")


def camera_line(cam: str) -> str:
    c = cam.lower()
    if any(m in c for m in MOVES) and "locked" not in c:
        move = re.sub(r"\s*\([^)]*\)", "", cam).split(",")
        move = ", ".join(x.strip() for x in move if any(m in x.lower() for m in MOVES))
        if not move:   # the move is only inside the setup note, e.g. "static (P rising to M height)"
            if "rising" in c:
                return ("Camera: rises slowly with them, from seated height to standing head height, keeping them in frame; "
                        "no other camera movement, no shake, no zoom pulsing.")
            move = cam
        return f"Camera: {move} only, slow and steady; no other camera movement, no shake, no zoom pulsing."
    return "LOCKED CAMERA, no camera movement at all."


def action_text(a: str) -> str:
    a = re.sub(r"\bStart:\s*", "It begins: ", a)
    a = re.sub(r"\bEnd(?: \([^)]*\))?:\s*", "It ends: ", a)
    return a


def build(film_slug: str, tag: str, sel: list[str], skip: set[str]) -> list[dict]:
    film = ROOT / "films" / film_slug
    shots = yaml.safe_load((film / "shots.yaml").read_text())["shots"]
    out = []
    for s in shots:
        if not any(s["id"] == x or s["id"].startswith(x) for x in sel) or s["id"] in skip:
            continue
        if s.get("status") not in ("keyframe_ok", "motion_ok"):
            print(f"# {s['id']}: status {s.get('status')}, skipped (motion needs an approved keyframe)", file=sys.stderr)
            continue
        kf = s["keyframe"]
        chars = set(s.get("characters") or [])
        loc, light = s["location"], (s.get("lighting") or "")
        sc = int(s["id"][1:3])
        parts = [STYLE + " " + camera_line(s["camera"]), action_text(s["action"])]
        speakers = [d for d in (s.get("dialogue") or []) if d.get("on_screen") and d.get("speaker") in ALVARS]
        if speakers:
            parts.append("He speaks his line softly: the lips move gently and simply, a few small mouth shapes, no exaggerated jaw motion.")
        rules = ["Minimal, deliberate, economical acting with held poses; motion is simple and readable, like hand-drawn animation."]
        if chars & ALVARS:
            rules.append("Every saint keeps exactly the same face, outline, hair, build, costume, malas and white clay tiruman marks "
                         "throughout; the marks stay fixed on the skin and never slide, fade or change shape. The forehead namam is "
                         "always the vertical white squared U with the red line in its centre and the short stem onto the nose, even in a "
                         "lightning flash; it never turns into horizontal lines.")
            # director 2026-11-17 (wave-1 reel): calm, divine faces; heads level; Bhoothathalvar a simple smile, never a grin
            rules.append("Faces stay calm and serene; heads stay level, chins never lifted or tipped back.")
            # director 2026-11-18 (cut v016 0:50): the poonal flipped to the right shoulder and the arm marks multiplied
            rules.append("The thin white sacred thread stays over his LEFT shoulder, running diagonally across the chest to the RIGHT side "
                         "of the waist, for the whole shot; it never moves to the right shoulder. Each upper arm keeps exactly ONE broad, "
                         "solid white patch on the outer side of the arm: marks never multiply, split into stripes or bars, or turn into "
                         "U shapes, and no new marks appear as he moves.")
            if "bhoothathalvar" in chars:
                rules.append("Bhoothathalvar keeps a simple, gentle smile, lips closed or barely parted: never a wide open grin or laugh.")
            # director 2026-11-18 (cut v001): talking Alvars moved their lips all at once; one speaks, the other(s) listen, then reply
            if len(chars & ALVARS) >= 2:
                rules.append("Only one person speaks at a time: whoever is not speaking keeps the lips closed and still while listening; "
                             "never two mouths moving at once.")
        if loc == "idaikazhi" and light.startswith("dark-storm"):
            rules.append("The room stays very DARK: near-black indigo walls; only cold blue storm light from the front door, no warm light.")
        # director 2026-11-17: the light builds gradually to Perumal; a shot never brightens past its step of the ramp
        if loc == "idaikazhi" and light and "->" not in light and not light.startswith("dark-storm"):
            rules.append("The light level and colour stay exactly as in the first frame for the whole shot: nothing brightens, flares or "
                         "spreads; shadows stay where they are.")
        if loc == "idaikazhi" and "->" in light:
            rules.append("The light changes only as described, gradually, from the first frame's level to the last frame's level.")
        if loc in ("thirukovalur-storm", "ashrama-exterior") and sc <= 5:
            rules.append("Storm: rain falls and lightning flickers; every lamp in the hut stays dark.")
        if loc == "idaikazhi" and s["id"] < "S06-040":
            rules.append("The small clay lamp in the niche stays unlit.")
        if "perumal" not in chars and 5 <= sc <= 8:
            rules.append("Any divine presence is formless light in empty air only: no figure, face, hands or silhouette ever appears in it, "
                         "and the light never starts on, inside or behind a body.")
        if "perumal" in chars:
            rules.append("Perumal stays frontal, serene and still, His four arms, chakra, conch, namam, Periya Piratti on His right chest "
                         "(viewer's left) and the Kaustubha unchanged; only a gentle breath, a soft blink and the light around Him move.")
        # Thirumangai Alvar film (director decisions 2026-11-20..22): look A (Kaliyan) wears no marks; A2/B wear the Thenkalai
        # tiruman; he never wears a sacred thread; the horse walks with a correct four-legged gait
        tm = {c.split(":", 1)[1].split()[0] for c in chars if c.startswith("thirumangai-alvar:")}
        if tm & {"A", "D"}:
            # 2026-11-23 (S02-330 take-01): naming the mark ("NO tiruman") primed Wan to paint one; describe bare skin instead
            rules.append("His forehead is plain, bare dark skin for the whole shot, exactly as in the first frame: nothing is ever "
                         "painted or drawn on his forehead, face, chest or arms.")
        if tm & {"A2", "B"}:
            rules.append("His white clay tiruman marks stay fixed on the skin and never slide, fade, multiply or change shape; the forehead "
                         "namam is always the vertical white squared U with the red line in its centre and the short stem onto the nose. "
                         "He wears no sacred thread.")
        if tm - {"C"}:   # not for the baby (look C)
            rules.append("He keeps exactly the same face, dark skin, hair, build and costume as in the first frame.")
        if any(c.startswith("adal-ma") for c in chars):
            rules.append("The horse always has exactly four legs moving in a correct, natural gait; its white coat, mane and tack stay as in the first frame.")
        if "anjali" in s["action"].lower():   # director 2026-11-17: palms fully touching
            rules.append("Whenever hands are joined in anjali, both palms press flat and fully together from the heel of the hand to the fingertips, fingers aligned and pointing upward: no gap between the palms, never a peak or tent shape.")
        rules.append("Bodies stay lean and soft: no defined pectorals, six-pack abs or bodybuilder muscles ever appear.")   # CLAUDE.md lean-body guard
        rules.append("No morphing, no smooth floaty motion, no new people, no text or lettering.")
        parts.append(" ".join(rules))
        prompt = "\n\n".join(parts) + "\n"
        pf = film / f"prompts/{s['id']}-motion-{tag}.md"
        if pf.exists():
            sys.exit(f"refusing to overwrite {pf}; use a new tag")
        pf.write_text(prompt)
        out.append({"id": s["id"], "start": kf["approved"], "end": kf.get("end"), "duration": s["duration_s"],
                    "gen_duration": max(4, math.ceil(s["duration_s"])), "prompt_file": str(pf.relative_to(film)), "prompt": prompt})
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    skip = set()
    if "--skip" in args:
        i = args.index("--skip"); skip = set(args[i + 1].split(",")); del args[i:i + 2]
    if len(args) < 3:
        sys.exit(__doc__)
    print(json.dumps(build(args[0], args[1], args[2:], skip), indent=1))
