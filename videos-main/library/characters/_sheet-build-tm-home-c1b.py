"""-c1b redos for batch "home" (2026-11-22), run once each. Reasons:
- vaidya-wife turnaround + expressions: the srichurnam line came out as a long stripe from the hairline (reads like sindoor in the
  parting); Kumudavalli's approved mark is a short stroke between the brows. Adds an explicit MARK SIZE sentence.
- srivaishnava-devotees lineup: the woman got a round red dot instead of the women's mark, and the back views show U-shaped marks
  (belly-style) at the back of the neck and the lower back instead of the cast rules' plain rectangles.
SCENE / COMPOSITION / REFS / AVOID are taken from the c1 prompt and amended; STYLE, CAST RULES and CHARACTER blocks are rebuilt
verbatim by tools/build_prompt.py."""
import subprocess, sys
from pathlib import Path
ROOT = Path("/Users/srikanthsamudrala/Documents/Projects/video-ai")
LIB = ROOT / "library/characters"
ANCHOR = ROOT / "films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png"
TIRUMAN = ROOT / "style/refs/tiruman-thenkalai-diagram.png"
CAST = LIB / "_rules/thirumangai-cast-rules.md"
MARK_SIZE = (" MARK SIZE: the red-orange line is SHORT, a small upright stroke: it starts just above the point between her brows and rises "
             "only about a third of the way up her forehead, ending well below the hairline; it never reaches the hairline or the hair parting "
             "and is never a long stripe. The white line is a tiny, short horizontal dash directly below it, at the level of her brows.")
MARK_AVOID = "; a long red stripe up the forehead, a red line reaching the hairline or running along the hair parting (sindoor); a round red or orange dot"

def sections(md):
    t = md.read_text()
    out = {}
    for key, nxt in (("SCENE", "COMPOSITION"), ("COMPOSITION", "REFERENCE IMAGES"), ("REFERENCE IMAGES", "AVOID"), ("AVOID", None)):
        start = t.index(f"\n\n{key}: ") + len(f"\n\n{key}: ")
        end = t.index(f"\n\n{nxt}: ") if nxt else len(t)
        out[key] = t[start:end].strip()
    return out

jobs = []
def redo(cid, stem_c1, labels, approved, scene_fn, avoid_add, cast=False, tiruman=False):
    d = LIB / cid / "sheet/style-c"
    s = sections(d / f"{stem_c1}.md")
    stem = stem_c1.replace("-c1-codex", "-c1b-codex")
    md, png = d / f"{stem}.md", d / f"{stem}.png"
    assert not md.exists() and not png.exists(), png
    cmd = [sys.executable, "-I", str(ROOT / "tools/build_prompt.py"), "--style", str(ROOT / "style/style-c.md")]
    if cast:
        cmd += ["--cast", str(CAST)]
    for l in labels:
        cmd += ["--char", f"{LIB / cid / 'gita.md'}::{l}"]
    cmd += ["--scene", scene_fn(s["SCENE"]), "--composition", s["COMPOSITION"], "--refs", s["REFERENCE IMAGES"], "--avoid", s["AVOID"] + avoid_add]
    md.write_text(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)
    line = f"{md} {png} {LIB / cid / 'explorations' / approved} {ANCHOR}"
    if tiruman:
        line += f" {TIRUMAN}"
    jobs.append(line)

# ---- vaidya-wife: both sheets, mark size
for kind in ("turnaround", "expressions"):
    redo("vaidya-wife", f"vaidya-wife-{kind}-c1-codex", ("A",), "vaidya-wife-explore-v1a.png", lambda sc: sc + MARK_SIZE, MARK_AVOID)

# ---- srivaishnava-devotees: woman's mark + back marks
OLD_BACK = ("on the men and the boy the short upright mark at the back of the neck and the nearly rectangular mark at the centre of the lower back "
            "(the upper-arm marks only as a thin sliver at the outer edge of each arm, never on the back of the arm);")
NEW_BACK = ("on the men and the boy exactly TWO marks on the back, as in the tiruman diagram's back view: at the back of the neck ONE short, upright, "
            "plain white RECTANGLE (not a U), and at the centre of the lower back ONE plain, nearly rectangular white patch (a single solid "
            "rectangle, NOT a U and NOT two or three U shapes like the belly marks), each with one thin red line up its centre (the upper-arm "
            "marks only as a thin sliver at the outer edge of each arm, never on the back of the arm);")
OLD_W = "FOREHEAD MARK of the woman (D), the one change from image 1: "
NEW_W = "FOREHEAD MARK of the woman (D), the one change from image 1 (a thin vertical LINE, never a round dot or bindi): "
def dev_scene(sc):
    assert sc.count(OLD_BACK) == 1 and sc.count(OLD_W) == 1
    sc = sc.replace(OLD_BACK, NEW_BACK).replace(OLD_W, NEW_W)
    return sc.replace(" She has no body marks.", MARK_SIZE + " She has no body marks.")
redo("srivaishnava-devotees", "srivaishnava-devotees-lineup-turnaround-c1-codex", ("A", "B", "C", "D", "E"), "srivaishnava-devotees-explore-v1.png",
     dev_scene, MARK_AVOID + " on the woman; U-shaped marks on the back; the three belly marks repeated on the lower back", cast=True, tiruman=True)

q = LIB / "_sheet-queue-tm-home-c1b.txt"
assert not q.exists()
q.write_text("\n".join(jobs) + "\n")
print(q); print(len(jobs), "jobs")
