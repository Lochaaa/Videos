#!/usr/bin/env python3
"""Share characters between films (director 2026-11-19).

Characters live ONCE in the studio library, `library/characters/<id>/` (gita.md, approved.json, element.json,
explorations/, sheet/style-*/, voice.json). A film uses a character through a symlink:
    films/<slug>/characters/<id>  ->  ../../../library/characters/<id>
so every tool, skill and prompt path (`films/<slug>/characters/<id>/gita.md`, ...) keeps working, and a change to a
character (a new sheet, a gita fix, a Higgsfield element) is seen by every film that uses it.
Shared rules files (e.g. the Alvars' tiruman cast rules) live in `library/characters/_rules/<name>.md` and are linked
as `films/<slug>/characters/_cast-rules.md`. Each film records its cast in `films/<slug>/cast.yaml`.
Per-style sheets and the element map (element.json: style -> element id) already make a character usable in films
made in different styles. Film-only material (cast lineups, `_lineups/`) stays in the film.

Commands
  tools/cast.py list                          library characters: status line, styles with sheets, films using each
  tools/cast.py add <film> <id> [<id> ...]    use library characters in a film (creates the links + cast.yaml)
  tools/cast.py add <film> --rules <name>     link a shared rules file as the film's characters/_cast-rules.md
  tools/cast.py remove <film> <id>            stop using a character in a film (removes the link only; library untouched)
  tools/cast.py new <id> [--name "Name"]      start a new shared character (gita.md skeleton, explorations/, sheet/)
  tools/cast.py share <film> <id> [...]       move a film's own character folder into the library and link it back
  tools/cast.py share <film> --rules <name>   move the film's characters/_cast-rules.md to library/characters/_rules/<name>.md
  tools/cast.py check                         verify every film link resolves
"""
import os
import shutil
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "library" / "characters"
RULES = LIB / "_rules"
FILMS = ROOT / "films"


def film_dir(slug: str) -> Path:
    d = FILMS / slug
    if not d.is_dir():
        sys.exit(f"no film {slug} (films/: {', '.join(p.name for p in FILMS.iterdir() if p.is_dir())})")
    return d


def rel_link(link: Path, target: Path) -> None:
    link.parent.mkdir(parents=True, exist_ok=True)
    link.symlink_to(os.path.relpath(target, link.parent))


def load_cast(film: Path) -> dict:
    p = film / "cast.yaml"
    return yaml.safe_load(p.read_text()) if p.exists() else {"characters": [], "rules": None}


def save_cast(film: Path, cast: dict) -> None:
    cast["characters"] = sorted(set(cast.get("characters") or []))
    head = ("# Characters this film uses from the studio library (library/characters/). Managed by tools/cast.py;\n"
            "# films/<slug>/characters/<id> are symlinks into the library, so edits there are shared with every film.\n")
    (film / "cast.yaml").write_text(head + yaml.safe_dump(cast, sort_keys=False, allow_unicode=True))


def status_line(c: Path) -> str:
    g = c / "gita.md"
    if not g.exists():
        return "(no gita.md)"
    for line in g.read_text().splitlines():
        if line.startswith("Status:"):
            return line[7:].strip()[:110]
    return "(no status line)"


def users(cid: str) -> list[str]:
    out = []
    for f in sorted(p for p in FILMS.iterdir() if p.is_dir()):
        l = f / "characters" / cid
        if l.is_symlink() and l.resolve() == (LIB / cid).resolve():
            out.append(f.name)
    return out


def cmd_list() -> None:
    if not LIB.exists():
        sys.exit("library/characters/ does not exist yet (tools/cast.py share <film> <id> creates it)")
    for c in sorted(p for p in LIB.iterdir() if p.is_dir() and not p.name.startswith("_")):
        styles = sorted(s.name for s in (c / "sheet").glob("style-*")) if (c / "sheet").exists() else []
        print(f"{c.name:18s} films: {', '.join(users(c.name)) or '-':22s} sheets: {', '.join(styles) or '-'}")
        print(f"{'':18s} {status_line(c)}")
    if RULES.exists():
        print("rules files:", ", ".join(p.stem for p in sorted(RULES.glob("*.md"))) or "-")


