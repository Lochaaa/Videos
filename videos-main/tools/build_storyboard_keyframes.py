#!/usr/bin/env python3
"""Build storyboard keyframe jobs (one Codex still per shot) from a film's shots.yaml.

For each shot: STYLE + LOCATION RULES + CHARACTER blocks (verbatim, by look label) + LOCATION block + SCENE (the shot's
beat, action, composition, lighting, colour, emotion) + COMPOSITION (camera) + REFERENCE IMAGES + AVOID. References
(max 5): style anchor, the location's approved plate, up to 2-3 character sheets, the tiruman diagram last when a
Srivaishnava man's marks show.

Writes prompts to films/<slug>/prompts/<shot>-key-<tag>.md and prints a jobs list for tools/run_jobs.sh
(output films/<slug>/renders/<shot>/key-<tag>.png). Never overwrites.

Usage: tools/build_storyboard_keyframes.py <film> <tag> [--sections 1,2] [--shots S08-040,S08-220] > jobs.txt
"""
import argparse, json, re, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "library/characters"
ANCHOR = ROOT / "films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png"
TIRU = ROOT / "style/refs/tiruman-thenkalai-diagram.png"
NAMAM = ROOT / "style/refs/tiruman-namam-face.png"
MARKED = {"thirumangai-alvar:A2", "thirumangai-alvar:B", "neermel-nadappan:S", "nizhalil-odhunguvan:S", "thaladhuvan:S",
          "tholavazhakkan:S", "vaidya", "srivaishnava-devotees"}
DEITIES = {"perumal", "thirunaraiyur-nambi", "kanchi-varadaraja", "thiruninravur-bhaktavatsala", "vedupari-groom", "ranganatha",
           "perumal-padma-gada", "kapila-maharshi"}
FIXED_REF = {"thirumangai-alvar-archa": "explorations/thirumangai-alvar-archa-restyle-v3.png",
             "ranganatha": "explorations/ranganatha-restyle-art-v4b.png",
             "thadalan": "explorations/thadalan-explore-v1c.png",
             "srirangam-builders": "explorations/srirangam-builders-lineup-explore-v1c.png",
             "thiruninravur-bhaktavatsala": "explorations/thiruninravur-bhaktavatsala-explore-v2.png",
             "thirunaraiyur-nambi": "../perumal-padma-gada/sheet/style-c/perumal-padma-gada-turnaround-c1-codex.png"}


def blocks(gita: Path) -> dict:
    t = gita.read_text()
    out = {}
    for m in re.finditer(r"^## [^\n]*?[Bb]lock ?([A-Za-z0-9+]*)[^\n]*\n(.*?)(?=^## |\Z)", t, re.S | re.M):
        heading = m.group(0).splitlines()[0]
        if "Retired" in heading or "retired" in heading:
            continue
        text = " ".join(l.lstrip("> ").strip() for l in m.group(2).splitlines() if l.startswith(">")).strip()
        if not text:
            continue
        lab = re.search(r"block\s+([A-Za-z0-9]+)\s*:", heading)
        key = lab.group(1) if lab else "_default"
        out.setdefault(key, text)
        out.setdefault("_first", text)
    return out


def style_block() -> str:
    t = (ROOT / "style/style-c.md").read_text()
    m = re.search(r"^## [^\n]*block[^\n]*\n(.*?)(?=^## |\Z)", t, re.S | re.M)
    return " ".join(l.lstrip("> ").strip() for l in m.group(1).splitlines() if l.startswith(">")).strip()


def rules_block(film: Path) -> str:
    t = (film / "locations/_location-rules.md").read_text()
    m = re.search(r"^## Location rules block[^\n]*\n(.*?)(?=^## |\Z)", t, re.S | re.M)
    return " ".join(l.lstrip("> ").strip() for l in m.group(1).splitlines() if l.startswith(">")).strip()


def parse_char(tok: str):
    m = re.match(r"\s*([a-z0-9-]+)(?::([A-Za-z0-9]+))?(?:\+[A-Z]+)?\s*(?:\((.*)\))?", tok)
    return m.group(1), m.group(2), (m.group(3) or "").strip()


