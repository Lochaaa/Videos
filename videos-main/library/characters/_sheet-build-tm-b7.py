"""Showrunner 2026-11-22, b7: Thayar temple forms sheets (blocks B, C) + Uthamar Koil v5 + Kanchipuram v5 (basic)."""
import subprocess, sys, re
from pathlib import Path
ROOT = Path("/Users/srikanthsamudrala/Documents/Projects/video-ai"); LIB = ROOT / "library/characters"; LOC = ROOT / "films/thirumangai-alvar/locations"
ANCHOR = ROOT / "films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png"
PAPER = "plain warm cream watercolour paper with soft torn painted edges and no scenery"
jobs = []
def bp(char, scene, comp, refs, avoid):
    return subprocess.run([sys.executable, "-I", str(ROOT / "tools/build_prompt.py"), "--style", str(ROOT / "style/style-c.md"), "--char", str(char),
                           "--scene", scene, "--composition", comp, "--refs", refs, "--avoid", avoid], capture_output=True, text=True, check=True).stdout
def add(md, text, refs):
    md = Path(md); png = md.with_suffix(".png"); assert not md.exists() and not png.exists(), md
    md.write_text(text); jobs.append(" ".join([str(md), str(png)] + [str(r) for r in refs]))
d = LIB / "thayar"; base_t = d / "sheet/style-c/thayar-turnaround-c1b-codex.png"
AV = ("photorealism; 3D render; anime; any text, labels, numbers, captions, signatures or watermark; any change to her face, skin, forehead mark, crown, jewels or saree colour compared with image 1; "
      "blue or dark skin; a white namam or any white forehead mark; glamour or beauty-filter treatment, heavy make-up, glossy lips, a revealing drape, a bare midriff, sheer cloth or a sensual pose; a modern saree drape")
REF = lambda what: (f"Image 1 is the DIRECTOR-APPROVED design of {what}: keep its pose, hands, attributes, face, crown, jewels and saree EXACTLY. Image 2 is the STYLE ANCHOR: match only its ink-and-watercolour technique, line, washes and paper; never copy its people, faces or marks. "
                    "Image 3 is her approved base model sheet (Thayar): take her face, crown, jewels, saree and proportions from it.")
add(d / "sheet/style-c/thayar-B-vanjulavalli-turnaround-c1-codex.md", bp(d / "gita.md::B",
    f"MODEL SHEET (turnaround) of Vanjulavalli Nachiyar on {PAPER}: four full-body views of the same goddess side by side at the same scale, standing on her pink lotus in the pose of image 1 (right hand in varada, left hand relaxed): FRONT, THREE-QUARTER (turned to her left), SIDE PROFILE (facing left) and BACK (the back of the crown, her long hair, the saree drape and garland from behind). Gracious and sovereign: here the Thayar has precedence.",
    "Four views in one row, evenly spaced, each head to toe, all at exactly the same scale on one ground line. Horizontal 3:2. No text, labels or numbers.", REF("Vanjulavalli Nachiyar"), AV + "; four arms; a lotus in her right hand"),
    [d / "explorations/thayar-vanjulavalli-explore-v1.png", ANCHOR, base_t])
add(d / "sheet/style-c/thayar-C-ennai-petra-views-c1-codex.md", bp(d / "gita.md::C",
    f"MODEL SHEET (seated views) of Ennai Petra Thayar on {PAPER}: three views of the same goddess side by side at the same scale, seated in padmasana on her lotus with her four arms and attributes exactly as in image 1: FRONT, THREE-QUARTER (turned to her left) and SIDE PROFILE (facing left); plus, at the right, a head-and-shoulders close-up of her face speaking gently to the Lord. Motherly, tender and commanding: 'the mother who gave birth to me'.",
    "Three seated views and one close-up in one row, evenly spaced, same scale. Horizontal 3:2. No text, labels or numbers.", REF("Ennai Petra Thayar"), AV + "; more or fewer than four arms; standing"),
    [d / "explorations/thayar-ennai-petra-explore-v1.png", ANCHOR, base_t])
