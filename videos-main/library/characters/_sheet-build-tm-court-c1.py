"""Build Style C prompts for batch "court" (2026-11-22 director answers): lineup turnarounds for the approved groups,
turnarounds for the one-scene sculptor and farmer, and three exploration redos (chola-king a/b ornament, thirugnanasambandar v2)."""
import subprocess, sys
from pathlib import Path
ROOT = Path("/Users/srikanthsamudrala/Documents/Projects/video-ai")
LIB = ROOT / "library/characters"
ANCHOR = ROOT / "films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png"
PAPER = "plain warm cream watercolour paper with soft torn painted edges and no scenery"
LEAN = "defined pectorals, pectoral contour lines, six-pack abs, visible abdominal muscles or muscle separation, bulging biceps or veins, bodybuilder or heroic-athlete physiques"
BASE_AVOID = "photorealism; 3D render; anime; any text, labels, numbers, captions, signatures or watermark; " + LEAN
TURN_COMP = "Four views in one row, evenly spaced, each head to toe, all at exactly the same scale and height on one ground line. Horizontal 3:2. No text, labels or numbers."
LINE_COMP = ("Two rows on one sheet: the TOP ROW shows each figure in FRONT view, the BOTTOM ROW the same figures in BACK view, in the same "
             "left-to-right order and at exactly the same scale; every figure head to toe on its row's ground line, evenly spaced with clear "
             "paper between figures. Horizontal 3:2. No text, labels or numbers.")
EXPL_BG = ("Character design exploration on a plain, softly washed Style C paper background (a quiet wash of warm ochre fading to soft "
           "indigo, visible paper grain, painted paper edges); no setting, no other figures.")
EXPL_COMP = "Full body, head to toe, the figure filling about 85% of the frame height, centred. Vertical 2:3. No text, labels or numbers."
ANCHOR_ONLY = ("Image 1 is the STYLE ANCHOR: match only its ink-and-watercolour technique, line, washes, light shapes and paper; never copy its "
               "people, faces, hair, costumes, malas or the white forehead and body marks they wear, and never its composition.")

def ref_text(what, keep, extra=""):
    return (f"Image 1 is the DIRECTOR-APPROVED design{what}: keep {keep} EXACTLY. Image 2 is the STYLE ANCHOR: match only its "
            f"ink-and-watercolour technique, line, washes and paper; never copy its people, faces, costumes, malas or the white forehead and body marks they wear.{extra}")

jobs = []
def build(md, chars, scene, comp, refs, avoid):
    assert not md.exists(), md
    cmd = [sys.executable, "-I", str(ROOT / "tools/build_prompt.py"), "--style", str(ROOT / "style/style-c.md")]
    for c in chars:
        cmd += ["--char", c]
    cmd += ["--scene", scene, "--composition", comp, "--refs", refs, "--avoid", avoid]
    md.write_text(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)

def sheet(cid, kind, labels, scene, comp, refs, avoid, approved, tag="c1"):
    d = LIB / cid / "sheet/style-c"; d.mkdir(parents=True, exist_ok=True)
    stem = f"{cid}-{kind}-{tag}-codex"
    md, png = d / f"{stem}.md", d / f"{stem}.png"
    assert not png.exists(), png
    build(md, [f"{LIB / cid / 'gita.md'}::{l}" for l in labels], scene, comp, refs, avoid)
    jobs.append(f"{md} {png} {LIB / cid / 'explorations' / approved} {ANCHOR}")

def explore(cid, label, out_stem, prev, scene, refs, avoid, comp=EXPL_COMP):
    d = LIB / cid / "explorations"
    md, png = d / f"{out_stem}.md", d / f"{out_stem}.png"
    assert not png.exists(), png
    build(md, [f"{LIB / cid / 'gita.md'}::{label}"], scene, comp, refs, avoid)
    jobs.append(f"{md} {png} {ANCHOR} {d / prev}")

