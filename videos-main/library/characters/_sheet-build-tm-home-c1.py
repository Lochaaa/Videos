"""Build Style C model-sheet prompts for the 2026-11-22 approvals, batch "home": vaidya, vaidya-wife, neelan-parents,
nizhalil-odhunguvan, tholavazhakkan, neermel-nadappan, apsaras, srivaishnava-devotees; plus the exploration redo
old-vaishnava-woman v1b (forehead mark only). Pattern: _sheet-build-tm-b1.py; brief: films/thirumangai-alvar/research/sheet-brief-v1.md."""
import subprocess, sys
from pathlib import Path
ROOT = Path("/Users/srikanthsamudrala/Documents/Projects/video-ai")
LIB = ROOT / "library/characters"
ANCHOR = ROOT / "films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png"
TIRUMAN = ROOT / "style/refs/tiruman-thenkalai-diagram.png"
CAST = ROOT / "library/characters/_rules/thirumangai-cast-rules.md"
PAPER = "plain warm cream watercolour paper with soft torn painted edges and no scenery"
LEAN = "defined pectorals, pectoral contour lines, six-pack abs, visible abdominal muscles or muscle separation, bulging biceps or veins, bodybuilder or heroic-athlete physiques"
BASE_AVOID = "photorealism; 3D render; anime; glossy or airbrushed skin; any text, labels, numbers, captions, signatures or watermark; " + LEAN
TURN_COMP = "Four views in one row, evenly spaced, each head to toe, all at exactly the same scale and height on one ground line. Horizontal 3:2. No text, labels or numbers."
EXPR_COMP = "Six head-and-shoulders portraits in a neat 3x2 grid, same scale and lighting, no dividing lines with writing. Horizontal 3:2. No text, labels or numbers."
def LINEUP_COMP(n):
    return (f"Two rows on one sheet: TOP ROW the {n} figures in FRONT view, left to right in the order given; BOTTOM ROW the same {n} "
            "figures in BACK view, in the same order and at exactly the same scale, each directly below their own front view. Every figure "
            "full body, head to toe, on a shared ground line per row, with clear space between them. Horizontal 3:2. No text, labels or numbers.")
# Women's forehead mark: director 2026-11-22, event 20261122-144216-aa3a (all Srivaishnava women wear Kumudavalli's mark).
MARK = ("On her forehead a single thin, vertical red-orange srichurnam line between her brows and, just below it, a very small, short "
        "horizontal line of white thiruman (white clay); no other marks.")
NO_DOT = "a round red dot, bindi, kumkum or pottu, a namam, or any forehead mark other than the thin red-orange line with the very small white line below it"
MARKS_MEN = ("MARKS: the CAST RULES paragraph was written for Thirumangai Alvar; for {who} use ONLY its TIRUMAN part (the shape, placement "
             "and red srichurnam line of the twelve Thenkalai marks: forehead namam, both upper arms, chest, three on the neck, three on the "
             "belly, back of the neck, lower back), on every part of the body that is in view in each view. Its sentences about the Alvar's "
             "looks, thread and ornaments do NOT apply: thread and ornaments are exactly as in the CHARACTER {para}. {not_alvar}")
TIRU_REF = (" The LAST image is the TIRUMAN DIAGRAM: it governs the shape and placement of the {whose} twelve marks only; never copy its flat "
            "graphic style, its colours, its skin tone or its figures.")
def MARK_AVOID(who="any man"):
    return f"; Vadakalai (Y- or V-shaped) forehead marks, a rounded U, horizontal stripes, Shaiva ash lines or a round red dot on {who}; marks that look like flat bright stickers; marks on the backs of the upper arms"

def ref_text(what, keep, extra=""):
    return (f"Image 1 is the DIRECTOR-APPROVED design{what}: keep {keep} EXACTLY. Image 2 is the STYLE ANCHOR: match only its "
            f"ink-and-watercolour technique, line, washes and paper; never copy its people, faces, costumes, malas or the white forehead and body marks they wear.{extra}")

