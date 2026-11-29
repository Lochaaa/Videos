#!/usr/bin/env python3
"""Studio review app (director 2026-11-19): see any film's script, shots, takes, cuts and characters, and leave feedback.

Run:   python3 tools/review_app/server.py            then open http://127.0.0.1:8765
       python3 tools/review_app/server.py --port 9000

Local only (binds 127.0.0.1): it serves the media straight from films/ and library/ (with HTTP Range, so video seeks).
The app NEVER edits production files. Every note or approval the director makes is appended to
    films/<slug>/dailies/inbox.jsonl              (append-only, one JSON event per line)
and Claude answers in
    films/<slug>/dailies/inbox-status.json        ({event id: {state, reply, updated}})
Claude reads/answers/watches the inbox with tools/review_inbox.py (see .claude/skills/inbox/SKILL.md).
Two working areas the app writes besides the inbox: voice tracks (Sound tab, audio/voice/<track>/) and narration
wording drafts (Script tab "Edit wording", scripts/edits/narration-<lang>.edits.json, tools/script_lines.py). The
scripts themselves only change when Claude applies a script_edits event, as a new version.
"""
import argparse
import json
import mimetypes
import re
import secrets
import sys
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import voice_track as VT  # noqa: E402  (voice tracks: Sound tab)
import script_lines as SL  # noqa: E402  (narration wording editor: Script tab)
TRACK = re.compile(r"^[a-z0-9][a-z0-9-]*$")
MAX_UPLOAD = 2 << 30
FILMS = ROOT / "films"
APP = Path(__file__).resolve().parent
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def film_dir(slug: str) -> Path:
    if not SLUG.match(slug or "") or not (FILMS / slug).is_dir():
        raise FileNotFoundError(slug)
    return FILMS / slug


def first_heading(p: Path) -> str:
    if p.exists():
        for line in p.read_text().splitlines():
            if line.startswith("# "):
                return line[2:].strip()
    return ""


def status_line(p: Path) -> str:
    if p.exists():
        for line in p.read_text().splitlines():
            if line.startswith("Status:"):
                return line[7:].strip()
    return ""


def read_inbox(film: Path) -> list[dict]:
    p = film / "dailies" / "inbox.jsonl"
    events = []
    if p.exists():
        for line in p.read_text().splitlines():
            if line.strip():
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    sp = film / "dailies" / "inbox-status.json"
    status = json.loads(sp.read_text()) if sp.exists() else {}
    for e in events:
        e["status"] = status.get(e["id"], {"state": "new"})
    return events


def read_queue(film: Path, shots: list[dict], inbox: list[dict]) -> list[dict]:
    """Items waiting for the director: Claude's explicit requests (dailies/review-queue.json, written with
    tools/review_inbox.py ask) plus automatic ones (a shot whose new take awaits motion approval, or whose keyframe awaits
    approval). An item is 'answered' once an inbox event refers to it (queue_id, or an approval/note on the same shot
    after it was raised); Claude closes it after acting."""
    qp = film / "dailies" / "review-queue.json"
    items = [i for i in (json.loads(qp.read_text()).get("items", []) if qp.exists() else []) if i.get("state") != "closed"]
    have = {i["target"].get("id") for i in items if (i.get("target") or {}).get("type") == "shot"}
    for s in shots:
        if s["id"] in have or s["status"] == "omitted":
            continue
        if s["status"] == "keyframe_ok" and s["select"]:
            items.append({"id": f"auto-motion-{s['id']}", "auto": True, "kind": "motion", "title": f"Approve the new take of {s['id']}",
                          "look_for": f"{s['beat']}. A new take is selected and waits for your motion approval.",
                          "target": {"type": "shot", "id": s["id"]}, "media": [s["select"]], "since": ""})
        elif s["status"] == "draft" and s["keyframe"]["approved"]:
            items.append({"id": f"auto-key-{s['id']}", "auto": True, "kind": "keyframe", "title": f"Approve the keyframe of {s['id']}",
                          "look_for": s["beat"], "target": {"type": "shot", "id": s["id"]},
                          "media": [m for m in (s["keyframe"]["approved"], s["keyframe"]["end"]) if m], "since": ""})
    for i in items:
        tg = i.get("target") or {}
        ans = [e for e in inbox if e.get("queue_id") == i["id"] or
               (tg.get("type") == "shot" and (e.get("target") or {}).get("id") == tg.get("id") and e["ts"] >= (i.get("since") or ""))]
        i["answered"] = bool(ans)
        i["answers"] = [e["id"] for e in ans]
        i["media"] = [m for m in (i.get("media") or []) if (film / m).exists()]
    order = {"motion": 0, "keyframe": 1, "look": 2, "script": 3, "decision": 4}
    return sorted(items, key=lambda i: (i["answered"], order.get(i.get("kind"), 9), i.get("since") or "", i["id"]))


