"""Build Style C model-sheet prompts for batch "heroes" (2026-11-22 approvals): thirumangai-alvar looks A, A2, B, C, D and
kumudavalli-nachiyar looks APSARA and GIRL. Pattern: _sheet-build-tm-b1.py; brief: films/thirumangai-alvar/research/sheet-brief-v1.md."""
import subprocess, sys
from pathlib import Path
ROOT = Path("/Users/srikanthsamudrala/Documents/Projects/video-ai")
LIB = ROOT / "library/characters"
STYLE = ROOT / "style/style-c.md"
ANCHOR = ROOT / "films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png"
DIAG = ROOT / "style/refs/tiruman-thenkalai-diagram.png"
TM_CAST = LIB / "_rules/thirumangai-cast-rules.md"
PAPER = "plain warm cream watercolour paper with soft torn painted edges and no scenery"
LEAN = "defined pectorals, pectoral contour lines, six-pack abs, visible abdominal muscles or muscle separation, bulging biceps or veins, bodybuilder or heroic-athlete physiques"
BASE_AVOID = "photorealism; 3D render; anime; any text, labels, numbers, captions, signatures or watermark; " + LEAN
TURN_COMP = "Four views in one row, evenly spaced, each head to toe, all at exactly the same scale and height on one ground line. Horizontal 3:2. No text, labels or numbers."
EXPR_COMP = "Six head-and-shoulders portraits in a neat 3x2 grid, same scale and lighting, no dividing lines with writing. Horizontal 3:2. No text, labels or numbers."
HANDS_COMP = "Six studies in a neat 3x2 grid, same scale and lighting, hands drawn with clear, correct anatomy (five fingers each). Horizontal 3:2. No text, labels or numbers."
TOPKNOT = ("His topknot sits on his own LEFT side of the head: toward the viewer's RIGHT in the front view and toward the viewer's LEFT "
           "in the back view.")


def ref_text(what, keep, diag=False, extra=""):
    s = (f"Image 1 is the DIRECTOR-APPROVED design{what}: keep {keep} EXACTLY. Image 2 is the STYLE ANCHOR: match only its "
         f"ink-and-watercolour technique, line, washes and paper; never copy its people, faces, costumes, malas or the white forehead and body marks they wear.")
    if diag:
        s += (" Image 3 (the last) is the TIRUMAN DIAGRAM: it governs the SHAPE AND PLACEMENT of his twelve white clay marks ONLY "
              "(never its drawing style, colours or figure).")
    return s + extra


jobs = []


def job(cid, look, label, kind, scene, comp, refs_txt, avoid, approved, cast=False, diag=False, tag="c1"):
    d = LIB / cid / "sheet/style-c"; d.mkdir(parents=True, exist_ok=True)
    stem = f"{cid}-{look}-{kind}-{tag}-codex"
    md, png = d / f"{stem}.md", d / f"{stem}.png"
    assert not png.exists() and not md.exists(), png
    cmd = [sys.executable, "-I", str(ROOT / "tools/build_prompt.py"), "--style", str(STYLE)]
    if cast:
        cmd += ["--cast", str(TM_CAST)]
    cmd += ["--char", f"{LIB / cid / 'gita.md'}::{label}", "--scene", scene, "--composition", comp, "--refs", refs_txt, "--avoid", avoid]
    md.write_text(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)
    refs = [LIB / cid / "explorations" / approved, ANCHOR] + ([DIAG] if diag else [])  # diagram always LAST
    for r in refs:
        assert r.exists(), r
    jobs.append(" ".join(str(x) for x in [md, png, *refs]))


# =============== Thirumangai Alvar
cid = "thirumangai-alvar"
NO_MARKS = "ANY tiruman, namam, forehead or body marks (this look has a bare forehead and bare body); malas or bead necklaces"
MARKS_AVOID = ("armlets; Vadakalai or Shaiva marks; horizontal stripes; a rounded, V- or Y-shaped forehead mark; marks on the back of the "
               "upper arms; crisp sticker-like marks")
COMMON_AVOID = "a sacred thread; a beard; a centred or upright topknot; light or medium-brown skin; footwear; a villain or bandit caricature; blood"

