"""Showrunner 2026-11-22, batch b4: Chola king sheets (v3a), Nizhalil look S upright (c1b), Bhaktavatsala turnaround c1c (legs from v2)."""
import subprocess, sys, re
from pathlib import Path
ROOT = Path("/Users/srikanthsamudrala/Documents/Projects/video-ai"); LIB = ROOT / "library/characters"
ANCHOR = ROOT / "films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png"; TIRU = ROOT / "style/refs/tiruman-thenkalai-diagram.png"
NAMAM = ROOT / "style/refs/tiruman-namam-face.png"
PAPER = "plain warm cream watercolour paper with soft torn painted edges and no scenery"
LEAN = "defined pectorals, pectoral contour lines, six-pack abs, visible abdominal muscles or muscle separation, bulging biceps or veins, bodybuilder or heroic-athlete physiques"
BASE = "photorealism; 3D render; anime; any text, labels, numbers, captions, signatures or watermark; " + LEAN
TURN = "Four views in one row, evenly spaced, each head to toe, all at exactly the same scale and height on one ground line. Horizontal 3:2. No text, labels or numbers."
EXPR = "Six head-and-shoulders portraits in a neat 3x2 grid, same scale and lighting, no dividing lines with writing. Horizontal 3:2. No text, labels or numbers."
STYLE_REF = "Image 2 is the STYLE ANCHOR: match only its ink-and-watercolour technique, line, washes and paper; never copy its people, faces, costumes, malas or the white forehead and body marks they wear."
jobs = []
def bp(char, scene, comp, refs, avoid):
    return subprocess.run([sys.executable, "-I", str(ROOT / "tools/build_prompt.py"), "--style", str(ROOT / "style/style-c.md"), "--char", str(char),
                           "--scene", scene, "--composition", comp, "--refs", refs, "--avoid", avoid], capture_output=True, text=True, check=True).stdout
def add(md, text, refs):
    md = Path(md); png = md.with_suffix(".png"); assert not md.exists() and not png.exists(), md
    md.write_text(text); jobs.append(" ".join([str(md), str(png)] + [str(r) for r in refs]))
# Chola king
d = LIB / "chola-king"; ap = d / "explorations/chola-king-explore-v3a.png"
keep = ("his face, drooping grey moustache, heavy-set build, the short cylindrical Pallava-period crown, the broad jewelled collar, layered gold necklaces, armlets, heavy ear ornaments, bangles, "
        "the jewelled waist belt, the madder-red upper cloth and sash, the cream veshti with its red border and the tiger banner on its staff")
refs = f"Image 1 is the DIRECTOR-APPROVED design: keep {keep} EXACTLY. {STYLE_REF}"
av = BASE + "; any change to his face, crown, ornaments or colours compared with image 1; a tall god-crown; Mughal or modern jewellery; a sacred thread; forehead or body marks; footwear; a cruel or comic look"
add(d / "sheet/style-c/chola-king-turnaround-c1-codex.md", bp(d / "gita.md::A",
    f"MODEL SHEET (turnaround) of the Chola king on {PAPER}: four full-body views of the same king side by side at the same scale, in a dignified, upright neutral standing pose, his left hand resting on the staff of the tiger banner: FRONT, THREE-QUARTER (turned to his right), SIDE PROFILE (facing right) and BACK (the back of the crown, the collar's clasp, the knot of the sash and the hang of the upper cloth). Regal, proud and just; never cruel or comic.",
    TURN, refs, av), [ap, ANCHOR])
add(d / "sheet/style-c/chola-king-expressions-c1-codex.md", bp(d / "gita.md::A",
    f"EXPRESSION SHEET of the Chola king on {PAPER}: six head-and-shoulders portraits of the same king with his crown, each turned slightly toward the viewer: top row (1) regal and composed, (2) warm praise, pleased with a young warrior, (3) stern displeasure; bottom row (4) anger, commanding, mouth open, (5) wary respect toward a rival, (6) gracious, bestowing an honour. Dignified in every portrait; never comic.",
    EXPR, refs, av), [ap, ANCHOR])