def edl_spans(e: dict) -> list[dict]:
    """Shot spans of a cut, in seconds on the cut's timeline: [{id, in, out}]. Two EDL formats exist:
    full cuts (cut/vNNN-edl.json: rec_in/rec_out in frames + fps) and section cuts (tools/section_cut.py,
    cut/S01-vNNN-edl.json: start/len in seconds). Shots in neither format are skipped, never fatal."""
    fps = e.get("fps") or 24
    out = []
    for s in e.get("shots") or []:
        try:
            if "rec_in" in s and "rec_out" in s:
                a, b = s["rec_in"] / fps, s["rec_out"] / fps
            elif "start" in s and "len" in s:
                a = float(s["start"]); b = a + float(s["len"])
            else:
                continue
        except (TypeError, ValueError):
            continue
        out.append({"id": s.get("id"), "in": a, "out": b})
    return out


CUT_VERSION = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def edl_shot_at(film: Path, version: str, t: float) -> str | None:
    """The shot on screen at t seconds of cut <version> (None if unknown). Never raises on a bad or odd EDL:
    the shot is only a convenience on a note, and a note must never be lost because of it."""
    if not CUT_VERSION.match(version or ""):
        return None
    p = film / "cut" / f"{version}-edl.json"
    try:
        e = json.loads(p.read_text())
    except (OSError, ValueError):
        return None
    fps = e.get("fps") or 24
    tt = round(t * fps) / fps   # snap to the frame grid, as the frame-based lookup always did
    for s in edl_spans(e):
        if s["in"] <= tt < s["out"]:
            return s["id"]
    return None


def film_summary(film: Path) -> dict:
    shots = (yaml.safe_load((film / "shots.yaml").read_text()) or {}).get("shots", []) if (film / "shots.yaml").exists() else []
    counts: dict[str, int] = {}
    for s in shots:
        counts[s.get("status", "draft")] = counts.get(s.get("status", "draft"), 0) + 1
    cuts = sorted(p.stem for p in (film / "cut").glob("v*-edl.json")) if (film / "cut").exists() else []
    inbox = read_inbox(film)
    return {"slug": film.name, "title": re.split(r" [—-] |: ", first_heading(film / "gita.md"))[0] or film.name, "shots": len(shots), "status_counts": counts,
            "latest_cut": cuts[-1].replace("-edl", "") if cuts else None,
            "open_notes": sum(1 for e in inbox if e["status"].get("state") not in ("done", "declined"))}


def film_summary_full(film: Path) -> dict:
    d = film_data(film)
    s = d["summary"]
    s["to_review"] = sum(1 for i in d["queue"] if not i["answered"])
    return s