jobs = []
def build(md, chars, scene, comp, refs, avoid, cast=False):
    cmd = [sys.executable, "-I", str(ROOT / "tools/build_prompt.py"), "--style", str(ROOT / "style/style-c.md")]
    if cast:
        cmd += ["--cast", str(CAST)]
    for c in chars:
        cmd += ["--char", c]
    cmd += ["--scene", scene, "--composition", comp, "--refs", refs, "--avoid", avoid]
    md.write_text(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)

def job(cid, kind, scene, comp, refs, avoid, approved, labels=("A",), label="", cast=False, tiruman=False, tag="c1"):
    d = LIB / cid / "sheet/style-c"; d.mkdir(parents=True, exist_ok=True)
    stem = f"{cid}{'-' + label if label else ''}-{kind}-{tag}-codex"
    md, png = d / f"{stem}.md", d / f"{stem}.png"
    assert not png.exists() and not md.exists(), png
    build(md, [f"{LIB / cid / 'gita.md'}::{l}" for l in labels], scene, comp, refs, avoid, cast)
    line = f"{md} {png} {LIB / cid / 'explorations' / approved} {ANCHOR}"
    if tiruman:
        line += f" {TIRUMAN}"
    jobs.append(line)

# ---- The physician (vaidya): variant a, Thenkalai tiruman (diagram LAST), no thread
cid, ap = "vaidya", "vaidya-explore-v1a.png"
keep = ("his face, short neatly trimmed grey-white beard and grey moustache, wavy grey hair swept back into a small low knot, gold ear studs, "
        "his slender, lean, slightly stooped build with a softly modelled, unmuscled body, the twelve Thenkalai tiruman with their red srichurnam "
        "lines, the long tulasi-bead mala, the off-white veshti with its narrow herb-green border, the narrow sage-green upper cloth over his left "
        "shoulder, the bamboo staff with nodes and the small undyed herb bag at the front of his waist")
marks = MARKS_MEN.format(who="this man", para="paragraph", not_alvar="He is NOT Thirumangai Alvar: an elderly physician with his own face.")
refs = ref_text("", keep, TIRU_REF.format(whose=""))
av = (BASE_AVOID + "; any change to his face, beard, hair, build, marks, costume or colours compared with image 1; a sacred thread; a moustache without a beard"
      + MARK_AVOID() + "; a turban, crown or shawl; spectacles, stitched shirts or jackets, footwear, modern bottles or steel vessels; comic or fussy caricature")
job(cid, "turnaround",
    f"MODEL SHEET (turnaround) of the physician on {PAPER}: four full-body views of the same elderly man side by side at the same scale, in a calm "
    "neutral standing pose with his slight scholarly stoop, the bamboo staff upright in his right hand with its foot on the ground, his left arm relaxed: "
    "FRONT (the forehead namam, the three neck marks, the chest mark, the three belly marks and the outer edges of both upper-arm marks; the sage-green "
    "cloth hanging straight down from his left shoulder), THREE-QUARTER (turned to his left, as in image 1), SIDE PROFILE (facing left, showing the full "
    "broad mark on the outer side of his right upper arm, the staff, the herb bag at the front of his waist and his stoop) and BACK (the small low hair "
    "knot, the short upright mark at the back of the neck, the nearly rectangular mark at the centre of the lower back, the sage cloth hanging down "
    "behind his left shoulder, the tuck of the veshti; no marks on the backs of the arms). " + marks,
    TURN_COMP, refs, av, ap, cast=True, tiruman=True)
job(cid, "expressions",
    f"EXPRESSION SHEET of the physician on {PAPER}: six head-and-shoulders portraits of the same elderly man, each turned slightly toward the viewer, "
    "his forehead namam, neck marks, beard, ear studs, mala and the sage cloth on his left shoulder identical in all six: top row (1) gentle and kind, a "
    "soft attentive smile, (2) wonder: finding the weeping child at the temple tank, eyes wide and soft, brows lifted, lips parted, (3) fatherly joy, a "
    "broad warm smile with crinkled eyes; bottom row (4) worry, brows drawn together, eyes lowered, (5) blessing: his right hand raised at shoulder "
    "height, palm forward, eyes gentle and half-lowered, (6) hosting: welcoming an honoured guest with a courteous bow of the head and a warm smile. "
    "Warm and dignified, never comic. " + marks,
    EXPR_COMP, refs, av, ap, cast=True, tiruman=True)

