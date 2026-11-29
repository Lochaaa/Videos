#!/usr/bin/env python3
"""Claude's side of the review app inbox (tools/review_app/server.py).

The director's notes and approvals arrive in films/<slug>/dailies/inbox.jsonl (append-only); Claude's answers go to
films/<slug>/dailies/inbox-status.json and show up in the app's Inbox tab within ~10 s.

  tools/review_inbox.py list <film> [--all]          open events (state not done/declined), oldest first
  tools/review_inbox.py show <film> <id>             one event in full (JSON)
  tools/review_inbox.py reply <film> <id> --state seen|working|done|question|declined [--text "..."]
  tools/review_inbox.py watch <film> [--interval 3]  print each NEW event as one line, forever (run under the Monitor
                                                     tool so every note the director sends wakes the session); a batch
                                                     the director sends at once arrives as one "NEW BATCH" block

Review queue (the app's "To review" tab): call out everything the director must look at.
  tools/review_inbox.py ask <film> --kind motion|keyframe|look|script|decision --title "..." --look "what to check"
        --target shot:S05-010 | cut:v020@96.0 | script:script-te.md | character:perumal | location:vayalali | general
        [--media renders/... cut/v020-review.mp4 ...]
  tools/review_inbox.py queue <film> [--all]         open items (answered ones marked)
  tools/review_inbox.py close <film> <item-id> [--text "how it was resolved"]
Shots whose new take awaits motion approval (status keyframe_ok) or whose keyframe awaits approval appear there
automatically; `ask` adds the precise "what to look at" for anything else (fixes, sequences, scripts, decisions).
"""
import argparse
import fcntl
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATES = ("new", "seen", "working", "done", "question", "declined")


def paths(slug: str) -> tuple[Path, Path]:
    d = ROOT / "films" / slug / "dailies"
    if not d.parent.is_dir():
        sys.exit(f"no film {slug}")
    return d / "inbox.jsonl", d / "inbox-status.json"


def events(slug: str) -> list[dict]:
    p, _ = paths(slug)
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


class locked:
    """Exclusive lock for a read-modify-write of a state file (two replies at once used to corrupt inbox-status.json)."""
    def __init__(self, path: Path):
        self.f = open(str(path) + ".lock", "w")
    def __enter__(self):
        fcntl.flock(self.f, fcntl.LOCK_EX)
    def __exit__(self, *a):
        fcntl.flock(self.f, fcntl.LOCK_UN); self.f.close()


def write_atomic(path: Path, text: str) -> None:
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_text(text)
    tmp.replace(path)


def status(slug: str) -> dict:
    _, s = paths(slug)
    return json.loads(s.read_text()) if s.exists() else {}


def one_line(e: dict, st: dict | None = None) -> str:
    t = e.get("target") or {}
    tgt = {"shot": lambda: f"shot {t.get('id')}" + (f" take {Path(t['take']).name}" if t.get("take") else "") + (f" @{t['t']}s" if t.get("t") is not None else ""),
           "cut": lambda: f"cut {t.get('version')}" + (f" @{t['t']}s" if t.get("t") is not None else "") + (f" ({t.get('shot')})" if t.get("shot") else ""),
           "script": lambda: f"{t.get('file', 'script')}" + (f" quote: {t['quote'][:120]!r}" if t.get("quote") else ""),
           "character": lambda: f"character {t.get('id')}",
           "location": lambda: f"location {t.get('id')}"}.get(t.get("type"), lambda: t.get("type", "general"))()
    state = (st or {}).get("state", "new")
    re_ = f" (reply to {e['re']})" if e.get("re") else ""
    q = f" [review item {e['queue_id']}]" if e.get("queue_id") else ""
    return f"[{e['id']}] {state:8s} {e['kind']:16s} {tgt}{re_}{q}: {e.get('text', '')}"


def parse_target(s: str) -> dict:
    if s == "general":
        return {"type": "general"}
    typ, _, rest = s.partition(":")
    if typ == "cut":
        v, _, tt = rest.partition("@")
        return {"type": "cut", "version": v, **({"t": float(tt)} if tt else {})}
    if typ == "script":
        return {"type": "script", "file": rest}
    if typ in ("shot", "character", "location"):
        return {"type": typ, "id": rest}
    sys.exit(f"bad --target {s}")


