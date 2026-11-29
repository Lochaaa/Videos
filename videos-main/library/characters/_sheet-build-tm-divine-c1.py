"""Build Style C model-sheet prompts for the 2026-11-22 approvals, batch "divine": perumal-padma-gada, thayar (A),
vedupari-groom, vedupari-bride, garuda, kapila-maharshi, vedupari-party (lineup); plus two exploration redos:
thirunaraiyur-nambi v2 (on the padma-gada form) and thiruninravur-bhaktavatsala v2 (legs and feet).
Pattern: library/characters/_sheet-build-tm-b1.py; brief: films/thirumangai-alvar/research/sheet-brief-v1.md."""
import subprocess, sys
from pathlib import Path
ROOT = Path("/Users/srikanthsamudrala/Documents/Projects/video-ai")
LIB = ROOT / "library/characters"
ANCHOR = ROOT / "films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png"
DIAGRAM = ROOT / "style/refs/tiruman-thenkalai-diagram.png"      # men's tiruman (face + body)
NAMAM = ROOT / "style/refs/tiruman-namam-face.png"                # the Lord's forehead namam (as the locked Perumal sheets)
P_TURN = LIB / "perumal/sheet/style-c/perumal-turnaround-c1-codex.png"     # LOCKED, read only
P_EXPR = LIB / "perumal/sheet/style-c/perumal-expressions-c1-codex.png"    # LOCKED, read only
P_FACE = LIB / "perumal/sheet/style-c/perumal-element-face-c1.png"         # LOCKED, read only
PG_V5 = LIB / "perumal-padma-gada/explorations/perumal-padma-gada-explore-v5.png"
PAPER = "plain warm cream watercolour paper with soft torn painted edges and no scenery"
LEAN = "defined pectorals, pectoral contour lines, six-pack abs, visible abdominal muscles or muscle separation, bulging biceps or veins, bodybuilder or heroic-athlete physiques"
BASE_AVOID = "photorealism; 3D render; anime; any text, labels, numbers, captions, signatures or watermark; " + LEAN
TURN_COMP = "Four views in one row, evenly spaced, each head to toe, all at exactly the same scale and height on one ground line. Horizontal 3:2. No text, labels or numbers."
EXPR_COMP = "Six head-and-shoulders portraits in a neat 3x2 grid, same scale and lighting, no dividing lines with writing. Horizontal 3:2. No text, labels or numbers."
EXPL_COMP = "Full body, head to toe, the figure filling about 85% of the frame height, centred. Vertical 2:3. No text, labels or numbers."
STYLE_REF = ("Image 2 is the STYLE ANCHOR: match only its ink-and-watercolour technique, line, washes and paper; never copy its people, "
             "faces, costumes, malas or the white forehead and body marks they wear.")
LORD_AVOID = (BASE_AVOID + "; any change to his face, eyes, smile, crown, skin colour, namam or ornaments; larger or heavily outlined eyes, "
              "a longer face or a wider smile; more or fewer than four arms; the chakra held with two or more fingers; body marks on the Lord; "
              "hollow U-shaped neck marks; marks on the back of the arm; Thayar missing from his chest or on his left side; the Srivatsa missing, "
              "golden, jewelled or perfectly geometric; a white or clear Kaustubha; bright cartoon blue skin; glossy or waxy skin; airbrushed "
              "gradients; bloom haze; Shaiva marks; horizontal stripes; a forehead namam that is not the squared Thenkalai U with a stem; "
              "a casual, comic or caricatured look")

jobs = []
def job(cid, stem, chars, scene, comp, refs_text, avoid, refs, folder="sheet/style-c"):
    d = LIB / cid / folder; d.mkdir(parents=True, exist_ok=True)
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

# ---- 1. Perumal, padma-gada form (painted ON the locked Perumal sheets; only the lower hands differ)
cid = "perumal-padma-gada"
pg_hands = ("the LOWER RIGHT hand holds the single half-open pink lotus on a short green stem upright at waist height (no abhaya), and the "
            "LOWER LEFT hand rests palm down on the small rounded knob at the top of the slender, ridged golden gada, which stands upright at "
            "his left side beside his lotus pedestal, its fluted head at the BOTTOM tapering to a POINTED TIP that touches the ground (no hand "
            "on the hip)")