# ---- The physician's wife: variant a, women's mark (no diagram)
cid, ap = "vaidya-wife", "vaidya-wife-explore-v1a.png"
keep = ("her face, the wavy black hair with broad grey streaks in its low bun with the white jasmine flowers, the gold ear studs, nose stud, thin gold "
        "chain and one broad gold bangle on each wrist, her short, softly rounded, motherly figure, the brick-red saree with its narrow mustard-gold "
        "border in the old Tamil drape, the elbow-length brick-red blouse, the silver anklets and the small brass pot")
refs = ref_text("", keep, " The ONE thing that differs from image 1 is her forehead mark, described in SCENE.")
fm = " FOREHEAD MARK (the one change from image 1): " + MARK + " It replaces the small dark dot of image 1 and is identical wherever her face shows."
av = (BASE_AVOID + "; any change to her face, hair, build, saree colour or drape, jewellery or the brass pot compared with image 1; " + NO_DOT +
      "; the modern saree drape (pleats falling straight at the front with a free pallu hanging down the back); a white saree; a bare midriff; glass bangles; footwear; glamour styling; comic treatment")
job(cid, "turnaround",
    f"MODEL SHEET (turnaround) of the physician's wife on {PAPER}: four full-body views of the same woman side by side at the same scale, in a calm "
    "neutral standing pose, holding the small round brass pot in both hands in front of her waist: FRONT, THREE-QUARTER (turned to her left, as in image 1), "
    "SIDE PROFILE (facing left) and BACK (the low bun with the jasmine flowers at its side, the pallu over her left shoulder and the back of the old Tamil "
    "drape, the hem just above the ankles)." + fm,
    TURN_COMP, refs, av, ap)
job(cid, "expressions",
    f"EXPRESSION SHEET of the physician's wife on {PAPER}: six head-and-shoulders portraits of the same woman, each turned slightly toward the viewer, "
    "her forehead mark, jasmine, ear studs, nose stud and chain identical in all six: top row (1) warm and gentle, a soft closed-mouth smile, (2) wonder "
    "and tenderness, receiving the found child from her husband's hands, eyes glistening, (3) motherly joy, a broad happy smile; bottom row (4) quiet "
    "worry, brows drawn, lips pressed, (5) gracious welcome, hosting a guest, head slightly bowed with a courteous smile, (6) proud, tearful joy as the "
    "bride's mother, eyes wet, smiling. Warm and dignified, never comic." + fm,
    EXPR_COMP, refs, av, ap)

# ---- Neelan's parents: lineup turnaround (group), mother gets the women's mark
cid, ap = "neelan-parents", "neelan-parents-explore-v1b.png"
keep = ("the father's face, full curled moustache, high hair knot, gold ear studs, deep brown skin, lean smooth build, unbleached kacham, knotted "
        "rust-red sash and the cloth over his left shoulder; the mother's face, deep warm brown skin, low bun with jasmine, gold ear studs, nose stud, "
        "thin chain and one bangle on each wrist, the leaf-green saree with its rust-red border in the old Tamil drape and the rust-red blouse")
refs = ref_text(" (the couple: Neelan's father on the LEFT, his mother on the RIGHT)", keep,
                " The ONE thing that differs from image 1 is the mother's forehead mark, described in SCENE.")
av = (BASE_AVOID + "; any change to their faces, hair, skin tone, builds, costumes or colours compared with image 1; any mark on the father; on the mother " + NO_DOT +
      "; light, golden or medium-brown skin; a sacred thread; armlets, swords, shields or any sign of rank; the modern saree drape; a bare midriff; glass bangles; footwear; a baby or any third figure")