NO_MARKS = "any forehead or body marks (no namam, no U-shaped or vertical forehead lines, no ash stripes, no tilaka or dot); a sacred thread"

# ---- Chola ministers (group of two; image order A, B)
sheet("chola-ministers", "lineup-turnaround", ["A", "B"],
      f"MODEL SHEET (lineup turnaround) of the two Chola ministers on {PAPER}. TOP ROW, FRONT views, left to right as in image 1: "
      "(1) the first minister, the tall lean one, holding the palm-leaf records between their wooden covers in both hands at his waist; "
      "(2) the second minister, the short portly one, the iron stylus in his right hand and the single palm leaf in his left. "
      "BOTTOM ROW, BACK views of the same two men in the same order and at the same scale: (1) his neat grey hair knot, the white upper cloth "
      "with its madder-red border over his left shoulder and across his back, the long white lower cloth; (2) the back of his white head-cloth, "
      "the upper cloth over his left shoulder and across his round, solid back. Both calm, upright, courteous and watchful, barefoot.",
      LINE_COMP,
      ref_text(" (a lineup of two)", "both men's faces, hair and head-cloth, the gold bead necklaces with the gold rhombus badge, the gold ear rings, the white cloths with madder-red borders, their props, builds and colours"),
      BASE_AVOID + "; any change to their faces, builds, costumes, props or colours compared with image 1; shawls, jewelled turbans, stitched coats; sneering, sly comic glances or rubbing hands; " + NO_MARKS + "; footwear",
      "chola-ministers-explore-v1b.png")

# ---- Chola messengers (group of two; image order A, B)
sheet("chola-messengers", "lineup-turnaround", ["A", "B"],
      f"MODEL SHEET (lineup turnaround) of the two royal messengers on {PAPER}. TOP ROW, FRONT views, left to right as in image 1: "
      "(1) the first messenger, slim, holding out the king's order in both hands: the short stack of palm leaves with its red cord and round "
      "clay tiger seal; (2) the second messenger, stocky, the tall brass-capped bamboo staff upright in his right hand. BOTTOM ROW, BACK views "
      "of the same two men in the same order and at the same scale: (1) the back of his madder-red head-cloth with his hair below it, the "
      "madder-red sash band round his waist, the cream lower cloth with its red border; (2) the back of his head-cloth, his broad back, the "
      "sash band, the staff upright beside him. Formal and patient; barefoot.",
      LINE_COMP,
      ref_text(" (a lineup of two)", "both men's faces, moustaches, madder-red head-cloths, brass ear studs, cream lower cloths with madder-red borders, madder-red sashes, the sealed palm-leaf order, the brass-capped staff, their builds and colours"),
      BASE_AVOID + "; any change to their faces, builds, costumes, props or colours compared with image 1; soldiers' gear (helmets, shields, spears, swords); jewelled turbans, stitched coats; comic bumbling; " + NO_MARKS + "; footwear",
      "chola-messengers-explore-v1.png")

