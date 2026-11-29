#!/usr/bin/env python3
"""Build Style C location plates by restyling the existing Style B plates (plus a fresh top-down view).

Restyle edits keep layout, camera and lighting state far better than fresh generations. Prompts are
assembled with tools/build_prompt.py so the style block, location rules and location gita are pasted
verbatim.

Usage:
  tools/build_location_restyle.py <film-slug> <version-tag> > jobs.txt
  tools/run_jobs.sh jobs.txt 4
Outputs: films/<film>/locations/<loc>/sheet/style-c/<loc>-<plate>-<tag>-codex.png
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLE = "style/style-c.md"
ANCHOR = "films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png"
DIAGRAM = "style/refs/tiruman-thenkalai-diagram.png"

# (location, plate name, source plate relative to the film dir, lighting/scene note)
PLATES = [
    ("thirukovalur-storm", "establish", "locations/thirukovalur-storm/explorations/thirukovalur-storm-establish-v1-styleb-codex.png",
     "Night in the monsoon storm: the tall gopuram above the forest, the tiny town at its foot, the lone hut in its clearing."),
    ("ashrama-exterior", "night", "locations/ashrama-exterior/explorations/ashrama-exterior-night-v1-styleb-codex.png",
     "Night in the storm: rain pouring off the thatch, lightning through the forest."),
    ("ashrama-exterior", "dawn", "locations/ashrama-exterior/sheet/ashrama-exterior-dawn-styleb-codex.png",
     "Dawn after the storm: washed, glistening, soft rose and gold light, mist between the trees."),
    ("idaikazhi", "master-dark", "locations/idaikazhi/explorations/idaikazhi-master-dark-v2-styleb-codex.png",
     "Lighting state dark-storm: almost black, the niche lamp unlit, only thin slivers of cold blue lightning around the front door at the left."),
    ("idaikazhi", "master-one-lamp", "locations/idaikazhi/sheet/idaikazhi-master-one-lamp-styleb-codex.png",
     "Lighting state one-lamp: one small clay lamp burning in the niche, warm amber light, deep shadows at both ends."),
    ("idaikazhi", "master-two-lamps", "locations/idaikazhi/sheet/idaikazhi-master-two-lamps-styleb-codex.png",
     "Lighting state two-lamps: the lamp in the niche burning brighter, warm light filling the passage."),
    ("idaikazhi", "master-presence", "locations/idaikazhi/sheet/idaikazhi-master-presence-styleb-codex.png",
     "Lighting state presence: a soft golden radiance hanging in the empty air in the middle of the passage, the niche lamp unlit, lightning at the front door."),
    ("idaikazhi", "master-darshan", "locations/idaikazhi/sheet/idaikazhi-master-darshan-styleb-codex.png",
     "Lighting state darshan: divine golden radiance with painted radiating rays filling the passage from its centre."),
    ("idaikazhi", "frontdoor-dark", "locations/idaikazhi/sheet/idaikazhi-frontdoor-dark-styleb-codex.png",
     "Lighting state dark-storm, looking toward the front door: lightning slivers around the door."),
    ("idaikazhi", "innerdoor-dark", "locations/idaikazhi/sheet/idaikazhi-innerdoor-dark-styleb-codex.png",
     "Lighting state dark-storm, looking toward the inner door; the niche is on the LEFT wall in this view."),
    ("idaikazhi", "reverse-dark", "locations/idaikazhi/sheet/idaikazhi-reverse-dark-styleb-codex.png",
     "Lighting state dark-storm, the reverse angle looking at the front wall: inner door at the left, front door with lightning at the right."),
    ("idaikazhi", "seated-dark", "locations/idaikazhi/sheet/idaikazhi-seated-dark-styleb-codex.png",
     "Lighting state dark-storm, seen from a low seated eye-line."),
    ("vision-cosmic-lamp", "vision", "locations/vision-cosmic-lamp/explorations/vision-cosmic-lamp-vision-v1-styleb-codex.png",
     "The cosmic vision: the earth as the lamp-bowl, the ocean as its ghee, the sun as its flame, vast space around."),
    ("vision-heart-lamp", "vision", "locations/vision-heart-lamp/explorations/vision-heart-lamp-v1-styleb-codex.png",
     "The inner vision: the lamp of love, a lotus-like bowl with a single flame."),
]
TINY = ("It must read as a TINY, cramped passage: barely 1.7 metres between the two doors, the low bamboo rafters just above a standing man's head, "
        "low doors; if anything make it feel smaller and more cramped than image 1, never larger.")
AVOID = ("changing the camera angle, layout or lighting state of image 1, a spacious room, a high ceiling, people, figures or silhouettes, deities "
         "(except in the vision plates as described), modern objects, glass, concrete, glossy or airbrushed rendering, bloom haze, photorealism, "
         "3D render, anime, any text or lettering")


def prompt_for(film_dir: Path, loc: str, scene: str, comp: str, refs: str, avoid: str) -> str:
    args = [sys.executable, "-I", str(ROOT / "tools/build_prompt.py"), "--style", str(ROOT / STYLE),
            "--cast", str(film_dir / "locations/_location-rules.md"), "--char", str(film_dir / f"locations/{loc}/gita.md"),
            "--scene", scene, "--composition", comp, "--refs", refs, "--avoid", avoid]
    out = subprocess.run(args, check=True, capture_output=True, text=True).stdout
    return out.replace("CAST RULES:", "LOCATION RULES:").replace("CHARACTER:", "LOCATION:")


def main(film: str, tag: str) -> None:
    F = ROOT / "films" / film
    plan = F / "locations/idaikazhi/floorplan-ref.png"
    jobs = []
    for loc, name, src, note in PLATES:
        idk = loc == "idaikazhi"
        scene = (f"TASK: RESTYLE EDIT of image 1. Repaint the whole image in the STYLE above, keeping EXACTLY its camera angle, framing, layout, "
                 f"architecture and lighting state. {note}" + (f" {TINY}" if idk else ""))
        comp = "Same composition and camera as image 1. Horizontal 16:9."
        refs = ("Image 1 is the APPROVED PLATE to restyle. Image 2 is the STYLE ANCHOR: match only its ink-and-watercolour technique, line, "
                "washes, paper and torn painted edges; do not copy its people or composition."
                + (" Image 3 is a LAYOUT DIAGRAM of the passage: use it only to keep doors, niche and proportions correct; copy none of its flat "
                   "drawing style or labels." if idk else ""))
        refs_files = [F / src, ROOT / ANCHOR] + ([plan] if idk else [])
        jobs.append((loc, name, prompt_for(F, loc, scene, comp, refs, AVOID), refs_files))
    # Fresh top-down view (the Style A/B attempts were not top-down).
    td_scene = ("The passage alone, empty, at night during the storm (lighting state dark-storm), seen STRAIGHT DOWN from directly above through a "
                "cut-away roof, like an architect's bird's-eye cutaway: the camera points straight at the floor. The beaten-earth floor is a long, "
                "narrow rectangle in the middle of the frame, about twice as long as it is wide. Around it the thick mud walls are seen from above as "
                "cut-through sections with rough ochre tops. The FRONT DOOR is in the wall at frame LEFT (cold blue lightning glinting through its "
                "gaps onto the floor); the INNER DOOR is in the wall at frame RIGHT; the NICHE WALL is at frame TOP, with the small arched niche "
                "and its unlit clay lamp seen from above in that wall; the plain front wall is at frame BOTTOM. A few cut bamboo rafter ends and "
                "straws of palm thatch at the cut edges. Readable but dark: deep indigo and violet washes, the walls lit faintly.")
    td_comp = "Top-down plan view, camera perpendicular to the floor, no perspective tilt, the whole passage visible. Horizontal 16:9."
    td_refs = ("Image 1 is the LAYOUT DIAGRAM (the floor plan seen from above): match its layout exactly (front door left, inner door right, niche "
               "wall at the top), but copy none of its flat drawing style or labels. Image 2 is the same passage painted from the side (materials and "
               "colours of the walls, doors, niche and rafters). Image 3 is the STYLE ANCHOR: match only its ink-and-watercolour technique.")
    td_avoid = ("any perspective view from the side or at an angle, a view of walls standing up, a room interior from eye level, a spacious room, "
                "people, figures, modern objects, any text, labels or lettering, photorealism, 3D render")
    jobs.append(("idaikazhi", "topdown-dark", prompt_for(F, "idaikazhi", td_scene, td_comp, td_refs, td_avoid),
                 [plan, F / "locations/idaikazhi/explorations/idaikazhi-master-dark-v2-styleb-codex.png", ROOT / ANCHOR]))
    # Size reference with the three saints (Alvar torsos visible, so the tiruman diagram goes LAST).
    sc_scene = ("TASK: RESTYLE EDIT of image 1, a size test of three saints standing close in a circle inside the tiny passage. Repaint it in the "
                "STYLE above, keeping EXACTLY the composition, the three men's positions, poses, identities, costumes, malas and every white clay "
                "tiruman mark (solid filled neck, chest and outer-arm patches with a thin red line starting a little above each bottom edge and "
                "running just past the top; three long narrow flat-bottomed U marks on the belly; squared-U forehead namam with stem and red line). "
                "Bodies lean and softly modelled; the stocky saint in yellow is broad and solid with a flat stomach, never muscular. " + TINY)
    sc_refs = ("Image 1 is the APPROVED SIZE TEST to restyle. Image 2 is the STYLE ANCHOR: match only its technique. Image 3 is a TIRUMAN DIAGRAM: "
               "copy only the marks; marks are painted in the same light and technique as the skin.")
    sc_avoid = ("changing who they are, the composition or the passage, defined muscles or six-pack abs, a spacious room, a high ceiling, glossy "
                "skin, photorealism, 3D render, anime, any text")
    jobs.append(("idaikazhi", "scale-circle", prompt_for(F, "idaikazhi", sc_scene, "Same composition as image 1. Horizontal 16:9.", sc_refs, sc_avoid),
                 [F / "renders/style-tests/scale-test-idaikazhi-circle-v2-styleb-codex.png", ROOT / ANCHOR, ROOT / DIAGRAM]))

    for loc, name, text, refs_files in jobs:
        for r in refs_files:
            if not Path(r).exists():
                sys.exit(f"missing ref: {r}")
        pf = F / f"prompts/loc-{loc}-{name}-{tag}-stylec.md"
        pf.write_text(text)
        out = F / f"locations/{loc}/sheet/style-c/{loc}-{name}-{tag}-codex.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        print(" ".join(str(x) for x in [pf, out, *refs_files]))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
