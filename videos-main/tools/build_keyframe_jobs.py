#!/usr/bin/env python3
"""Build keyframe (start-frame) jobs for shots in shots.yaml, for tools/run_jobs.sh (Codex image_gen).

Every prompt is assembled from verbatim blocks (style, cast rules, character gitas, location rules, location
gita) plus the shot's own beat, action, lighting, colour and camera. References, in order (max 5):
  1. the approved Style C location plate for the shot's lighting state / camera angle (the SET)
  2. a second plate when the angle and the lighting come from different plates
  3. one composite CAST reference: one row per character (approved turnaround + expressions sheet)
  4. the Style C anchor, if there is room
  5. LAST: the Thenkalai tiruman diagram whenever an Alvar is in the shot (governs mark shape/placement only)

Usage:
  tools/build_keyframe_jobs.py <film> <tag> <shot-id or scene prefix ...> [--note "director note"] > jobs.txt
  e.g. tools/build_keyframe_jobs.py mudhal-alvars v1 S01 S02 > films/mudhal-alvars/dailies/run-queue-key-v1-s01s02.txt
Outputs: films/<film>/renders/<shot>/<shot>-key-<tag>-codex.png ; prompts/<shot>-key-<tag>.md
EDIT mode (repaint an existing keyframe, changing one thing):
  ... <film> <tag> <shots> --from <src-tag> --end              END frame from the action's "End:" -> <shot>-key-end-<tag>
  ... <film> <tag> <shots> --from <src-tag> --edit "change"    corrected start frame             -> <shot>-key-<tag>
"""
import json
import re
import sys
from pathlib import Path

import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from build_prompt import quoted_block  # noqa: E402

STYLE = ROOT / "style/style-c.md"
ANCHOR = ROOT / "films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png"
DIAGRAM = ROOT / "style/refs/tiruman-thenkalai-diagram.png"
ALVARS = ["poigai-alvar", "bhoothathalvar", "peyalvar"]
LOOK = {"poigai-alvar": "Poigai Alvar (lotus-pink cloth, high topknot, clean-shaven)",
        "bhoothathalvar": "Bhoothathalvar (turmeric-saffron cloth, low bun, short rounded beard)",
        "peyalvar": "Peyalvar (crimson cloth, long loose wavy hair, light stubble)",
        "perumal": "Perumal (four arms, dark rain-cloud blue, crown, on a pink lotus)"}

CAMERA_SETUPS = {
    "M": "MASTER setup: side-on from the camera-side wall, looking at the niche wall; front door at frame LEFT, inner door at frame RIGHT, rafters just above the frame (for the circle, camera at about head height so the centre of the ring stays visible).",
    "P": "PROFILE TWO-SHOT: the master angle at seated height (about 80 cm) on the seated pair.",
    "S": "SIDE SINGLE: from the camera-side wall at seated eye level; the seated Alvar turns three-quarter toward camera.",
    "D": "DOOR DIAGONAL: from the camera-side wall at the inner-door end, angled back toward the front door.",
    "C": "IN-CIRCLE: the camera stands at the CENTRE of the ring looking out at one Alvar, who faces it; eyeline just off the lens.",
    "O": "OVER-THE-SHOULDER across the ring, the foreground shoulder soft and out of focus.",
    "T": "TOP-DOWN: straight down through the cut-away roof; front door at frame LEFT, niche wall at frame TOP.",
    "X": "EXTERIOR DOOR: from the door recess beside the frame, looking back out along the front wall; the arrival at frame left-centre facing screen right toward the shut door at the right edge.",
}
CIRCLE = ("BLOCKING (the circle): a small, tight ring in the middle of the passage, all facing the centre: Bhoothathalvar at the back of the ring "
          "against the niche wall, facing the master camera, the niche just to frame right of his head; Peyalvar on the front-door side (frame "
          "left in the master), turned three-quarter toward the centre; Poigai Alvar on the inner-door side (frame right in the master), turned "
          "three-quarter toward the centre; shoulders almost touching, heads just under the rafters.")


def shot_scene(sid: str) -> int:
    return int(sid[1:3])