pg_av = LORD_AVOID + "; abhaya or a hand on the hip in the lower hands; a flat base or a round ball at the foot of the gada; the gada held upside down; any weapon or object other than the chakra, conch, lotus and gada; the Trivikrama raised-leg pose"
job(cid, "perumal-padma-gada-turnaround-c1-codex", [""],
    f"MODEL SHEET (turnaround) of Perumal in his padma-gada form on {PAPER}, painted ON image 3, the LOCKED Perumal turnaround: keep its four "
    "full-body views of the same Lord side by side at the same scale, each standing on his pink lotus (FRONT, THREE-QUARTER, SIDE PROFILE and "
    "BACK), with the same order, poses, angles, scale and spacing, and his face, crown, hair, skin, namam, ornaments, garland, silks and chest "
    "(the slightly dark Srivatsa triangle, the small golden Thayar on his right chest, the lotus-red Kaustubha) EXACTLY as in image 3, and his "
    "upper hands as in image 3 (the flaming chakra balanced on the raised upper-right index finger alone, the white conch in the upper left "
    f"hand). Change ONLY his two LOWER hands in every view, to those of image 1: {pg_hands}. The lotus is always in his lower RIGHT hand and "
    "the gada always at his LEFT side (in the FRONT view the lotus on the viewer's left and the gada on the viewer's right; in the BACK view the "
    "lotus on the viewer's right and the gada on the viewer's left). Serene, majestic and compassionate.",
    TURN_COMP,
    "Image 1 is the DIRECTOR-APPROVED design of this form: keep EXACTLY its lower hands (the lotus and the gada with its pointed tip) and its "
    f"colours. {STYLE_REF} Image 3 is the LOCKED Perumal turnaround (approved Style C): the four views, their layout and his whole figure are "
    "taken from it; only the lower hands differ. Image 4 is his LOCKED FACE close-up: every face must match it. Image 5 (the last) is a NAMAM "
    "DIAGRAM: copy only the exact shape of the white forehead mark (squared U with a flat base, a short stem onto the nose, the red-orange line "
    "in the centre); the Lord wears no body marks. Marks are painted in the same technique and light as the skin.",
    pg_av, [PG_V5, ANCHOR, P_TURN, P_FACE, NAMAM])
job(cid, "perumal-padma-gada-expressions-c1-codex", [""],
    f"EXPRESSION SHEET of Perumal in his padma-gada form on {PAPER}, painted ON image 3, the LOCKED Perumal expressions sheet: six "
    "head-and-shoulders portraits of the same Lord with the same 3x2 layout, framing and scale, and his face, crown, hair, namam, makara "
    "earrings, necklaces, garland and chest (the slightly dark Srivatsa triangle, the small golden Thayar on his right chest, the lotus-red "
    "Kaustubha) EXACTLY as in image 3, each turned slightly toward the viewer: top row (1) serene and majestic, (2) compassion, a gentle smile, "
    "(3) tender, eyes lowered toward a devotee at his feet; bottom row (4) quiet delight, a warm smile with the lips just parted, (5) speaking "
    "softly, granting grace, (6) eyes closed in serene bliss. Dignified and compassionate in every portrait; never casual, comic or laughing.",
    EXPR_COMP,
    "Image 1 is the DIRECTOR-APPROVED design of this form (his face and finery are the locked Perumal's). "
    f"{STYLE_REF} Image 3 is the LOCKED Perumal expressions sheet (approved Style C): layout, framing and his face, crown and chest are taken "
    "from it. Image 4 is his LOCKED FACE close-up: every face must match it. Image 5 (the last) is a NAMAM DIAGRAM: copy only the exact shape "
    "of the white forehead mark; the Lord wears no body marks. Marks are painted in the same technique and light as the skin.",
    pg_av + "; a broad laugh or open-mouthed grin", [PG_V5, ANCHOR, P_EXPR, P_FACE, NAMAM])

# ---- 2. Thayar, base design a (block A)
cid, ap = "thayar", LIB / "thayar/explorations/thayar-explore-v1a.png"
keep = ("her face, golden skin, kajal-lined lotus eyes, the single thin vertical red-orange srichurnam line on her forehead (no white mark), "
        "the jewelled golden karanda-makuta crown, her long wavy black hair, the round gold ear ornaments, the small nose ornament, the necklaces "
        "with the lotus pendant, armlets, bangles and waist belt, the long white-and-pink garland, the deep lotus-red silk saree with its broad "
        "gold border in the old Tamil drape with the elbow-length red blouse, the golden anklets, the soft golden prabha and her pink lotus pedestal")