# ---- Look A: Kaliyan, the chieftain-warrior (no cast rules, NO diagram)
ap = "thirumangai-alvar-A-explore-v5a.png"
keep = ("his face, thick upturned moustache, very dark deep-brown skin, curly black hair in the topknot tilted toward the viewer's right with "
        "the peacock-teal cloth and its two trailing ends, the small gold ear studs, the broad gold armlets, the single gold kazhal on his "
        "right ankle, the knee-length peacock-teal kacham with its gold border, the dark-brown leather belt over the teal sash, the long "
        "straight sword with its brass hilt, the round dark-hide shield with its studded brass rim and boss, and his strong but smooth, lean build")
av = (BASE_AVOID + "; any change to his face, moustache, skin tone, hair, costume, props or colours compared with image 1; " + NO_MARKS +
      "; a turban, crown, helmet or armour; a curved sabre, spear or bow; " + COMMON_AVOID)
job(cid, "A", "A", "turnaround",
    f"MODEL SHEET (turnaround) of Kaliyan, the chieftain-warrior, on {PAPER}: four full-body views of the same man side by side at the same "
    "scale, in a proud, square neutral standing pose, chin up, the long straight sword held point-down in his right hand and the round shield "
    "on his left forearm: FRONT (the shield held a little aside so his chest, belt and sash show), THREE-QUARTER (turned toward the viewer's "
    "right), SIDE PROFILE (facing left, showing his left side: the tilted topknot on the near side of his head, the trailing teal cloth ends "
    "and the curve of the shield) and BACK (the topknot, the loose curls at the nape, the two cloth ends, the belt, sash and the tucked kacham "
    f"at the back, the back of the shield). {TOPKNOT} The gold kazhal is on his RIGHT ankle in every view. Bare forehead and bare body in "
    "every view: no marks of any kind. A smooth, flat stomach.",
    TURN_COMP, ref_text("", keep), av, ap)
job(cid, "A", "A", "expressions",
    f"EXPRESSION SHEET of Kaliyan, the chieftain-warrior, on {PAPER}: six head-and-shoulders portraits of the same man (the tilted topknot "
    "with its teal cloth, the gold ear studs, the tops of the gold armlets where they show), each turned slightly toward the viewer: top row "
    "(1) proud and commanding, chin raised, gaze direct, (2) calling an order, mouth open, (3) a fierce battle cry, brows drawn down; bottom "
    "row (4) a confident, triumphant half-smile, (5) defiant, eyes narrowed at a rival, (6) stubborn resolve, jaw set. Fierce and proud, never "
    "cruel, villainous or comic. Bare forehead in every portrait: no marks.",
    EXPR_COMP, ref_text("", keep), av, ap)
job(cid, "A", "A", "hands-props",
    f"HANDS AND PROPS SHEET of Kaliyan, the chieftain-warrior, on {PAPER}: six clear studies at the same scale: top row (1) his right hand "
    "gripping the sword's brass hilt, the blade pointing down, (2) his right hand raising the sword, seen from the side, (3) the long, straight, "
    "single-edged sword alone, laid flat: plain brass hilt with its round guard and pommel, the full blade; bottom row (4) the round shield "
    "alone, front: dark hide, a brass rim set with small studs, one raised brass boss at the centre, (5) the same shield from the back: the "
    "inner hide with a plain leather arm strap and hand grip, (6) his left forearm through the shield strap, the hand closed on the grip, the "
    "broad gold armlet on his upper arm. Very dark, deep-brown skin; no marks on his arms.",
    HANDS_COMP, ref_text("", keep), av, ap)

# ---- Look A2: Kaliyan, the Vaishnava chieftain (--cast, diagram LAST)
ap = "thirumangai-alvar-A2-explore-v5a.png"
keep = ("his face, thick upturned moustache, very dark deep-brown skin, curly black hair in the topknot tilted toward the viewer's right with "
        "the peacock-teal cloth and its two trailing ends, the gold ear studs, the twelve white tiruman with their red centre lines, the "
        "tulasi and thamarai malas, the single gold kazhal on his right ankle, the knee-length peacock-teal kacham with its gold border, the "
        "dark-brown leather belt over the teal sash, the long straight sword, the round dark-hide shield with its studded brass rim and boss, "
        "and his strong but smooth, lean build")