def plates(film: Path, s: dict) -> list[Path]:
    loc = s["location"]
    appr = json.loads((film / f"locations/{loc}/approved.json").read_text())["set_plates"]
    P = lambda k: film / f"locations/{loc}" / appr[k]["c"]  # noqa: E731
    if loc.startswith("vision"):
        return [P("vision")]
    if loc == "thirukovalur-storm":
        return [P("establish")]
    if loc == "ashrama-exterior":
        return [P("dawn-after-storm" if "dawn" in (s["lighting"] or "") else "night")]
    # idaikazhi
    light = (s["lighting"] or "dark-storm").split("->")[0].strip()
    m = re.search(r"\(([A-Z])[\s,):]", s["camera"] + ")")
    cam = m.group(1) if m else "M"
    lit = {"one-lamp": "one-lamp", "two-lamps": "two-lamps", "presence": "presence", "darshan": "darshan"}.get(light)
    if cam == "X":
        return [film / "locations/ashrama-exterior" / json.loads((film / "locations/ashrama-exterior/approved.json").read_text())["set_plates"]["night"]["c"]]
    angle = {"T": "angle-topdown-dark", "D": "angle-frontdoor-dark", "P": "angle-seated-dark", "S": "angle-seated-dark"}.get(cam)
    if cam == "C":
        who = [c for c in s["characters"] if c in ALVARS]
        angle = {"peyalvar": "angle-frontdoor-dark", "poigai-alvar": "angle-innerdoor-dark"}.get(who[0] if who else "", None)
    empty = not s["characters"]
    master = P(lit) if lit else P("dark-storm")  # director 2026-11-17: the room is near-black before the presence
    if angle and lit:
        return [P(angle), master]
    if angle:
        return [P(angle)]
    return [master]


def cast_composite(film: Path, chars: list[str]) -> Path:
    out = film / "renders/_refs" / f"cast-{'+'.join(chars)}-c.png"
    if out.exists():
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for c in chars:
        sheets = json.loads((film / f"characters/{c}/approved.json").read_text())["final_sheets"]["c"]
        ims = [Image.open(film / f"characters/{c}" / p).convert("RGB").resize((768, 512)) for p in sheets]
        row = Image.new("RGB", (1536, 512), (245, 235, 215))
        for k, im in enumerate(ims):
            row.paste(im, (k * 768, 0))
        rows.append(row)
    comp = Image.new("RGB", (1536, 512 * len(rows) + 8 * (len(rows) - 1)), (40, 30, 25))
    for k, r in enumerate(rows):
        comp.paste(r, (0, k * 520))
    comp.save(out)
    return out


