#!/usr/bin/env python3
"""Build the dailies review page for a film: films/<film>/dailies/site/ (index.html + media/), ready to publish as an Artifact.

Per shot: a small preview clip cut frame-accurately from the cut master (so it carries the verse audio and the temp
captions), the approved keyframe as poster, beat, status, timecode, latest substantive note and any blind-critic flag.
Top: the cut itself (a <15 MB proxy), the critic's scores. The page saves the director's per-shot verdict and note in
the artifact's `db` (collection `reviews`, one doc per shot id, plus `cut-<version>`), which Claude reads back.

Usage: tools/build_dailies.py <film> <cut-version e.g. v001>
"""
import html
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FF = "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"
FF = FF if Path(FF).exists() else "ffmpeg"
FPS = 24
SCENES = {1: "The storm", 2: "The first arrives", 3: "The second arrives", 4: "The third arrives", 5: "The fourth",
          6: "The lamp of the world", 7: "The lamp of love", 8: "The vision", 9: "The first pasurams"}
# Per-cut page data (critic scores/flags, open questions) lives in films/<film>/dailies/dailies-<ver>.json:
# {date, status_line, todo: [html], critic: {overall, verdict, scores: [[name, n]], strongest: html, note, flags: {shot: [issue|strong, text]}}}
# Score changes are shown against the newest earlier dailies-<ver>.json.


def tc(frames: int) -> str:
    s, f = divmod(frames, FPS)
    return f"{s // 60:02d}:{s % 60:02d}:{f:02d}"