# ---- Chola army (three types; image order A, B, C)
sheet("chola-army", "lineup-turnaround", ["A", "B", "C"],
      f"MODEL SHEET (lineup turnaround) of the three Chola soldier types on {PAPER}. TOP ROW, FRONT views, left to right as in image 1: "
      "(1) the spearman, the bamboo spear upright in his right hand with its butt on the ground and the tall tiger-ochre shield on his left "
      "arm, its painted seated tiger facing the viewer; (2) the archer, the tall bamboo bow upright in his left hand, the quiver cord across "
      "his chest; (3) the cavalry rider seated on his dark-bay horse, horse and rider seen from the FRONT (the horse facing the viewer, head "
      "and chest toward us), the lance upright in his right hand, his bare feet hanging free with no stirrups. BOTTOM ROW, BACK views of the "
      "same three in the same order and at the same scale: (1) the spearman from behind: the hair knot with the madder-red band's ends, the "
      "sash band, the tucked kacham at the back, the plain dark-wood back of the shield with two iron bands on his left arm, the spear upright; "
      "(2) the archer from behind: the long bamboo quiver of pale-feathered arrows on his back, the bow upright in his left hand; (3) horse and "
      "rider from BEHIND: the horse's black tail and hindquarters, the madder-red saddle cloth with its cream border, the rider's back and the "
      "flared neck guard of his helmet, the lance upright. The mounted rider is drawn at the same human scale as the foot soldiers, so horse "
      "and rider stand taller. Disciplined and steady.",
      LINE_COMP,
      ref_text(" (a lineup of three)", "every soldier's face, hair knot and madder-red band, brass ear studs, the cream kacham with madder-red border, the madder-red sash, the tiger-ochre shield with its seated tiger in side profile (tail curled up high behind it), the spear, bow and quiver, the rider's low leather helmet with brass rim and neck guard and his brass-hilted sword, the dark-bay horse with black mane, tail and lower legs and its madder-red saddle cloth, and their lean, smooth builds"),
      BASE_AVOID + "; any change to their faces, costumes, gear or colours compared with image 1; plate armour, chain mail, metal breastplates, plumed or crested helmets, curved sabres, firearms, footwear, metal stirrups; a front-facing roaring tiger head or a circle on the shield; a white or grey horse; blood or gore; " + NO_MARKS,
      "chola-army-explore-v1.png")

# ---- Neelan's army (three types; image order A, B, C)
sheet("neelan-army", "lineup-turnaround", ["A", "B", "C"],
      f"MODEL SHEET (lineup turnaround) of the three fighter types of Neelan's band on {PAPER}. TOP ROW, FRONT views, left to right as in "
      "image 1: (1) the swordsman, the straight sword held down in his right hand and the small round dark hide shield with its brass boss on "
      "his left forearm; (2) the archer, the tall dark bamboo bow upright in his left hand, the short hide quiver at his right hip and the "
      "dagger in his sash; (3) the horseman seated on his dun horse, horse and rider seen from the FRONT (the horse facing the viewer), the "
      "sword held upright in his right hand and the round shield on his left forearm, his bare feet hanging free with no stirrups. BOTTOM ROW, "
      "BACK views of the same three in the same order and at the same scale: (1) the swordsman from behind: the plain hair knot, the "
      "peacock-teal sash with its hanging ends edged with a cream zigzag border, the tucked walnut-brown kacham, the back of the round shield "
      "on his left forearm; (2) the archer from behind: the hair knot, the teal sash, the quiver at his right hip, the bow upright; (3) horse "
      "and rider from BEHIND: the dun horse's black tail and hindquarters, the dark-brown saddle cloth, the rider's back with the teal sash "
      "ends hanging. The mounted rider is drawn at the same human scale as the foot fighters. Fast, light and loyal.",
      LINE_COMP,
      ref_text(" (a lineup of three)", "every fighter's face, beard or moustache, plain hair knot, brass ear studs, the dark walnut-brown kacham, the peacock-teal sash with cream zigzag border, the straight swords, small round dark hide shields with brass boss, the bow, hide quiver and dagger, the dun horse with black mane, tail and lower legs and its dark-brown saddle cloth, and their lean builds"),
      BASE_AVOID + "; any change to their faces, costumes, gear or colours compared with image 1; bandit kerchiefs or masks, eye patches, scars; teal veshtis, teal hair cloths or teal saddle cloths; a white or grey horse; plate armour, chain mail, helmets, curved sabres, footwear, metal stirrups; blood or gore; " + NO_MARKS,
      "neelan-army-explore-v1.png")

