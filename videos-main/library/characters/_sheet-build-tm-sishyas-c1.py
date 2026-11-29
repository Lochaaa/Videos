"""Build Style C turnaround prompts for look S (the Alvar's sishya) of Kaliyan's four companions (2026-11-22).
Director: companions become sishyas (event 20261122-150008-8f21), tiruman after the Vedupari (event 20261122-143030-b0c8),
lineup films/thirumangai-alvar/characters/_lineups/companions-sishyas-explore-v1.png accepted (event 20261122-153651-c353).
Refs per job: 1 = his crop from the approved lineup, 2 = his approved look-A turnaround (face/build only),
3 = Style C anchor, LAST = tiruman diagram. Pattern: _sheet-build-tm-heroes-c1.py. Writes _sheet-queue-tm-sishyas-c1.txt."""
import subprocess, sys
from pathlib import Path
ROOT = Path("/Users/srikanthsamudrala/Documents/Projects/video-ai")
LIB = ROOT / "library/characters"
STYLE = ROOT / "style/style-c.md"
ANCHOR = ROOT / "films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png"
DIAG = ROOT / "style/refs/tiruman-thenkalai-diagram.png"
LINEUPS = ROOT / "films/thirumangai-alvar/characters/_lineups"
QUEUE = LIB / "_sheet-queue-tm-sishyas-c1.txt"
TAG = sys.argv[1] if len(sys.argv) > 1 else "c1"
ONLY = sys.argv[2:]  # optional subset of ids (for a redo)
PAPER = "plain warm cream watercolour paper with soft torn painted edges and no scenery"
LEAN = ("defined pectorals, pectoral contour lines, six-pack abs, visible abdominal muscles or muscle separation, bulging "
        "biceps or veins, bodybuilder or heroic-athlete physiques")
TURN_COMP = ("Four views in one row, evenly spaced, each head to toe, all at exactly the same scale and height on one ground "
             "line. Horizontal 3:2. No text, labels or numbers.")
SHAPES = ("The marks exactly as block S and the diagram shape them: the forehead namam is a SQUARED U with sharp corners, a flat "
          "base and a short stem onto the bridge of the nose, reaching up to the hairline; the three neck marks are short "
          "upright rectangles (the side ones tilted in at the top); the three belly marks are long, narrow, flat-bottomed U "
          "shapes side by side just below the navel, the centre one slightly lower. Every srichurnam line is a clear "
          "VERMILION RED (never yellow, orange-yellow or pale), straight, starting a fifth of the way up each white mark and "
          "running up through its top onto bare skin. The mala's string passes low across the base of the neck at the back, "
          "below the back-of-neck mark, which stays fully visible. Marks are only ever on skin, never on cloth.")
FEET = ("Correct feet in every view: a distinct left foot and right foot, each with its big toe on the inner side, never two "
        "identical or mirrored feet. Exactly two arms and two hands. A smooth, softly modelled torso. Calm and devoted.")
AVOID = ("photorealism; 3D render; anime; any text, labels, numbers, captions, signatures or watermark; " + LEAN +
         "; a rounded, V-shaped or Y-shaped forehead mark; a yellow, orange-yellow or pale centre line (every srichurnam line "
         "must be clearly vermilion red); Vadakalai or Shaiva marks, ash stripes or horizontal lines; marks on the back of the "
         "upper arms; marks painted on cloth; crisp sticker-like marks; weapons, daggers, tool pouches, picks or ropes; a "
         "sacred thread; any change to his face or build compared with images 1 and 2; extra hands or arms; two identical or "
         "mirrored feet; footwear; caricature or comic treatment")


def refs_text(keep, fix, not2):
    return (f"Image 1 is the DIRECTOR-APPROVED sishya design (his figure cropped from the approved lineup): keep {keep} "
            f"EXACTLY.{fix} Image 2 is his DIRECTOR-APPROVED earlier model sheet (look A, before the marks): use it ONLY for "
            "his face, head shape, build and proportions from every angle (front, three-quarter, side, back); never copy its "
            f"{not2} or its unmarked skin. Image 3 is the STYLE ANCHOR: match only its ink-and-watercolour technique, line, "
            "washes and paper; never copy its people, faces, costumes or malas. Image 4 (the last) is the TIRUMAN DIAGRAM: it "
            "governs the SHAPE AND PLACEMENT of his twelve white clay marks ONLY (never its drawing style, colours or figure).")


