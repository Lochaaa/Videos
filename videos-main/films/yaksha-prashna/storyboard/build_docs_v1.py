#!/usr/bin/env python3
"""Write the documents that follow from shots.yaml and the narration scripts (storyboard v1). Never overwrites.

  films/yaksha-prashna/script.md                   v2 screenplay (beat sheet + scenes; every line with its id)
  films/yaksha-prashna/scripts/script-v1-ta.md      Tamil recording script (id, shot, plays at, speaker, text, est, room)
  films/yaksha-prashna/scripts/script-v1-en.md      English recording script
  films/yaksha-prashna/dailies/storyboard-v1.md     storyboard review page: every shot with all its fields
Run: python3 films/yaksha-prashna/storyboard/build_docs_v1.py
"""
import json
import sys
from pathlib import Path

import yaml

FILM = Path(__file__).resolve().parent.parent
ROOT = FILM.parent.parent
SCENES = {
    "S01": "The Pandavas in the forest", "S02": "The mysterious deer and the search for water",
    "S03": "The brothers discover the enchanted lake", "S04": "The mysterious voice warns them",
    "S05": "The brothers fall dead after drinking", "S06": "Yudhishthira arrives at the lake",
    "S07": "The Yaksha's questions", "S08": "Yudhishthira's extraordinary answers, and the choice",
    "S09": "The Yaksha reveals his divine identity", "S10": "Restoration of the brothers and the conclusion",
}
SPEAKER = {"narrator": "NARRATOR", "yudhishthira": "YUDHISHTHIRA", "bhima": "BHIMA", "arjuna": "ARJUNA", "nakula": "NAKULA",
           "sahadeva": "SAHADEVA", "arani-brahmin": "BRAHMIN", "yaksha": "YAKSHA (voice)", "dharma-deva": "DHARMA DEVA"}


def tc(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:04.1f}"


