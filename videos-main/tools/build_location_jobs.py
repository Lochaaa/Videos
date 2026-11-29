#!/usr/bin/env python3
"""Build location exploration prompts (both styles) and print a jobs list for tools/run_jobs.sh.

Each shot is defined in SHOTS below: (location id, tag, scene text, composition text, use floor-plan ref).
Usage: tools/build_location_jobs.py <film-slug> <version-tag> [location-id ...] > jobs.txt
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLES = {
    "a": ("style/style-a-folk-storybook.md", ["style/refs/style-a-forest.png"],
          "Image 1 is a STYLE reference only: match its illustration technique, palette, texture and decorative foliage; do not copy its characters, deer or composition.", ""),
    "b": ("style/style-b-temple-festival.md", ["style/refs/style-b-collage.jpg"],
          "Image 1 is a STYLE reference only, a collage of four paintings by another artist (used with permission): match their painterly brushwork, cinematic light, palette and atmosphere; "
          "do not copy their deities, people, compositions or architecture, and add no lettering or signature.", ", flat vector or cartoon look"),
}
PLAN = (" The LAST image is a LAYOUT DIAGRAM of this passage: copy only its layout (front door at the left end, inner door at the right end, the arched niche in the far wall at centre-right, "
        "the lime-washed lower band, bamboo rafters and thatch overhead, the cramped proportions: a passage only about 1.7 m long with the ceiling just above head height and low doors, where three standing people fill it completely), not its flat drawing style, colours or the blue placeholder outlines.")
AVOID = "a large or spacious room, a high ceiling, wide gaps between the doors, people, figures or silhouettes of people, deities, animals, modern objects, electric light, glass, concrete, any text or lettering, photorealism, 3D render, anime"
SHOTS = [
    ("thirukovalur-storm", "establish", "The location alone, at night in the storm (lighting state: night-storm).",
     "Cinematic extreme wide establishing shot from a low vantage on the forest path: the tall gopuram rising above the forest canopy in the distance, the tiny town huddled at its foot, and the lone hut in its clearing in the middle ground. Horizontal 16:9.", False),
    ("ashrama-exterior", "night", "The location alone, at night in the storm (lighting state: night-storm): rain pouring off the thatch, lightning flashing through the forest.",
     "Cinematic wide shot of the hut alone in its forest clearing from a three-quarter front angle across the yard, showing the low front door, the thinnai on both sides and the tulasi madam in the foreground, giant trees crowding behind. Horizontal 16:9.", False),
    ("idaikazhi", "master-onelamp", "The passage alone, empty, lit by one small clay oil lamp burning in the wall niche (lighting state: one-lamp): warm amber light on the walls and floor, deep shadows at both ends, the doors barely visible.",
     "The MASTER SHOT: a close, side-on view from just inside the opposite wall, looking at the niche wall with a slightly wide lens so the tiny space feels cramped: the front door at the left edge of the frame and the inner door at the right edge are barely 1.7 metres apart, the low doors are only about as tall as a man's shoulders, and the low rafters cross just above the top of the frame. Horizontal 16:9.", True),
    ("idaikazhi", "master-dark", "The passage alone, empty, at night during the storm, with the lamp in the niche UNLIT (lighting state: dark-storm): almost pitch black; only thin slivers of cold blue lightning through the gaps around the front door on the left faintly catch an edge of the wall, the door and the floor; most of the image is near-black.",
     "The MASTER SHOT: a close, side-on view from just inside the opposite wall, looking at the niche wall with a slightly wide lens so the tiny space feels cramped: the front door at the left edge of the frame and the inner door at the right edge are barely 1.7 metres apart, the low doors are only about as tall as a man's shoulders, and the low rafters cross just above the top of the frame. Horizontal 16:9.", True),
    ("vision-cosmic-lamp", "vision", "The vision alone (lighting state: cosmic).",
     "Cinematic wide shot, the earth-bowl lamp slightly below centre, the sun-flame rising from it, vast space around. Horizontal 16:9.", False),
]


def main(film: str, tag: str, only: list[str]) -> None:
    F = ROOT / "films" / film
    rules = F / "locations/_location-rules.md"
    for loc, shot, scene, comp, plan in SHOTS:
        if only and loc not in only:
            continue
        for st, (sfile, srefs, rtext, aextra) in STYLES.items():
            args = [sys.executable, "-I", str(ROOT / "tools/build_prompt.py"), "--style", str(ROOT / sfile), "--cast", str(rules),
                    "--char", str(F / f"locations/{loc}/gita.md"), "--scene", scene, "--composition", comp,
                    "--refs", rtext + (PLAN if plan else ""), "--avoid", AVOID + aextra]
            prompt = subprocess.run(args, check=True, capture_output=True, text=True).stdout
            prompt = prompt.replace("CAST RULES:", "LOCATION RULES:").replace("CHARACTER:", "LOCATION:")
            pf = F / f"prompts/loc-{loc}-{shot}-{tag}-style{st}.md"
            pf.write_text(prompt)
            out = F / f"locations/{loc}/explorations/{loc}-{shot}-{tag}-style{st}-codex.png"
            refs = [str(ROOT / r) for r in srefs] + ([str(F / "locations/idaikazhi/floorplan-ref.png")] if plan else [])
            print(" ".join([str(pf), str(out)] + refs))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