def quoted(p, label=None):
    t = Path(p).read_text(); pat = (r"^## [^\n]*block " + re.escape(label) + r"\b[^\n]*\n(.*?)(?=^## |\Z)") if label else r"^## [^\n]*block[^\n]*\n(.*?)(?=^## |\Z)"
    m = re.search(pat, t, re.S | re.M); return " ".join(l.lstrip("> ").strip() for l in m.group(1).splitlines() if l.startswith(">")).strip()
style = quoted(ROOT / "style/style-c.md"); rules = quoted(LOC / "_location-rules.md")
SP = ("Paint it the Style C way, as the approved temple plates: muted colour (weathered lime-cream and pale stone with faded touches of teal, green and red), every carved detail kept, ink contour lines, transparent washes, sky in loose wet-in-wet washes running onto visible paper.")
LAV = ("saturated or bright paint, glossy or airbrushed rendering, photographic detail; onion or Mughal domes, round arches; people; any text, lettering, signatures or watermark; electric light, wires, signboards, modern objects; photorealism; 3D render; anime")
u = LOC / "uthamar-koil/explorations"
add(u / "uthamar-koil-afternoon-dust-v5.md", f"STYLE: {style}\n\nLOCATION RULES: {rules}\n\nLOCATION: {quoted(LOC / 'uthamar-koil/gita.md')}\n\nSCENE: TASK: EDIT image 1, the previous plate (same light, camera, river and distant Srirangam). ONE CHANGE (director: \"main temple behind gopuram should be a lot inside. Right now, it looks as if it is next to the main gopuram\"): move the main temple (the barrel-roofed vimana with its row of finials and its hall) FAR BACK inside the walls: a long stretch of enclosure wall and courtyard runs from the gopuram to it, so it reads clearly smaller and much further away, rising above the wall well behind the gopuram, not beside it. Keep the gopuram, wall, tree, river and Srirangam as they are. {SP}\n\nCOMPOSITION: Horizontal 16:9 film frame. No people, no text.\n\nREFERENCE IMAGES: Image 1 is the previous plate to edit. Image 2 is the STYLE ANCHOR: match its technique, washes, paper and limited palette; never copy its people or composition.\n\nAVOID: the vimana next to or touching the gopuram; {LAV}\n",
    [u / "uthamar-koil-afternoon-dust-v4.png", ANCHOR])
k = LOC / "kanchipuram/explorations"
add(k / "kanchipuram-dream-v5.md", f"STYLE: {style}\n\nLOCATION RULES: {rules}\n\nLOCATION: {quoted(LOC / 'kanchipuram/gita.md')}\n\nSCENE: Neelan's dream of Kanchipuram at night, a BASIC, calm view of the temple city (director: \"Let's go with a basic version of Kanchi temple city\"): seen from a slight rise, a quiet town of tiled and thatched roofs among palms under a deep blue moonlit sky; only FOUR or FIVE temple gopurams rise above the roofs, spaced apart, in the look of the approved temple plates (muted weathered lime and stone, figure tiers, wagon-roof crowns), and on a low hill near the centre the Varadaraja temple with its vimana touched by a soft golden dream-light; one temple tank with a small pavilion catching moonlight. Simple, uncluttered, dreamlike: big shapes, few details, lots of quiet sky. {SP}\n\nCOMPOSITION: Horizontal 16:9 film frame, wide establishing view, the horizon low, most of the frame sky and roofs. No people, no text.\n\nREFERENCE IMAGES: Image 1 is the STYLE ANCHOR: match its technique, washes, paper and limited palette; never copy its people or composition.\n\nAVOID: dozens of towers, a crowded or busy city, a bird's-eye map view, bright colours; {LAV}\n",
    [ANCHOR])
q = LIB / "_sheet-queue-tm-b7.txt"; assert not q.exists(); q.write_text("\n".join(jobs) + "\n"); print(q, len(jobs))