th_av = (BASE_AVOID + "; any change to her face, skin, forehead mark, crown, jewels, saree colour or drape compared with image 1; blue or dark "
         "skin; more than two arms; a conch, discus or any weapon; a white namam or any white forehead mark; glamour or beauty-filter treatment, "
         "heavy make-up, glossy lips, a revealing drape, a bare midriff, sheer cloth or a sensual pose; a modern saree drape; Shaiva marks; horizontal stripes")
th_ref = (f"Image 1 is the DIRECTOR-APPROVED design: keep {keep} EXACTLY. {STYLE_REF}")
job(cid, "thayar-turnaround-c1-codex", ["A"],
    f"MODEL SHEET (turnaround) of Thayar, the Divine Mother, on {PAPER}: four full-body views of the same goddess side by side at the same "
    "scale, each standing on her own pink lotus in her calm, graceful pose with a very gentle sway, her RIGHT hand raising the single half-open "
    "pink lotus at shoulder height and her LEFT hand lowered in varada, open palm toward the front, fingers pointing down: FRONT (the lotus on "
    "the viewer's left), THREE-QUARTER (turned toward the viewer's right, the lotus hand nearest to us), SIDE PROFILE (facing the viewer's "
    "right) and BACK (her long wavy black hair falling down her back to the waist, the back of the crown, the pallu and its gold border falling "
    "from her left shoulder, the lotus hand on the viewer's right). Serene, gracious and motherly.",
    TURN_COMP, th_ref, th_av, [ap, ANCHOR])
job(cid, "thayar-expressions-c1-codex", ["A"],
    f"EXPRESSION SHEET of Thayar on {PAPER}: six head-and-shoulders portraits of the same goddess wearing her crown, each turned slightly "
    "toward the viewer: top row (1) serene and gracious, (2) motherly compassion, a gentle closed-lip smile, (3) listening tenderly, head "
    "slightly inclined; bottom row (4) speaking gently and persuasively, lips slightly parted (the mother who moves the Lord to grace), (5) "
    "quiet joy, a warm smile, (6) eyes lowered in blessing. The single red-orange forehead line, crown, nose ornament, ear ornaments and "
    "necklaces identical in all six. Dignified and motherly; never glamorous, coy, scolding or comic.",
    EXPR_COMP, th_ref, th_av, [ap, ANCHOR])

# ---- 3. The Vedupari bridegroom (variant a; the Lord's face; human)
cid, ap = "vedupari-groom", LIB / "vedupari-groom/explorations/vedupari-groom-explore-v1a.png"
keep = ("his face, the white Thenkalai namam and body tiruman, the warm dark-brown skin, the sacred thread from his LEFT shoulder, the round "
        "gold ear rings, the long necklace of round gold beads, the gold bangles, the jasmine-and-red-flower garland, the cream silk panchakacham "
        "with its broad gold border, the turmeric-yellow waist cloth knotted at his left hip, and his tall, smooth, softly modelled build")
fixes = (" Two fixes from image 1, as his design requires: his long wavy black hair is gathered into a loose knot LOW at the back of his head, "
         "wound with white jasmine (never falling loose); and the plain silver toe ring sits on the SECOND toe of his RIGHT foot. His chest and "
         "stomach are smooth and plain, with no muscle lines.")
gr_ref = (f"Image 1 is the DIRECTOR-APPROVED design: keep {keep} EXACTLY.{fixes} {STYLE_REF} Image 3 is Perumal's LOCKED FACE close-up: the "
          "groom's face must match it exactly (same eyes, brows, nose, smile and namam); nothing else of the Lord is used. Image 4 (the last) is "
          "the TIRUMAN DIAGRAM: it governs only the shape and placement of the white marks.")
