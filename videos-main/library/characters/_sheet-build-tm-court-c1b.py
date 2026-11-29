"""Batch "court" -c1b redos (2026-11-22): neelan-army lineup and farmer turnaround came back with defined pectorals,
ab lines and back muscle grooves (against the studio lean-body rule). Same SCENE/COMPOSITION/REFS/AVOID as c1, rebuilt
with build_prompt.py, plus one BODY FIX sentence in SCENE and REFS."""
import re, subprocess, sys
from pathlib import Path
ROOT = Path("/Users/srikanthsamudrala/Documents/Projects/video-ai")
LIB = ROOT / "library/characters"
ANCHOR = ROOT / "films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png"

def sections(md):
    t = md.read_text()
    out = {}
    for key in ("SCENE", "COMPOSITION", "REFERENCE IMAGES", "AVOID"):
        m = re.search(rf"^{key}: (.*?)(?=\n\n[A-Z ]+: |\Z)", t, re.S | re.M)
        out[key] = m.group(1).strip()
    return out

BODY = ("BODY FIX compared with the c1 sheet: draw every body as lean and wiry but SMOOTH and softly modelled: each chest one simple "
        "flat plane with NO pectoral shapes and NO nipple-and-pec contour lines, a plain flat stomach with NO abdominal lines, backs "
        "smooth with NO shoulder-blade or spine muscle grooves, arms and legs of ordinary thickness with smooth contours and no bulging "
        "muscles or veins. Keep everything else exactly as in image 1.")
jobs = []
def redo(cid, kind, labels, approved):
    d = LIB / cid / "sheet/style-c"
    src = d / f"{cid}-{kind}-c1-codex.md"
    md, png = d / f"{cid}-{kind}-c1b-codex.md", d / f"{cid}-{kind}-c1b-codex.png"
    assert not md.exists() and not png.exists(), png
    s = sections(src)
    cmd = [sys.executable, "-I", str(ROOT / "tools/build_prompt.py"), "--style", str(ROOT / "style/style-c.md")]
    for l in labels:
        cmd += ["--char", f"{LIB / cid / 'gita.md'}::{l}"]
    cmd += ["--scene", s["SCENE"] + " " + BODY, "--composition", s["COMPOSITION"],
            "--refs", s["REFERENCE IMAGES"] + " Do NOT copy any muscle definition from image 1: bodies stay smooth.",
            "--avoid", s["AVOID"] + "; shoulder-blade or spine muscle grooves; sinewy anatomical-study musculature"]
    md.write_text(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)
    jobs.append(f"{md} {png} {LIB / cid / 'explorations' / approved} {ANCHOR}")

redo("neelan-army", "lineup-turnaround", ["A", "B", "C"], "neelan-army-explore-v1.png")
redo("farmer", "turnaround", ["A"], "farmer-explore-v1.png")
q = LIB / "_sheet-queue-tm-court-c1b.txt"
assert not q.exists()
q.write_text("\n".join(jobs) + "\n")
print(q, len(jobs), "jobs")