# ---- Rich travellers (four; image order A, C, B, D)
sheet("rich-travellers", "lineup-turnaround", ["A", "C", "B", "D"],
      f"MODEL SHEET (lineup turnaround) of the merchant household and their cart driver on {PAPER}. TOP ROW, FRONT views, left to right in "
      "the same order as image 1: (1) the senior merchant clutching the brass-bound wooden casket to his belly with both hands; (2) the "
      "merchant's wife holding the end of her pallu close, a small round red dot (kumkum bindi) between her brows and no other marks; (3) the "
      "young merchant with the cloth bundle over his left shoulder; (4) the cart driver with the long bamboo goad in his left hand and the rope "
      "coil over his right shoulder. BOTTOM ROW, BACK views of the same four in the same order and at the same scale: (1) his grey hair knot, "
      "the mustard-gold upper cloth over his left shoulder and back, the ivory lower cloth with its gold border; (2) her low bun with the white "
      "jasmine, the pallu falling down her back, the rust-red saree with its mustard-gold border to her ankles, the short rust-red blouse; "
      "(3) his hair knot, the bundle over his left shoulder, the rust-red sash, the mustard-gold lower cloth; (4) his twisted head-cloth from "
      "behind, the rope coil, the faded waist cloth, the goad. Anxious, dignified people.",
      LINE_COMP,
      ref_text(" (a lineup of four)", "every figure's face, hair, build, gold jewellery, cloth colours and borders, props, and the wife's small red bindi"),
      BASE_AVOID + "; any change to their faces, builds, costumes, jewellery or colours compared with image 1; a comic fat-merchant or miser caricature; cowering slapstick; weapons; glass bangles in quantity, metal trunks, stitched jackets, footwear; a sheer saree or a bare midriff; any Vaishnava or Shaiva sect mark (no namam, no srichurnam line, no white clay line, no ash stripes); a sacred thread",
      "rich-travellers-explore-v1.png")

# ---- Sculptor (one-scene: turnaround only)
sheet("sculptor-shilpi", "turnaround", ["A"],
      f"MODEL SHEET (turnaround) of the sculptor on {PAPER}: four full-body views of the same old craftsman side by side at the same scale, "
      "in his natural, slightly stooped standing pose, the flat iron chisel in his right hand and the round wooden mallet in his left, the "
      "brass plumb bob hanging on its cord from his waist knot: FRONT, THREE-QUARTER (turned to his right), SIDE PROFILE (facing right, showing "
      "the stoop of his neck and shoulders) and BACK (the faded brick-red head-cloth's knot and loose end, white hair escaping below it, his "
      "thin, wiry back, the knotted waist cloth and the frayed hem of his lower cloth). Fine stone dust on his hands and shins. Wary and watchful.",
      TURN_COMP,
      ref_text("", "his face, white stubble beard and moustache, bushy white brows, the faded brick-red head-cloth with its loose end, the small dark iron ear studs, his wiry, stooped build, the dusty grey-beige wrapped lower cloth and knotted waist cloth, the chisel, mallet and brass plumb bob"),
      BASE_AVOID + "; any change to his face, build, costume or colours compared with image 1; " + NO_MARKS + "; a comic, foreign or villainous look; modern tools (steel hammers with metal handles, measuring tapes, spectacles); footwear",
      "sculptor-shilpi-explore-v1.png")

# ---- Farmer (one-scene: turnaround only)
sheet("farmer", "turnaround", ["A"],
      f"MODEL SHEET (turnaround) of the farmer on {PAPER}: four full-body views of the same man side by side at the same scale, standing square "
      "and planted, the mammutti hoe upright beside him with its blade on the ground and both hands resting on the top of its long handle: "
      "FRONT, THREE-QUARTER (turned to his left), SIDE PROFILE (facing left, showing the hoe's right-angled blade) and BACK (the twisted "
      "off-white head-cloth from behind, the earth-brown cloth over his left shoulder falling down his back, the tucked lower cloth, dried mud "
      "on his calves and heels). Stubborn and shrewd, never foolish.",
      TURN_COMP,
      ref_text("", "his face, grey-flecked moustache and stubble, the twisted off-white head-cloth, his wiry build, the mud-stained off-white lower cloth, the earth-brown shoulder cloth and the mammutti hoe"),
      BASE_AVOID + "; any change to his face, build, costume or colours compared with image 1; a comic or foolish peasant; a villain; " + NO_MARKS + "; footwear; a turban with a fan or crest; modern tools (steel spades, buckets); printed cloth; heavy mud speckle",
      "farmer-explore-v1.png")