gr_av = (BASE_AVOID + "; any change to his face compared with image 3 or to his costume and colours compared with image 1; hair falling loose; "
         "a crown or kireetam; four arms; a conch, discus or weapon; the Srivatsa, the Kaustubha or a small goddess on his chest; a halo, aura or "
         "golden glow; blue skin; a turban; footwear; a stitched shirt; a sacred thread over the right shoulder; Vadakalai, horizontal or Shaiva "
         "marks; a thali; fear, comedy or a casual slouch")
job(cid, "vedupari-groom-turnaround-c1-codex", ["A"],
    f"MODEL SHEET (turnaround) of the Vedupari bridegroom on {PAPER}: four full-body views of the same young man side by side at the same "
    "scale, standing at ease on the paper ground, arms relaxed at his sides, barefoot: FRONT (the silver toe ring on the second toe of his right "
    "foot, on the viewer's left), THREE-QUARTER (turned toward the viewer's right, his right foot with the toe ring nearest to us), SIDE PROFILE "
    "(facing the viewer's right) and BACK (the low hair knot wound with jasmine, the knot of the yellow waist cloth at his left hip, the tucks of "
    "the panchakacham, the sacred thread crossing his back from the left shoulder, and the back marks as in the tiruman diagram: a small mark on "
    "the nape and one on the lower back). Gentle, serene and quietly amused: a newly married young man on the road.",
    TURN_COMP, gr_ref, gr_av, [ap, ANCHOR, P_FACE, DIAGRAM])
job(cid, "vedupari-groom-expressions-c1-codex", ["A"],
    f"EXPRESSION SHEET of the Vedupari bridegroom on {PAPER}: six head-and-shoulders portraits of the same young man (no crown; the low hair "
    "knot with jasmine; the forehead namam and neck marks), each turned slightly toward the viewer: top row (1) serene and gentle, (2) quietly "
    "amused, a soft knowing smile, (3) calm and unafraid, a steady, kind look; bottom row (4) warm delight and affection, a bright open smile "
    "(never a laugh), (5) speaking softly and intimately, leaning a little forward as if to whisper, (6) eyes lowered with patient tenderness. "
    "Gentle, gracious and human; never afraid, comic or casual.",
    EXPR_COMP, gr_ref, gr_av, [ap, ANCHOR, P_FACE, DIAGRAM])

# ---- 4. The Vedupari bride (variant a, retry v2a; forehead mark fixed to her block)
cid, ap = "vedupari-bride", LIB / "vedupari-bride/explorations/vedupari-bride-explore-v2a.png"
mark = ("one thin, vertical red-orange srichurnam line between her brows and, just below it, a very small, short, HORIZONTAL white dash, "
        "wider than it is tall (never a V, U, Y, chevron or triangle)")
keep = ("her face (Thayar's face), warm golden-brown skin, the low bun with jasmine and its small gold hair ornament, the nethi chutti, the "
        "small gold nose ornament, the gold ear ornaments, the short gold necklace and the longer thin chain, the gold bangles, the slim gold "
        "waist belt, the madder-red silk saree with its broad gold border in the old Tamil drape with the elbow-length red blouse, the "
        "jasmine-and-red-flower garland and the thin silver anklets")
br_ref = (f"Image 1 is the DIRECTOR-APPROVED design: keep {keep} EXACTLY. ONE CHANGE from image 1: her forehead mark is {mark}; the small white "
          f"V under her red line in image 1 is wrong. {STYLE_REF}")
br_av = (BASE_AVOID + "; any change to her face, hair, jewels, saree colour or drape compared with image 1 other than the forehead mark; a "
         "white V, U, Y, chevron or triangle on the forehead; a white namam; a round red dot; a crown; four arms; a lotus in her hands; a lotus "
         "pedestal; a halo, aura or golden glow; a thali; toe rings; heavy bridal make-up; glossy lips; a revealing drape, a bare midriff or "
         "sheer cloth; a coy or flirtatious look; a modern saree drape; fear or comedy")
job(cid, "vedupari-bride-turnaround-c1-codex", ["A"],
    f"MODEL SHEET (turnaround) of the Vedupari bride on {PAPER}: four full-body views of the same young woman side by side at the same scale, "
    "standing calmly on the paper ground (no lotus), gently holding the end of her wedding garland with both hands at her waist, barefoot: "
    "FRONT, THREE-QUARTER (turned toward the viewer's left), SIDE PROFILE (facing the viewer's left, the pallu over her left shoulder) and "
    "BACK (the low bun at the nape wound with jasmine and its small gold hair ornament, the pallu falling down her back from her left shoulder, "
    f"the pleats and gold border of the old Tamil drape). Her forehead mark wherever her face shows: {mark}. Shy but serene and composed.",
    TURN_COMP, br_ref, br_av, [ap, ANCHOR])