def build(film_slug: str, tag: str, sel: list[str], note: str = "") -> None:
    film = ROOT / "films" / film_slug
    shots = yaml.safe_load((film / "shots.yaml").read_text())["shots"]
    shots = [s for s in shots if any(s["id"] == x or s["id"].startswith(x + "-") or s["id"].startswith(x) for x in sel)]
    style = quoted_block(STYLE)
    cast_rules = quoted_block(film / "characters/_cast-rules.md")
    loc_rules = quoted_block(film / "locations/_location-rules.md")
    for s in shots:
        if s.get("status") == "locked":
            print(f"# {s['id']} is locked, skipped", file=sys.stderr)
            continue
        chars = [c for c in (s.get("characters") or []) if c in ALVARS + ["perumal"]]
        has_alvar = any(c in ALVARS for c in chars)
        sc = shot_scene(s["id"])
        parts = [f"STYLE: {style}"]
        if has_alvar:
            parts.append(f"CAST RULES: {cast_rules}")
        for c in chars:
            parts.append(f"CHARACTER: {quoted_block(film / f'characters/{c}/gita.md')}")
        parts.append(f"LOCATION RULES: {loc_rules}")
        loc_gita = film / "locations" / s["location"] / "gita.md"
        parts.append(f"LOCATION: {quoted_block(loc_gita)}")
        scene = [f"(shot {s['id']}, the FIRST frame of the shot) {s['beat']}.", f"Action: {s['action']}",
                 "Paint the opening moment of this action (if the action names a Start, paint the Start)."]
        if s.get("lighting"):
            scene.append(f"Lighting state: {s['lighting']}. Colour: {s.get('colour', '')}.")
        close = "ECU" in s["camera"] or "choker" in s["camera"].lower()
        if close:
            scene.append("TIGHT CLOSE-UP: only the face fills the frame, exactly as framed in the action; the eyes large and expressive; no room, "
                         "body, hands or other people visible; the background is a soft near-black wash. Paint the eyes, lids, lashes and brows "
                         "with the same simple brush-ink line and flat watercolour washes as the approved character sheets: lashes as single "
                         "ink strokes, never individually drawn hairs; skin in flat washes, never pores or photographic detail.")
        if s["location"] == "idaikazhi" and len([c for c in chars if c in ALVARS]) == 3 and (sc >= 5 or s["id"] >= "S04-050"):
            scene.append(CIRCLE)
        if s["location"] in ("thirukovalur-storm", "ashrama-exterior") and sc <= 5:
            scene.append("Every lamp in the ashrama has gone out: the hut is completely DARK, with no warm light, glowing doorway or window; "
                         "only cold lightning catches its thatch and walls.")
        if s["location"] == "idaikazhi" and (s.get("lighting") or "").startswith("dark-storm") and close:
            # director 2026-11-17 (eye close-ups): dark before the Lord; a hard light band across the eyes read as a white patch
            scene.append("It is DARK: night in a pitch-dark hut before any divine light. The face falls mostly into near-black indigo and violet "
                         "shadow; only a dim, soft edge of cold blue storm light from one side touches the brow, the white namam, the rims of the "
                         "lids and the wet eyes, so the eyes and the namam are the brightest things in the frame and still clearly readable. No "
                         "warm lit skin, no gold, no band, stripe or patch of pale light across the face.")
        elif s["location"] == "idaikazhi" and (s.get("lighting") or "").startswith("dark-storm"):
            scene.append("The ROOM is very DARK: walls, rafters, niche, floor and doors fall into near-black indigo and violet washes, barely "
                         "readable; no warm light on any wall. The saints stay readable, lit by cold blue storm light from the front door as "
                         "hard-edged pale-blue light shapes on faces, shoulders and marks, with a faint dim fill.")
        if s["location"] == "idaikazhi" and s["id"] < "S06-040":
            scene.append("The small clay lamp in the niche is UNLIT: no flame and no glow in or around the niche (it kindles by itself only later).")
        if s["location"] == "idaikazhi" and "perumal" not in chars and "S05-030" <= s["id"] < "S08-030" and len([c for c in chars if c in ALVARS]) >= 2:
            scene.append("The golden presence is formless light in the EMPTY AIR at the centre of the ring; it never sits on, in front of or behind "
                         "any body, chest or mark. If the centre would overlap a body from this camera, keep the source just out of frame and "
                         "show only its warm light on their faces.")
        if has_alvar and sc <= 5:
            scene.append("Wet look: soaked hair and rain beads on skin.")
        elif has_alvar and 6 <= sc:
            scene.append("Dry hair and skin (the warmth has dried them).")
        if "anjali" in s["action"].lower():   # director 2026-11-17: palms fully touching
            scene.append("Whenever hands are joined in anjali, both palms press flat and fully together from the heel of the hand to the fingertips, fingers aligned and pointing upward: no gap between the palms, never a peak or tent shape.")
        if "title" in s["action"].lower():
            scene.append("Paint a CLEAN image with NO title or lettering: the title card is added later in the edit.")
        if "perumal" not in chars:
            scene.append("No deity, no divine figure, face or silhouette anywhere" + ("; any divine presence is formless light only." if 5 <= sc <= 8 else "."))
        else:
            scene.append("Perumal stands in the centre of the ring, frontal to the camera (Periya Piratti on His right chest = viewer's left).")
        m = re.search(r"\(([A-Z])[\s,):]", s["camera"] + ")")
        setup = CAMERA_SETUPS.get(m.group(1), "") if (m and s["location"] == "idaikazhi") else ""
        if note:
            scene.append(f"DIRECTOR NOTE (overrides anything above): {note}")
        parts.append("SCENE: " + " ".join(scene))
        parts.append(f"COMPOSITION: {s['camera']}. {setup} Horizontal 16:9. Characters lean and softly modelled.")
        refs = plates(film, s)
        texts = []
        face = film / f"characters/{chars[0]}/sheet/style-c/{chars[0]}-element-face-c1.png" if (close and len(chars) == 1) else None
        if face and face.exists():
            # close-up of one character: the approved face crop leads; the set plate only gives the room's darkness
            refs = [face, refs[-1]]
            texts.append(f"Image 1 is the APPROVED FACE of {LOOK[chars[0]]}: paint this exact man (face shape, brows, eyes, nose, hairline, hair, "
                         "beard or clean-shaven lip, namam), but in this shot's darkness, not in the warm light of the sheet.")
            texts.append("Image 2 is the SET in this shot's lighting state: take only the darkness and colour of the room from it.")
        else:
            texts.append(f"Image 1 is the approved SET plate in the film's style (layout, architecture, lighting, technique).")
            if len(refs) == 2:
                texts.append("Image 2 is the same set in this shot's LIGHTING state: take the light from it and the camera angle from image 1.")
        if chars:
            refs.append(cast_composite(film, chars))
            rows = "; ".join(f"row {k + 1}: {LOOK[c]}" for k, c in enumerate(chars))
            texts.append(f"Image {len(refs)} is the CAST REFERENCE, one row per character (turnaround and expressions): {rows}. "
                         "Match each character exactly (face, hair, build, costume, malas, marks); do not copy the sheet layout.")
        if len(refs) < (4 if has_alvar else 5):
            refs.append(ANCHOR)
            texts.append(f"Image {len(refs)} is the STYLE ANCHOR: match only its ink-and-watercolour technique.")
        if has_alvar:
            refs.append(DIAGRAM)
            texts.append(f"Image {len(refs)} (the last) is the TIRUMAN DIAGRAM: it governs the shape and placement of the white clay marks ONLY; "
                         "marks are painted in the same light and technique as the skin.")
        parts.append("REFERENCE IMAGES: " + " ".join(texts))
        avoid = ["defined pectorals, six-pack abs or bodybuilder physiques", "glossy or waxy skin", "airbrushed gradients", "bloom haze",
                 "a spacious room or a high ceiling" if s["location"] == "idaikazhi" else "modern objects",
                 "earrings or metal jewellery on the Alvars" if has_alvar else "people unless named",
                 "hollow U-shaped neck marks, marks on the back of the arm" if has_alvar else "",
                 "extra people", "any text, lettering or captions", "photorealism", "3D render", "anime"]
        parts.append("AVOID: " + ", ".join(a for a in avoid if a) + ".")
        prompt = "\n\n".join(parts) + "\n"
        pf = film / f"prompts/{s['id']}-key-{tag}.md"
        if pf.exists():
            sys.exit(f"refusing to overwrite {pf} (prompts are never edited after sending); use a new tag")
        pf.write_text(prompt)
        out = film / f"renders/{s['id']}/{s['id']}-key-{tag}-codex.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        print(" ".join(str(x) for x in [pf, out, *refs]))