av = (BASE_AVOID + "; any change to his face, moustache, skin tone, hair, costume, props or colours compared with image 1; " + MARKS_AVOID +
      "; a turban, crown, helmet or armour; " + COMMON_AVOID)
MARKS_TURN = ("The twelve tiruman exactly as the cast rules and the diagram place them: the FRONT view shows the forehead namam, the three neck "
              "marks, the chest patch, the three belly marks and the outer edges of the upper-arm patches; the SIDE PROFILE shows the broad "
              "patch on the outer side of the near upper arm in full; the BACK view shows the back-of-neck mark and the lower-back patch (at "
              "most a thin sliver of the arm patches at the outer edges).")
job(cid, "A2", "A2", "turnaround",
    f"MODEL SHEET (turnaround) of Kaliyan, the Vaishnava chieftain, on {PAPER}: four full-body views of the same man side by side at the same "
    "scale, in a proud but steady neutral standing pose, chin up, the long straight sword held point-down in his right hand and the round "
    "shield on his left forearm: FRONT (the shield held a little aside so his chest marks, malas, belt and sash show), THREE-QUARTER (turned "
    "toward the viewer's right), SIDE PROFILE (facing left, showing his left side: the tilted topknot on the near side of his head, the "
    "trailing teal cloth ends, the left upper-arm mark) and BACK (the topknot, the curls at the nape, the two cloth ends, the belt, sash and "
    f"tucked kacham at the back, the back of the shield). {TOPKNOT} {MARKS_TURN} The gold kazhal is on his RIGHT ankle in every view; no "
    "armlets. A smooth, flat stomach.",
    TURN_COMP, ref_text("", keep, diag=True), av, ap, cast=True, diag=True)
job(cid, "A2", "A2", "expressions",
    f"EXPRESSION SHEET of Kaliyan, the Vaishnava chieftain, newly devoted, on {PAPER}: six head-and-shoulders portraits of the same man (the "
    "tilted topknot with its teal cloth, the gold ear studs, the forehead namam, the three neck marks, the tops of the upper-arm marks and the "
    "malas where they show), each turned slightly toward the viewer: top row (1) earnest and steady, a sincere new Vaishnava, (2) humble "
    "reverence, head slightly bowed, (3) quiet joy, a warm, proud smile; bottom row (4) resolute, set on keeping his vow, (5) a troubled "
    "conscience, brows drawn and eyes lowered, (6) eyes lifted in wonder and devotion. Still a proud chieftain, never cruel or comic. The "
    "forehead namam and the neck marks identical in all six.",
    EXPR_COMP, ref_text("", keep, diag=True), av, ap, cast=True, diag=True)

# ---- Look B: Thirumangai Alvar, the saint (--cast, diagram LAST)
ap = "thirumangai-alvar-B-explore-v6.png"
keep = ("his face, thick upturned moustache, very dark deep-brown skin, curly black hair in the plainly bound topknot tilted toward the viewer's "
        "right, the twelve white tiruman with their red centre lines, the tulasi and thamarai malas, the white ankle-length veshti with its "
        "peacock-teal border, the teal angavastram knotted at his left hip with its hanging end, the anjali hands, the vel, and his strong "
        "but smooth, lean build")
av = (BASE_AVOID + "; any change to his face, moustache, skin tone, hair, costume, marks or colours compared with image 1; a sword, a shield, "
      "any weapon besides the one vel; the vel pointing at anyone; a trident; gold jewellery, ear studs, armlets or anklets; " + MARKS_AVOID +
      "; " + COMMON_AVOID)