job(cid, "lineup-turnaround",
    f"LINEUP TURNAROUND SHEET of Neelan's parents (the first CHARACTER is the father, the second the mother) on {PAPER}: TOP ROW, both in FRONT view in a "
    "calm neutral standing pose at the same scale: the father on the left, arms relaxed at his sides; the mother on the right, hands lightly joined in "
    "front of her. BOTTOM ROW, the same two in BACK view, in the same order and at the same scale: the father (his high hair knot, the tuck of the kacham "
    "at the back, the upper cloth hanging behind his left shoulder) and the mother (the low bun with jasmine, the pallu over her left shoulder and the back "
    "of the old Tamil drape). FOREHEAD MARK of the mother (the one change from image 1): " + MARK + " The father has NO marks of any kind. An ordinary "
    "village couple: plain cotton, no sign of rank, no thread. The father's body is lean and smooth, softly modelled with NO visible chest or abdominal muscles.",
    LINEUP_COMP(2), refs, av, ap, labels=("A", "B"))

# ---- The companions (pre-Vedupari look: no marks)
COMP_AVOID = "; any forehead or body marks (no namam, no U-shaped or vertical forehead lines, no ash stripes, no tilaka or dot); a sacred thread"
PRE = " Bare forehead and bare body: no marks of any kind (this is his look before the Vedupari)."
def expr(name, extra, rows):
    return (f"EXPRESSION SHEET of {name} on {PAPER}: six head-and-shoulders portraits of the same man, each turned slightly toward the viewer, {extra}: "
            f"{rows} Dignified and human, never comic, sneaky or villainous. Bare forehead in all six.")

cid, ap = "nizhalil-odhunguvan", "nizhalil-odhunguvan-explore-v2a.png"
keep = ("his face with its very dark brown, almost black eyes and thin moustache, the deep indigo-charcoal hood and wrap, the knee-length indigo-charcoal "
        "kacham, the narrow peacock-teal sash with its long ends, the wooden-hilted dagger at his left hip, his small, slight, wiry build, dark brown skin, "
        "bare feet and no jewellery")
refs = ref_text("", keep)
av = (BASE_AVOID + "; any change to his face, hood, build, costume or colours compared with image 1; blue, grey or light-coloured eyes" + COMP_AVOID +
      "; jewellery or anything that glints; black ninja-style clothing, a mask or face cloth; a sword and round shield, armour, a helmet, a turban, a jacket or footwear; comic, sneaky-villain or bandit-caricature treatment; blood")
job(cid, "turnaround",
    f"MODEL SHEET (turnaround) of Nizhalil Odhunguvan on {PAPER}: four full-body views of the same small, slight man side by side at the same scale, "
    "standing in his habitual low stance (knees a little bent, shoulders drawn in, the hood up and the wrap closed round his shoulders, his right hand free "
    "at his side): FRONT, THREE-QUARTER (turned to his left, as in image 1), SIDE PROFILE (facing right, showing the deep hood, the rounded hunch of his "
    "shoulders, the bent knees and the dagger at his left hip) and BACK (the hood and wrap falling over his back, the teal sash knot, the tuck of the "
    "kacham at the back)." + PRE,
    TURN_COMP, refs, av, ap)
job(cid, "expressions",
    expr("Nizhalil Odhunguvan", "his hood up, his very dark brown eyes and thin moustache identical in all six",
         "top row (1) loyal: a steady, quiet look of trust, the faintest smile, (2) alert: eyes sliding sideways, watching from the shadow, still and "
         "listening, (3) laughing together with his friends, a rare open laugh, the hood slipping back a little; bottom row (4) grim in the raids: jaw "
         "set, eyes hard and narrowed, (5) awe at the Vedupari reveal: eyes wide, mouth open, face lifted into a warm golden light, (6) devotion: eyes "
         "softly closed, head bowed, at peace."),
    EXPR_COMP, refs, av, ap)

