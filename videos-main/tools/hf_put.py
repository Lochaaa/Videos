#!/usr/bin/env python3
"""PUT local files to the presigned upload URLs a Higgsfield media_upload call returned.

The upload URLs are long and only live in the Claude Code session log (or a saved tool-result file), so this
finds each media_id's upload_url there and PUTs the matching file. Then call media_confirm with the ids.

Usage: tools/hf_put.py <session.jsonl or tool-result.txt> <media_id>=<file.png> [...]
       tools/hf_put.py <session.jsonl> --by-name <file> [...]   (media ids looked up by file basename)
Prints one line per file: media_id http_status file
"""
import json
import re
import subprocess
import sys
from pathlib import Path


def find_urls(log: Path, ids: set[str]) -> dict[str, str]:
    urls = {}
    pat = re.compile(r'https://upload\.higgsfield\.ai/[^"\'\s\\]+')
    for line in log.read_text().splitlines():
        if "upload_url" not in line:
            continue
        for u in pat.findall(line):
            for mid in ids:
                if f"/{mid}." in u:
                    urls[mid] = u
    return urls


def ids_by_name(log: Path, files: list[str]) -> dict[str, str]:
    """--by-name: map each local file to the media_id of the LATEST media_upload entry for its basename (the tool's
    instructions text reads '--data-binary @<basename> '<upload_url>'')."""
    want = {Path(f).name: f for f in files}
    pat = re.compile(r"@([^\s'\\]+) '(https://upload\.higgsfield\.ai/[^/]+/([0-9a-f-]{36})\.)")
    found = {}
    for line in log.read_text().splitlines():
        if "data-binary" not in line:
            continue
        for name, _, mid in pat.findall(line):
            if name in want:
                found[name] = mid
    missing = set(want) - set(found)
    if missing:
        sys.exit(f"no media_upload entry found for: {sorted(missing)}")
    return {found[n]: want[n] for n in want}


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    log = Path(sys.argv[1])
    if sys.argv[2] == "--by-name":
        pairs = ids_by_name(log, sys.argv[3:])
    else:
        pairs = dict(a.split("=", 1) for a in sys.argv[2:])
    urls = find_urls(log, set(pairs))
    missing = set(pairs) - set(urls)
    if missing:
        sys.exit(f"no upload_url found for: {sorted(missing)}")
    for mid, f in pairs.items():
        ctype = "image/png" if f.endswith(".png") else "image/jpeg" if f.endswith((".jpg", ".jpeg")) else "video/mp4"
        r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-X", "PUT", "-H", f"Content-Type: {ctype}",
                            "--data-binary", f"@{f}", urls[mid]], capture_output=True, text=True)
        print(mid, r.stdout, f)


if __name__ == "__main__":
    main()