def film_data(film: Path) -> dict:
    def exists(rel):
        return bool(rel) and (film / rel).exists()
    data = yaml.safe_load((film / "shots.yaml").read_text()) if (film / "shots.yaml").exists() else {}
    shots = []
    for s in data.get("shots", []):
        m, k = s.get("motion") or {}, s.get("keyframe") or {}
        if not isinstance(m, dict): m = {}   # tolerate a plain string (storyboard drafts)
        if not isinstance(k, dict): k = {}
        takes = []
        for t in (m.get("takes") or []):
            takes.append({"path": t, "exists": exists(t), "selected": t == m.get("select"), "approved": t == m.get("approved")})
        sel = m.get("select") or m.get("approved")
        if sel and sel not in [t["path"] for t in takes]:
            takes.append({"path": sel, "exists": exists(sel), "selected": True, "approved": sel == m.get("approved")})
        shots.append({"id": s["id"], "scene": s["id"][:3], "beat": s.get("beat", ""), "status": s.get("status", "draft"),
                      "duration_s": s.get("duration_s"), "camera": s.get("camera", ""), "action": s.get("action", ""),
                      "lighting": s.get("lighting", ""), "characters": s.get("characters") or [], "location": s.get("location", ""),
                      "keyframe": {"approved": k.get("approved") if exists(k.get("approved")) else None,
                                   "end": k.get("end") if exists(k.get("end")) else None,
                                   # draft frames waiting for approval (newest first), so every shot has something to judge
                                   "candidates": [str(q.relative_to(film)) for q in sorted((film / "renders" / s["id"]).glob("key-*.png"),
                                                  key=lambda q: q.stat().st_mtime, reverse=True)] if (film / "renders" / s["id"]).exists() else []},
                      "select": sel if exists(sel) else None, "takes": takes, "notes": s.get("notes") or []})
    scripts = [{"name": p.name, "text": p.read_text()} for p in sorted(film.glob("script*.md"), key=lambda q: (q.name != "script.md", q.name))]
    # translated recording scripts (scripts/script-final-vN-<lang>.md): the newest version of each language
    newest: dict[str, tuple[int, Path]] = {}
    for p in (film / "scripts").glob("script-*-v*-*.md") if (film / "scripts").exists() else []:
        if m := re.match(r"^(script-[a-z]+)-v(\d+)-([a-z]{2})\.md$", p.name):
            k = f"{m.group(1)}-{m.group(3)}"
            if k not in newest or int(m.group(2)) > newest[k][0]:
                newest[k] = (int(m.group(2)), p)
    scripts += [{"name": f"scripts/{p.name}", "text": p.read_text()} for _, p in sorted(newest.values(), key=lambda x: x[1].name)]
    script_langs = []
    try:
        script_langs = [{"lang": l, "name": SL.LANGS[l], "version": SL.versions(film.name, l)[-1][0]} for l in SL.langs(film.name)] \
            if (film / "scripts" / "narration-source-te.json").exists() else []
    except Exception as e:   # the line editor is optional; never break the film page over it
        print(f"script langs failed: {e!r}", file=sys.stderr, flush=True)
    cuts = []
    # full cuts (v012-edl.json) and section cuts from tools/section_cut.py (S02-v002-edl.json)
    edls = [p for p in (film / "cut").glob("*-edl.json") if re.fullmatch(r"(?:[A-Z]\d\d-)?v[^/]*-edl\.json", p.name)] if (film / "cut").exists() else []
    for e in sorted(edls, reverse=True):
        v = e.stem.replace("-edl", "")
        notes = film / "cut" / f"{v}-notes.md"
        critic = film / "dailies" / f"critic-{v}.md"
        subs = [p.name for p in sorted((film / "cut").glob(f"{v}*.srt"), key=lambda q: (q.name != f"{v}.srt", q.name))
                if re.fullmatch(rf"{re.escape(v)}(-[a-z]{{2}})?\.srt", p.name)]   # this cut's own subtitles only
        try:
            ej = json.loads(e.read_text())
        except (OSError, ValueError):
            ej = {}
        cuts.append({"version": v, "review": f"cut/{v}-review.mp4" if (film / "cut" / f"{v}-review.mp4").exists() else None,
                     "master": (film / "cut" / f"{v}.mp4").exists(), "notes": notes.read_text() if notes.exists() else "",
                     "critic": critic.read_text() if critic.exists() else "", "subs": subs, "shots": edl_spans(ej)})
    chars = []
    cdir = film / "characters"
    for c in sorted(cdir.iterdir()) if cdir.exists() else []:
        if c.name.startswith("_") or not c.is_dir():
            continue
        sheets = sorted(str(p.relative_to(film)) for p in (c / "sheet" / "style-c").glob("*.png"))[:6] if (c / "sheet" / "style-c").exists() else []
        if not sheets and (c / "sheet").exists():
            sheets = sorted(str(p.relative_to(film)) for p in (c / "sheet").glob("*/*.png"))[:6]
        # no approved sheet yet: show the newest exploration stills instead (new characters in pre-production)
        explorations = [] if sheets else [str(p.relative_to(film)) for p in sorted((c / "explorations").glob("*.png"),
                                          key=lambda q: q.stat().st_mtime, reverse=True)[:9]] if (c / "explorations").exists() else []
        chars.append({"id": c.name, "title": first_heading(c / "gita.md") or c.name, "status": status_line(c / "gita.md"),
                      "shared": c.is_symlink(), "sheets": sheets or explorations, "sheets_label": "sheets" if sheets else "explorations",
                      "gita": (c / "gita.md").read_text() if (c / "gita.md").exists() else ""})
    inbox = read_inbox(film)
    return {"summary": film_summary(film), "scripts": scripts, "script_langs": script_langs, "shots": shots, "cuts": cuts, "characters": chars,
            "inbox": inbox, "queue": read_queue(film, shots, inbox)}