job(cid, "vedupari-bride-expressions-c1-codex", ["A"],
    f"EXPRESSION SHEET of the Vedupari bride on {PAPER}: six head-and-shoulders portraits of the same young woman, each turned slightly toward "
    "the viewer: top row (1) serene and composed, (2) shy, a gentle smile with lowered eyes, (3) calm and unafraid, a steady look; bottom row "
    "(4) quiet compassion, (5) a warm smile toward her husband, (6) eyes closed in quiet prayer. Her forehead mark identical in all six: "
    f"{mark}; nethi chutti, nose ornament, ear ornaments and necklaces identical too. Dignified; never afraid, coy, flirtatious or comic.",
    EXPR_COMP, br_ref, br_av, [ap, ANCHOR])

# ---- 5. Garuda (variant a; wings folded on the turnaround)
cid, ap = "garuda", LIB / "garuda/explorations/garuda-explore-v1a.png"
keep = ("his face (large, round, devoted eyes, the long hooked eagle-like nose curving down like a beak over his upper lip, the small curled "
        "moustache), the white Thenkalai namam as a squared U with a flat base and sharp corners (never a V), the golden skin, his long dark wavy "
        "hair, the jewelled karanda-makuta crown, the green serpent ear ornaments, armlets and waist belt, the golden necklaces, bracelets and "
        "anklets, the knee-length crimson silk lower cloth with its gold border, and the crimson-red and gold wings drawn as a few large feather shapes")
ga_ref = (f"Image 1 is the DIRECTOR-APPROVED design: keep {keep} EXACTLY; his body strong but lean and softly modelled, the chest one smooth "
          f"plane. {STYLE_REF} Image 3 (the last) is the TIRUMAN DIAGRAM: it governs only the shape of the white forehead namam; Garuda wears no body marks.")
ga_av = (BASE_AVOID + "; any change to his face, colours, crown, serpents or costume compared with image 1; a full bird's head or a beak "
         "replacing the face; an eagle's body; claws for hands or feet; four arms; blue skin; a conch, discus or weapon; a fierce, angry, "
         "monstrous or comic look; threatening serpents; realistic, busy feathers; body marks; a V-shaped namam; Vadakalai, horizontal or Shaiva marks")
job(cid, "garuda-turnaround-c1-codex", [""],
    f"MODEL SHEET (turnaround) of Garuda (Periya Thiruvadi) on {PAPER}: four full-body views of the same divine being side by side at the same "
    "scale, standing upright in a calm, noble neutral pose, his hands joined in anjali at his chest, his two great wings FOLDED behind his back "
    "(their tops rising just above his shoulders, the long crimson-and-gold flight feathers falling behind him to his calves): FRONT, "
    "THREE-QUARTER (turned toward the viewer's left), SIDE PROFILE (facing the viewer's left, showing the long hooked nose curving over his "
    "upper lip and the folded wing along his back) and BACK (the folded wings covering most of his back, the back of the crown, his long dark "
    "hair, the serpent belt). Serene and devoted.",
    TURN_COMP, ga_ref, ga_av, [ap, ANCHOR, DIAGRAM])
job(cid, "garuda-expressions-c1-codex", [""],
    f"EXPRESSION SHEET of Garuda on {PAPER}: six head-and-shoulders portraits of the same divine being wearing his crown and serpent ear "
    "ornaments, the tops of his folded wings showing behind his shoulders, each turned slightly toward the viewer: top row (1) serene devotion, "
    "eyes lifted to the Lord above, (2) calm attention, a steady, noble gaze, (3) gentle joy, a soft smile under the moustache; bottom row (4) "
    "eyes closed in devotion, (5) humble, head slightly bowed, eyes lowered, (6) reverent wonder, eyes wide, looking up. The squared U namam "
    "identical in all six. Devoted and noble; never fierce, angry or comic.",
    EXPR_COMP, ga_ref, ga_av, [ap, ANCHOR, DIAGRAM])