cid, ap = "tholavazhakkan", "tholavazhakkan-explore-v2b.png"
keep = ("his clean-shaven face with thick white brows and broad smile, the bald crown with curly white side hair and small knot, heavy gold hoop ear rings, "
        "his short, broad, rounded build with the slight paunch, the off-white veshti with its broad madder-brown border, the peacock-teal sash with long "
        "ends, the dark madder-brown mantle with its teal border over his left shoulder and left forearm, and the palm-leaf bundle and stylus at his left front")
refs = ref_text("", keep)
av = (BASE_AVOID + "; any change to his face, hair, build, costume or colours compared with image 1; any beard, moustache or stubble; bright red or crimson cloth"
      + COMP_AVOID + "; weapons; a Western lawyer's or judge's look (robes, wigs, books, spectacles); a turban, jacket or footwear; a fat-comic, windbag or sly-villain treatment")
job(cid, "turnaround",
    f"MODEL SHEET (turnaround) of Tholavazhakkan on {PAPER}: four full-body views of the same man side by side at the same scale, standing very straight "
    "with his chest out, his right arm relaxed at his side (not raised), his left forearm under the mantle with the hand resting on the palm-leaf bundle at "
    "his sash: FRONT, THREE-QUARTER (turned to his left, as in image 1), SIDE PROFILE (facing left, showing his paunch, his upright stance and the bare "
    "right arm and right side of the chest) and BACK (the small white hair knot, the madder mantle passing over his left shoulder and around his back, "
    "the tuck of the veshti at the back)." + PRE,
    TURN_COMP, refs, av, ap)
job(cid, "expressions",
    expr("Tholavazhakkan", "his clean-shaven face, white brows, gold hoop ear rings and the madder mantle on his left shoulder identical in all six",
         "top row (1) loyal: a warm, steady look at his lord, a firm closed-mouth smile, (2) alert: eyes narrowed, weighing an opponent's words, one "
         "brow raised, (3) laughing together, head tipped back in a big hearty laugh; bottom row (4) grim in the raids: the smile gone, mouth set in a "
         "hard line, brows low, (5) awe at the Vedupari reveal: eyes wide and wet, mouth open, face lifted into a warm golden light, (6) devotion: eyes "
         "closed, a peaceful smile, head slightly bowed."),
    EXPR_COMP, refs, av, ap)

cid, ap = "neermel-nadappan", "neermel-nadappan-explore-v2a.png"
keep = ("his face, black curls and the teal headband with its knot and short fluttering ends, the small dark ear rings, his tall, very lean heron build "
        "with long neck, arms and legs, the faded grey-blue kacham falling to mid-thigh, the teal sash with its zigzag-edged ends, the dagger at his left "
        "hip and the long bamboo pole")
refs = ref_text("", keep)
av = (BASE_AVOID + "; any change to his face, hair, build, costume or colours compared with image 1; a brief, loincloth or underwear-like cloth" + COMP_AVOID +
      "; a sword and round shield, armour, a helmet, a turban, a jacket or footwear; comic, clownish or bandit-caricature treatment; a face kerchief; blood")
job(cid, "turnaround",
    f"MODEL SHEET (turnaround) of Neermel Nadappan on {PAPER}: four full-body views of the same tall, lean young man side by side at the same scale, in a "
    "light, ready neutral standing pose, weight on the balls of his feet, the long bamboo pole held upright in his right hand with its foot on the ground "
    "(the pole a head taller than he is): FRONT, THREE-QUARTER (turned to his left, as in image 1), SIDE PROFILE (facing right, showing his long neck, "
    "narrow flat torso, the dagger at his left hip and the full mid-thigh kacham) and BACK (the headband knot and its short ends, the sash knot, the tuck "
    "of the kacham at the back)." + PRE,
    TURN_COMP, refs, av, ap)
job(cid, "expressions",
    expr("Neermel Nadappan", "his teal headband, curls and small ear rings identical in all six",
         "top row (1) loyal: an open, earnest look, a ready half-smile, (2) alert: scanning ahead across a river, eyes bright and narrowed, head turned, "
         "(3) laughing together, a wide boyish laugh; bottom row (4) grim in the raids: the smile gone, jaw tight, eyes intent, (5) awe at the Vedupari "
         "reveal: eyes wide, mouth open, face lifted into a warm golden light, (6) devotion: eyes softly closed, a gentle peaceful smile, head bowed."),
    EXPR_COMP, refs, av, ap)