def voice_data(film: Path, track: str) -> dict:
    slug = film.name
    lines = VT.load_lines(slug, track)
    st = VT.read_state(slug, track)
    files = {}
    for j in sorted((VT.tdir(slug, track) / "files").glob("*.json")):
        m = json.loads(j.read_text())
        files[m["id"]] = m
    cut = lines.get("cut")
    try:
        E = VT.edl(slug, VT.latest_cut(slug))
        cut = E["version"]
        shots = [{"id": s["id"], "in": s["rec_in"] / E["fps"], "out": s["rec_out"] / E["fps"]} for s in E["shots"]]
        for l in lines["lines"]:
            l["start_now"] = round(VT.line_start(l, E), 3)
    except SystemExit:
        shots = []
    fits = {lid: VT.fit(next(l for l in lines["lines"] if l["id"] == lid), p)
            for lid, p in st["placement"].items() if any(l["id"] == lid for l in lines["lines"])}
    renders = []
    rd = VT.tdir(slug, track) / "renders"
    for r in sorted(rd.glob("render-*.json"), reverse=True) if rd.exists() else []:
        rr = json.loads(r.read_text())
        renders.append({"version": rr["version"], "review": f"cut/{rr['version']}-review.mp4" if (film / "cut" / f"{rr['version']}-review.mp4").exists() else None,
                        "too_long": rr.get("too_long", []), "stretched": rr.get("stretched", [])})
    return {"track": track, "lang": lines.get("lang"), "lines": lines["lines"], "lines_cut": lines.get("cut"), "cut": cut,
            "review": f"cut/{cut}-review.mp4" if cut and (film / "cut" / f"{cut}-review.mp4").exists() else None,
            "shots": shots, "files": files, "clips": st["clips"], "placement": st["placement"], "fits": fits,
            "renders": renders, "whisper": bool(VT.whisper_model()), "max_stretch": VT.MAX_STRETCH}