def char_ref(cid: str, label: str | None) -> Path | None:
    d = LIB / cid
    if cid in FIXED_REF:
        p = (d / FIXED_REF[cid]).resolve()
        return p if p.exists() else None
    aj = d / "approved.json"
    if aj.exists():
        a = json.loads(aj.read_text())
        cands = []
        if label and a.get("looks", {}).get(label):
            cands += list((a["looks"][label].get("sheets", {}).get("c") or {}).values())
            cands += a["looks"][label].get("identity_refs", {}).get("c", [])
        cands += [v for v in (a.get("sheets", {}).get("c") or {}).values() if isinstance(v, str)]
        cands += a.get("identity_refs", {}).get("c", [])
        for c in cands:
            if isinstance(c, str) and c.endswith(".png") and "turnaround" in c and (d / c).exists():
                return d / c
        for c in cands:
            if isinstance(c, str) and c.endswith(".png") and (d / c).exists():
                return d / c
    g = d / "gita.md"
    if g.exists():
        st = next((l for l in g.read_text().splitlines() if l.startswith("Status:")), "")
        for p in re.findall(r"`([^`]+\.png)`", st):
            if (d / p).exists():
                return d / p
    ex = sorted((d / "explorations").glob("*.png"), key=lambda q: q.stat().st_mtime, reverse=True) if (d / "explorations").exists() else []
    return ex[0] if ex else None


