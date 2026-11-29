"""Build Style C model-sheet prompts for the 2026-11-22 approvals (batch 1): chola-commander, thaladhuvan, kapila-disciples."""
import subprocess, sys, json
from pathlib import Path
ROOT = Path("/Users/srikanthsamudrala/Documents/Projects/video-ai")
LIB = ROOT / "library/characters"
ANCHOR = ROOT / "films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png"
PAPER = "plain warm cream watercolour paper with soft torn painted edges and no scenery"
LEAN = "defined pectorals, pectoral contour lines, six-pack abs, visible abdominal muscles or muscle separation, bulging biceps or veins, bodybuilder or heroic-athlete physiques"
BASE_AVOID = "photorealism; 3D render; anime; any text, labels, numbers, captions, signatures or watermark; " + LEAN
TURN_COMP = "Four views in one row, evenly spaced, each head to toe, all at exactly the same scale and height on one ground line. Horizontal 3:2. No text, labels or numbers."
EXPR_COMP = "Six head-and-shoulders portraits in a neat 3x2 grid, same scale and lighting, no dividing lines with writing. Horizontal 3:2. No text, labels or numbers."

def ref_text(what, keep, extra=""):
    return (f"Image 1 is the DIRECTOR-APPROVED design{what}: keep {keep} EXACTLY. Image 2 is the STYLE ANCHOR: match only its "
            f"ink-and-watercolour technique, line, washes and paper; never copy its people, faces, costumes, malas or the white forehead and body marks they wear.{extra}")

jobs = []
def job(cid, label, kind, scene, comp, refs, avoid, approved, tag="c1"):
    d = LIB / cid / "sheet/style-c"; d.mkdir(parents=True, exist_ok=True)
    stem = f"{cid}{'-' + label if label else ''}-{kind}-{tag}-codex"
    md, png = d / f"{stem}.md", d / f"{stem}.png"
    assert not png.exists() and not md.exists(), png
    char = f"{LIB / cid / 'gita.md'}::{label or 'A'}"
    out = subprocess.run([sys.executable, "-I", str(ROOT / "tools/build_prompt.py"), "--style", str(ROOT / "style/style-c.md"),
                          "--char", char, "--scene", scene, "--composition", comp, "--refs", refs, "--avoid", avoid],
                         capture_output=True, text=True, check=True).stdout
    md.write_text(out)
    jobs.append(f"{md} {png} {LIB / cid / 'explorations' / approved} {ANCHOR}")

# ---- Chola commander
cid, ap = "chola-commander", "chola-commander-explore-v1b.png"
keep = "his face, grizzled moustache and stubble, low leather helmet with brass rim and neck guard, gold ear rings, cream kacham with madder-red border, madder-red sash and dagger, the tall tiger shield and the bamboo spear, and his sturdy, smooth, unmuscled build"
av = BASE_AVOID + "; any change to his face, helmet, costume, shield or colours compared with image 1; any forehead or body marks; a sacred thread; plate armour, chain mail or a breastplate; a plumed or crested helmet; footwear; villain or comic caricature; blood"
job(cid, "", "turnaround",
    f"MODEL SHEET (turnaround) of the Chola commander on {PAPER}: four full-body views of the same man side by side at the same scale, in a calm, square neutral standing pose, the spear upright in his right hand with its butt on the ground and the shield on his left arm: FRONT (the shield turned a little aside so his torso and sash show), THREE-QUARTER (turned to his right, the painted tiger on the shield facing the viewer), SIDE PROFILE (facing right, showing the helmet's flared neck guard and the curve of the shield) and BACK (helmet neck guard, the hair knot under it, the sash knot ends and the tucked kacham at the back, the back of the shield on his left arm).",
    TURN_COMP, ref_text("", keep), av, ap)