class H(BaseHTTPRequestHandler):
    server_version = "StudioReview/1"

    def log_message(self, fmt, *args):
        pass

    def send_json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def send_file(self, p: Path, ctype: str | None = None):
        size = p.stat().st_size
        ctype = ctype or mimetypes.guess_type(p.name)[0] or "application/octet-stream"
        rng = self.headers.get("Range")
        start, end = 0, size - 1
        if rng and (m := re.match(r"bytes=(\d*)-(\d*)", rng)):
            if m.group(1):
                start = int(m.group(1)); end = int(m.group(2)) if m.group(2) else size - 1
            else:
                start = max(0, size - int(m.group(2)))
            end = min(end, size - 1)
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        with p.open("rb") as f:
            f.seek(start)
            left = end - start + 1
            while left > 0:
                chunk = f.read(min(1 << 20, left))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError):
                    return
                left -= len(chunk)

    def do_GET(self):
        path = unquote(urlparse(self.path).path)
        try:
            if path in ("/", "/index.html"):
                return self.send_file(APP / "index.html", "text/html; charset=utf-8")
            if path == "/api/films":
                return self.send_json([film_summary_full(f) for f in sorted(p for p in FILMS.iterdir() if p.is_dir())])
            if m := re.match(r"^/api/film/([^/]+)$", path):
                return self.send_json(film_data(film_dir(m.group(1))))
            if m := re.match(r"^/api/inbox/([^/]+)$", path):
                return self.send_json(read_inbox(film_dir(m.group(1))))
            if m := re.match(r"^/api/lines/([^/]+)/([a-z]{2})$", path):
                film = film_dir(m.group(1))
                if m.group(2) not in SL.langs(film.name):
                    return self.send_json({"error": "no such language"}, 404)
                return self.send_json(SL.lines(film.name, m.group(2)))
            if m := re.match(r"^/api/voice/([^/]+)/([^/]+)$", path):
                if not TRACK.match(m.group(2)):
                    return self.send_json({"error": "bad track"}, 400)
                return self.send_json(voice_data(film_dir(m.group(1)), m.group(2)))
            if m := re.match(r"^/(media|vtt)/([^/]+)/(.+)$", path):
                film = film_dir(m.group(2))
                p = (film / m.group(3)).resolve()
                if ROOT.resolve() not in p.parents or not p.is_file():   # stay inside the studio (films/ and library/)
                    return self.send_json({"error": "not found"}, 404)
                if m.group(1) == "vtt":
                    txt = p.read_text()
                    vtt = "WEBVTT\n\n" + re.sub(r"(\d\d:\d\d:\d\d),(\d\d\d)", r"\1.\2", txt)
                    b = vtt.encode()
                    self.send_response(200)
                    self.send_header("Content-Type", "text/vtt; charset=utf-8")
                    self.send_header("Content-Length", str(len(b)))
                    self.end_headers()
                    return self.wfile.write(b)
                return self.send_file(p)
            return self.send_json({"error": "not found"}, 404)
        except FileNotFoundError:
            return self.send_json({"error": "not found"}, 404)

    @staticmethod
    def make_event(film: Path, body: dict, batch: str | None = None) -> dict:
        """Validate one note/approval and turn it into an inbox event (raises ValueError when it is not acceptable)."""
        kind = body.get("kind", "note")
        if kind not in ("note", "approve_keyframe", "approve_motion", "accept", "reply", "voice_render"):
            raise ValueError("bad kind")
        target = dict(body.get("target") or {"type": "general"})
        if target.get("type") == "cut" and target.get("t") is not None:
            try:
                target["shot"] = edl_shot_at(film, str(target.get("version") or ""), float(target["t"]))
            except Exception as e:   # the shot lookup must never cost the director a note
                print(f"edl_shot_at failed for {target}: {e!r}", file=sys.stderr, flush=True)
                target["shot"] = None
        text = (body.get("text") or "").strip()
        if not text and kind in ("note", "reply"):
            raise ValueError("empty note")
        ev = {"id": datetime.now().strftime("%Y%m%d-%H%M%S-") + secrets.token_hex(2), "ts": datetime.now().isoformat(timespec="seconds"),
              "film": film.name, "kind": kind, "target": target, "text": text}
        for k in ("re", "queue_id"):
            if body.get(k):
                ev[k] = str(body[k])
        if batch:
            ev["batch"] = batch
        return ev

    def do_PUT(self):
        """Audio upload / in-app recording for a voice track: raw request body = the audio file."""
        u = urlparse(self.path)
        m = re.match(r"^/api/voice/([^/]+)/([^/]+)/upload$", u.path)
        if not m or not TRACK.match(m.group(2)):
            return self.send_json({"error": "not found"}, 404)
        try:
            film = film_dir(m.group(1))
        except FileNotFoundError:
            return self.send_json({"error": "no film"}, 404)
        q = {k: v[0] for k, v in __import__("urllib.parse").parse.parse_qs(u.query).items()}
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > MAX_UPLOAD:
            return self.send_json({"error": "empty or too large"}, 400)
        name = re.sub(r"[^A-Za-z0-9._ -]+", "_", q.get("name", "audio"))[-100:] or "audio"
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td) / name
            with tmp.open("wb") as f:
                left = n
                while left > 0:
                    chunk = self.rfile.read(min(1 << 20, left))
                    if not chunk:
                        break
                    f.write(chunk)
                    left -= len(chunk)
            try:
                anchor = float(q["anchor"]) if q.get("anchor") not in (None, "") else None
                r = VT.ingest(film.name, m.group(2), tmp, name=name, source="record" if anchor is not None else "upload",
                              line=q.get("line") or None, anchor=anchor)
            except ValueError as e:   # unreadable audio
                return self.send_json({"error": str(e)}, 400)
        return self.send_json({"file": {k: v for k, v in r["file"].items() if k != "peaks"}, "clip": r["clip"]})

    def voice_post(self, path: str, body: dict):
        m = re.match(r"^/api/voice/([^/]+)/([^/]+)/(placement|split|autoassign|relines)$", path)
        if not m or not TRACK.match(m.group(2)):
            return self.send_json({"error": "not found"}, 404)
        film = film_dir(m.group(1)); slug, track, act = film.name, m.group(2), m.group(3)
        if act == "placement":
            lines = {l["id"] for l in VT.load_lines(slug, track)["lines"]}
            with VT.locked_state(slug, track) as st:
                clips = {c["id"] for c in st["clips"]}
                new = {}
                for lid, p in (body.get("placement") or {}).items():
                    if lid not in lines or p.get("clip") not in clips:
                        continue
                    new[lid] = {"clip": p["clip"], "in": round(float(p["in"]), 3), "out": round(float(p["out"]), 3),
                                "nudge": round(float(p.get("nudge", 0)), 3), "gain_db": round(float(p.get("gain_db", 0)), 1)}
                    if p.get("tempo"):          # set by tools/voice_track.py placements (<= 8 % speed-up); keep it
                        new[lid]["tempo"] = round(min(max(float(p["tempo"]), 1.0), VT.MAX_STRETCH), 4)
                st["placement"] = new
            return self.send_json({"ok": True, "placed": len(new)})
        if act == "split":
            return self.send_json({"clips": VT.split(slug, track, str(body.get("file", "")), float(body.get("gap", 0.45)))})
        if act == "autoassign":
            return self.send_json(VT.autoassign(slug, track, bool(body.get("dialogue"))))
        if act == "relines":
            d = VT.build_lines(slug, track)
            return self.send_json({"lines": len(d["lines"]), "cut": d["cut"]})

    def lines_post(self, path: str, body: dict):
        """Script tab, "Edit wording": save one line's draft, or send every unsent draft to Claude as ONE inbox event.
        Drafts live in films/<slug>/scripts/edits/ (the app's working file); the scripts themselves are only changed
        by Claude (tools/script_lines.py apply), as a new version."""
        m = re.match(r"^/api/lines/([^/]+)/([a-z]{2})/(draft|send)$", path)
        if not m:
            return self.send_json({"error": "not found"}, 404)
        film = film_dir(m.group(1)); lang = m.group(2)
        if lang not in SL.langs(film.name):
            return self.send_json({"error": "no such language"}, 404)
        if m.group(3) == "draft":
            d = SL.save_draft(film.name, lang, str(body.get("id", "")), str(body.get("text", "")))
            return self.send_json({"ok": True, "draft": d})
        edits = SL.unsent(film.name, lang)
        if not edits:
            return self.send_json({"error": "no unsent edits"}, 400)
        v = SL.versions(film.name, lang)[-1]
        comment = (body.get("comment") or "").strip()
        ev = {"id": datetime.now().strftime("%Y%m%d-%H%M%S-") + secrets.token_hex(2), "ts": datetime.now().isoformat(timespec="seconds"),
              "film": film.name, "kind": "script_edits",
              "target": {"type": "script", "file": f"scripts/{v[1].name}", "lang": lang},
              "text": f"{SL.LANGS[lang]} narration v{v[0]}: {len(edits)} wording edit{'s' if len(edits) != 1 else ''} "
                      f"({', '.join(e['id'] for e in edits[:12])}{' …' if len(edits) > 12 else ''})" + (f"\n{comment}" if comment else ""),
              "edits": edits}
        try:
            (film / "dailies").mkdir(exist_ok=True)
            with (film / "dailies" / "inbox.jsonl").open("a") as f:
                f.write(json.dumps(ev, ensure_ascii=False) + "\n")
        except OSError as e:
            return self.send_json({"error": f"could not write the inbox ({e}); nothing was sent"}, 500)
        SL.mark_sent(film.name, lang, edits, ev["id"])
        return self.send_json(ev)

    def do_POST(self):
        path = urlparse(self.path).path
        if path.startswith("/api/lines/"):
            n = int(self.headers.get("Content-Length") or 0)
            try:
                return self.lines_post(path, json.loads(self.rfile.read(n) or b"{}"))
            except (json.JSONDecodeError, FileNotFoundError, ValueError, KeyError) as e:
                return self.send_json({"error": f"bad request: {e}"}, 400)
        if path.startswith("/api/voice/"):
            n = int(self.headers.get("Content-Length") or 0)
            try:
                return self.voice_post(path, json.loads(self.rfile.read(n) or b"{}"))
            except (json.JSONDecodeError, FileNotFoundError, ValueError, KeyError) as e:
                return self.send_json({"error": f"bad request: {e}"}, 400)
        if path not in ("/api/feedback", "/api/feedback/batch"):
            return self.send_json({"error": "not found"}, 404)
        n = int(self.headers.get("Content-Length") or 0)
        try:
            body = json.loads(self.rfile.read(n) or b"{}")
            film = film_dir(body.get("film", ""))
        except (json.JSONDecodeError, UnicodeDecodeError, FileNotFoundError, AttributeError, TypeError):
            return self.send_json({"error": "bad request"}, 400)
        try:
            if path == "/api/feedback":
                evs = [self.make_event(film, body)]
            else:
                # a batch: every note the director collected, sent at once; one batch id ties them together
                batch = "b-" + datetime.now().strftime("%Y%m%d-%H%M%S-") + secrets.token_hex(2)
                items = list(body.get("items") or [])
                if (body.get("comment") or "").strip():
                    items.append({"kind": "note", "target": {"type": "general"}, "text": body["comment"]})
                if not items:
                    raise ValueError("empty batch")
                evs = [self.make_event(film, it, batch) for it in items]
        except ValueError as e:
            return self.send_json({"error": str(e)}, 400)
        except Exception as e:   # never drop the connection silently: the page must be able to say what went wrong
            import traceback
            traceback.print_exc(); sys.stderr.flush()
            return self.send_json({"error": f"server error ({type(e).__name__}: {e}); nothing was saved"}, 500)
        try:
            (film / "dailies").mkdir(exist_ok=True)
            with (film / "dailies" / "inbox.jsonl").open("a") as f:   # one write: the batch lands as a block
                f.write("".join(json.dumps(ev, ensure_ascii=False) + "\n" for ev in evs))
        except OSError as e:
            return self.send_json({"error": f"could not write the inbox ({e}); nothing was saved"}, 500)
        return self.send_json(evs[0] if path == "/api/feedback" else {"batch": evs[0].get("batch"), "events": evs})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), H)
    print(f"Studio review app: http://127.0.0.1:{a.port}  (films: {', '.join(p.name for p in FILMS.iterdir() if p.is_dir())}; Ctrl-C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    sys.exit(main())
