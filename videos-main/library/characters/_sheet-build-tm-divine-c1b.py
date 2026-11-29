"""Batch "divine" c1b redos (2026-11-22), after checking the c1 sheets:
- thayar turnaround: the side view put the lotus in her LEFT (far) hand -> redo with the side view spelled out;
- vedupari-bride turnaround + expressions: the small white V under her red line survived -> redo with a drawn
  forehead-mark diagram (refs/bride-forehead-mark-diagram.png, drawn here) as the LAST reference;
- vedupari-party lineup: the two younger men show pectoral and abdominal lines (gita: soften at sheet stage) -> ONE CHANGE.
Pattern: library/characters/_sheet-build-tm-divine-c1.py."""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path("/Users/srikanthsamudrala/Documents/Projects/video-ai")
LIB = ROOT / "library/characters"
ANCHOR = ROOT / "films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png"
DIAGRAM = ROOT / "style/refs/tiruman-thenkalai-diagram.png"
PAPER = "plain warm cream watercolour paper with soft torn painted edges and no scenery"
LEAN = "defined pectorals, pectoral contour lines, six-pack abs, visible abdominal muscles or muscle separation, bulging biceps or veins, bodybuilder or heroic-athlete physiques"
BASE_AVOID = "photorealism; 3D render; anime; any text, labels, numbers, captions, signatures or watermark; " + LEAN
TURN_COMP = "Four views in one row, evenly spaced, each head to toe, all at exactly the same scale and height on one ground line. Horizontal 3:2. No text, labels or numbers."
EXPR_COMP = "Six head-and-shoulders portraits in a neat 3x2 grid, same scale and lighting, no dividing lines with writing. Horizontal 3:2. No text, labels or numbers."
STYLE_REF = ("Image 2 is the STYLE ANCHOR: match only its ink-and-watercolour technique, line, washes and paper; never copy its people, "
             "faces, costumes, malas or the white forehead and body marks they wear.")

# ---- the bride's forehead-mark diagram (flat shapes, no text; same look as style/refs/tiruman-namam-face.png)
MARK = LIB / "vedupari-bride/refs/bride-forehead-mark-diagram.png"
if not MARK.exists():
    MARK.parent.mkdir(parents=True, exist_ok=True)
    W, H = 460, 630
    im = Image.new("RGB", (W, H), (238, 227, 204)); d = ImageDraw.Draw(im)
    cx = W // 2
    d.ellipse((20, 40, W - 20, H - 20), fill=(168, 112, 72))                 # face
    d.chord((15, 0, W - 15, 210), 180, 360, fill=(34, 26, 22))                # hair cap
    d.rectangle((15, 100, W - 15, 112), fill=(34, 26, 22))
    d.rectangle((cx - 7, 150, cx + 7, 300), fill=(208, 74, 40))               # thin vertical red-orange srichurnam line
    d.rounded_rectangle((cx - 26, 308, cx + 26, 322), radius=6, fill=(242, 235, 221))  # tiny HORIZONTAL white dash below it
    d.arc((85, 300, 205, 360), 200, 340, fill=(34, 26, 22), width=6)         # brows
    d.arc((255, 300, 375, 360), 200, 340, fill=(34, 26, 22), width=6)
    d.ellipse((105, 352, 175, 378), fill=(34, 26, 22)); d.ellipse((285, 352, 355, 378), fill=(34, 26, 22))  # eyes
    d.line((cx, 380, cx - 12, 450, cx + 6, 458), fill=(110, 70, 45), width=4)  # nose
    d.arc((180, 470, 280, 525), 20, 160, fill=(110, 50, 45), width=5)        # mouth
    im.save(MARK)
    (MARK.parent / "bride-forehead-mark-diagram.md").write_text(
        "Drawn by `library/characters/_sheet-build-tm-divine-c1b.py` (2026-11-22): a flat diagram of the bride's forehead mark "
        "as her block gives it (one thin vertical red-orange srichurnam line and, just below it, a very small, short horizontal "
        "white dash). Reference for mark SHAPE and PLACEMENT only; attach LAST. Not a design.\n")

jobs = []
def job(cid, stem, chars, scene, comp, refs_text, avoid, refs):
    d = LIB / cid / "sheet/style-c"
    md, png = d / f"{stem}.md", d / f"{stem}.png"
    assert not png.exists() and not md.exists(), png
    cmd = [sys.executable, "-I", str(ROOT / "tools/build_prompt.py"), "--style", str(ROOT / "style/style-c.md")]
    for c in chars:
        cmd += ["--char", f"{LIB / cid / 'gita.md'}{'::' + c if c else ''}"]
    cmd += ["--scene", scene, "--composition", comp, "--refs", refs_text, "--avoid", avoid]
    md.write_text(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)
    for r in refs:
        assert Path(r).exists(), r
    jobs.append(" ".join([str(md), str(png)] + [str(r) for r in refs]))