SPEC = {
    "neermel-nadappan": dict(
        name="Neermel Nadappan", a_turn="neermel-nadappan-turnaround-c1-codex.png",
        scene=("four full-body views of the same tall, very lean young man side by side at the same scale, standing straight "
               "and calm, the long bamboo walking staff held upright in his right hand with its foot on the ground beside his "
               "right foot, his left hand raised, palm flat and fingers together, before his chest in salutation: FRONT, "
               "THREE-QUARTER (turned toward the viewer's right), SIDE PROFILE (facing left, showing his left side: the broad "
               "mark on the outer side of his left upper arm in full, the staff in his far hand) and BACK (the headband knot "
               "and its two short ends at the back of his head on his right side, the curls at the nape, the short upright "
               "back-of-neck mark, the nearly rectangular lower-back patch just above the sash, the tucked kacham at the back, "
               "the staff on the viewer's right). The headband sits at the hairline ABOVE the forehead mark in every view, so "
               "the whole namam shows on bare skin. The FRONT view shows the forehead namam, the three neck marks, the broad "
               "chest patch, the three belly marks and the outer edges of both upper-arm patches; at most a thin sliver of the "
               "arm patches shows in the back view. No dagger."),
        keep=("his face, ready smile, short tight black curls, the peacock-teal headband with its knot and two short fluttering "
              "ends, the small dark ear rings, the tall, very lean heron build, the tulasi mala, the long bamboo staff, the "
              "faded grey-blue mid-thigh kacham and the peacock-teal sash with its ochre-gold zigzag ends"),
        fix=(" Correct three drawing errors in image 1: it shows THREE hands (draw exactly two: the right hand grips the staff, "
             "the left hand is raised flat before his chest); it paints the forehead mark over the headband (the headband sits "
             "at the hairline ABOVE the namam); and its neck marks look like little U shapes (they are three short upright "
             "rectangles)."),
        not2="dagger", avoid="; the headband covering any part of the forehead mark; U-shaped neck marks; a third hand"),
    "nizhalil-odhunguvan": dict(
        name="Nizhalil Odhunguvan", a_turn="nizhalil-odhunguvan-turnaround-c1-codex.png",
        scene=("four full-body views of the same small, slight man side by side at the same scale, standing in his low crouch "
               "with knees bent, holding one small bell-metal cymbal in each hand in front of his waist, their short yellow "
               "cords hanging: FRONT (the shawl open from the throat to the waist: the forehead namam, the three neck marks, "
               "the broad chest patch, the mala and the three belly marks just below the navel, above the teal sash), "
               "THREE-QUARTER (turned toward the viewer's right), SIDE PROFILE (facing right: the bare head with its small hair "
               "knot, a side neck mark, the shawl falling from his shoulders, a cymbal in front of him) and BACK (the bare head "
               "and the small hair knot, the short upright back-of-neck mark just above the shawl's edge, the shawl covering "
               "his back to the knees, the teal sash). The hood is DOWN in every view: his head is uncovered. The shawl covers "
               "his shoulders and upper arms in every view, so his arm marks and the lower-back mark are hidden under it. No "
               "dagger."),
        keep=("his small narrow face with the thin moustache and very dark eyes, the uncovered head with its small hair knot, "
              "the small dark ear rings, his small slight build in its low crouch, the tulasi mala, the deep indigo-charcoal "
              "shawl open at the front with the hood down, the knee-length indigo-charcoal kacham, the peacock-teal sash with "
              "its long ends and the two small bell-metal cymbals with their yellow cords"),
        fix=" Image 1 shows only two neck marks: draw all three (one at the centre of the throat and one on each side).",
        not2="hood, dagger", avoid="; the hood up over his head; a face cloth or mask"),
    "thaladhuvan": dict(
        name="Thaladhuvan", a_turn="thaladhuvan-A-turnaround-c1-codex.png",
        scene=("four full-body views of the same short, round man side by side at the same scale, standing calm and upright, "
               "holding the bundle of palm-leaf manuscripts tied with yellow cord in both hands against his lower chest, above "
               "the belly marks, his long fingers curled round it: FRONT (the forehead namam, the three neck marks, the broad "
               "chest patch, the three belly marks and the outer edges of both upper-arm patches), THREE-QUARTER (turned toward "
               "the viewer's right), SIDE PROFILE (facing left, showing his left side: the round belly, the broad mark on the "
               "outer side of his left upper arm in full, the bundle in front of his chest) and BACK (the balding crown, the "
               "small round hair knot, the short upright back-of-neck mark below it, the nearly rectangular lower-back patch "
               "just above the sash, the tucked kacham at the back; at most a thin sliver of the arm patches). No tool pouch."),
        keep=("his round, good-natured face with the neat moustache, the balding head with curly side hair and the small round "
              "knot at the back, the small round brass ear rings, his short, round, sturdy build with the soft belly and long "
              "fingers, the tulasi mala, the palm-leaf manuscript bundle tied with yellow cord, the rust-brown kacham and the "
              "peacock-teal sash with their cream zigzag borders"),
        fix="", not2="tool pouch with its iron picks", avoid="; a fat-comic or clownish body"),
    "tholavazhakkan": dict(
        name="Tholavazhakkan", a_turn="tholavazhakkan-turnaround-c1-codex.png",
        scene=("four full-body views of the same broad, white-haired elder side by side at the same scale, standing very "
               "straight and calm, holding the brass kundika in both hands in front of his belly, a little to his left, so the "
               "three belly marks just below the navel show: FRONT (the forehead namam, the three neck marks, the broad chest "
               "patch, the belly marks; the mantle over his left shoulder and down his left side; his bare right arm with its "
               "mark at the outer edge), THREE-QUARTER (turned toward the viewer's right, his bare right side toward us), SIDE "
               "PROFILE (facing right, showing his bare right side: the broad mark on the outer side of his right upper arm in "
               "full, the kundika in front of him, the mantle on his far side) and BACK (the bald crown and the small white "
               "hair knot, the gold hoops, the short upright back-of-neck mark, the mantle hanging from his left shoulder down "
               "the left side of his back, leaving the right side and the centre of his lower back bare with the nearly "
               "rectangular lower-back patch just above the sash). The mantle covers his left shoulder and upper arm in every "
               "view, so his left upper-arm mark is hidden under it. No palm-leaf bundle or stylus."),
        keep=("his broad, square, clean-shaven smiling face, thick white brows, bald crown with curly white side hair and its "
              "small knot, heavy gold hoop ear rings, his solid, rounded build with the slight paunch, the tulasi mala, the "
              "brass kundika with its long neck, the ankle-length off-white veshti with its madder-brown border, the "
              "peacock-teal sash and the deep madder-brown mantle with its teal border over his left shoulder"),
        fix=(" Correct one error in image 1: it paints a white mark on the mantle over his left arm; marks are only ever on "
             "skin, so his left upper-arm mark is hidden under the mantle."),
        not2="palm-leaf bundle and stylus at the sash",
        avoid="; a palm-leaf bundle or stylus at the sash; the mantle covering the centre of his lower back"),
}

