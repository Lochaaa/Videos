#!/usr/bin/env python3
"""Build restyle jobs: turn each character's APPROVED sheet in one style into the same sheet in another style.

Restyle edits keep identity, layout and marks far better than fresh generations (and pass Codex's
safety filter more often). Prompts are assembled with tools/build_prompt.py so every locked block
(style, cast rules, character gita) is pasted verbatim.

Usage:
  tools/build_restyle_pack.py <film-slug> <from-style> <to-style> <version-tag> [character ...] > jobs.txt
  e.g. tools/build_restyle_pack.py mudhal-alvars b c c1 > films/mudhal-alvars/dailies/run-queue-pack-c1.txt
Then run: tools/run_jobs.sh <jobs.txt> [N]
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLE_FILES = {
    "a": ("style/style-a-folk-storybook.md", "style/refs/style-a-forest.png"),
    "b": ("style/style-b-temple-festival.md", "style/refs/style-b-collage.jpg"),
    "c": ("style/style-c.md", "films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png"),
}
# Approved sheets for characters whose approved.json has no final_sheets entry.
FALLBACK_SHEETS = {
    "perumal": {"b": ["sheet/style-b/perumal-turnaround-v1-codex.png", "sheet/style-b/perumal-expressions-v2-codex.png"],
                "a": []},
}
KEEP_ALVAR = ("KEEP EXACTLY from image 1: the sheet layout (number of views or portraits, their order, poses, angles, scale and spacing); "
              "the character's identity (face, hair, beard or stubble, age, build), costume and its colours, both malas, and EVERY white clay tiruman "
              "mark in its place and shape. Correct one known flaw while restyling: the three neck marks are SOLID, filled short upright rectangles "
              "(never hollow U shapes), the two side ones tilted so their tops lean in toward the throat; every body mark has its thin red line starting "
              "a little above the mark's bottom edge and running just past its top. Arm marks sit on the OUTER side of each upper arm, starting at the top "
              "of the arm; in the back view only a thin sliver shows at the arm's outer edge.")
KEEP_PERUMAL = ("KEEP EXACTLY from image 1: the sheet layout (number of views or portraits, their order, poses, angles, scale and spacing); His face, "
                "crown, four arms and what each hand holds (the chakra balanced on the raised right index finger, the conch in the upper left hand, "
                "abhaya, the hand on the hip), the squared Thenkalai namam, Thayar on His right chest, the slightly dark Srivatsa triangle, the "
                "lotus-red Kaustubha, garlands, silks, ornaments and all colours; dark rain-cloud blue skin with a golden radiance.")
AVOID = ("changing the layout, poses or number of views, changing who the character is, defined pectorals, six-pack abs, veins or any bodybuilder "
         "physique, hollow U-shaped neck marks, marks on the back of the arm, glossy or waxy skin, airbrushed gradients, bloom haze, photorealism, "
         "3D render, anime, any text, labels, numbers, captions or signature")


def main() -> None:
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    film, src, dst, tag = sys.argv[1:5]
    chars = sys.argv[5:] or ["poigai-alvar", "bhoothathalvar", "peyalvar", "perumal"]
    fdir = ROOT / "films" / film
    cdir = fdir / "characters"
    style_file, anchor = STYLE_FILES[dst]
    for c in chars:
        appr = json.loads((cdir / c / "approved.json").read_text())
        sheets = (appr.get("final_sheets") or FALLBACK_SHEETS.get(c, {})).get(src, [])
        if not sheets:
            print(f"# {c}: no approved style-{src} sheets, skipped", file=sys.stderr)
            continue
        is_perumal = c == "perumal"
        diag = ROOT / ("style/refs/tiruman-namam-face.png" if is_perumal else "style/refs/tiruman-thenkalai-diagram.png")
        name = "Perumal" if is_perumal else c.replace("-", " ").title()
        for sheet in sheets:
            kind = "turnaround" if "turnaround" in sheet else "expressions"
            build = ""
            if c == "bhoothathalvar":
                build = ("BUILD: stocky, broad-shouldered and strong but softly rounded like a gentle middle-aged ascetic: smooth arms and torso with "
                         "NO visible muscle definition. ")
            scene = (f"TASK: RESTYLE EDIT of image 1, the approved {kind} sheet of {name}. Repaint the whole sheet in the STYLE above, on plain "
                     f"warm cream watercolour paper with soft torn painted edges and no scenery. {build}"
                     f"{KEEP_PERUMAL if is_perumal else KEEP_ALVAR}")
            comp = "Same layout as image 1. Horizontal 3:2. No text, labels or numbers."
            refs_text = ("Image 1 is the APPROVED CHARACTER SHEET to restyle. Image 2 is the STYLE ANCHOR: match only its ink-and-watercolour "
                         "technique, line, washes and paper; do not copy its people or composition. Image 3 is a "
                         + ("NAMAM DIAGRAM: copy only the exact shape of the white forehead mark." if is_perumal else
                            "TIRUMAN DIAGRAM: copy only the exact shapes and placements of its white clay marks.")
                         + " Marks are painted in the same technique and light as the skin.")
            args = [sys.executable, "-I", str(ROOT / "tools/build_prompt.py"), "--style", str(ROOT / style_file)]
            if not is_perumal:
                args += ["--cast", str(cdir / "_cast-rules.md")]
            args += ["--char", str(cdir / c / "gita.md"), "--scene", scene, "--composition", comp, "--refs", refs_text,
                     "--avoid", AVOID + (", a muscular torso" if is_perumal else "")]
            prompt = subprocess.run(args, check=True, capture_output=True, text=True).stdout
            pfile = fdir / "prompts" / f"{c}-{kind}-{tag}-style{dst}.md"
            pfile.write_text(prompt)
            out = cdir / c / "sheet" / f"style-{dst}" / f"{c}-{kind}-{tag}-codex.png"
            out.parent.mkdir(parents=True, exist_ok=True)
            print(" ".join(str(x) for x in [pfile, out, cdir / c / sheet, ROOT / anchor, diag]))


if __name__ == "__main__":
    main()