# ---- Apsaras: lineup turnaround, keep the bindis (director event 20261122-143030-882b)
cid, ap = "apsaras", "apsaras-explore-v1.png"
keep = ("each apsara's face and hair (A's high bun with its jewelled gold band, B's loose low bun with no band, C's tall three-ring coiffure with its "
        "jewelled gold band), the very small dark bindi, the gold ear discs, collar, armlets, bangles and waist belt, the saree colour and patterned "
        "border, the old Tamil drape, the floating scarf and the anklets (gold for A and B, silver for C)")
refs = ref_text(" (a lineup of three: A the first apsara in pale gold on the LEFT, B the second in coral peach in the MIDDLE, C the third in sea-foam aqua on the RIGHT)", keep)
av = (BASE_AVOID + "; any change to their faces, hair, ornaments, saree colours or drapes compared with image 1; removing the small bindis; a srichurnam line, "
      "namam or any other forehead mark; tall god-crowns; fairy wings; sensual poses, sheer or wet saree cloth, bare midriffs or revealing drapes; the modern saree drape; a lilac or white saree; footwear; comic or coy treatment")
job(cid, "lineup-turnaround",
    f"LINEUP TURNAROUND SHEET of the three apsaras (the first, second and third CHARACTER) on {PAPER}: TOP ROW, the three in FRONT view, left to right A, "
    "B, C, at one consistent scale on one ground line (B the shortest, C the tallest), each in a calm, graceful neutral standing pose with arms relaxed a "
    "little away from the body and her scarf floating in soft loops behind her shoulders and around her arms. BOTTOM ROW, the same three in BACK view in "
    "the same order and at the same scale: A's high bun and its band, B's soft low bun, C's tiered coiffure, the pallu over the left shoulder and the back "
    "of each old Tamil drape, the scarves looping behind. Each keeps the very small dark bindi of image 1. Celestial but modest: fully dressed, opaque "
    "sarees, no bare midriff.",
    LINEUP_COMP(3), refs, av, ap, labels=("A", "B", "C"))

# ---- Srivaishnava devotees: lineup turnaround, men's tiruman (diagram LAST), woman's mark
cid, ap = "srivaishnava-devotees", "srivaishnava-devotees-explore-v1.png"
keep = ("each devotee's face, build and hair (A's white tuft, B's high knot, C's tuft, D's bun with jasmine, E's small tuft), the men's and the boy's "
        "twelve Thenkalai tiruman with their red srichurnam lines, the malas, C's sacred thread over his LEFT shoulder, and the costumes and colours (A "
        "white veshti with the cloth tied at the waist; B off-white veshti with earth-brown border and earth-brown shoulder cloth; C white panchakacham "
        "with gold-yellow border, cloth over the right forearm and palm-leaf bundle; D faded indigo saree with red border in the old Tamil drape; E small "
        "white veshti and the banana leaf)")
refs = ref_text(" (a lineup of five: left to right A the elder, B the young man, C the brahmin, D the woman, E the child)", keep,
                " The ONE thing that differs from image 1 is the woman's forehead mark, described in SCENE." +
                TIRU_REF.format(whose="men's and the boy's") + " The diagram never applies to the woman.")
marks = MARKS_MEN.format(who="the three men (A, B, C) and the boy (E)", para="paragraphs",
                         not_alvar="None of them is Thirumangai Alvar: ordinary devotees with their own faces.")
av = (BASE_AVOID + "; any change to their faces, builds, hair, costumes or colours compared with image 1; a sacred thread on anyone except the brahmin "
      "devotee; a thread over the right shoulder" + MARK_AVOID("any man or on the boy") + "; on the woman any body mark, or " + NO_DOT +
      "; the modern saree drape; a bare midriff; stitched shirts; footwear; caricature of any community")