# Redo overrides (2026-11-22): c1b for Neermel Nadappan, whose c1 front view repeated the lineup's three hands
# (staff hand + joined hands), U-shaped neck marks and the namam painted onto the headband.
REDO = {
    ("c1b", "neermel-nadappan"): dict(
        lead=("HANDS (most important): he has exactly TWO hands in every view. His RIGHT hand grips the staff; his LEFT "
              "hand alone is raised, palm flat and fingers together, in front of the LEFT side of his chest. The two hands "
              "NEVER meet and are never joined together (no two-handed anjali: the right hand is on the staff). NECK: the "
              "three neck marks are small upright white RECTANGLES like short bars, never U shapes, arches or horseshoes. "
              "HEADBAND: the teal headband sits high on the curls at the hairline; the namam is painted on the bare "
              "forehead skin below it and never continues onto the cloth. "),
        fix_extra=(" From image 1 take ONLY his face, hair, headband, ear rings, build, mala, staff, kacham, sash and "
                   "colours; ignore its hands and its neck marks completely."),
        avoid_extra=("; both hands joined together; a hand on the staff plus two joined hands; three hands; U-shaped, "
                     "arched or horseshoe neck marks; white paint on the headband")),
}

jobs = []
for cid, s in SPEC.items():
    if ONLY and cid not in ONLY:
        continue
    r = REDO.get((TAG, cid), {})
    s = dict(s, fix=s["fix"] + r.get("fix_extra", ""), avoid=s["avoid"] + r.get("avoid_extra", ""))
    d = LIB / cid / "sheet/style-c"
    stem = f"{cid}-S-turnaround-{TAG}-codex"
    md, png = d / f"{stem}.md", d / f"{stem}.png"
    assert not png.exists() and not md.exists(), png
    scene = (f"MODEL SHEET (turnaround) of {s['name']} as the Alvar's sishya (look S), on {PAPER}: {r.get('lead', '')}"
             f"{s['scene']} {SHAPES} {FEET}")
    cmd = [sys.executable, "-I", str(ROOT / "tools/build_prompt.py"), "--style", str(STYLE),
           "--char", f"{LIB / cid / 'gita.md'}::S", "--scene", scene, "--composition", TURN_COMP,
           "--refs", refs_text(s["keep"], s["fix"], s["not2"]), "--avoid", AVOID + s["avoid"]]
    md.write_text(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)
    refs = [LINEUPS / f"companions-sishyas-{cid}-crop.png", d / s["a_turn"], ANCHOR, DIAG]  # diagram always LAST
    for r in refs:
        assert r.exists(), r
    jobs.append(" ".join(str(x) for x in [md, png, *refs]))

q = QUEUE if TAG == "c1" else QUEUE.with_name(f"_sheet-queue-tm-sishyas-{TAG}.txt")
assert not q.exists(), q
q.write_text("\n".join(jobs) + "\n")
print(q)
print("\n".join(jobs))
