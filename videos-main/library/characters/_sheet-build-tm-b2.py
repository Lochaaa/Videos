"""Showrunner 2026-11-22, batch b2 (director batch b-20261122-152116-5e20): A2 expressions c1b (red line), Sambandar sheets
(v2b), Bhaktavatsala stepping turnaround (v2), old Vaishnava woman turnaround (v1c), companions-as-sishyas lineup exploration."""
import json, re, subprocess, sys
from pathlib import Path
from PIL import Image
ROOT = Path("/Users/srikanthsamudrala/Documents/Projects/video-ai"); LIB = ROOT / "library/characters"
ANCHOR = ROOT / "films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png"
TIRU = ROOT / "style/refs/tiruman-thenkalai-diagram.png"; NAMAM = ROOT / "style/refs/tiruman-namam-face.png"
WMARK = LIB / "vedupari-bride/refs/bride-forehead-mark-diagram.png"
PAPER = "plain warm cream watercolour paper with soft torn painted edges and no scenery"
LEAN = "defined pectorals, pectoral contour lines, six-pack abs, visible abdominal muscles or muscle separation, bulging biceps or veins, bodybuilder or heroic-athlete physiques"
BASE = "photorealism; 3D render; anime; any text, labels, numbers, captions, signatures or watermark; " + LEAN
TURN = "Four views in one row, evenly spaced, each head to toe, all at exactly the same scale and height on one ground line. Horizontal 3:2. No text, labels or numbers."
EXPR = "Six head-and-shoulders portraits in a neat 3x2 grid, same scale and lighting, no dividing lines with writing. Horizontal 3:2. No text, labels or numbers."
STYLE_REF = "Image 2 is the STYLE ANCHOR: match only its ink-and-watercolour technique, line, washes and paper; never copy its people, faces, costumes, malas or the white forehead and body marks they wear."
jobs = []
def bp(char, scene, comp, refs, avoid, cast=None):
    args = [sys.executable, "-I", str(ROOT / "tools/build_prompt.py"), "--style", str(ROOT / "style/style-c.md")]
    if cast: args += ["--cast", str(cast)]
    args += ["--char", str(char), "--scene", scene, "--composition", comp, "--refs", refs, "--avoid", avoid]
    return subprocess.run(args, capture_output=True, text=True, check=True).stdout
def add(md, text, refs):
    md = Path(md); png = md.with_suffix(".png"); assert not md.exists() and not png.exists(), md
    md.parent.mkdir(parents=True, exist_ok=True); md.write_text(text); jobs.append(" ".join([str(md), str(png)] + [str(r) for r in refs]))

# 1) A2 expressions c1b: the red srichurnam line must be RED
src = LIB / "thirumangai-alvar/sheet/style-c/thirumangai-alvar-A2-expressions-c1-codex.md"; t = src.read_text()
a, b = t.split("\n\nCOMPOSITION:", 1)
a += (" ONE CHANGE from the earlier sheet attempt: the COLOUR of the thin centre line in every mark. In all six portraits the line down the centre of the forehead namam"
      " and of every body mark is a clear, saturated VERMILION RED (red-orange srichurnam, like red kumkum), clearly red against the white clay and the brown skin;"
      " never yellow, ochre, gold, orange-yellow or pale, and never lost in the warm light.")
b = b.replace("AVOID: ", "AVOID: a yellow, ochre, golden or pale centre line in the marks; ", 1)
add(src.with_name("thirumangai-alvar-A2-expressions-c1b-codex.md"), a + "\n\nCOMPOSITION:" + b,
    [LIB / "thirumangai-alvar/explorations/thirumangai-alvar-A2-explore-v5a.png", ANCHOR, TIRU])

# 2) Thirugnanasambandar sheets from v2b
cid = "thirugnanasambandar"; d = LIB / cid; ap = d / "explorations/thirugnanasambandar-explore-v2b.png"
keep = ("his face (a youth of sixteen, longer, leaner face, no beard or moustache), the curly hair in a small top knot with its gold band, the three horizontal lines of holy ash on forehead, chest and arms, "
        "the rudraksha mala, the sacred thread over his LEFT shoulder, the gold ear rings and bangles, the belt of small gold bells, the white veshti with its gold border, the small golden cymbals on their red cord and the vel")
refs = f"Image 1 is the DIRECTOR-APPROVED design: keep {keep} EXACTLY. {STYLE_REF}"
av = (BASE + "; any Vaishnava mark: no U-shaped namam, no vertical white or red forehead line; ash lines that are vertical, or more or fewer than three; a red dot; a crown; a beard or moustache;"
      " a small child or a chubby child's face; the vel raised, pointed or brandished; a trident; a sword or shield; footwear")