# ---- Vihara monks (two types; image order A, B)
sheet("vihara-monks", "lineup-turnaround", ["A", "B"],
      f"MODEL SHEET (lineup turnaround) of the two monks of the Nagapattinam vihara on {PAPER}. TOP ROW, FRONT views, left to right as in "
      "image 1: (1) the elder monk in muted earth-ochre robes covering both shoulders, the small tied bundle of palm-leaf strips held against "
      "his chest in his right hand, the pale cloth belt; (2) the younger monk in deeper ochre-brown robes covering both shoulders, holding the "
      "round dark-brown clay alms bowl against his body with both hands. BOTTOM ROW, BACK views of the same two in the same order and at the "
      "same scale: (1) his shaven head from behind and the upper robe wrapped over both shoulders, falling in long, simple folds down his back; "
      "(2) his shaven head and the deep ochre-brown upper robe over both shoulders, long simple folds down to the ankle-length lower robe. Calm, "
      "grave and dignified; barefoot. Robes plain, with a few long fold lines only.",
      LINE_COMP,
      ref_text(" (a lineup of two)", "both monks' faces, shaven heads, builds, robe colours and drape, the palm-leaf letter and the clay alms bowl"),
      BASE_AVOID + "; any change to their faces, robes or colours compared with image 1; villainy, mockery, comic or sinister treatment; Tibetan, Chinese, Japanese or Southeast Asian robes (maroon-and-yellow, black, wide sleeves, hats); bright saffron; patchwork panels or patterns on the robes; Hindu-type malas; " + NO_MARKS + "; footwear",
      "vihara-monks-lineup-explore-v1.png")

# ---- Sabha elders (three types; image order B, A, C)
sheet("sabha-elders", "lineup-turnaround", ["B", "A", "C"],
      f"MODEL SHEET (lineup turnaround) of the three elders of the sabha on {PAPER}. TOP ROW, FRONT views, left to right in the same order as "
      "image 1: (1) the second elder, heavy-set, in his white head-cloth, arms folded across his chest, the off-white veshti with its indigo "
      "border and the upper cloth over his left shoulder; (2) the presiding elder, the judge, tallest, the dark wooden brass-capped staff "
      "upright in his right hand, the white mantle with its madder-red border over both shoulders; (3) the third elder, small, frail and "
      "slightly bent, the palm-leaf records held against his chest, the pale ochre-yellow upper cloth round his shoulders. BOTTOM ROW, BACK "
      "views of the same three in the same order and at the same scale: (1) the back of his white head-cloth, the upper cloth over his left "
      "shoulder and across his broad back, the indigo border at the hem; (2) his neat white hair knot, the white mantle with its madder-red "
      "border hanging down his back, the staff upright beside him; (3) his bald crown with the white fringe and the tiny knot, the ochre-yellow "
      "cloth over his bent back. Fair, grave and attentive; barefoot.",
      LINE_COMP,
      ref_text(" (a lineup of three)", "all three elders' faces, hair, beard and moustache, head-cloth, gold ear rings, builds, cloths, borders and colours, the staff and the palm-leaf records"),
      BASE_AVOID + "; any change to their faces, builds, costumes or colours compared with image 1; Western judge imagery (wigs, gavels, robes, a bench or throne); comic, corrupt or villain treatment; " + NO_MARKS + "; footwear",
      "sabha-elders-lineup-explore-v1.png")

