#!/usr/bin/env python3
"""Build character-pack prompts (turnaround + expression sheet) for locked characters.

Writes one prompt file per job into films/<film>/prompts/ and prints a jobs list
(one line per job: "<prompt> <output.png> <ref1> <ref2> ...") for tools/run_jobs.sh.

Usage:
  tools/build_pack_jobs.py <film-slug> <version-tag> [character ...] > jobs.txt
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLES = {
    "a": {
        "file": "style/style-a-folk-storybook.md",
        "refs": ["style/refs/style-a-forest.png"],
        "ref_text": "Image 1 is a STYLE reference only: match its illustration technique, palette, texture and figure proportions. Do not copy its characters, deer, composition or costumes.",
        "backdrop": "a plain warm cream textured-paper background with no border decoration and soft even light",
        "avoid_extra": "",
    },
    "b": {
        "file": "style/style-b-temple-festival.md",
        "refs": ["style/refs/style-b-collage.jpg"],  # 4 paintings in one image: Codex accepts at most 5 refs
        "ref_text": "Image 1 is a STYLE reference only, a collage of four paintings by another artist (used with permission): match their painterly brushwork, warm palette and soft golden light. Do not copy their deities, people, compositions or architecture, and add no lettering or signature.",
        "backdrop": "a plain warm neutral painted studio backdrop with soft, even, golden light and no scenery",
        "avoid_extra": ", flat vector or cartoon look",
    },
}
ALVAR_DIAG = ("The LAST image is a TIRUMAN DIAGRAM (face, front torso, back torso): copy only the exact shapes and placements of its white clay marks. "
              "Do not copy its flat drawing style, face, body shape or colours.")
NAMAM_DIAG = ("The LAST image is a NAMAM DIAGRAM: copy only the exact shape of the white forehead mark. Do not copy its flat drawing style or face.")
ALVAR_AVOID = ("changes to the character's face, hair, beard, build, costume or colours compared with the character reference, a rounded, V-shaped or Y-shaped forehead mark, "
               "rounded bottoms on the belly marks, crisp geometric or sticker-like marks, marks in any place other than the twelve listed, any horizontal stripes or bars, "
               "earrings, ear studs, bangles, rings, armlets or any gold or metal jewellery, coloured dhoti, bodybuilder muscles, fat or chubby bodies, caricature, crowns, Shaiva markings, "
               "any text, labels, numbers, lettering, captions, signatures or watermark, photorealism, 3D render, anime")
PERUMAL_AVOID = ("changes to his face, crown, ornaments, silks or colours compared with the character reference, more or fewer than four arms, the chakra held with two or more fingers, "
                 "Thayar missing or on his left side, a golden or jewelled Srivatsa, the Kaustubha as a white diamond, muscular body or defined abs, bright or cartoon blue skin, "
                 "a rounded, V-shaped or Y-shaped forehead mark, Shaiva markings, a casual or comic expression, the Trivikrama raised-leg pose, "
                 "any text, labels, numbers, lettering, captions, signatures or watermark, photorealism, 3D render, anime")

TURN = ("Character turnaround model sheet: four full-body views of the SAME character side by side in one row, at exactly the same scale and height, standing on the same ground line, evenly spaced, "
        "in a neutral standing pose with arms relaxed and slightly away from the body: (1) front view, (2) three-quarter view, (3) side profile, (4) back view. "
        "{marks} Horizontal 3:2. No text, labels or numbers.")
EXPR = ("Expression sheet: six head-and-shoulders portraits of the SAME character arranged in a neat 3x2 grid, at the same scale and in the same lighting, each turned slightly toward the viewer: "
        "{exprs} {marks} Horizontal 3:2. No text, labels, numbers or dividing lines with writing.")
ALVAR_EXPRS = ("top row: (1) serene and calm, (2) radiant joy, (3) awe and wonder looking upward; bottom row: (4) sorrow and longing, (5) singing a hymn with the mouth open, "
               "(6) eyes closed in prayer.")
PERUMAL_EXPRS = ("top row: (1) serene and majestic, (2) compassionate gentle smile, (3) a gracious downward glance of blessing; bottom row: (4) joyful smile, (5) speaking gently, "
                 "(6) eyes half-closed in deep tranquility. Each portrait includes the crown and the top of the chest with the Srivatsa, Thayar and the Kaustubha.")


def build(film: str, tag: str, chars: list[str]) -> None:
    fdir = ROOT / "films" / film
    cdir = fdir / "characters"
    cast = cdir / "_cast-rules.md"
    for c in chars:
        appr = json.loads((cdir / c / "approved.json").read_text())
        is_perumal = c == "perumal"
        name = "Perumal" if is_perumal else c.replace("-", " ").title()
        for st, cfg in STYLES.items():
            char_refs = [str(cdir / c / r) for r in appr["identity_refs"][st]]
            n_style = len(cfg["refs"])
            idx = ", ".join(str(n_style + 1 + i) for i in range(len(char_refs)))
            ref_text = (f"{cfg['ref_text']} Image(s) {idx} are the CHARACTER reference: match this exact character (face, hair, build, costume, colours, ornaments and marks) "
                        f"but render him fully in the style of the style reference(s). {NAMAM_DIAG if is_perumal else ALVAR_DIAG}")
            diag = str(ROOT / ("style/refs/tiruman-namam-face.png" if is_perumal else "style/refs/tiruman-thenkalai-diagram.png"))
            marks = ("The forehead namam, Srivatsa, Thayar and Kaustubha are shown correctly wherever visible." if is_perumal else
                     "Every tiruman visible from each angle is shown correctly; the back view shows the back-of-neck and lower-back marks.")
            avoid = (PERUMAL_AVOID if is_perumal else ALVAR_AVOID) + cfg["avoid_extra"]
            if c == "bhoothathalvar":
                avoid += ", defined muscles (he is stocky and strong but softly rounded)"
            build_note = ("BUILD: stocky, broad-shouldered and strong but softly rounded like a gentle middle-aged ascetic: smooth arms and torso with NO visible muscle definition, "
                          "no veins, no six-pack, no bodybuilder physique. " if c == "bhoothathalvar" else "")
            for kind, comp in [("turnaround", build_note + TURN.format(marks=marks)),
                               ("expressions", EXPR.format(exprs=PERUMAL_EXPRS if is_perumal else ALVAR_EXPRS, marks=marks if is_perumal else "The forehead namam and neck marks are visible in every portrait."))]:
                args = [sys.executable, "-I", str(ROOT / "tools/build_prompt.py"), "--style", str(ROOT / cfg["file"])]
                if not is_perumal:
                    args += ["--cast", str(cast)]
                args += ["--char", str(cdir / c / "gita.md"),
                         "--scene", f"{name}, shown on {cfg['backdrop']}.",
                         "--composition", comp, "--refs", ref_text, "--avoid", avoid]
                prompt = subprocess.run(args, check=True, capture_output=True, text=True).stdout
                pfile = fdir / "prompts" / f"{c}-{kind}-{tag}-style{st}.md"
                pfile.write_text(prompt)
                out = cdir / c / "sheet" / f"style-{st}" / f"{c}-{kind}-{tag}-codex.png"
                refs = [str(ROOT / r) for r in cfg["refs"]] + char_refs + [diag]
                print(" ".join([str(pfile), str(out)] + refs))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    film, tag = sys.argv[1], sys.argv[2]
    chars = sys.argv[3:] or ["poigai-alvar", "bhoothathalvar", "peyalvar", "perumal"]
    build(film, tag, chars)