job(cid, "B", "B", "turnaround",
    f"MODEL SHEET (turnaround) of Thirumangai Alvar, the saint, on {PAPER}: four full-body views of the same man side by side at the same "
    "scale, standing upright and still as in his temple image at Thiruvali-Thirunagari: hands joined before his chest in anjali, the vel "
    "standing almost upright at his left side, held close in the crook of his arms, its butt on the ground by his left foot and its blade above "
    "his head: FRONT, THREE-QUARTER (turned toward the viewer's right), SIDE PROFILE (facing left, showing his left side: the vel in front of "
    "his left shoulder, the left upper-arm mark, the angavastram knot and its hanging end) and BACK (the topknot, the curls at the nape, the "
    "back-of-neck mark and the lower-back patch, the angavastram knot at his left hip, the vel shaft at his left side, which is toward the "
    f"viewer's LEFT in this back view). {TOPKNOT} {MARKS_TURN} In the turnaround his eyes are softly open with a calm, lowered gaze and a "
    "gentle half-smile. A smooth, flat stomach.",
    TURN_COMP, ref_text("", keep, diag=True), av, ap, cast=True, diag=True)
job(cid, "B", "B", "expressions",
    f"EXPRESSION SHEET of Thirumangai Alvar, the saint, on {PAPER}: six head-and-shoulders portraits of the same man (the plainly bound "
    "tilted topknot, the forehead namam, the three neck marks, the top of the chest mark and the malas where they show), each turned slightly "
    "toward the viewer: top row (1) deep calm: softened, peaceful eyes and a gentle, humble half-smile, (2) grace: a tender, compassionate "
    "downward look, (3) the glow of devotion: eyes lifted, his face lit softly from within; bottom row (4) singing a pasuram, mouth open in "
    "song, eyes half-closed, (5) eyes closed in prayer, (6) tears of love: tears on his cheeks with a trembling, joyful smile. Reverent and "
    "dignified, never comic. The forehead namam and the neck marks identical in all six.",
    EXPR_COMP, ref_text("", keep, diag=True), av, ap, cast=True, diag=True)
job(cid, "B", "B", "hands-props",
    f"HANDS AND PROPS SHEET of Thirumangai Alvar, the saint, on {PAPER}: six clear studies at the same scale: top row (1) his hands joined in "
    "anjali, front view: palms pressed together, fingers pointing up, (2) the same anjali hands in side view, held before his chest, (3) a "
    "half-figure from the waist up, front view: the anjali before his chest and the vel resting in the crook of his left arm, against his left "
    "shoulder, its blade above his head, the chest, neck and arm marks and the malas showing; bottom row (4) the same half-figure from the "
    "side, facing left, the vel shaft passing through the crook of his left elbow, (5) close-up of the crook of his left elbow holding the vel "
    "shaft close beside the joined hands, (6) the vel alone, upright: a plain brown wooden shaft and a broad, leaf-shaped iron blade.",
    HANDS_COMP, ref_text("", keep, diag=True), av, ap, cast=True, diag=True)

# ---- Look C: Neelan, the newborn (no cast rules, NO diagram)
ap = "thirumangai-alvar-C-infant-explore-v1.png"
keep = "the baby's face, very dark deep-brown skin, short curly black hair, large dark eyes and the loose unbleached cotton wrap"
av = (BASE_AVOID + "; any change to the baby's face, skin tone or hair compared with image 1; any mark, dot, kajal or pottu on the baby; a "
      "waist thread, amulet, bangle or any ornament on the baby; any adult's face or head; the mother's face from image 1; other figures; "
      "pale or light skin on the baby; a doll-like or plastic look; scenery, lamps or furniture")
job(cid, "C", "C", "infant-sheet",
    f"MODEL SHEET of Neelan, the newborn, on {PAPER}: four views of the same baby at the same scale, evenly spaced in one row: (1) FRONT: "
    "lying on his back on a plain folded unbleached cloth, loosely wrapped, his face, one shoulder and his small hands free, looking up "
    "wide-eyed; (2) HELD IN ARMS, SIDE VIEW: cradled in his mother's arms, seen from the side, only her forearms and hands drawn (warm "
    "medium-brown skin, a plain gold bangle, a glimpse of her green cotton saree as in image 1), her face and the rest of her out of frame; "
    "(3) THREE-QUARTER view: lying on the cloth, head turned a little, one small hand near his cheek; (4) BACK OF HEAD: held upright against "
    "his mother's shoulder (only her green-draped shoulder and one supporting hand drawn), seen from behind: the back of his head with its "
    "short curly black hair, his small ears and the cloth wrap. Calm and tender; no marks, thread or ornaments on the baby in any view.",
    "Four views in one row, evenly spaced, the baby at exactly the same scale in each. Horizontal 3:2. No text, labels or numbers.",
    ref_text(" (draw ONLY the baby from it, never the mother's face)", keep), av, ap)