# ---- Sambandar's disciples (two types; image order A, B)
sheet("sambandar-disciples", "lineup-turnaround", ["A", "B"],
      f"MODEL SHEET (lineup turnaround) of Thirugnanasambandar's two disciples on {PAPER}. TOP ROW, FRONT views, left to right as in image 1: "
      "(1) the elder disciple, tall, with the high jata bun and the long grey-black beard, the rough knotted staff upright in his left hand and "
      "his right palm raised in a polite, firm request to stop; (2) the younger disciple, slim, the closed pearl-fringed white parasol upright "
      "in his left hand and his right hand open in a courteous invitation. Holy ash on both exactly as in image 1: three parallel HORIZONTAL "
      "white lines on the forehead, on each upper arm and across the chest. BOTTOM ROW, BACK views of the same two in the same order and at the "
      "same scale: (1) his high matted jata bun and long matted hair falling down his back, the white upper cloth over his left shoulder, the "
      "staff upright; (2) his neat hair knot, the white cloth tied round his waist, the parasol upright beside him. Firm but courteous; barefoot.",
      LINE_COMP,
      ref_text(" (a lineup of two)", "both disciples' faces, hair, beard, the three horizontal holy-ash lines on forehead, upper arms and chest, the rudraksha malas and wrist strings, the gold ear rings, the white cloths, the staff and the pearl-fringed parasol"),
      BASE_AVOID + "; any change to their faces, hair, costumes or colours compared with image 1; any Vaishnava mark (no U-shaped namam, no vertical white or red forehead line, no srichurnam): the people in image 2 wear Vaishnava marks, never copy them; ash lines that are not horizontal or not exactly three; hostility, sneering or grabbing; caricature; turbans, jackets, footwear; a sacred thread",
      "sambandar-disciples-lineup-explore-v1.png")

# ---- EXPLORATION REDO: chola-king a (v3a from v2a) and b (v2b from v1b), ONE CHANGE = more ornament
BANNER = ("the Chola tiger banner planted upright beside him: a long vertical cloth banner hanging from a short crossbar at the top of a "
          "tall, plain bamboo pole with a small brass finial: pale tiger-ochre cloth with a madder-red border, painted at its centre with a "
          "calm seated tiger in side profile, its tail curled up over its back, in dark brown-black brush strokes")
ORN = ("ONE CHANGE from image 2: MORE ROYAL ORNAMENT of the Pallava period, true to its sculpture. Keep his face, hair, beard or moustache, "
       "build, the crown's shape and height, his costume, colours, the banner and his pose exactly as in image 2, and add: a broad jewelled "
       "gold collar close round his neck with one row of small red stones; below it a long necklace of heavy gold beads falling to mid-chest "
       "with one round gold pendant; on each upper arm a broad gold keyura armlet rising to a pointed, leaf-shaped crest; two heavy gold "
       "bracelets on each wrist; larger, heavy, round gold ear ornaments hanging almost to his jaw; layered gold waist ornaments (a slim gold "
       "band round his belly above the sash and, low on his hips over the lower cloth, a gold girdle of linked plaques with a jewelled clasp "
       "at the front and short loops of gold beads); and on the crown a broad gold band with one row of small red stones at its base and two "
       "narrow raised bands with a simple leaf-and-bead pattern between them. The crown stays a SHORT, straight-sided gold cylinder with a "
       "small cone on top, like a low drum: no tiers, no spikes, never tall or pointed. All ornament in large, simple gold shapes, no filigree. "
       "His FOREHEAD IS COMPLETELY BARE skin from the brows up to the crown: no white mark, no U or V shape, no red or white line, no dot of any "
       "kind (the marks in the style anchor belong to other characters and must never be copied).")
KING_AVOID = ("photorealism; 3D render; anime; text, labels, numbers or captions; " + LEAN + "; any forehead or body marks (tiruman, namam, "
              "white clay patches, holy-ash stripes, red dots); a sacred thread; plate armour, chain mail or metal breastplates; stitched "
              "shirts, jackets, coats or kurtas; Mughal, Maratha or jewelled turbans; Mughal, Rajput or modern jewellery (many-stranded pearl "
              "ropes, turban jewels, modern chokers or pendants, watches); filigree or gem-encrusted surfaces; footwear or sandals; modern "
              "items; villain, sneering or comic caricature; blood or gore; a tall, tiered, pointed or heavily jewelled god-crown or any crown "
              "taller than his face; a red flag, a circle or a front-facing roaring tiger head on the banner; any change to his face, body, "
              "costume colours or pose compared with image 2")