def main():
    outs = [FILM / "script.md", FILM / "scripts/script-v1-ta.md", FILM / "scripts/script-v1-en.md", FILM / "dailies/storyboard-v1.md"]
    if any(o.exists() for o in outs):
        sys.exit("refusing to overwrite: " + ", ".join(str(o.relative_to(ROOT)) for o in outs if o.exists()))
    sy = yaml.safe_load((FILM / "shots.yaml").read_text())
    shots = sy["shots"]
    lines = {lang: {r["id"]: r for r in json.loads((FILM / f"scripts/narration-{lang}.json").read_text())} for lang in ("ta", "en")}
    start, t = {}, 0.0
    for s in shots:
        start[s["id"]] = t
        t += s["duration_s"]
    total = t
    scene_span = {}
    for s in shots:
        a, b = scene_span.get(s["scene"], (start[s["id"]], 0))
        scene_span[s["scene"]] = (a, start[s["id"]] + s["duration_s"])

    # ---------------- script.md v2 ----------------
    md = [
        "# Yaksha Prashna: Script", "",
        "Status: **v2: the director's decisions of 2026-11-29 applied; for review, not approved.** The story draft v1 is kept as "
        "`script-draft-v1.md`. Changes from v1, all on the director's answers of 2026-11-29: Style C; option (b), so the "
        "friends and gain/happiness questions and the third boon are cut; the four brothers **die** (narration: \"fell dead\", "
        "\"lay dead\"; image: peaceful, unhurt); the Yaksha, the crane's voice, the deer and Dharma Deva are one being, with no Yama "
        "imagery; characters in the shared library; the conduct question **softened** (\"what makes a person truly noble: birth, "
        "learning or conduct?\", no caste word); title **Yaksha Prashna**.",
        f"Running time: **{tc(total)}** ({len(shots)} shots), timed so that both the **Tamil** and the **English** reads fit at natural speed (hard rule 11). "
        "The source of every line and shot is `storyboard/build_storyboard_v1.py`; the lines live in `scripts/narration-ta.json` and "
        "`scripts/narration-en.json` (same ids), the shots in `shots.yaml`.",
        "Speaker ids: `narrator`, `yudhishthira`, `bhima`, `nakula`, `arani-brahmin`, `yaksha` (the voice, the crane and the Yaksha are "
        "one voice), `dharma-deva` (the Yaksha's voice, warmer: director 2026-11-29). Sources and open flags: `research/source-notes.md`. Respect rules: `gita.md`.",
        "", "## Logline", "",
        "Thirsty and lost in the forest of exile, four mighty Pandava brothers drink from a forbidden lake and fall dead. Only the eldest, "
        "Yudhishthira, stops to listen. A mysterious being asks him the questions of life and death, then offers a choice that tests "
        "whether his wisdom is real.",
        "", "## Beat sheet", "", "| Scene | | Time | Shots |", "|---|---|---|---|",
    ]
    for sc, name in SCENES.items():
        a, b = scene_span[sc]
        md.append(f"| {int(sc[1:])} | {name} | {tc(a)}–{tc(b)} | {sum(1 for s in shots if s['scene'] == sc)} |")
    md += ["", "---", "", "## Script", ""]
    for sc, name in SCENES.items():
        a, b = scene_span[sc]
        md += [f"### Scene {int(sc[1:])}: {name} ({tc(a)}–{tc(b)})", ""]
        for s in (x for x in shots if x["scene"] == sc):
            md.append(f"**{s['id']}** ({s['duration_s']} s, {s['location']}, {s['lighting']}). {s['action']}")
            md.append("")
            for i in s["narration_ids"]:
                e, ta = lines["en"][i], lines["ta"][i]
                md.append(f"> **{e['speaker']}** `{i}`: {e['text']}  ")
                md.append(f"> {ta['text']}")
                md.append("")
    (FILM / "script.md").write_text("\n".join(md).rstrip() + "\n")

    # ---------------- recording scripts ----------------
    for lang, title in (("ta", "Tamil"), ("en", "English")):
        out = [f"# Yaksha Prashna: {title} recording script v1", "",
               "Status: **draft for the director** (2026-11-29). One row per line. *Plays at* is the start of its shot on the "
               "storyboard timeline; *room* is the shot's length. Read at natural speed: never speed a line up (hard rule 11); if a "
               "read runs long, the following lines are staggered into quieter shots.",
               "Voices: narrator (an epic documentary voice); Yudhishthira (calm, warm, mature); the Yaksha (deep, slow, from everywhere; "
               "a little reverb); Dharma Deva (the Yaksha's voice, warmer); Bhima, Nakula and the Brahmin (short lines).", ""]
        for sc, name in SCENES.items():
            out += [f"## Scene {int(sc[1:])}: {name}", "", "| id | shot | plays at | speaker | text | est | room |", "|---|---|---|---|---|---|---|"]
            for s in (x for x in shots if x["scene"] == sc):
                for i in s["narration_ids"]:
                    r = lines[lang][i]
                    out.append(f"| {i} | {s['id']} | {tc(start[s['id']])} | {r['speaker']} | {r['text']} | {r['est_s']} | {s['duration_s']} |")
            out.append("")
        (FILM / f"scripts/script-v1-{lang}.md").write_text("\n".join(out))

    # ---------------- storyboard review page ----------------
    sb = ["# Yaksha Prashna: Storyboard v1 (text)", "",
          f"Status: **draft for the director** (2026-11-29). {len(shots)} shots, {tc(total)}, Style C, 16:9, 24 fps. Every shot is "
          "`status: draft`: no keyframe or motion has been generated, nothing approved. Keyframe prompts: `prompts/<shot>-key-sb1.md` "
          "(built, not sent). Jobs list for later: `storyboard/keyframe-jobs-sb1.txt` (Codex, free; run only on the director's go).", "",
          "Colour script and lighting ramp: `gita.md` (Style section). Lake layout: `locations/enchanted-lake/gita.md`.", ""]
    for sc, name in SCENES.items():
        a, b = scene_span[sc]
        sb += [f"## Scene {int(sc[1:])}: {name} ({tc(a)}–{tc(b)})", ""]
        for s in (x for x in shots if x["scene"] == sc):
            chars = ", ".join(s["characters"]) or "(none)"
            sb += [f"### {s['id']}: {s['beat']}", "",
                   "| field | |", "|---|---|",
                   f"| Shot / scene | {s['id']} / {s['scene']} |",
                   f"| Duration | {s['duration_s']} s (plays at {tc(start[s['id']])}; the longer read (Tamil or English) needs {s['read_need_s']} s) |",
                   f"| Characters | {chars} |",
                   f"| Location | {s['location']} |",
                   f"| Camera angle | {s['camera_angle']}, {s['camera'].split(', ')[-2] if s['camera'].count(', ') >= 2 else ''} |",
                   f"| Camera movement | {s['camera_move']} |",
                   f"| Action | {s['action']} |",
                   f"| Expression | {s['expression']} |",
                   f"| Lighting / colour | {s['lighting']} / {s['colour']} |",
                   f"| Composition | {s['composition']} |",
                   f"| Emotion | {s['emotion']} |",
                   f"| Image prompt | `{s['keyframe']['prompt']}` |",
                   f"| Motion prompt | {s['motion_prompt']} |",
                   f"| Narration (Tamil) | {s['narration'] or '(none)'} |",
                   f"| Narration (English) | {s['narration_en'] or '(none)'} |",
                   f"| Sound effects | {s['sfx']} |",
                   f"| Music | {s['music']} |", ""]
    (FILM / "dailies/storyboard-v1.md").write_text("\n".join(sb))
    print(f"wrote script.md v2, scripts/script-v1-ta.md, scripts/script-v1-en.md, dailies/storyboard-v1.md ({len(shots)} shots, {tc(total)})")


if __name__ == "__main__":
    main()