add(d / f"sheet/style-c/{cid}-turnaround-c1-codex.md", bp(d / "gita.md::A",
    f"MODEL SHEET (turnaround) of Thirugnanasambandar on {PAPER}: four full-body views of the same youth side by side at the same scale, in a calm, graceful neutral standing pose, the vel held upright in his right hand with its butt on the ground and the cymbals in his left: FRONT, THREE-QUARTER (turned to his right), SIDE PROFILE (facing right) and BACK (the top knot with its gold band, the sacred thread over the left shoulder, the ash lines on the back of the arms, the knot of the veshti). Full respect: the young saint of the Shaiva tradition.",
    TURN, refs, av), [ap, ANCHOR])
add(d / f"sheet/style-c/{cid}-expressions-c1-codex.md", bp(d / "gita.md::A",
    f"EXPRESSION SHEET of Thirugnanasambandar on {PAPER}: six head-and-shoulders portraits of the same youth, each turned slightly toward the viewer: top row (1) radiant joy, (2) singing a hymn, mouth open, (3) serene and wise; bottom row (4) warm respect, greeting an honoured guest, (5) listening with keen interest, (6) eyes closed in devotion. Luminous and dignified; never comic.",
    EXPR, refs, av), [ap, ANCHOR])

# 3) Thiruninravur Bhaktavatsala: stepping turnaround painted on the locked Perumal turnaround (expressions = the locked Perumal's)
cid = "thiruninravur-bhaktavatsala"; d = LIB / cid; ap = d / "explorations/thiruninravur-bhaktavatsala-explore-v2.png"
refs = (f"Image 1 is the DIRECTOR-APPROVED design of this form (v2): keep its stepping pose, the swinging garland and its correct legs and feet (one left, one right). {STYLE_REF} "
        "Image 3 is the LOCKED Perumal turnaround (approved Style C): his whole figure, face, crown, ornaments, silks, chest and all four hands are taken from it; only the legs and the garland move. "
        "Image 4 is his LOCKED FACE close-up: every face must match it. Image 5 (the last) is a NAMAM DIAGRAM: copy only the exact shape of the white forehead mark; the Lord wears no body marks.")
av = (BASE + "; any change to his face, crown, skin colour, namam, ornaments or hands; more or fewer than four arms; the chakra held with two or more fingers; body marks on the Lord;"
      " two left feet or two right feet, big toes on the outer side of the feet, twisted or crossed legs; Thayar missing from his chest or on his left side; bright cartoon blue skin; a casual or comic expression")
add(d / f"sheet/style-c/{cid}-turnaround-c1-codex.md", bp(d / "gita.md",
    f"MODEL SHEET (turnaround) of Bhaktavatsala Perumal of Thiruninravur on {PAPER}, painted ON image 3, the LOCKED Perumal turnaround: four full-body views of the same Lord side by side at the same scale (FRONT, THREE-QUARTER, SIDE PROFILE and BACK), with his face, crown, hair, skin, namam, ornaments, silks, chest and ALL FOUR hands exactly as in image 3, but in every view in the gentle walking step of image 1: his right foot still on the pink lotus and his left foot stepping forward off it onto the ground, the garland swinging slightly with the step; in the SIDE PROFILE the stride reads clearly (front foot flat, back heel lifting). Each view has one left leg and one right leg with the big toes on the inner side. The Lord who goes after the Alvar to receive his hymn: compassionate and eager, still majestic.",
    TURN, refs, av), [ap, ANCHOR, LIB / "perumal/sheet/style-c/perumal-turnaround-c1-codex.png", LIB / "perumal/sheet/style-c/perumal-element-face-c1.png", NAMAM])

# 4) Old Vaishnava woman turnaround from v1c
cid = "old-vaishnava-woman"; d = LIB / cid; ap = d / "explorations/old-vaishnava-woman-explore-v1c.png"
refs = (f"Image 1 is the DIRECTOR-APPROVED design: keep her face, white hair, the SHORT forehead mark (a short red srichurnam line with a tiny white dash below), ear studs, tulasi mala, the ochre saree with its red border and its drape, and the small cloth-wrapped bundle (her covered Vamana murti) held to her chest EXACTLY. {STYLE_REF} "
        "Image 3 (the last) is a MARK DIAGRAM: copy only the exact shape and proportions of her forehead mark.")