# ---- Thayar turnaround c1b: the side view's hands
cid, ap = "thayar", LIB / "thayar/explorations/thayar-explore-v1a.png"
prev = LIB / "thayar/sheet/style-c/thayar-turnaround-c1-codex.png"
keep = ("her face, golden skin, kajal-lined lotus eyes, the single thin vertical red-orange srichurnam line on her forehead (no white mark), "
        "the jewelled golden karanda-makuta crown, her long wavy black hair, the round gold ear ornaments, the small nose ornament, the necklaces "
        "with the lotus pendant, armlets, bangles and waist belt, the long white-and-pink garland, the deep lotus-red silk saree with its broad "
        "gold border in the old Tamil drape with the elbow-length red blouse, the golden anklets, the soft golden prabha and her pink lotus pedestal")
job(cid, "thayar-turnaround-c1b-codex", ["A"],
    f"MODEL SHEET (turnaround) of Thayar, the Divine Mother, on {PAPER}: four full-body views of the same goddess side by side at the same "
    "scale, each standing on her own pink lotus in her calm, graceful pose with a very gentle sway. In EVERY view the half-open pink lotus is in "
    "her RIGHT hand, raised at shoulder height, and her LEFT hand is lowered in varada, open palm toward the front, fingers pointing down; the "
    "hands never swap. FRONT: the lotus on the viewer's left. THREE-QUARTER (turned toward the viewer's right): the lotus hand nearest to us. "
    "SIDE PROFILE (facing the viewer's right, so her RIGHT side is toward us): her NEAR arm, the RIGHT arm, raises the lotus at shoulder height "
    "in front of her face line, and her far LEFT arm is lowered in varada, mostly hidden behind her body. BACK: her long wavy black hair falling "
    "down her back to the waist, the back of the crown, the pallu and its gold border falling from her left shoulder, the lotus hand on the "
    "viewer's right. Serene, gracious and motherly.",
    TURN_COMP,
    f"Image 1 is the DIRECTOR-APPROVED design: keep {keep} EXACTLY. {STYLE_REF} Image 3 is the previous try of this sheet: keep its FRONT, "
    "THREE-QUARTER and BACK views, its layout and scale; ONE CHANGE: in its SIDE PROFILE the lotus was wrongly in her left (far) hand; redraw "
    "that view with the lotus in her near RIGHT hand as described.",
    BASE_AVOID + "; the lotus in her LEFT hand in any view; the hands swapped; any change to her face, skin, forehead mark, crown, jewels, "
    "saree colour or drape compared with image 1; blue or dark skin; more than two arms; a conch, discus or any weapon; a white namam or any "
    "white forehead mark; glamour or beauty-filter treatment, heavy make-up, glossy lips, a revealing drape, a bare midriff, sheer cloth or a "
    "sensual pose; a modern saree drape; Shaiva marks; horizontal stripes",
    [ap, ANCHOR, prev])

# ---- Vedupari bride c1b: the forehead mark, with the drawn diagram LAST
cid, ap = "vedupari-bride", LIB / "vedupari-bride/explorations/vedupari-bride-explore-v2a.png"
mark = ("one thin, vertical red-orange srichurnam line between her brows, standing alone on bare skin, and, just below its lower end, a "
        "TINY, FLAT, HORIZONTAL white dash, about three times as wide as the red line and no taller than the red line is wide; the red line is "
        "NOT enclosed, framed or underlined by any white V, U, Y, chevron, triangle or shield shape, and there is no other white on her forehead")
keep = ("her face (Thayar's face), warm golden-brown skin, the low bun with jasmine and its small gold hair ornament, the nethi chutti, the "
        "small gold nose ornament, the gold ear ornaments, the short gold necklace and the longer thin chain, the gold bangles, the slim gold "
        "waist belt, the madder-red silk saree with its broad gold border in the old Tamil drape with the elbow-length red blouse, the "
        "jasmine-and-red-flower garland and the thin silver anklets")
br_ref = (f"Image 1 is the DIRECTOR-APPROVED design: keep {keep} EXACTLY. ONE CHANGE from image 1: her forehead mark is {mark}; the white V "
          f"under her red line in image 1 is WRONG and must not be copied. {STYLE_REF} Image 3 (the last) is a FOREHEAD MARK DIAGRAM: copy only "
          "the shape and placement of the mark from it (the thin red-orange vertical line and the tiny flat white dash just below it); ignore "
          "its flat face, colours and features.")
br_av = (BASE_AVOID + "; a white V, U, Y, chevron, triangle or shield shape on the forehead; white around or behind the red line; a white "
         "namam; a round red dot; any change to her face, hair, jewels, saree colour or drape compared with image 1 other than the forehead mark; "
         "a crown; four arms; a lotus in her hands; a lotus pedestal; a halo, aura or golden glow; a thali; toe rings; heavy bridal make-up; "
         "glossy lips; a revealing drape, a bare midriff or sheer cloth; a coy or flirtatious look; a modern saree drape; fear or comedy")