# ---- 6. Kapila Maharshi (seated; kamandalu fixed as flagged on the card)
cid, ap = "kapila-maharshi", LIB / "kapila-maharshi/explorations/kapila-maharshi-explore-v1.png"
keep = ("his face, long lotus eyes half-lowered, the long full beard and moustache of dark brown streaked with grey, the tall coil of matted "
        "jata with long locks over his shoulders, the warm tawny-brown skin, the white Thenkalai namam and body tiruman, the thin sacred thread "
        "over his LEFT shoulder, the tulasi mala and rosary, the saffron-ochre lower cloth, the spotted deerskin with its head at the front, the "
        "barely visible golden glow behind his head, and his lean, softly modelled build")
pot = ("ONE CHANGE from image 1: his water pot (kamandalu) is dark wood with a round body and a short, narrow neck with a small spout, with NO "
       "lid and NO handle (never the kettle-like pot of image 1).")
ka_ref = (f"Image 1 is the DIRECTOR-APPROVED design: keep {keep} EXACTLY. {pot} {STYLE_REF} Image 3 (the last) is the TIRUMAN DIAGRAM: it "
          "governs only the shape and placement of the white marks.")
ka_av = (BASE_AVOID + "; any change to his face, hair, beard, marks, cloth or colours compared with image 1; a kettle or teapot; a pot with a "
         "lid or a loop handle; a wild-eyed, angry or frightening ascetic; a dishevelled, filthy or emaciated look; ash stripes, tripundra, "
         "rudraksha, a trident or any Shaiva marker; Vadakalai or horizontal marks; a crown or jewels; four or more arms; blue skin; a bright "
         "halo; snow or mountain scenery")
job(cid, "kapila-maharshi-turnaround-c1-codex", [""],
    f"MODEL SHEET (turnaround) of Kapila Maharshi on {PAPER}: four views of the same sage side by side at the same scale, each seated upright in "
    "padmasana on his spotted deerskin in his teaching pose (right hand raised before his chest in the teaching gesture, left hand on his left "
    "knee holding the tulasi rosary), the water pot on the ground at his right side: FRONT, THREE-QUARTER (turned toward the viewer's left), "
    "SIDE PROFILE (facing the viewer's left) and BACK (the tall coil of jata and the long locks down his back, the sacred thread crossing his "
    "back from the left shoulder, the back marks as in the tiruman diagram: a small mark on the nape and one on the lower back, the saffron "
    "cloth). Grave, still and compassionate.",
    "Four seated views in one row, evenly spaced, each showing the whole seated figure and the deerskin, all at exactly the same scale on one "
    "ground line. Horizontal 3:2. No text, labels or numbers.",
    ka_ref, ka_av, [ap, ANCHOR, DIAGRAM])
job(cid, "kapila-maharshi-expressions-c1-codex", [""],
    f"EXPRESSION SHEET of Kapila Maharshi on {PAPER}: six head-and-shoulders portraits of the same sage, each turned slightly toward the "
    "viewer: top row (1) teaching, speaking gently, eyes half-lowered, (2) serene contemplation, a faint peaceful smile, (3) grave attention, "
    "listening; bottom row (4) the stern moment of the curse: brows drawn together, eyes lifted and fixed, mouth firm, grave and severe but never "
    "wild, angry or frightening, (5) compassion as he softens the curse and promises her redemption: a gentle, sorrowing kindness, (6) eyes "
    "closed in meditation. The namam, neck marks, beard and jata identical in all six.",
    EXPR_COMP, ka_ref, ka_av, [ap, ANCHOR, DIAGRAM])

# ---- 7. The Vedupari wedding party (group lineup, front row + back row)
cid, ap = "vedupari-party", LIB / "vedupari-party/explorations/vedupari-party-explore-v1.png"
aunt_mark = ("On her forehead a single thin, vertical red-orange srichurnam line between her brows and, just below it, a very small, short "
             "horizontal line of white thiruman (white clay); no other marks.")
keep = ("each person's face, hair, skin, marks, costume colours and jewel box: the elder (cream and maroon, grey hair knot, tulasi mala, round "
        "lidded brass casket), the aunt (rust-orange saree with a deep-green border and green blouse, jasmine bun, small inlaid wooden box), the "
        "young relative (white veshti with green-and-gold border, leaf-green waist cloth, brass-cornered wooden chest on his right shoulder), the "
        "attendant (white head cloth, off-white tucked cloth with a knotted sash, carrying pole with two lidded brass boxes)")
