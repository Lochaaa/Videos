#!/usr/bin/env python3
"""Narration scripts per language, line by line (director 2026-11-25: "enable me to change the script wording in the app").

A film's translated narration lives in films/<film>/scripts/:
    narration-source-te.json          the Telugu lines with their timing on the approved cut (id, te, te_dur_s, room_s ...)
    narration-<lang>[-vN].json        one line per Telugu id: [{id, text, est_s}]       (no -vN = version 1)
    narration-<lang>-read[-vN].txt    the narrator's read-through: "N01-001  text" lines under "== section ==" headings
    script-final-v<N>-<lang>.md       the full recording script; its line table rows are "| id | plays at | te / room | text | est |"
    edits/narration-<lang>.edits.json the review app's working drafts: {"edits": {id: {text, ts, sent}}}

The review app (Script tab, "Edit wording") writes ONLY the drafts file and, on "Send to Claude", one inbox event
(kind script_edits, with the list of {id, old, new}). Claude applies it with
    python3 tools/script_lines.py apply <film> <lang> <event-id> [<event-id> ...] [--replace "OLD=>NEW" --note "..."]
which writes the NEXT version of the .json, the read-through .txt and the .md (never overwrites), re-estimates every
edited line and prints how each one fits its slot. Drafts that are now in the new version are dropped from the drafts file.

    python3 tools/script_lines.py status <film> [<lang>]      versions, drafts, lines over their room
    python3 tools/script_lines.py check <film> <lang>         every line outside its limits

Timing estimate (the same rules the writers used; the app's editor mirrors them in JavaScript):
    en  words / 2.7 per second; a capitalised name/term of 4-5 syllables counts as 2 words, 6+ as 3; other words of 5+ as 2
    hi  Devanagari aksharas / 6.0 per second (a consonant with virama adds none)
    ta  Tamil syllables / 5.5 per second (a pulli consonant adds none)
Limits per line: estimate <= room - 0.4 s (hard); estimate <= Telugu time x 1.15 (soft).
"""
import argparse
import json
import re
import sys
import threading
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGS = {"en": "English", "hi": "Hindi", "ta": "Tamil"}
RATE = {"en": 2.7, "hi": 6.0, "ta": 5.5}
GAP = 0.4          # room kept before the next line
SOFT = 1.15        # x Telugu time
_LOCK = threading.Lock()


# ---------- timing estimate ----------
def _en_syllables(w: str) -> int:
    w = w.lower()
    n = len(re.findall(r"[aeiouy]+", w))
    if n > 1 and w.endswith("e") and not w.endswith(("le", "ee", "ye")):
        n -= 1
    return max(1, n)


def units(lang: str, text: str) -> float:
    """Speech units of a line: weighted words (en) or syllables (hi, ta)."""
    text = re.sub(r"\[[^\]]*\]", "", text)       # [PASURAM ...] / [sung ...] cues are not read
    if lang == "en":
        u = 0
        for w in re.findall(r"[A-Za-zÀ-ɏ]+(?:['’][A-Za-z]+)?", text):
            s = _en_syllables(w)
            if w[0].isupper():      # names and terms: 4-5 syllables count as 2 words, 6+ as 3
                u += 3 if s >= 6 else 2 if s >= 4 else 1
            else:                   # ordinary long words read faster
                u += 2 if s >= 5 else 1
        u += len(re.findall(r"\d+", text)) * 2
        return u
    if lang == "hi":
        n = 0
        for m in re.finditer(r"[क-हक़-य़]़?(्)?", text):
            n += 0 if m.group(1) else 1
        n += len(re.findall(r"[ऄ-औॠॡ]", text))
        return n
    if lang == "ta":
        n = 0
        for m in re.finditer(r"[க-ஹ](்)?", text):
            n += 0 if m.group(1) else 1
        n += len(re.findall(r"[அ-ஔ]", text))
        return n
    raise ValueError(lang)


def estimate(lang: str, text: str) -> float:
    return round(units(lang, text) / RATE[lang], 2)


def fit(est: float, src: dict) -> str:
    """ok | tight | over | long (past Telugu x 1.15 but inside the room)."""
    if src.get("placeholder"):
        return "ok"
    lim = (src.get("room_s") or 0) - GAP
    if est > lim + 0.005:
        return "over"
    if est > lim - 0.15:
        return "tight"
    if src.get("te_dur_s") and est > src["te_dur_s"] * SOFT:
        return "long"
    return "ok"


# ---------- files and versions ----------
def sdir(film: str) -> Path:
    return ROOT / "films" / film / "scripts"