job(cid, "vedupari-bride-turnaround-c1b-codex", ["A"],
    f"MODEL SHEET (turnaround) of the Vedupari bride on {PAPER}: four full-body views of the same young woman side by side at the same scale, "
    "standing calmly on the paper ground (no lotus), gently holding the end of her wedding garland with both hands at her waist, barefoot: "
    "FRONT, THREE-QUARTER (turned toward the viewer's left), SIDE PROFILE (facing the viewer's left, the pallu over her left shoulder) and "
    "BACK (the low bun at the nape wound with jasmine and its small gold hair ornament, the pallu falling down her back from her left shoulder, "
    f"the pleats and gold border of the old Tamil drape). Her forehead mark wherever her face shows: {mark}. Shy but serene and composed.",
    TURN_COMP, br_ref, br_av, [ap, ANCHOR, MARK])
job(cid, "vedupari-bride-expressions-c1b-codex", ["A"],
    f"EXPRESSION SHEET of the Vedupari bride on {PAPER}: six head-and-shoulders portraits of the same young woman, each turned slightly toward "
    "the viewer: top row (1) serene and composed, (2) shy, a gentle smile with lowered eyes, (3) calm and unafraid, a steady look; bottom row "
    f"(4) quiet compassion, (5) a warm smile toward her husband, (6) eyes closed in quiet prayer. Her forehead mark identical in all six: {mark}; "
    "nethi chutti, nose ornament, ear ornaments and necklaces identical too. Dignified; never afraid, coy, flirtatious or comic.",
    EXPR_COMP, br_ref, br_av, [ap, ANCHOR, MARK])

# ---- Vedupari party lineup c1b: smooth torsos
cid, ap = "vedupari-party", LIB / "vedupari-party/explorations/vedupari-party-explore-v1.png"
prev = LIB / "vedupari-party/sheet/style-c/vedupari-party-lineup-turnaround-c1-codex.png"
aunt_mark = ("On her forehead a single thin, vertical red-orange srichurnam line between her brows and, just below it, a very small, short "
             "horizontal line of white thiruman (white clay); no other marks.")
keep = ("each person's face, hair, skin, marks, costume colours and jewel box: the elder (cream and maroon, grey hair knot, tulasi mala, round "
        "lidded brass casket), the aunt (rust-orange saree with a deep-green border and green blouse, jasmine bun, small inlaid wooden box), the "
        "young relative (white veshti with green-and-gold border, leaf-green waist cloth, brass-cornered wooden chest on his right shoulder), the "
        "attendant (white head cloth, off-white tucked cloth with a knotted sash, carrying pole with two lidded brass boxes)")
job(cid, "vedupari-party-lineup-turnaround-c1b-codex", ["A", "B", "C", "D"],
    f"LINEUP MODEL SHEET (front and back) of the four members of the Vedupari wedding party on {PAPER}, as in image 3: TOP ROW the four in FRONT "
    "view, left to right: the elder with the round brass casket (first CHARACTER), the aunt with the small inlaid box (second), the young "
    "relative with the brass-cornered chest on his right shoulder (third), the attendant with the carrying pole and two brass boxes (fourth); "
    "BOTTOM ROW the same four in BACK view, in the same order and at the same scale. ONE CHANGE from image 3: the men's BODIES. The young "
    "relative, the attendant and the elder have smooth, softly modelled, ordinary torsos: each chest drawn as one simple flat plane with NO "
    "pectoral shapes, NO nipple-and-pec contour lines and NO muscle separation; plain, slim stomachs with NO abdominal lines; arms of normal "
    "thickness with smooth contours; their backs smooth, with no muscle grooves. The white marks stay exactly where they are (as in the tiruman "
    f"diagram). {aunt_mark} Calm, gracious and slightly too serene to be ordinary people, but plainly human.",
    "Two rows of four full-body figures, evenly spaced with no overlap, all at exactly the same scale: top row front views, bottom row back "
    "views in the same order. Horizontal 3:2. No text, labels or numbers.",
    f"Image 1 is the DIRECTOR-APPROVED lineup: keep {keep} EXACTLY. {STYLE_REF} Image 3 is the previous try of this sheet: keep its layout, "
    "poses, faces, costumes and jewel boxes; do NOT keep the muscle lines on the men's chests, stomachs and backs. Image 4 (the last) is the "
    "TIRUMAN DIAGRAM: it governs only the shape and placement of the white marks on the three men; the aunt wears only the small forehead lines described.",
    BASE_AVOID + "; nipples drawn as dark dots; any change to their faces, costumes, colours or jewel boxes compared with image 1; crowns, "
    "halos or auras; blue skin; four arms; a conch, discus or any weapon; a bride or bridegroom among them; modern items (metal trunks, modern "
    "padlocks, glass, steel); footwear; stitched shirts; Vadakalai, horizontal or Shaiva marks; a sacred thread on the attendant; a thread over "
    "the right shoulder; a white namam on the woman; caricature",
    [ap, ANCHOR, prev, DIAGRAM])

q = LIB / "_sheet-queue-tm-divine-c1b.txt"
assert not q.exists()
q.write_text("\n".join(jobs) + "\n")
print(q); print(len(jobs), "jobs")