# Nizhalil S upright
d = LIB / "nizhalil-odhunguvan"; src = (d / "sheet/style-c/nizhalil-odhunguvan-S-turnaround-c1-codex.md").read_text()
s = re.sub(r"^CHARACTER: .*$", lambda m: "CHARACTER: " + subprocess.run([sys.executable, "-c", f"import sys; sys.path.insert(0,'{ROOT}/tools'); import build_prompt as b; from pathlib import Path; print(b.quoted_block(Path('{d}/gita.md'), 'S'))"], capture_output=True, text=True, check=True).stdout.strip(), src, count=1, flags=re.M)
a, b = s.split("\n\nCOMPOSITION:", 1)
a += (" ONE CHANGE from the earlier sheet attempt: his STANCE. In all four views he stands UPRIGHT and at ease like an ordinary devotee: legs STRAIGHT (knees not bent), feet close together and flat on the ground, back straight, shoulders relaxed; no crouch, no bowed or crooked legs."
      " Everything else (face, hood down, dark shawl, tiruman with red lines, tulasi mala, cymbals, teal sash, lower cloth) as before.")
b = b.replace("AVOID: ", "AVOID: a crouch, bent or crooked knees, bowed legs, a hunched back; ", 1)
add(d / "sheet/style-c/nizhalil-odhunguvan-S-turnaround-c1b-codex.md", a + "\n\nCOMPOSITION:" + b,
    [ROOT / "films/thirumangai-alvar/characters/_lineups/companions-sishyas-nizhalil-odhunguvan-crop.png", d / "sheet/style-c/nizhalil-odhunguvan-turnaround-c1-codex.png", ANCHOR, TIRU])
# Bhaktavatsala c1c
d = LIB / "thiruninravur-bhaktavatsala"; s = (d / "sheet/style-c/thiruninravur-bhaktavatsala-turnaround-c1b-codex.md").read_text()
pre, rest = s.split("\n\nSCENE:", 1); sc, rest2 = rest.split("\n\nCOMPOSITION:", 1)
sc = ("SCENE: TASK: EDIT image 1, his turnaround sheet. Keep EVERYTHING in image 1 exactly as it is (views 1, 3 and 4 completely; in view 2 the whole figure above the knees) except this ONE CHANGE: the LOWER LEGS AND FEET of VIEW 2 (the three-quarter view, second from the left). "
      "The director still sees two right feet there. COPY the lower legs and feet of image 3 (his DIRECTOR-APPROVED exploration, which shows the same stepping pose from a similar three-quarter angle with correct feet) into view 2, matching their positions, angles and toes: one foot on the pink lotus, the other stepping forward onto the ground. "
      "Anatomy check: his RIGHT foot and his LEFT foot are mirror images of each other; on each foot the BIG TOE is on the side nearer the other foot and the smallest toe on the far side; the forward foot, seen from this angle, shows its inner arch.")
add(d / "sheet/style-c/thiruninravur-bhaktavatsala-turnaround-c1c-codex.md", pre + "\n\n" + sc + "\n\nCOMPOSITION:" + rest2.replace("Image 1 is his EARLIER TURNAROUND sheet to edit: keep everything except view 2's feet.", "Image 1 is his turnaround sheet to edit: keep everything except view 2's lower legs and feet.", 1),
    [d / "sheet/style-c/thiruninravur-bhaktavatsala-turnaround-c1b-codex.png", ANCHOR, d / "explorations/thiruninravur-bhaktavatsala-explore-v2.png", LIB / "perumal/sheet/style-c/perumal-element-face-c1.png", NAMAM])
q = LIB / "_sheet-queue-tm-b4-c1.txt"; assert not q.exists(); q.write_text("\n".join(jobs) + "\n"); print(q, len(jobs))