def last_note(notes) -> str:
    for n in reversed(notes or []):
        n = str(n)
        if "approved the motion" in n or "approved all keyframes" in n:
            continue
        n = re.sub(r"^2026-\d\d-\d\d\s*", "", n)
        return n if len(n) <= 240 else n[:237].rsplit(" ", 1)[0] + "…"
    return ""


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    film, ver = sys.argv[1], sys.argv[2]
    F = ROOT / "films" / film
    site = F / "dailies" / "site"; media = site / "media"
    media.mkdir(parents=True, exist_ok=True)
    shots = [s for s in yaml.safe_load((F / "shots.yaml").read_text())["shots"] if s.get("status") != "omitted"]
    edl = json.loads((F / f"cut/{ver}-edl.json").read_text())
    edl = edl["shots"] if isinstance(edl, dict) else edl
    rec = {}; f0 = 0
    for r in edl:
        rec[r["id"]] = (f0, f0 + r["frames"]); f0 += r["frames"]
    master = F / f"cut/{ver}.mp4"
    meta = json.loads((F / f"dailies/dailies-{ver}.json").read_text())
    crit = meta["critic"]; CRITIC = {k: tuple(v) for k, v in crit["flags"].items()}
    prev = sorted(q for q in (F / "dailies").glob("dailies-v*.json") if q.stem < f"dailies-{ver}")
    prev = json.loads(prev[-1].read_text())["critic"] if prev else None
    prev_scores = dict(map(tuple, prev["scores"])) if prev else {}

    def clip(s):
        a, b = rec[s["id"]]
        out = media / f"{s['id']}-{ver}.mp4"
        if not out.exists():
            subprocess.run([FF, "-v", "error", "-y", "-ss", f"{a / FPS:.4f}", "-i", str(master), "-frames:v", str(b - a),
                            "-vf", "scale=480:270", "-c:v", "libx264", "-crf", "30", "-preset", "medium", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "64k", "-ac", "1", "-movflags", "+faststart", str(out)], check=True)
        jpg = media / f"{s['id']}-{Path(s['keyframe']['approved']).stem}.jpg"
        if not jpg.exists():
            im = Image.open(F / s["keyframe"]["approved"]).convert("RGB"); im.thumbnail((480, 270)); im.save(jpg, quality=78)
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(clip, shots))
    cut = media / f"cut-{ver}.mp4"
    if not cut.exists():
        subprocess.run([FF, "-v", "error", "-y", "-i", str(master), "-vf", "scale=640:360", "-c:v", "libx264", "-b:v", "330k",
                        "-maxrate", "420k", "-bufsize", "800k", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k",
                        "-movflags", "+faststart", str(cut)], check=True)
    faces = []
    for c in ("poigai-alvar", "bhoothathalvar", "peyalvar", "perumal"):
        src = F / f"characters/{c}/sheet/style-c/{c}-element-face-c1.png"
        out = media / f"face-{c}.jpg"
        if src.exists() and not out.exists():
            im = Image.open(src).convert("RGB"); im.thumbnail((240, 240)); im.save(out, quality=80)
        if out.exists():
            faces.append(c)

    E = html.escape
    by_scene = {}
    for s in shots:
        by_scene.setdefault(int(s["id"][1:3]), []).append(s)
    total = sum(round(s["duration_s"] * FPS) for s in shots)
    n_ok = sum(1 for s in shots if s["status"] in ("motion_ok", "locked"))
    nav = "".join(f'<a href="#scene-{k}"><span class="mono">S{k:02d}</span> {E(SCENES[k])}</a>' for k in sorted(by_scene))
    scenes_html = []
    for k in sorted(by_scene):
        cards = []
        for s in by_scene[k]:
            a, b = rec[s["id"]]
            flag = CRITIC.get(s["id"])
            flag_html = (f'<p class="flag flag-{flag[0]}"><span class="flag-k">{"Critic flag" if flag[0] == "issue" else "Critic: strong"}</span> {E(flag[1])}</p>'
                         if flag else "")
            note = last_note(s.get("notes"))
            dl = [x for x in (s.get("dialogue") or []) if x.get("line")]
            line = f'<p class="line">“{E(dl[0]["line"])}”<span class="who"> {E(dl[0]["speaker"])}</span></p>' if dl else ""
            sid = s["id"]
            cards.append(f'''
<article class="card" id="{sid}" data-shot="{sid}">
  <div class="media"><video src="media/{sid}-{ver}.mp4" poster="media/{sid}-{Path(s['keyframe']['approved']).stem}.jpg" controls preload="none" playsinline></video></div>
  <div class="body">
    <header class="slate"><span class="mono id">{sid}</span><span class="pill">{E(s["status"].replace("_", " "))}</span>
      <span class="mono tc" title="record in / duration">{tc(a)} · {s["duration_s"]} s · {b - a} fr</span></header>
    <h3>{E(s["beat"])}</h3>
    {line}{flag_html}
    {f'<p class="note"><span class="note-k">Latest note</span> {E(note)}</p>' if note else ''}
    <div class="review" data-review>
      <div class="verdict" role="group" aria-label="Verdict for {sid}">
        <button type="button" data-v="approve" aria-pressed="false">Approve</button>
        <button type="button" data-v="retake" aria-pressed="false">Retake</button>
      </div>
      <label class="sr" for="n-{sid}">Note for {sid}</label>
      <textarea id="n-{sid}" rows="2" placeholder="Note for {sid}"></textarea>
      <div class="row"><button type="button" class="save" disabled>Save</button><span class="saved" aria-live="polite"></span></div>
    </div>
  </div>
</article>''')
        scenes_html.append(f'<section class="scene" id="scene-{k}"><h2><span class="mono">S{k:02d}</span> {E(SCENES[k])}'
                           f'<span class="count">{len(by_scene[k])} shots</span></h2><div class="grid">{"".join(cards)}</div></section>')
    def delta(v, old):
        return "" if old is None or old == v else f' <span class="delta">({v - old:+d})</span>'
    scores_html = "".join(f'<li><span class="sk">{E(n)}</span><span class="bar" style="--v:{v}"><i></i></span><span class="mono sv">{v}{delta(v, prev_scores.get(n))}</span></li>'
                          for n, v in crit["scores"])
    faces_html = "".join(f'<figure><img src="media/face-{c}.jpg" alt="{E(c)} approved face, Style C" loading="lazy">'
                         f'<figcaption>{E(c.replace("-", " ").title())}</figcaption></figure>' for c in faces)
    page = (ROOT / "tools/dailies_template.html").read_text()
    for k, v in {"{{NAV}}": nav, "{{SCENES}}": "".join(scenes_html), "{{SCORES}}": scores_html, "{{FACES}}": faces_html,
                 "{{VER}}": ver, "{{N_OK}}": str(n_ok), "{{N}}": str(len(shots)), "{{RUNTIME}}": f"{total // FPS // 60}:{total // FPS % 60:02d}",
                 "{{FRAMES}}": str(total), "{{DATE}}": E(meta["date"]), "{{STATUS_LINE}}": E(meta["status_line"]),
                 "{{TODO}}": "".join(f"<li>{x}</li>" for x in meta["todo"]), "{{OVERALL}}": str(crit["overall"]),
                 "{{OVERALL_DELTA}}": f" (was {prev['overall']})" if prev else "",
                 "{{VERDICT}}": E(crit["verdict"]), "{{STRONGEST}}": crit["strongest"], "{{CRITIC_NOTE}}": E(crit.get("note", ""))}.items():
        page = page.replace(k, v)
    (site / "index.html").write_text(page)
    size = sum(p.stat().st_size for p in media.iterdir())
    print(f"{site/'index.html'}: {len(shots)} shots, media {len(list(media.iterdir()))} files, {size/1e6:.1f} MB; cut proxy {cut.stat().st_size/1e6:.1f} MB")


if __name__ == "__main__":
    main()