job(cid, "", "expressions",
    f"EXPRESSION SHEET of the Chola commander on {PAPER}: six head-and-shoulders portraits of the same man wearing his helmet, each turned slightly toward the viewer: top row (1) stern and steady, (2) commanding, mouth open calling an order, (3) a cool, appraising look at an opponent; bottom row (4) sudden alarm, eyes wide, (5) grim determination with jaw set, (6) weary and defeated, eyes lowered (routed, never humiliated). Stern but never cruel, sneering or comic.",
    EXPR_COMP, ref_text("", keep), av, ap)

# ---- Thaladhuvan
cid, ap = "thaladhuvan", "thaladhuvan-explore-v1a.png"
keep = "his face, neat moustache, balding head with curly side hair and the small knot at the back, brass ear rings, his short, round, sturdy build with the soft belly, the rust-brown kacham and the peacock-teal sash with their cream zigzag borders, and the dark oiled-cloth tool pouch with its yellow cord at his left hip"
av = BASE_AVOID + "; any change to his face, hair, build, costume or colours compared with image 1; a fat-comic, clownish or thief-caricature treatment; any forehead or body marks; a sacred thread; modern padlocks, keys on a ring, metal toolboxes or bags; a sword or shield; footwear"
job(cid, "A", "turnaround",
    f"MODEL SHEET (turnaround) of Thaladhuvan on {PAPER}: four full-body views of the same man side by side at the same scale, in a relaxed neutral standing pose with arms slightly away from the body so his long fingers read clearly: FRONT, THREE-QUARTER (turned to his left, the tool pouch at his left hip toward the viewer), SIDE PROFILE (facing left, showing the round belly and the tool pouch) and BACK (the small hair knot, the sash knot ends and the tucked kacham at the back).",
    TURN_COMP, ref_text("", keep), av, ap)
job(cid, "A", "expressions",
    f"EXPRESSION SHEET of Thaladhuvan on {PAPER}: six head-and-shoulders portraits of the same man, each turned slightly toward the viewer: top row (1) cheerful and easy, (2) concentrating, eyes narrowed and lips pursed as if about to blow (his signature look), (3) a shrewd, knowing half-smile; bottom row (4) surprise, brows up, (5) worried, glancing sideways, (6) warm open laugh. Good-natured and capable, never clownish or comic.",
    EXPR_COMP, ref_text("", keep), av, ap)
job(cid, "A", "hands-props",
    f"HANDS AND PROPS SHEET of Thaladhuvan on {PAPER}: his signature long, slender, nimble fingers (surprisingly long for his round body) drawn large and clear in six studies: top row (1) both hands at work on a heavy wooden bar-bolt across a wooden door, one hand sliding the bar, the other probing with a thin iron hook, (2) one hand turning a thin iron hook between the fingers, (3) his fingers lifting the links of a heavy iron chain; bottom row (4) the tool pouch of dark oiled cloth bound with yellow cord, closed, (5) the same pouch open, three or four plain thin iron picks and hooks laid out beside it, (6) his face in profile close to a wooden bolt, lips pursed as if to blow, one long-fingered hand on the bolt. Period objects only: wooden bars and bolts, an iron chain, plain iron picks.",
    "Six studies in a neat 3x2 grid, same scale and lighting, hands drawn with clear, correct anatomy (five fingers each). Horizontal 3:2. No text, labels or numbers.",
    ref_text("", keep), av, ap)