# ---- Look D: Neelan, the youth (no cast rules, NO diagram)
ap = "thirumangai-alvar-D-youth-explore-v1.png"
keep = ("his face, smooth upper lip, very dark deep-brown skin, curly black hair in the topknot tilted toward the viewer's right with the faded "
        "teal cloth and its two trailing ends, the small gold ear studs, the short unbleached kacham, the faded teal sash knotted at the front "
        "with its hanging ends, the wooden practice sword and the plain hide shield, and his slim, long-limbed build with a smooth stomach")
av = (BASE_AVOID + "; any change to his face, skin tone, hair or costume compared with image 1; a moustache; lines, creases or shading shapes "
      "across the stomach; " + NO_MARKS + "; a metal sword or metal shield fittings; armlets, anklets or necklaces; " + COMMON_AVOID)
job(cid, "D", "D", "turnaround",
    f"MODEL SHEET (turnaround) of Neelan, the youth of about sixteen in weapons training, on {PAPER}: four full-body views of the same youth "
    "side by side at the same scale, in a relaxed, ready neutral standing pose, the wooden practice sword pointing down in his right hand and "
    "the plain hide shield on his left forearm: FRONT (the shield held a little aside so his torso and sash show), THREE-QUARTER (turned "
    "toward the viewer's right), SIDE PROFILE (facing left, showing the tilted topknot on the near side of his head and the shield's curve) and "
    f"BACK (the topknot, the curls at the nape, the two cloth ends, the sash and the tucked kacham at the back). {TOPKNOT} His stomach is "
    "flat and smooth, painted as one plain, unbroken wash with only the navel. Bare forehead and bare body: no marks of any kind.",
    TURN_COMP, ref_text("", keep), av, ap)
job(cid, "D", "D", "expressions",
    f"EXPRESSION SHEET of Neelan, the youth of about sixteen, on {PAPER}: six head-and-shoulders portraits of the same youth (the tilted "
    "topknot with its faded teal cloth, the small gold ear studs), each turned slightly toward the viewer: top row (1) his quick, confident "
    "grin, (2) fierce concentration, eyes fixed on an opponent, (3) an open, joyful laugh; bottom row (4) proud, chin up after a win, (5) "
    "stubborn defiance, brows knit, (6) earnest attention, listening to his weapons master. Bold and likeable, never cruel or comic. No "
    "moustache; bare forehead in every portrait.",
    EXPR_COMP, ref_text("", keep), av, ap)

# =============== Kumudavalli Nachiyar (block A LOCKED and untouched; new looks APSARA and GIRL; women: never the men's diagram)
cid = "kumudavalli-nachiyar"
MARK = ("her forehead mark exactly as in her locked design: a single thin, vertical red-orange srichurnam line between her brows and, just "
        "below it, a very small, short horizontal line of white thiruman")

# ---- APSARA
ap = "kumudavalli-nachiyar-apsara-explore-v1.png"
keep = ("her face, forehead marks, centre-parted hair with the long plait, jasmine, gold plait ornaments and the gold tassel, the small low gold "
        "crown band, every ornament including the armlets, the water-lily-lilac saree with its deep-violet border and gold line in the old "
        "Tamil drape, the deep-violet blouse, the floating pale-lilac scarf with its silver edge, the white kumuda flower and the silver anklets")
av = (BASE_AVOID + "; any change to her face, marks, saree colour or drape, jewellery, crown band or hair compared with image 1; a tall crown; "
      "a round red dot on the forehead; the modern saree drape; wings; a halo, bloom or haze; sensual, glamour or pin-up styling; heavy "
      "make-up or glossy lips; a bare midriff; water, lily pads or any scenery")