av = BASE + "; a long red line reaching up the forehead (sindoor-like); a missing white dash; a round red dot; a pitiful or comic look; uncovering the bundle; footwear; a modern saree drape"
add(d / f"sheet/style-c/{cid}-turnaround-c1-codex.md", bp(d / "gita.md::A",
    f"MODEL SHEET (turnaround) of the old Vaishnava woman of Sirkazhi on {PAPER}: four full-body views of the same small, slightly bent old woman side by side at the same scale, holding the covered bundle to her chest with both hands: FRONT, THREE-QUARTER (turned to her left), SIDE PROFILE (facing left, showing her slight stoop) and BACK (her white hair knot and the back of the drape). Lively, proud and warm; never pitiful or comic.",
    TURN, refs, av), [ap, ANCHOR, WMARK])

# 5) Companions as the Alvar's sishyas: lineup exploration (one composite identity ref of their approved front views)
fronts = [LIB / "neermel-nadappan/sheet/style-c/neermel-nadappan-turnaround-c1-codex.png", LIB / "nizhalil-odhunguvan/sheet/style-c/nizhalil-odhunguvan-turnaround-c1-codex.png",
          LIB / "thaladhuvan/sheet/style-c/thaladhuvan-A-turnaround-c1-codex.png", LIB / "tholavazhakkan/sheet/style-c/tholavazhakkan-turnaround-c1-codex.png"]
crops = []
for f in fronts:
    im = Image.open(f).convert("RGB"); w, h = im.size; crops.append(im.crop((0, 0, w // 4, h)))
H = max(c.height for c in crops); comp = Image.new("RGB", (sum(c.width for c in crops), H), "white"); x = 0
for c in crops: comp.paste(c, (x, 0)); x += c.width
lineups = ROOT / "films/thirumangai-alvar/characters/_lineups"; lineups.mkdir(parents=True, exist_ok=True)
compf = lineups / "companions-front-views-ref.png"; assert not compf.exists(); comp.save(compf)
chars = [LIB / f"{c}/gita.md::A" for c in ["neermel-nadappan", "nizhalil-odhunguvan", "thaladhuvan", "tholavazhakkan"]]
args = [sys.executable, "-I", str(ROOT / "tools/build_prompt.py"), "--style", str(ROOT / "style/style-c.md")]
for c in chars: args += ["--char", str(c)]
scene = ("LINEUP (character exploration) of Kaliyan's four companions years later, now the DISCIPLES (sishyas) of Thirumangai Alvar, on plain warm cream watercolour paper with soft torn painted edges and no scenery: "
         "the four men of the CHARACTER blocks, left to right in the order of image 1 (the tall youth, the hooded slight man, the short round man, the broad white-haired pleader), each the SAME person as in image 1 "
         "(same face, hair, build, skin and colours) but changed into a disciple: (1) each now wears the full Thenkalai tiruman, the twelve white clay marks with the red-orange srichurnam line, exactly as in the LAST image; "
         "(2) a mala of tulasi beads at the neck; (3) their raiding things are gone (no tool pouch, dagger or rope); instead the tall youth holds his bamboo pole as a walking staff, the hooded man carries a pair of small bell-metal cymbals and wears his dark cloth as a shawl with the hood down, "
         "the short round man carries a bundle of palm-leaf manuscripts tied with cord, the pleader holds a brass water pot (kundika with a long neck, no spout or handle); "
         "(4) they keep their own lower cloths and peacock-teal sashes. Calm, devoted, older and gentler than in image 1; each stands in a respectful pose, two with hands joined. Each figure full body, no other people.")
refs = ("Image 1 is the four companions' DIRECTOR-APPROVED front views from their model sheets, left to right: keep each man's face, hair, build, skin and costume colours. "
        "Image 2 is the STYLE ANCHOR: match only its technique, line, washes and paper; never copy its people. Image 3 (the last) is a TIRUMAN DIAGRAM (face, front torso, back torso): copy only the exact shapes and placements of its white clay marks with the red line; do not copy its drawing style, face or body.")
av = (BASE + "; a rounded, V-shaped or Y-shaped forehead mark; marks on wrong places; a yellow centre line; Shaiva marks or ash stripes; weapons, daggers, tool pouches, ropes;"
      " a sacred thread; changes to the men's faces or builds compared with image 1; footwear; caricature")
args += ["--scene", scene, "--composition", "Four figures in one row, evenly spaced, each head to toe, at the same scale on one ground line. Horizontal 3:2. No text, labels or numbers.", "--refs", refs, "--avoid", av]
add(lineups / "companions-sishyas-explore-v1.md", subprocess.run(args, capture_output=True, text=True, check=True).stdout, [compf, ANCHOR, TIRU])

q = LIB / "_sheet-queue-tm-b2-c1.txt"; assert not q.exists(); q.write_text("\n".join(jobs) + "\n"); print(q, len(jobs))