def queue_cmd(a) -> None:
    qp = ROOT / "films" / a.film / "dailies" / "review-queue.json"
    if not qp.parent.parent.is_dir():
        sys.exit(f"no film {a.film}")
    if a.cmd in ("ask", "close"):
        with locked(qp):
            return _queue_write(a, qp)
    q = json.loads(qp.read_text()) if qp.exists() else {"items": []}
    evs = events(a.film)
    for i in q["items"]:
        if a.all or i.get("state") != "closed":
            ans = [e["id"] for e in evs if e.get("queue_id") == i["id"]]
            print(f"[{i['id']}] {i.get('state'):6s} {i['kind']:8s} {i['title']}" + (f"  <- answered by {', '.join(ans)}" if ans else ""))


def _queue_write(a, qp: Path) -> None:
    q = json.loads(qp.read_text()) if qp.exists() else {"items": []}
    now = datetime.now().isoformat(timespec="seconds")
    if a.cmd == "ask":
        if not a.kind or not a.title:
            sys.exit("ask needs --kind and --title")
        for m in a.media:
            if not (qp.parent.parent / m).exists():
                sys.exit(f"--media {m} does not exist under films/{a.film}/")
        item = {"id": "q-" + datetime.now().strftime("%Y%m%d-%H%M%S-") + format(len(q["items"]) % 1000, "03d"), "kind": a.kind,
                "title": a.title, "look_for": a.look, "target": parse_target(a.target), "media": a.media, "since": now, "state": "open"}
        q["items"].append(item)
        print(f"{item['id']}: {a.title}")
    elif a.cmd == "close":
        it = next((i for i in q["items"] if i["id"] == a.id), None)
        if not it:
            sys.exit(f"no item {a.id} (automatic items close themselves when the shot is approved)")
        it.update(state="closed", closed=now, **({"closed_note": a.text} if a.text else {}))
        print(f"{a.id}: closed")
    write_atomic(qp, json.dumps(q, indent=1, ensure_ascii=False))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["list", "show", "reply", "watch", "ask", "queue", "close"])
    ap.add_argument("film"); ap.add_argument("id", nargs="?")
    ap.add_argument("--all", action="store_true"); ap.add_argument("--state", choices=STATES); ap.add_argument("--text", default=None)
    ap.add_argument("--interval", type=float, default=3.0)
    ap.add_argument("--kind", choices=["motion", "keyframe", "look", "script", "decision"]); ap.add_argument("--title")
    ap.add_argument("--look", default=""); ap.add_argument("--target", default="general"); ap.add_argument("--media", nargs="*", default=[])
    a = ap.parse_args()
    if a.cmd in ("ask", "queue", "close"):
        return queue_cmd(a)
    if a.cmd == "list":
        st = status(a.film)
        evs = [e for e in events(a.film) if a.all or st.get(e["id"], {}).get("state", "new") not in ("done", "declined")]
        out, last = [], None
        for e in evs:   # notes the director sent together are listed under their batch
            if e.get("batch") != last:
                last = e.get("batch")
                if last:
                    out.append(f"== batch {last} ({sum(1 for x in evs if x.get('batch') == last)} open) ==")
            out.append(("   " if e.get("batch") else "") + one_line(e, st.get(e["id"])))
        print("\n".join(out) or "inbox clear")
    elif a.cmd == "show":
        e = next((e for e in events(a.film) if e["id"] == a.id), None)
        print(json.dumps({**e, "status": status(a.film).get(a.id)}, indent=1, ensure_ascii=False) if e else f"no event {a.id}")
    elif a.cmd == "reply":
        if not a.id or not a.state:
            sys.exit("reply needs <id> and --state")
        if not any(e["id"] == a.id for e in events(a.film)):
            sys.exit(f"no event {a.id}")
        _, sp = paths(a.film)
        with locked(sp):
            st = status(a.film)
            cur = st.get(a.id, {})
            cur.update(state=a.state, updated=datetime.now().isoformat(timespec="seconds"))
            if a.text is not None:
                cur["reply"] = a.text
            st[a.id] = cur
            write_atomic(sp, json.dumps(st, indent=1, ensure_ascii=False))
        print(f"{a.id}: {a.state}")
    elif a.cmd == "watch":
        p, _ = paths(a.film)
        seen = {e["id"] for e in events(a.film)}
        print(f"watching {p} ({len(seen)} existing events)", flush=True)
        while True:
            time.sleep(a.interval)
            new = [e for e in events(a.film) if e["id"] not in seen]
            for b in dict.fromkeys(e.get("batch") for e in new):
                group = [e for e in new if e.get("batch") == b]
                if b:
                    print(f"NEW BATCH {b}: {len(group)} notes from the director", flush=True)
                for e in group:
                    seen.add(e["id"])
                    print("NEW " + one_line(e), flush=True)


if __name__ == "__main__":
    main()