def cmd_add(slug: str, ids: list[str], rules: str | None) -> None:
    film = film_dir(slug)
    cast = load_cast(film)
    for cid in ids:
        src = LIB / cid
        if not src.is_dir():
            sys.exit(f"{cid} is not in the library (tools/cast.py list; or tools/cast.py new {cid})")
        link = film / "characters" / cid
        if link.is_symlink() and link.resolve() == src.resolve():
            print(f"{cid}: already linked")
        elif link.exists() or link.is_symlink():
            sys.exit(f"{link} already exists and is not a link to the library: share it instead (tools/cast.py share {slug} {cid})")
        else:
            rel_link(link, src)
            print(f"{cid}: linked into {slug}")
        cast.setdefault("characters", []).append(cid)
    if rules:
        src = RULES / f"{rules}.md"
        if not src.exists():
            sys.exit(f"no rules file {src}")
        link = film / "characters" / "_cast-rules.md"
        if link.exists() and not link.is_symlink():
            sys.exit(f"{link} is a film-own file: share it first (tools/cast.py share {slug} --rules <name>)")
        if link.is_symlink():
            link.unlink()
        rel_link(link, src)
        cast["rules"] = rules
        print(f"rules {rules}: linked as {slug}/characters/_cast-rules.md")
    save_cast(film, cast)


def cmd_remove(slug: str, cid: str) -> None:
    film = film_dir(slug)
    link = film / "characters" / cid
    if not link.is_symlink():
        sys.exit(f"{link} is not a library link; nothing removed (film-own folders are never deleted by this tool)")
    link.unlink()
    cast = load_cast(film)
    cast["characters"] = [c for c in cast.get("characters") or [] if c != cid]
    save_cast(film, cast)
    print(f"{cid}: unlinked from {slug} (library/characters/{cid} kept)")


def cmd_new(cid: str, name: str | None) -> None:
    d = LIB / cid
    if d.exists():
        sys.exit(f"{d} already exists")
    for sub in ("explorations", "sheet"):
        (d / sub).mkdir(parents=True)
    title = name or cid.replace("-", " ").title()
    (d / "gita.md").write_text(f"# {title}: Character Gita\n\nStatus: **exploration** (new shared character). Lock states: exploration -> sheet_ok -> locked (director only).\n\n"
                               "## Canonical description block (paste verbatim)\n\n> (to be written by the character-designer, then approved by the director)\n")
    print(f"created {d.relative_to(ROOT)} (gita.md, explorations/, sheet/); add it to a film with: tools/cast.py add <film> {cid}")


def cmd_share(slug: str, ids: list[str], rules: str | None) -> None:
    film = film_dir(slug)
    cast = load_cast(film)
    LIB.mkdir(parents=True, exist_ok=True)
    for cid in ids:
        src = film / "characters" / cid
        if src.is_symlink():
            print(f"{cid}: already shared")
            cast.setdefault("characters", []).append(cid)
            continue
        if not src.is_dir():
            sys.exit(f"no character folder {src}")
        dst = LIB / cid
        if dst.exists():
            sys.exit(f"{dst} already exists in the library: compare them by hand; nothing moved")
        shutil.move(str(src), str(dst))
        rel_link(src, dst)
        cast.setdefault("characters", []).append(cid)
        print(f"{cid}: moved to library/characters/{cid} and linked back into {slug}")
    if rules:
        src = film / "characters" / "_cast-rules.md"
        dst = RULES / f"{rules}.md"
        if src.is_symlink():
            print("rules: already shared")
        else:
            if dst.exists():
                sys.exit(f"{dst} already exists; nothing moved")
            RULES.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))
            rel_link(src, dst)
            print(f"rules: moved to library/characters/_rules/{rules}.md and linked back as {slug}/characters/_cast-rules.md")
        cast["rules"] = rules
    save_cast(film, cast)


def cmd_check() -> None:
    bad = 0
    for f in sorted(p for p in FILMS.iterdir() if p.is_dir()):
        for l in sorted((f / "characters").glob("*")) if (f / "characters").exists() else []:
            if l.is_symlink():
                ok = l.exists()
                bad += not ok
                print(f"{'ok ' if ok else 'BROKEN'} {f.name}/characters/{l.name} -> {os.readlink(l)}")
    print("all links resolve" if not bad else f"{bad} broken link(s)")


def main() -> None:
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    rules = None
    if "--rules" in a:
        i = a.index("--rules"); rules = a[i + 1]; del a[i:i + 2]
    name = None
    if "--name" in a:
        i = a.index("--name"); name = a[i + 1]; del a[i:i + 2]
    cmd, rest = a[0], a[1:]
    if cmd == "list":
        cmd_list()
    elif cmd == "add" and rest:
        cmd_add(rest[0], rest[1:], rules)
    elif cmd == "remove" and len(rest) == 2:
        cmd_remove(*rest)
    elif cmd == "new" and len(rest) == 1:
        cmd_new(rest[0], name)
    elif cmd == "share" and rest:
        cmd_share(rest[0], rest[1:], rules)
    elif cmd == "check":
        cmd_check()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