def build_edit(film_slug: str, tag: str, sel: list[str], src_tag: str, change: str = "", end: bool = False) -> None:
    """EDIT mode: repaint an existing keyframe of the shot, changing only one thing.
    --end: paint the shot's END frame from its start (change = the text after 'End:' in the action, unless given).
    --edit "change": a corrected start frame (output <id>-key-<tag>)."""
    film = ROOT / "films" / film_slug
    shots = yaml.safe_load((film / "shots.yaml").read_text())["shots"]
    shots = [s for s in shots if any(s["id"] == x or s["id"].startswith(x) for x in sel)]
    style = quoted_block(STYLE)
    cast_rules = quoted_block(film / "characters/_cast-rules.md")
    for s in shots:
        if s.get("status") == "locked":
            print(f"# {s['id']} is locked, skipped", file=sys.stderr)
            continue
        # --from takes a tag of this shot's own keyframes, or a path (relative to the film) to another approved frame
        src = film / src_tag if src_tag.endswith(".png") else film / f"renders/{s['id']}/{s['id']}-key-{src_tag}-codex.png"
        if not src.exists():
            print(f"# note: {src.name} does not exist yet (run its job first)", file=sys.stderr)
        what = change
        if end and not what:
            m = re.search(r"End(?: \([^)]*\))?:\s*(.+)$", s["action"])
            if not m:
                sys.exit(f"{s['id']}: no 'End:' in the action; pass the change with --edit")
            what = m.group(1)
        chars = [c for c in (s.get("characters") or []) if c in ALVARS + ["perumal"]]
        has_alvar = any(c in ALVARS for c in chars)
        parts = [f"STYLE: {style}"]
        if has_alvar:
            parts.append(f"CAST RULES: {cast_rules}")
        for c in chars:
            parts.append(f"CHARACTER: {quoted_block(film / f'characters/{c}/gita.md')}")
        kind = "the END frame of the shot" if end else "a corrected keyframe"
        scene = [f"TASK: EDIT of image 1, the keyframe of shot {s['id']} ({s['beat']}). Paint {kind}. Keep EXACTLY from image 1: the camera, "
                 "framing and composition, the set, every character's identity, face shape, hair, costume, malas and every white clay mark, "
                 "the direction of the light and the ink-and-watercolour technique.",
                 f"Change ONLY this: {what}"]
        if "perumal" not in chars:
            scene.append("No deity, no divine figure, face or silhouette anywhere; any divine presence is formless light only.")
        parts.append("SCENE: " + " ".join(scene))
        parts.append("COMPOSITION: Same camera and framing as image 1. Horizontal 16:9.")
        refs = [src]
        texts = ["Image 1 is the shot's keyframe to edit."]
        if chars:
            refs.append(cast_composite(film, chars))
            rows = "; ".join(f"row {k + 1}: {LOOK[c]}" for k, c in enumerate(chars))
            texts.append(f"Image 2 is the CAST REFERENCE, one row per character: {rows}. Keep each character exactly as there.")
        # No style anchor in EDIT mode: image 1 already carries the style, and the anchor's people leak into
        # empty inserts (S06-040 v2 copied the anchor's three saints into a niche close-up).
        if has_alvar:
            refs.append(DIAGRAM)
            texts.append(f"Image {len(refs)} (the last) is the TIRUMAN DIAGRAM: it governs the shape and placement of the white clay marks ONLY.")
        parts.append("REFERENCE IMAGES: " + " ".join(texts))
        avoid = ["changing anything not named above", "defined pectorals, six-pack abs or bodybuilder physiques", "glossy or waxy skin",
                 "airbrushed gradients", "bloom haze", "earrings or metal jewellery on the Alvars" if has_alvar else "",
                 "hollow U-shaped neck marks, marks on the back of the arm" if has_alvar else "",
                 "extra people", "any text, lettering or captions", "photorealism", "3D render", "anime"]
        parts.append("AVOID: " + ", ".join(a for a in avoid if a) + ".")
        name = f"{s['id']}-key-end-{tag}" if end else f"{s['id']}-key-{tag}"
        pf = film / f"prompts/{name}.md"
        if pf.exists():
            sys.exit(f"refusing to overwrite {pf} (prompts are never edited after sending); use a new tag")
        pf.write_text("\n\n".join(parts) + "\n")
        out = film / f"renders/{s['id']}/{name}-codex.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        print(" ".join(str(x) for x in [pf, out, *refs]))


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    args = sys.argv[1:]
    opts = {}
    for flag, has_val in (("--note", True), ("--from", True), ("--edit", True), ("--end", False)):
        if flag in args:
            i = args.index(flag)
            opts[flag] = args[i + 1] if has_val else True
            del args[i:i + (2 if has_val else 1)]
    if "--from" in opts:
        build_edit(args[0], args[1], args[2:], opts["--from"], opts.get("--edit", ""), opts.get("--end", False))
    else:
        build(args[0], args[1], args[2:], opts.get("--note", ""))