job(cid, "apsara", "APSARA", "turnaround",
    f"MODEL SHEET (turnaround) of Kumudavalli Nachiyar in her apsara (divine) form, on {PAPER}: four full-body views of the same woman side by "
    "side at the same scale, standing calmly, holding the single white kumuda flower on its long green stem before her in both hands, the "
    "pale-lilac scarf floating in slow loops behind her shoulders and around her arms, a soft warm inner glow on her skin: FRONT, "
    "THREE-QUARTER (turned to her left), SIDE PROFILE (facing left) and BACK (the long plait down her back with its gold ornaments, the jasmine "
    "and the gold tassel at its end, the back of the crown band, the back of the old Tamil drape with the end tucked at the back). She stands "
    f"barefoot on the plain paper ground line. {MARK[0].upper() + MARK[1:]}.",
    TURN_COMP, ref_text("", keep), av, ap)
job(cid, "apsara", "APSARA", "expressions",
    f"EXPRESSION SHEET of Kumudavalli Nachiyar in her apsara (divine) form, on {PAPER}: six head-and-shoulders portraits of the same woman, "
    "same scale and lighting, each turned slightly toward the viewer: top row (1) serene, radiant calm with a soft smile, (2) gentle joy, "
    "(3) wonder, eyes lifted; bottom row (4) sorrow, tears on her cheeks (losing her divine form), (5) devotion, eyes closed in prayer, (6) "
    f"tenderness, gazing down at the white kumuda flower held near her face. The crown band, {MARK}, the nose ring, earrings and necklace "
    "identical in all six. Radiant and dignified, never sensual.",
    EXPR_COMP, ref_text("", keep), av, ap)

# ---- GIRL
ap = "kumudavalli-nachiyar-girl-explore-v1.png"
keep = ("her face, forehead marks, centre-parted hair with the long plait to her waist and the jasmine, the tiny nose stud, jhimikki earrings, "
        "thin chain and bangles, the water-lily-lilac pavadai with its deep-violet border and gold lines, the short-sleeved deep-violet blouse "
        "edged in gold, the silver anklets and the garland of tulasi and white flowers")
av = (BASE_AVOID + "; any change to her face, marks, dress, jewellery or hair compared with image 1; an older, teenage or grown-up look; a saree "
      "or half-saree; a bare midriff; kajal or make-up; a necklace pendant, waist belt or heavy jewellery; a round red dot on the forehead; "
      "glamour styling; footwear")
job(cid, "girl", "GIRL", "turnaround",
    f"MODEL SHEET (turnaround) of Kumudavalli Nachiyar as a girl of about ten, on {PAPER}: four full-body views of the same girl side by side "
    "at the same scale, standing calmly, holding the small garland of tulasi and white flowers before her in both hands: FRONT, THREE-QUARTER "
    "(turned to her left), SIDE PROFILE (facing left) and BACK (the long plait down her back to her waist, the jasmine at the back of her "
    f"head, the back of the blouse and the long skirt). Barefoot with thin silver anklets. {MARK[0].upper() + MARK[1:]}. A child's proportions.",
    TURN_COMP, ref_text("", keep), av, ap)
job(cid, "girl", "GIRL", "expressions",
    f"EXPRESSION SHEET of Kumudavalli Nachiyar as a girl of about ten, on {PAPER}: six head-and-shoulders portraits of the same girl, same "
    "scale and lighting, each turned slightly toward the viewer, child-appropriate: top row (1) curious, head tilted, eyes wide, (2) joyful, "
    "an open, happy smile, (3) devout, eyes closed in prayer, her small joined hands at the bottom edge; bottom row (4) tender with flowers, "
    "smiling down at a jasmine flower she holds near her cheek, (5) wonder, eyes lifted, (6) quiet, thoughtful calm. "
    f"{MARK[0].upper() + MARK[1:]}, the nose stud and earrings identical in all six. Innocent and dignified.",
    EXPR_COMP, ref_text("", keep), av, ap)

q = LIB / "_sheet-queue-tm-heroes-c1.txt"
assert not q.exists()
q.write_text("\n".join(jobs) + "\n")
print(q); print(len(jobs), "jobs")