def versions(film: str, lang: str) -> list[tuple[int, Path]]:
    pat = re.compile(rf"^narration-{lang}(?:-v(\d+))?\.json$")
    out = [(int(m.group(1) or 1), p) for p in sdir(film).glob(f"narration-{lang}*.json") if (m := pat.match(p.name))]
    return sorted(out)


def langs(film: str) -> list[str]:
    return [l for l in LANGS if versions(film, l)]


def read_path(film: str, lang: str, v: int) -> Path:
    return sdir(film) / (f"narration-{lang}-read.txt" if v == 1 else f"narration-{lang}-read-v{v}.txt")


def md_path(film: str, lang: str, v: int) -> Path:
    return sdir(film) / f"script-final-v{v}-{lang}.md"


def latest_md(film: str, lang: str) -> Path | None:
    c = sorted(((int(m.group(1)), p) for p in sdir(film).glob(f"script-final-v*-{lang}.md")
                if (m := re.match(rf"^script-final-v(\d+)-{lang}\.md$", p.name))))
    return c[-1][1] if c else None


def latest_read(film: str, lang: str) -> Path | None:
    c = sorted(((int(m.group(1) or 1), p) for p in sdir(film).glob(f"narration-{lang}-read*.txt")
                if (m := re.match(rf"^narration-{lang}-read(?:-v(\d+))?\.txt$", p.name))))
    return c[-1][1] if c else None


def source(film: str) -> dict:
    return {s["id"]: s for s in json.loads((sdir(film) / "narration-source-te.json").read_text())}


def drafts_path(film: str, lang: str) -> Path:
    return sdir(film) / "edits" / f"narration-{lang}.edits.json"


def read_drafts(film: str, lang: str) -> dict:
    p = drafts_path(film, lang)
    try:
        return json.loads(p.read_text()).get("edits", {}) if p.exists() else {}
    except ValueError:
        return {}


def _write_drafts(film: str, lang: str, edits: dict):
    p = drafts_path(film, lang)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps({"lang": lang, "updated": datetime.now().isoformat(timespec="seconds"), "edits": edits},
                              ensure_ascii=False, indent=1))
    tmp.replace(p)


def lines(film: str, lang: str) -> dict:
    """Everything the app's editor needs for one language: the current version's lines merged with the Telugu timing
    and the director's unsent/sent drafts (a draft equal to the current text is dropped)."""
    v, p = versions(film, lang)[-1]
    cur = json.loads(p.read_text())
    src = source(film)
    dr = read_drafts(film, lang)
    out = []
    for l in cur:
        s = src.get(l["id"], {})
        d = dr.get(l["id"])
        if d and d["text"] == l["text"]:
            d = None
        out.append({"id": l["id"], "section": s.get("section", l["id"][1:3]), "cut_time": s.get("cut_time"),
                    "te": s.get("te", ""), "te_dur_s": s.get("te_dur_s"), "room_s": s.get("room_s"),
                    "placeholder": bool(s.get("placeholder")), "shots": s.get("shots", []),
                    "text": l["text"], "est_s": 0.0 if s.get("placeholder") else estimate(lang, l["text"]), "draft": d})
    return {"lang": lang, "name": LANGS[lang], "version": v, "file": f"scripts/{p.name}", "rate": RATE[lang], "gap": GAP,
            "soft": SOFT, "lines": out}


def save_draft(film: str, lang: str, lid: str, text: str) -> dict | None:
    """The app saving one edited line (text == current text clears the draft). Returns the draft or None."""
    text = re.sub(r"\s+", " ", text or "").strip()
    _, p = versions(film, lang)[-1]
    cur = {l["id"]: l["text"] for l in json.loads(p.read_text())}
    if lid not in cur:
        raise ValueError(f"no line {lid}")
    with _LOCK:
        dr = read_drafts(film, lang)
        if not text or text == cur[lid]:
            dr.pop(lid, None); d = None
        else:
            d = dr[lid] = {"text": text, "ts": datetime.now().isoformat(timespec="seconds"), "sent": None}
        _write_drafts(film, lang, dr)
    return d


def unsent(film: str, lang: str) -> list[dict]:
    """[{id, old, new}] for every draft not sent yet (what "Send to Claude" puts in the inbox event)."""
    _, p = versions(film, lang)[-1]
    cur = {l["id"]: l["text"] for l in json.loads(p.read_text())}
    dr = read_drafts(film, lang)
    return [{"id": lid, "old": cur.get(lid, ""), "new": dr[lid]["text"]} for lid in sorted(dr)
            if not dr[lid].get("sent") and dr[lid]["text"] != cur.get(lid)]