job(cid, "vedupari-party-lineup-turnaround-c1-codex", ["A", "B", "C", "D"],
    f"LINEUP MODEL SHEET (front and back) of the four members of the Vedupari wedding party on {PAPER}. TOP ROW: the four in FRONT view, left "
    "to right: the elder with the round brass casket held at his chest (first CHARACTER), the aunt with the small inlaid box on her left palm "
    "(second), the young relative with the brass-cornered chest on his right shoulder (third), the attendant with the carrying pole and its two "
    "brass boxes across his shoulders (fourth); each full body, standing calmly, carrying his or her own jewel box exactly as in image 1. BOTTOM "
    "ROW: the same four in BACK view, in the same order and at the same scale: the elder's grey hair knot and the upper cloth over his left "
    "shoulder; the aunt's low bun with jasmine and the pallu down her back; the young man's hair knot, the thread crossing his back from the left "
    "shoulder and the chest on his shoulder; the attendant's head cloth, the pole across his shoulders with the boxes hanging, the knotted sash. "
    f"The three men's back marks as in the tiruman diagram (a small mark on the nape, one on the lower back). {aunt_mark} Calm, gracious and "
    "slightly too serene to be ordinary people, but plainly human.",
    "Two rows of four full-body figures, evenly spaced with no overlap, all at exactly the same scale: top row front views, bottom row back "
    "views in the same order. Horizontal 3:2. No text, labels or numbers.",
    f"Image 1 is the DIRECTOR-APPROVED lineup: keep {keep} EXACTLY; the two younger men's chests and stomachs smooth and plain, with no muscle "
    f"lines. {STYLE_REF} Image 3 (the last) is the TIRUMAN DIAGRAM: it governs only the shape and placement of the white marks on the three men; "
    "the aunt wears only the small forehead lines described.",
    BASE_AVOID + "; any change to their faces, costumes, colours or jewel boxes compared with image 1; crowns, halos or auras; blue skin; four "
    "arms; a conch, discus or any weapon; a bride or bridegroom among them; modern items (metal trunks, modern padlocks, glass, steel); footwear; "
    "stitched shirts; Vadakalai, horizontal or Shaiva marks; a sacred thread on the attendant; a thread over the right shoulder; a white namam "
    "on the woman; caricature",
    [ap, ANCHOR, DIAGRAM])

# ---- 8. EXPLORATION REDO: Thirunaraiyur Nambi v2, painted on the approved padma-gada form (v5)
cid = "thirunaraiyur-nambi"
job(cid, "thirunaraiyur-nambi-explore-v2", [""],
    "Character design exploration on a plain, softly washed Style C paper background (a quiet wash of warm cream and soft saffron-gold, visible "
    "paper grain, painted paper edges); no setting, no other figures. EDIT of image 2, the DIRECTOR-APPROVED padma-gada form of Perumal standing "
    "on his lotus. Keep EVERYTHING in image 2 exactly as it is: his face, eyes, smile, namam, crown, earrings, hair, skin colour, chest (the "
    "Srivatsa, the small golden Thayar on his right chest, the Kaustubha), necklaces, garland, sacred thread, silks, the lotus he stands on, his "
    "scale and proportions, and his LOWER hands exactly as they are (the pink lotus held upright in the lower right hand; the lower left hand "
    "resting palm down on the knob of the golden gada, whose fluted head tapers to a pointed tip on the ground). ONE CHANGE: the position of his "
    "two UPPER hands, for the samashrayanam of Thirunaraiyur Nambi, WITHOUT changing their grip (the chakra still balanced on the tip of the "
    "raised upper-right INDEX FINGER ALONE, the other fingers softly curled; the conch still held in the upper left hand as in image 2): both "
    "upper arms bend FORWARD and inward so that the chakra and the conch are held close on either side of his face, at the height of his face "
    "and a little in front of it: the golden chakra, wreathed in small flames, stands UPRIGHT beside his right cheek (on the VIEWER'S LEFT), its "
    "flat face turned toward the viewer; the white conch stands upright beside his left cheek (on the viewer's right), its mouth turned toward "
    "the viewer. Both are held still and level, offered forward as if to be pressed on a devotee's shoulders: not out at the sides, not above "
    "his head, not tilted, not drawn back, never about to be thrown.",
    EXPL_COMP,
    "Image 1 is the STYLE ANCHOR: match only its technique, never its people. Image 2 is the edit base: the DIRECTOR-APPROVED padma-gada form "
    "(his face and form are the locked Perumal's); keep him exactly, with only the change described. Image 3 is his LOCKED FACE close-up: his "
    "face must match it exactly. Image 4 (the last) is a NAMAM DIAGRAM: copy only the exact shape of the white forehead mark; the Lord wears no "
    "body marks.",
    LORD_AVOID + "; the chakra and conch held out at the sides or raised above the head; a chakra tilted, flung or poised to be thrown; abhaya "
    "or a hand on the hip; any change to the lotus or the gada; a flat base or a round ball at the foot of the gada; any weapon or object other "
    "than the chakra, conch, lotus and gada; a background scene",
    [ANCHOR, PG_V5, P_FACE, NAMAM], folder="explorations")