explore("chola-king", "A", "chola-king-explore-v3a", "chola-king-explore-v2a.png",
        f"{EXPL_BG} The Chola king stands upright in a calm three-quarter view, his right hand raised a little with the palm open in a measured "
        f"gesture of address, his left hand resting lightly on the pole of {BANNER}. {ORN} His thick grey-streaked moustache droops down at the "
        "ends, as in image 2.",
        ANCHOR_ONLY + " Image 2 is the previous exploration of this character (variant a): keep his face, moustache, build, crown shape, costume, colours, banner and pose; change ONLY the ornament as described.",
        KING_AVOID + "; an upward-curled moustache")
explore("chola-king", "B", "chola-king-explore-v2b", "chola-king-explore-v1b.png",
        f"{EXPL_BG} The Chola king stands upright and still in a calm three-quarter view, his right hand raised a little with the palm open in a "
        f"measured gesture of address, his left hand resting lightly on the pole of {BANNER}. {ORN} His short, neatly squared silver-grey beard "
        "and trimmed moustache stay as in image 2.",
        ANCHOR_ONLY + " Image 2 is the previous exploration of this character (variant b): keep his face, beard, lean build, crown shape, ivory-and-gold costume, tiger-ochre sash, banner and pose; change ONLY the ornament as described.",
        KING_AVOID)

# ---- EXPLORATION REDO: thirugnanasambandar v2 (from v1): about sixteen, holds the vel, cymbals still with him
explore("thirugnanasambandar", "A", "thirugnanasambandar-explore-v2", "thirugnanasambandar-explore-v1.png",
        f"{EXPL_BG} Thirugnanasambandar stands in a graceful, joyful three-quarter view, a radiant smile, a soft warm-gold light shape falling "
        "on him. ONLY TWO CHANGES from image 2: (1) his AGE: he is now about sixteen, a tall, slender youth, taller and longer-limbed than in "
        "image 2, still young and soft-faced with no beard or moustache; (2) the VEL: in his right hand he holds upright the vel he will give "
        "the Alvar, a long, straight spear with a plain brown wooden shaft and a broad, leaf-shaped iron blade, its butt on the ground beside "
        "his right foot and its blade rising above his head, held calmly at rest. His pair of small golden cymbals on their short red cord "
        "stays with him, held in his left hand before his chest. Keep everything else as in image 2: his face, curly hair with the small crown "
        "knot and slim gold band, the three HORIZONTAL lines of white holy ash across his forehead, on each upper arm and across his chest, the "
        "rudraksha mala, the thin sacred thread over his LEFT shoulder, the gold ear rings, bracelets and girdle of small bells, the knee-length "
        "white veshti with its gold border, bare feet.",
        ANCHOR_ONLY + " Image 2 is the previous exploration of Thirugnanasambandar: keep his face, hair, holy ash, rudraksha, sacred thread, ornaments, veshti and cymbals; change only his age (older, about sixteen) and add the vel.",
        "any Vaishnava mark: no U-shaped namam, no vertical white or red forehead line (the people in image 1 wear Vaishnava marks: never copy "
        "them onto him); ash lines that are vertical, or more or fewer than three; a red dot; a tall or ornate crown; a beard or moustache; a "
        "grown man's or action-hero look; a small child or chubby infant; the vel raised, pointed or brandished; a trident; a sword or shield; "
        "a sad, dim or lesser look; " + LEAN + "; photorealism; 3D render; anime; text",
        comp="Full body, head to toe, the whole vel inside the frame, the figure filling about 85% of the frame height, centred. Vertical 2:3. No text, labels or numbers.")

q = LIB / "_sheet-queue-tm-court-c1.txt"
assert not q.exists()
q.write_text("\n".join(jobs) + "\n")
print(q); print(len(jobs), "jobs")