def mark_sent(film: str, lang: str, edits: list[dict], event_id: str):
    """After the inbox event is written: those drafts are now 'sent, waiting for Claude'."""
    with _LOCK:
        dr = read_drafts(film, lang)
        for e in edits:
            if e["id"] in dr and dr[e["id"]]["text"] == e["new"]:
                dr[e["id"]]["sent"] = event_id
        _write_drafts(film, lang, dr)


# ---------- apply (Claude) ----------
def _row_text(row: str, lid: str, new: str, est: float) -> str:
    cells = row.split("|")
    # | id | plays at | te / room | text | est |  -> cells: ['', id, at, te/room, text, est, '']
    if len(cells) >= 7 and cells[1].strip() == lid:
        cells[4] = f" {new} "
        cells[5] = f" {est:.1f} "
        return "|".join(cells)
    return row


def _replace_word(text: str, old: str, new: str) -> str:
    """Whole-word, case-sensitive replace; the new word is capitalised at the start of a sentence."""
    def sub(m):
        before = text[:m.start()].rstrip(" \"'“‘")
        start = not before or before[-1] in ".!?:"
        return new[:1].upper() + new[1:] if start else new
    return re.sub(rf"(?<![\w-]){re.escape(old)}(?![\w-])", sub, text)


def apply(film: str, lang: str, event_ids: list[str], dry: bool = False,
          replace: list[tuple[str, str]] | None = None, note: str | None = None):
    """Write the next script version from inbox script_edits events (in order), then optional whole-word
    replacements across every line (the director's own instruction given in chat; `note` records it)."""
    inbox = ROOT / "films" / film / "dailies" / "inbox.jsonl"
    evs = {}
    for x in inbox.read_text().splitlines():
        if x.strip():
            e = json.loads(x)
            evs[e["id"]] = e
    edits = []
    for eid in event_ids:
        ev = evs.get(eid)
        if not ev or ev.get("kind") != "script_edits":
            sys.exit(f"{eid}: not a script_edits event")
        if (ev.get("target") or {}).get("lang") != lang:
            sys.exit(f"{eid} is for {ev['target'].get('lang')}, not {lang}")
        if not ev.get("edits"):
            sys.exit(f"{eid} has no edits")
        edits += ev["edits"]
    if not edits and not replace:
        sys.exit("nothing to apply: give an event id and/or --replace")
    v, p = versions(film, lang)[-1]
    cur = json.loads(p.read_text())
    byid = {l["id"]: l for l in cur}
    before = {l["id"]: l["text"] for l in cur}
    src = source(film)
    nv = v + 1
    out_json, out_read, out_md = sdir(film) / f"narration-{lang}-v{nv}.json", read_path(film, lang, nv), md_path(film, lang, nv)
    for q in (out_json, out_read, out_md):
        if q.exists():
            sys.exit(f"refusing to overwrite {q}")
    notes = []
    for e in edits:
        l = byid.get(e["id"])
        if not l:
            notes.append(f"  {e['id']}  SKIP: no such line"); continue
        if l["text"] != e["old"]:
            notes.append(f"  {e['id']}  NOTE: line changed since the edit; applying the director's new text anyway")
        l["text"] = re.sub(r"\s+", " ", e["new"]).strip()
    for old, new in replace or []:
        for l in cur:
            if l["text"]:
                l["text"] = _replace_word(l["text"], old, new)
    changed = {l["id"]: l["text"] for l in cur if l["text"] != before[l["id"]]}
    if not changed:
        sys.exit(f"nothing changes in {p.name} (already applied?); nothing written")
    report = []
    for lid, t in changed.items():
        byid[lid]["est_s"] = round(estimate(lang, t), 1)
        s = src.get(lid, {})
        report.append((lid, fit(estimate(lang, t), s), estimate(lang, t), round((s.get("room_s") or 0) - GAP, 2)))
    event_id = ", ".join(event_ids) if event_ids else ""
    label = "; ".join(([f"inbox {event_id}"] if event_ids else []) + ([note] if note else []))
    print(f"{LANGS[lang]} v{v} -> v{nv}: {len(changed)} lines ({label})")
    print(*notes, sep="\n") if notes else None
    for lid, f, est, lim in report:
        print(f"  {lid}  {f}" + (f"  est {est:.2f}s / limit {lim:.2f}s" if est is not None else "") + f"  | {changed[lid]}")
    if dry:
        return
    out_json.write_text(json.dumps(cur, ensure_ascii=False, indent=1) + "\n")
    rp = latest_read(film, lang)
    if rp:
        rl = []
        for row in rp.read_text().splitlines():
            m = re.match(r"^(N\d\d-\d{3})(\s+)(.*)$", row)
            rl.append(f"{m.group(1)}{m.group(2)}{changed[m.group(1)]}" if m and m.group(1) in changed else row)
        out_read.write_text("\n".join(rl) + "\n")
    mp = latest_md(film, lang)
    if mp:
        rows, seen = [], set()
        for row in mp.read_text().splitlines():
            m = re.match(r"^\|\s*(N\d\d-\d{3})\s*\|\s*\d+:\d\d\.\d\s*\|", row)   # only the main table (has "plays at")
            if m and m.group(1) in changed:
                row = _row_text(row, m.group(1), changed[m.group(1)], estimate(lang, changed[m.group(1)]))
                seen.add(m.group(1))
            rows.append(row)
        text = "\n".join(rows) + "\n"
        head, _, rest = text.partition("\n")      # the version in the title line ("... script v1", "... script) v1")
        stamp = datetime.now().strftime("%Y-%m-%d")
        text = (re.sub(rf"\bv{v}\b", f"v{nv}", head, count=1) + "\n\n"
                f"> **v{nv}** ({stamp}): the director's wording edits ({label}) applied; see "
                f"\"Changes in v{nv}\" at the end. Notes below this line are from the earlier version.\n" + rest)
        text += (f"\n## Changes in v{nv} ({stamp}, director's wording edits, {label})\n\n"
                 "| ID | new text | est. | room − 0.4 | fit |\n|---|---|---|---|---|\n" +
                 "".join(f"| {lid} | {changed[lid]} | {est:.1f} | {lim:.2f} | {f} |\n" for lid, f, est, lim in report
                         if est is not None))
        missing = set(changed) - seen
        if missing:
            print(f"  WARNING: not found in the md table: {', '.join(sorted(missing))}")
        out_md.write_text(text)
    with _LOCK:
        dr = read_drafts(film, lang)
        for lid, t in changed.items():
            if lid in dr and dr[lid]["text"] == t:
                dr.pop(lid)
        _write_drafts(film, lang, dr)
    print("wrote", *(q.relative_to(ROOT) for q in (out_json, out_read, out_md) if q.exists()), sep="\n  ")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    a1 = sp.add_parser("apply"); a1.add_argument("film"); a1.add_argument("lang", choices=LANGS)
    a1.add_argument("event", nargs="*", help="script_edits inbox event id(s), applied in order")
    a1.add_argument("--replace", action="append", default=[], metavar="OLD=>NEW",
                    help="whole-word replace in every line, after the events (the director's instruction in chat)")
    a1.add_argument("--note", help="what the replace is from, recorded in the md (e.g. 'director in chat: ...')")
    a1.add_argument("--dry-run", action="store_true")
    a2 = sp.add_parser("status"); a2.add_argument("film"); a2.add_argument("lang", nargs="?")
    a3 = sp.add_parser("check"); a3.add_argument("film"); a3.add_argument("lang", choices=LANGS)
    a = ap.parse_args()
    if a.cmd == "apply":
        rep = []
        for r in a.replace:
            if "=>" not in r:
                sys.exit(f"--replace needs OLD=>NEW, got {r!r}")
            rep.append(tuple(s.strip() for s in r.split("=>", 1)))
        if rep and not a.note:
            sys.exit("--replace needs --note saying where the instruction came from")
        return apply(a.film, a.lang, a.event, a.dry_run, rep, a.note)
    for lang in ([a.lang] if getattr(a, "lang", None) else langs(a.film)):
        d = lines(a.film, lang)
        bad = [(l["id"], fit(l["est_s"], l), l["est_s"], round((l["room_s"] or 0) - GAP, 2)) for l in d["lines"]]
        bad = [b for b in bad if b[1] in (("over",) if a.cmd == "status" else ("over", "tight", "long"))]
        dr = [l for l in d["lines"] if l["draft"]]
        print(f"{d['name']}: {d['file']} (v{d['version']}), {len(d['lines'])} lines, "
              f"{sum(1 for l in dr if not l['draft']['sent'])} unsent / {sum(1 for l in dr if l['draft']['sent'])} sent drafts, "
              f"{sum(1 for b in bad if b[1] == 'over')} over the room")
        for b in bad:
            print(f"  {b[0]}  {b[1]:5s}  est {b[2]:.2f}s / limit {b[3]:.2f}s")


if __name__ == "__main__":
    main()