# ---- 9. EXPLORATION REDO: Thiruninravur Bhaktavatsala v2, legs and feet corrected
cid = "thiruninravur-bhaktavatsala"
BV1 = LIB / "thiruninravur-bhaktavatsala/explorations/thiruninravur-bhaktavatsala-explore-v1.png"
job(cid, "thiruninravur-bhaktavatsala-explore-v2", [""],
    "Character design exploration on a plain, softly washed Style C paper background (a quiet wash of warm cream and soft saffron-gold, visible "
    "paper grain, painted paper edges); no setting, no other figures. EDIT of image 2, an earlier exploration of this form. Keep EVERYTHING in "
    "image 2 exactly as it is: his face, eyes, smile, namam, crown, earrings, hair, skin colour, chest (the Srivatsa, the small golden Thayar on "
    "his right chest, the Kaustubha), necklaces, the swinging garland, sacred thread, silks, ALL FOUR hands (the chakra on the raised index "
    "finger, the conch, the lower right raised in abhaya, the lower left on his hip), the head turned slightly toward the viewer's left, the "
    "lotus, the framing and the scale. ONE CHANGE: his LEGS AND FEET, which in image 2 are wrong (both look like left feet). Redraw them with "
    "correct anatomy: he faces us and has just taken one gentle step forward and down off his lotus. His RIGHT leg (on the VIEWER'S LEFT) stays "
    "behind, straighter, its RIGHT foot still standing on the lotus; his LEFT leg (on the viewer's right) steps forward with the knee softly bent, "
    "and its LEFT foot stands flat on the paper ground in front of the lotus, lower in the picture and a little larger: clearly the FRONT foot. "
    "Exactly one right foot and one left foot, mirror images of each other, five toes each: seen from the front, each BIG TOE is on the INNER "
    "side of its foot, the side toward the other foot (on the right foot, on the viewer's left, the big toe is at that foot's edge nearer the "
    "centre of the picture; on the left foot, on the viewer's right, the big toe is likewise at its edge nearer the centre), the little toes on "
    "the outer sides. Calm and majestic, not hurrying.",
    EXPL_COMP,
    "Image 1 is the STYLE ANCHOR: match only its technique, never its people. Image 2 is the edit base: the earlier exploration of this form "
    "(the locked Perumal taking one step); keep everything except the legs and feet. Image 3 is his LOCKED FACE close-up: his face must still "
    "match it. Image 4 (the last) is a NAMAM DIAGRAM: copy only the exact shape of the white forehead mark; the Lord wears no body marks.",
    LORD_AVOID + "; two left feet or two right feet; big toes on the outer side of the feet; more or fewer than five toes; twisted or "
    "backward feet; legs crossing or tangled; running, hurrying or a long stride; any change to his hands or attributes; any weapon other than "
    "the conch and discus; a background scene",
    [ANCHOR, BV1, P_FACE, NAMAM], folder="explorations")

q = LIB / "_sheet-queue-tm-divine-c1.txt"
assert not q.exists()
q.write_text("\n".join(jobs) + "\n")
print(q); print(len(jobs), "jobs")