# ---- Kapila's disciples (group): one turnaround per type, expressions for C (he carries the scene)
cid, ap = "kapila-disciples", "kapila-disciples-lineup-explore-v1b.png"
av_g = BASE_AVOID + "; any forehead or body marks (no namam, no U-shaped or vertical forehead lines, no ash stripes, no tilaka or dot); snow, furs, ash-covered bodies; footwear"
whoC = " (a lineup of three; draw ONLY the MIDDLE figure, the bent old disciple with the crooked staff)"
keepC = "his face, very large calm eyes, domed forehead, long white beard and loose white hair coil, his gaunt, deeply bent body, the thin sacred thread over his LEFT shoulder, the bark-cloth wrap, the undyed wool shawl and the crooked knotted staff"
avC = av_g + "; any change to his face, body, costume or colours compared with the middle figure of image 1; grotesque, monstrous, pitiful or comic features; drawing him darker, dirtier or less lovingly than a hero"
job(cid, "C", "turnaround",
    f"MODEL SHEET (turnaround) of the disciple of unusual appearance on {PAPER}: four full-body views of the same old ascetic side by side at the same scale, standing in his natural deeply bent pose leaning on the crooked staff held in both hands: FRONT, THREE-QUARTER (turned to his left), SIDE PROFILE (facing left, showing the strong curve of his back and his head carried low before his shoulders) and BACK (the curve of the back, the white hair coil, the wool shawl over the shoulders, the sacred thread passing over the left shoulder). Drawn with the same care, warmth and beauty of line as a hero.",
    TURN_COMP, ref_text(whoC, keepC), avC, ap)
job(cid, "C", "expressions",
    f"EXPRESSION SHEET of the disciple of unusual appearance on {PAPER}: six head-and-shoulders portraits of the same old ascetic, each turned slightly toward the viewer: top row (1) untroubled peace with a faint gentle smile, (2) listening attentively to his teacher, (3) eyes closed in meditation; bottom row (4) a soft, kindly laugh, (5) quiet compassion, looking down at someone with forgiving warmth, (6) reverent awe, looking up. His face is the most peaceful in the film: unusual and striking, never ugly, grotesque or comic.",
    EXPR_COMP, ref_text(whoC, keepC), avC, ap)
keepA = "his face, long grey-streaked beard, tall jata bun, lean build, the sacred thread over his LEFT shoulder, the bark-cloth lower garment with its grass cord, the oatmeal wool upper cloth and the wooden prayer beads"
avA = av_g + "; any change to his face, hair, costume or colours compared with the left figure of image 1; a teapot or kettle, a pot with a lid or a loop handle"
job(cid, "A", "turnaround",
    f"MODEL SHEET (turnaround) of Kapila's senior disciple on {PAPER}: four full-body views of the same sage side by side at the same scale, in a calm, upright neutral standing pose, the brass kundika held by its neck in his right hand and the prayer beads in his left: FRONT, THREE-QUARTER (turned to his right), SIDE PROFILE (facing right) and BACK (the tall jata bun, the wool cloth over the left shoulder, the sacred thread, the grass cord). ONE CHANGE from image 1: his water pot is a kundika (round body, tall narrow neck, no lid, no handle, a short spout on the shoulder), never the kettle-like pot of image 1.",
    TURN_COMP, ref_text(" (a lineup of three; draw ONLY the LEFT figure, the tall senior disciple)", keepA), avA, ap)
keepB = "his face, top knot, slim build, the sacred thread over his LEFT shoulder, the undyed lower cloth with its grass cord, the narrow cloth across his chest and the bundle of darbha grass and firewood"
avB = av_g + "; any change to his face, hair, costume or colours compared with the right figure of image 1"
job(cid, "B", "turnaround",
    f"MODEL SHEET (turnaround) of Kapila's young disciple on {PAPER}: four full-body views of the same youth side by side at the same scale, in an attentive neutral standing pose, the bundle of darbha grass and firewood held under his left arm: FRONT, THREE-QUARTER (turned to his left), SIDE PROFILE (facing left) and BACK (the top knot, the chest cloth and sacred thread over the left shoulder, the grass cord).",
    TURN_COMP, ref_text(" (a lineup of three; draw ONLY the RIGHT figure, the young disciple with the bundle)", keepB), avB, ap)

q = LIB / "_sheet-queue-tm-b1-c1.txt"
assert not q.exists()
q.write_text("\n".join(jobs) + "\n")
print(q); print(len(jobs), "jobs")