job(cid, "lineup-turnaround",
    f"LINEUP TURNAROUND SHEET of five Srivaishnava devotee types (CHARACTERS A to E in order) on {PAPER}: TOP ROW, the five in FRONT view, left to right A "
    "the elder, B the young man, C the brahmin, D the woman, E the child, at one consistent scale on one ground line (the child about as tall as the adults' "
    "waists), each standing calmly: A, B and D with hands joined in anjali, C holding the palm-leaf bundle in his left hand with the white cloth over his "
    "right forearm, E holding the folded banana leaf in both hands. BOTTOM ROW, the same five in BACK view in the same order and at the same scale: on the "
    "men and the boy the short upright mark at the back of the neck and the nearly rectangular mark at the centre of the lower back (the upper-arm marks only "
    "as a thin sliver at the outer edge of each arm, never on the back of the arm); A's, C's and E's tufts, B's knot, C's sacred thread crossing his back "
    "from his LEFT shoulder down to his RIGHT hip; D's bun with jasmine and the back of her old Tamil drape. ONLY the brahmin devotee (C) wears a sacred "
    "thread, over his LEFT shoulder (front view: from upper screen-right to lower screen-left; back view: from upper screen-left to lower screen-right); "
    "nobody else has a thread. FOREHEAD MARK of the woman (D), the one change from image 1: " + MARK + " She has no body marks. The men's bodies are "
    "softly modelled with NO visible muscles. " + marks,
    LINEUP_COMP(5), refs, av, ap, labels=("A", "B", "C", "D", "E"), cast=True, tiruman=True)

# ---- EXPLORATION REDO: old-vaishnava-woman v1b (director note 20261122-143030-8682): ONE CHANGE, the forehead mark
cid = "old-vaishnava-woman"
d = LIB / cid / "explorations"
md, png, prev = d / f"{cid}-explore-v1b.md", d / f"{cid}-explore-v1b.png", d / f"{cid}-explore-v1.png"
assert not md.exists() and not png.exists(), png
build(md, [f"{LIB / cid / 'gita.md'}::A"],
      "Character design exploration on a plain, softly washed Style C paper background (a quiet wash of warm ochre fading to soft indigo, visible paper "
      "grain, painted paper edges); no setting, no other figures. Correction of image 2, ONE CHANGE: her FOREHEAD MARK. " + MARK + " The thin red-orange "
      "line rises straight up from between her brows; the white line is tiny, short and horizontal, just below it; both are painted with the same brushwork "
      "and lit like the skin around them. Keep everything else EXACTLY as in image 2: her face, white hair and low bun, nose stud, ear rings, tulasi mala, "
      "the faded ochre saree with its maroon border in the old Tamil drape, the wrapped bundle held to her chest, her pose, the framing and the background. "
      "The bundle stays wrapped: no image or figure is visible.",
      "Same framing as image 2: full body, head to toe, the figure filling about 85% of the frame height, centred. Vertical 2:3. No text, labels or numbers.",
      "Image 1 is the STYLE ANCHOR: match only its ink-and-watercolour technique, line, washes, light shapes and paper; never copy its people, faces, hair, "
      "costumes, malas or the forehead and body marks they wear. Image 2 is the previous exploration of this character: keep everything in it (face, body, "
      "pose, costume, bundle, colours, background) except the change described in SCENE.",
      "a round red dot, bindi, kumkum or pottu; a U-shaped namam or any of the men's tiruman marks; any body marks; a wide or long white bar; any other "
      "change to image 2; a white saree; an unwrapped idol or any visible figure in the bundle; a pitiful, comic or witch-like old woman; the modern saree "
      "drape; photorealism; 3D render; anime; glossy or airbrushed skin; any text, labels, numbers or captions; modern items (spectacles, stitched shirts or "
      "jackets, footwear, steel vessels, glass bangles)")
jobs.append(f"{md} {png} {ANCHOR} {prev}")

q = LIB / "_sheet-queue-tm-home-c1.txt"
assert not q.exists()
q.write_text("\n".join(jobs) + "\n")
print(q); print(len(jobs), "jobs")
