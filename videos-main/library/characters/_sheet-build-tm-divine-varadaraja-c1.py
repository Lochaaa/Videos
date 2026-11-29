"""Style C model sheets for kanchi-varadaraja (approved 2026-11-22, event 20261122-150008-ec75), batch "divine", the Perumal
method: painted ON the LOCKED Perumal sheets, changing only the lower LEFT hand (on the gada). Same pattern as
library/characters/_sheet-build-tm-divine-c1.py (perumal-padma-gada). Separate queue as asked by the showrunner."""
import subprocess, sys
from pathlib import Path
ROOT = Path("/Users/srikanthsamudrala/Documents/Projects/video-ai")
LIB = ROOT / "library/characters"
ANCHOR = ROOT / "films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png"
NAMAM = ROOT / "style/refs/tiruman-namam-face.png"
P_TURN = LIB / "perumal/sheet/style-c/perumal-turnaround-c1-codex.png"     # LOCKED, read only
P_EXPR = LIB / "perumal/sheet/style-c/perumal-expressions-c1-codex.png"    # LOCKED, read only
P_FACE = LIB / "perumal/sheet/style-c/perumal-element-face-c1.png"         # LOCKED, read only
AP = LIB / "kanchi-varadaraja/explorations/kanchi-varadaraja-explore-v1.png"
PAPER = "plain warm cream watercolour paper with soft torn painted edges and no scenery"
LEAN = "defined pectorals, pectoral contour lines, six-pack abs, visible abdominal muscles or muscle separation, bulging biceps or veins, bodybuilder or heroic-athlete physiques"
BASE_AVOID = "photorealism; 3D render; anime; any text, labels, numbers, captions, signatures or watermark; " + LEAN
TURN_COMP = "Four views in one row, evenly spaced, each head to toe, all at exactly the same scale and height on one ground line. Horizontal 3:2. No text, labels or numbers."
EXPR_COMP = "Six head-and-shoulders portraits in a neat 3x2 grid, same scale and lighting, no dividing lines with writing. Horizontal 3:2. No text, labels or numbers."
STYLE_REF = ("Image 2 is the STYLE ANCHOR: match only its ink-and-watercolour technique, line, washes and paper; never copy its people, "
             "faces, costumes, malas or the white forehead and body marks they wear.")
AVOID = (BASE_AVOID + "; any change to his face, eyes, smile, crown, skin colour, namam or ornaments; larger or heavily outlined eyes, a "
         "longer face or a wider smile; more or fewer than four arms; the chakra held with two or more fingers; body marks on the Lord; hollow "
         "U-shaped neck marks; marks on the back of the arm; Thayar missing from his chest or on his left side; the Srivatsa missing, golden, "
         "jewelled or perfectly geometric; a white or clear Kaustubha; bright cartoon blue skin; glossy or waxy skin; airbrushed gradients; "
         "bloom haze; Shaiva marks; horizontal stripes; a forehead namam that is not the squared Thenkalai U with a stem; a casual, comic or "
         "caricatured look; a lotus in his hand; abhaya with the left hand; a gada in the right hand; the lower left hand on the hip; a gada "
         "with its head at the top; a flat base or a round ball at the foot of the gada; any weapon or object other than the chakra, conch and "
         "gada; face marks or scars; the Trivikrama raised-leg pose")

jobs = []
def job(stem, scene, comp, refs_text, avoid, refs):
    d = LIB / "kanchi-varadaraja/sheet/style-c"; d.mkdir(parents=True, exist_ok=True)
    md, png = d / f"{stem}.md", d / f"{stem}.png"
    assert not png.exists() and not md.exists(), png
    out = subprocess.run([sys.executable, "-I", str(ROOT / "tools/build_prompt.py"), "--style", str(ROOT / "style/style-c.md"),
                          "--char", str(LIB / "kanchi-varadaraja/gita.md"), "--scene", scene, "--composition", comp,
                          "--refs", refs_text, "--avoid", avoid], capture_output=True, text=True, check=True).stdout
    md.write_text(out)
    for r in refs:
        assert Path(r).exists(), r
    jobs.append(" ".join([str(md), str(png)] + [str(r) for r in refs]))