def loc_info(film: Path, tok: str, lighting: str):
    m = re.match(r"\s*([a-z0-9-]+)\s*(?:\((.*)\))?", tok or "")
    if not m:
        return None, "", None
    lid, detail = m.group(1), (m.group(2) or "").strip()
    d = film / "locations" / lid
    if not d.exists():
        return None, detail, None
    b = blocks(d / "gita.md")
    text = ""
    if lid == "srirangam":
        text = b.get("_default", b.get("_first", ""))
        for st in ("before", "after", "during"):
            if st in detail or st in (lighting or ""):
                text += " " + b.get(st, "")
                break
    elif lid == "montage":
        mm = re.search(r"block ([a-z-]+)", detail)
        text = b.get(mm.group(1), "") if mm else ""
    else:
        mm = re.search(r"block ([A-Z])", detail)
        text = b.get(mm.group(1), "") if mm else b.get("_default", b.get("A", b.get("_first", "")))
    # plate: approved paths in the status line first, matched to the lighting state / detail words
    ex_dir = d / "explorations"
    allp = sorted(ex_dir.glob("*.png")) if ex_dir.exists() else []
    st = next((l for l in (d / "gita.md").read_text().splitlines() if l.startswith("Status:")), "")
    approved = [ex_dir.parent / p for p in re.findall(r"`(explorations/[^`]+\.png)`", st) if (ex_dir.parent / p).exists()]
    words = set(re.findall(r"[a-z]+", ((lighting or "") + " " + detail).lower())) - {"the", "a", "of", "and", "at", "state", "block"}
    if lid == "montage":
        mm = re.search(r"block ([a-z-]+)", detail)
        pool = sorted([p for p in allp if mm and f"montage-{mm.group(1)}-" in p.name])
        plate = pool[-1] if pool else None
    else:
        def score(p):
            return sum(1 for w in words if w in p.stem)
        pool = approved + [p for p in allp if p not in approved]
        plate = max(pool, key=lambda p: (score(p), p in approved, p.stat().st_mtime)) if pool else None
    return lid, text + (f" (This shot: {detail}.)" if detail and lid not in ("montage",) else ""), plate


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("film"); ap.add_argument("tag"); ap.add_argument("--sections", default="")
    ap.add_argument("--shots", default="", help="comma-separated shot ids (only these)")
    a = ap.parse_args()
    film = ROOT / "films" / a.film
    secs = {int(x) for x in a.sections.split(",") if x} if a.sections else None
    shots = yaml.safe_load((film / "shots.yaml").read_text())["shots"]
    style = style_block(); rules = rules_block(film)
    (film / "prompts").mkdir(exist_ok=True)
    for s in shots:
        sec = int(s["id"][1:3])
        if secs and sec not in secs:
            continue
        if a.shots and s["id"] not in a.shots.split(","):
            continue
        md = film / "prompts" / f"{s['id']}-key-{a.tag}.md"
        png = film / "renders" / s["id"] / f"key-{a.tag}.png"
        if md.exists() or png.exists():
            continue
        chars = [parse_char(str(c)) for c in (s.get("characters") or [])]
        char_txt, refs_chars, marked, deity = [], [], False, False
        marked_names, shaiva = [], False
        for cid, lab, note in chars:
            g = LIB / cid / "gita.md"
            if not g.exists():
                continue
            b = blocks(g)
            txt = b.get(lab) if lab else None
            txt = txt or b.get("_default") or b.get("A") or b.get("_first", "")
            char_txt.append(f"CHARACTER ({cid}{':' + lab if lab else ''}{'; ' + note if note else ''}): {txt}")
            r = char_ref(cid, lab)
            if r and r not in refs_chars:
                refs_chars.append(r)
            key = f"{cid}:{lab}" if lab else cid
            if key in MARKED or cid in MARKED or (cid == "srivaishnava-devotees"):
                marked = True; marked_names.append(cid)
            if cid in ("thirugnanasambandar", "sambandar-disciples"):
                shaiva = True
            deity = deity or cid in DEITIES
        lid, loc_txt, plate = loc_info(film, str(s.get("location") or ""), str(s.get("lighting") or ""))
        refs = [ANCHOR] + ([plate] if plate else [])
        room = 5 - len(refs) - (1 if marked or deity else 0)
        refs += refs_chars[:max(0, room)]
        if deity:
            refs.append(NAMAM)
        elif marked:
            refs.append(TIRU)
        ref_txt = ["Image 1 is the STYLE ANCHOR: match only its ink-and-watercolour technique, line, washes, light shapes and paper; never copy its people, faces, costumes or composition."]
        i = 2
        if plate:
            ref_txt.append(f"Image {i} is the APPROVED design of this LOCATION: keep its architecture, layout, materials and colours; re-frame it for this shot's camera."); i += 1
        for r in refs[i - 1:len(refs) - (1 if (marked or deity) else 0)]:
            ref_txt.append(f"Image {i} is the APPROVED model sheet / design of {(r.parts[r.parts.index('characters')+1] if 'characters' in r.parts else r.stem)}: match that character's face, build, costume, colours and marks exactly."); i += 1
        if deity:
            ref_txt.append(f"Image {i} (the last) is a NAMAM DIAGRAM: copy only the exact shape of the Lord's forehead mark.")
        elif marked:
            ref_txt.append(f"Image {i} (the last) is the TIRUMAN DIAGRAM: it governs the shape and placement of the Thenkalai marks ONLY, and ONLY for {', '.join(sorted(set(marked_names)))} (the red centre lines are clearly vermilion red); never copy its drawing style or figure.")
        scene = (f"STORYBOARD KEYFRAME (the start frame of shot {s['id']}): {s.get('beat','')}. {s.get('action','')} "
                 f"Composition: {s.get('composition','')} Lighting: {s.get('lighting','')}. Colour: {s.get('colour','')}. "
                 f"The feeling the frame must carry: {s.get('emotion','')}")
        comp = f"Horizontal 16:9 film frame. Camera: {s.get('camera','')}. One single moment, no split panels. No text, no labels."
        avoid = ("any text, letters, numbers, captions, signatures or watermark; split screens or panels; photorealism; 3D render; anime; glossy or airbrushed rendering; "
                 "defined pectorals, six-pack abs or bodybuilder physiques; extra or missing fingers, two left or two right feet; faces that differ from the model sheets; "
                 "modern objects, electric light, wires; onion or Mughal domes, round arches")
        if deity:
            avoid += "; a casual, comic or sleepy pose for the Lord; more or fewer arms than His design"
        if shaiva:
            avoid += "; Vaishnava marks (U-shaped namam, white rectangular clay patches) on Thirugnanasambandar or his disciples: they wear only three horizontal lines of holy ash"
        parts = [f"STYLE: {style}", f"LOCATION RULES: {rules}"] + char_txt
        if loc_txt.strip():
            parts.append(f"LOCATION ({lid}): {loc_txt.strip()}")
        parts += [f"SCENE: {scene}", f"COMPOSITION: {comp}", "REFERENCE IMAGES: " + " ".join(ref_txt), f"AVOID: {avoid}"]
        md.write_text("\n\n".join(parts) + "\n")
        png.parent.mkdir(parents=True, exist_ok=True)
        print(" ".join([str(md), str(png)] + [str(r) for r in refs]))


if __name__ == "__main__":
    main()