hand = ("the LOWER LEFT hand hangs down at his left side and rests palm down on the small rounded knob at the top of the slender, ridged "
        "golden gada, which stands upright at his left side beside his lotus pedestal, its fluted head at the BOTTOM tapering to a POINTED TIP "
        "that touches the ground (no hand on the hip)")
job("kanchi-varadaraja-turnaround-c1-codex",
    f"MODEL SHEET (turnaround) of Varadaraja of Kanchi on {PAPER}, painted ON image 3, the LOCKED Perumal turnaround: keep its four full-body "
    "views of the same Lord side by side at the same scale, each standing on his pink lotus (FRONT, THREE-QUARTER, SIDE PROFILE and BACK), "
    "with the same order, poses, angles, scale and spacing, and his face, crown, hair, skin, namam, ornaments, garland, silks and chest (the "
    "slightly dark Srivatsa triangle, the small golden Thayar on his right chest, the lotus-red Kaustubha) EXACTLY as in image 3, his upper "
    "hands as in image 3 (the flaming chakra balanced on the raised upper-right index finger alone, the white conch in the upper left hand) and "
    f"his LOWER RIGHT hand raised in abhaya as in image 3. Change ONLY his LOWER LEFT hand in every view, to that of image 1: {hand}. The gada "
    "is always at his LEFT side (in the FRONT view on the viewer's right; in the BACK view on the viewer's left). Serene, majestic and "
    "compassionate, the giver of boons.",
    TURN_COMP,
    "Image 1 is the DIRECTOR-APPROVED design of this form: keep EXACTLY its lower left hand on the gada with its pointed tip, its abhaya, and "
    f"its colours. {STYLE_REF} Image 3 is the LOCKED Perumal turnaround (approved Style C): the four views, their layout and his whole figure "
    "are taken from it; only the lower left hand differs. Image 4 is his LOCKED FACE close-up: every face must match it. Image 5 (the last) is "
    "a NAMAM DIAGRAM: copy only the exact shape of the white forehead mark (squared U with a flat base, a short stem onto the nose, the "
    "red-orange line in the centre); the Lord wears no body marks. Marks are painted in the same technique and light as the skin.",
    AVOID, [AP, ANCHOR, P_TURN, P_FACE, NAMAM])
job("kanchi-varadaraja-expressions-c1-codex",
    f"EXPRESSION SHEET of Varadaraja of Kanchi on {PAPER}, painted ON image 3, the LOCKED Perumal expressions sheet: six head-and-shoulders "
    "portraits of the same Lord with the same 3x2 layout, framing and scale, and his face, crown, hair, namam, makara earrings, necklaces, "
    "garland and chest (the slightly dark Srivatsa triangle, the small golden Thayar on his right chest, the lotus-red Kaustubha) EXACTLY as in "
    "image 3, each turned slightly toward the viewer: top row (1) serene and majestic, (2) compassion, a gentle smile, (3) tender, eyes lowered "
    "toward a devotee; bottom row (4) gracious, granting a boon, a warm smile with the lips just parted, (5) speaking softly, as in the "
    "devotee's dream, (6) eyes closed in serene bliss. Dignified and compassionate in every portrait; never casual, comic or laughing.",
    EXPR_COMP,
    "Image 1 is the DIRECTOR-APPROVED design of this form (his face and finery are the locked Perumal's). "
    f"{STYLE_REF} Image 3 is the LOCKED Perumal expressions sheet (approved Style C): layout, framing and his face, crown and chest are taken "
    "from it. Image 4 is his LOCKED FACE close-up: every face must match it. Image 5 (the last) is a NAMAM DIAGRAM: copy only the exact shape "
    "of the white forehead mark; the Lord wears no body marks. Marks are painted in the same technique and light as the skin.",
    AVOID + "; a broad laugh or open-mouthed grin", [AP, ANCHOR, P_EXPR, P_FACE, NAMAM])

q = LIB / "_sheet-queue-tm-divine-varadaraja-c1.txt"
assert not q.exists()
q.write_text("\n".join(jobs) + "\n")
print(q); print(len(jobs), "jobs")
