#!/usr/bin/env python3
"""Build a one-page visual storyboard (HTML) from shots.yaml.

Usage: python3 storyboard/build_storyboard_page.py [out.html]
Thumbnails are framing diagrams (palette + shot size), not keyframes.
"""
import html, sys, yaml
from pathlib import Path

FILM = Path(__file__).resolve().parent.parent
data = yaml.safe_load((FILM / "shots.yaml").read_text())
shots = data["shots"]

# three swatches per scene: sky/ground, mid, accent (from the colour script)
PAL = {
    "S01": ("#1b1840", "#3a2a52", "#f2b542"),
    "S02": ("#e9d7a8", "#c9853f", "#8a3b22"),
    "S03": ("#2b2456", "#d9809a", "#5fa24a"),
    "S04": ("#251a45", "#7d5fb0", "#f0c7d3"),
    "S05": ("#3c2350", "#e8782c", "#2c4f9e"),
    "S06": ("#6e2a1e", "#c99a3b", "#3f8f6e"),
    "S07": ("#2f7f86", "#8f9799", "#d39a4b"),
    "S08": ("#43376e", "#c98a4f", "#6fae3e"),
    "S09": ("#1b1840", "#2c4f9e", "#f2b542"),
}
TITLES = {
    "S01": "Prologue", "S02": "The madal custom", "S03": "The turn", "S04": "The four goals",
    "S05": "Seeing Him", "S06": "His deeds", "S07": "The shrines", "S08": "The vow", "S09": "Coda",
}

def size_of(cam):
    c = cam.upper()
    for k in ("EWS", "ECU", "MCU", "WS", "MS", "CU"):
        if c.startswith(k) or f" {k}" in c[:12]:
            return k
    if "INSERT" in c:
        return "CU"
    return "WS"

SCALE = {"EWS": 0.22, "WS": 0.42, "MS": 0.85, "MCU": 1.25, "CU": 1.8, "ECU": 2.6}

def thumb(s):
    sc = s["id"][:3]
    bg, mid, acc = PAL[sc]
    k = size_of(s["camera"])
    has_people = bool(s.get("characters"))
    g = f"g{s['id'].replace('-', '')}"
    parts = [f'<defs><linearGradient id="{g}" x1="0" y1="0" x2="0" y2="1">'
             f'<stop offset="0" stop-color="{bg}"/><stop offset="1" stop-color="{mid}"/></linearGradient></defs>',
             f'<rect width="160" height="90" fill="url(#{g})"/>']
    horizon = 62 if k in ("EWS", "WS") else 78
    parts.append(f'<path d="M0 {horizon} Q40 {horizon-5} 80 {horizon} T160 {horizon} V90 H0Z" fill="{mid}" opacity=".7"/>')
    parts.append(f'<circle cx="122" cy="22" r="{6 if k in ("EWS","WS") else 10}" fill="{acc}" opacity=".85"/>')
    if has_people:
        n = min(len(s["characters"]), 3)
        z = SCALE[k]
        for i in range(n):
            cx = 80 + (i - (n - 1) / 2) * 34 * min(z, 1)
            base = 90 if z >= 0.85 else horizon + 4
            hr = 7 * z
            body_h = 34 * z
            top = base - body_h
            hy = top - hr * 0.55
            parts.append(f'<path d="M{cx-15*z:.1f} {base} L{cx-13*z:.1f} {top+7*z:.1f} Q{cx:.1f} {top-3*z:.1f} {cx+13*z:.1f} {top+7*z:.1f} L{cx+15*z:.1f} {base}Z" fill="#0d0b1c" opacity=".82"/>')
            parts.append(f'<circle cx="{cx:.1f}" cy="{hy:.1f}" r="{hr:.1f}" fill="#0d0b1c" opacity=".82"/>')
    else:
        parts.append(f'<rect x="70" y="{horizon-26}" width="20" height="26" fill="#0d0b1c" opacity=".55"/>'
                     f'<path d="M66 {horizon-26} L80 {horizon-40} L94 {horizon-26}Z" fill="#0d0b1c" opacity=".55"/>')
    parts.append(f'<text x="6" y="84" class="sz">{k}</text>')
    if s.get("gen") == "still":
        parts.append('<text x="154" y="84" class="sz" text-anchor="end">still</text>')
    return f'<svg viewBox="0 0 160 90" role="img" aria-label="{k} framing">{"".join(parts)}</svg>'

def tc(t):
    return f"{int(t//60)}:{int(t%60):02d}"

esc = html.escape
total = sum(s["duration_s"] for s in shots)

# colour script strip
strip, t = [], 0.0
for s in shots:
    bg, mid, acc = PAL[s["id"][:3]]
    w = s["duration_s"] / total * 100
    strip.append(f'<a href="#{s["id"]}" style="width:{w:.3f}%;background:linear-gradient({bg},{mid} 70%,{acc})" title="{esc(s["id"])} {tc(t)}"></a>')
    t += s["duration_s"]

# scene sections
secs, t, cur = [], 0.0, None
cards = []
def flush():
    if cur:
        bg, mid, acc = PAL[cur]
        secs.append(f'<section class="scene"><header><span class="sw" style="background:{bg}"></span><span class="sw" style="background:{mid}"></span><span class="sw" style="background:{acc}"></span>'
                    f'<h2>{cur} · {TITLES[cur]}</h2><p>{esc(data["colour_script"][cur])}</p></header><div class="grid">{"".join(cards)}</div></section>')
for s in shots:
    sc = s["id"][:3]
    if sc != cur:
        flush(); cur = sc; cards = []
    chars = ", ".join(s.get("characters") or []) or "no characters"
    note = ""
    if s.get("notes"):
        note = f'<p class="note">{esc(s["notes"][0])}</p>'
    cards.append(f'''<article class="card" id="{s["id"]}">
<div class="frame">{thumb(s)}</div>
<div class="meta"><b>{s["id"]}</b><span>{tc(t)} · {s["duration_s"]:g}s</span></div>
<p class="vo">“{esc(s["narration"])}”</p>
<p class="beat">{esc(s["beat"])}</p>
<dl><dt>Camera</dt><dd>{esc(s["camera"])}</dd><dt>Action</dt><dd>{esc(s["action"])}</dd>
<dt>Cast</dt><dd>{esc(chars)}</dd><dt>Light</dt><dd>{esc(s["lighting"])}</dd><dt>Feel</dt><dd>{esc(s["emotion"])}</dd></dl>{note}
</article>''')
    t += s["duration_s"]
flush()

page = f'''<title>Siriya Thirumadal Storyboard</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Marcellus&family=Source+Sans+3:wght@400;600&display=swap" rel="stylesheet">
<style>
/* VOICE occasion, hushed and devotional
   IDEA a director's storyboard sheet laid on a lamp-lit temple floor
   PICTURE the colour-script strip: every shot as a bar of its scene palette, true to duration
   COLOUR fixed night world: indigo ground, ivory ink, lamp-gold accent
   TYPE Marcellus display + Source Sans 3 text
   LAYOUT title and figures over the full-width strip; scenes as bands of 16:9 cards, 3 up on laptop, 1 on phone */
:root{{color-scheme:dark;--bg:#14122b;--panel:#1d1a3a;--ink:#f3ecdc;--dim:#b9b0c9;--gold:#f2b542;--rule:#3a3560}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Source Sans 3",system-ui,sans-serif;overflow-x:clip}}
.band{{padding-block:clamp(24px,4vw,56px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}}
.wrap{{max-width:1240px;margin:0 auto}}
.top{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:end;gap:20px}}
h1{{font:400 clamp(34px,5vw,52px)/1.05 Marcellus,serif;letter-spacing:-.02em;margin:0}}
.sub{{color:var(--dim);margin:.5em 0 0;max-width:60ch}}
.figs{{display:grid;grid-template-columns:repeat(3,auto);gap:4px 28px}}
.figs b{{font:400 32px/1 Marcellus,serif;color:var(--gold);white-space:nowrap}}
.figs span{{color:var(--dim);font-size:14px}}
.strip{{display:flex;height:84px;margin-top:28px;border-radius:4px;overflow:hidden;gap:2px}}
.strip a{{display:block;height:100%}}
.strip a:hover{{outline:2px solid var(--ink);outline-offset:-2px}}
.ticks{{display:flex;justify-content:space-between;color:var(--dim);font-size:13px;margin-top:6px}}
.scene{{margin-top:44px}}
.scene header{{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;border-bottom:1px solid var(--rule);padding-bottom:10px}}
.sw{{width:16px;height:16px;border-radius:50%;flex:none}}
.scene h2{{font:400 26px/1.1 Marcellus,serif;margin:0 8px 0 4px}}
.scene header p{{margin:0;color:var(--dim);font-size:14px;flex:1 1 280px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr));gap:18px;margin-top:18px}}
.card{{background:var(--panel);border:1px solid var(--rule);border-radius:6px;padding:12px;scroll-margin-top:16px}}
.card:target{{border-color:var(--gold)}}
.frame svg{{display:block;width:100%;aspect-ratio:16/9;border-radius:3px}}
.sz{{font:600 9px "Source Sans 3",sans-serif;fill:#fff;opacity:.85}}
.meta{{display:flex;justify-content:space-between;margin-top:10px;font-size:14px}}
.meta b{{color:var(--gold);letter-spacing:.02em}}
.meta span{{color:var(--dim);white-space:nowrap}}
.vo{{font:400 18px/1.35 Marcellus,serif;margin:8px 0 4px}}
.beat{{margin:0 0 8px;color:var(--dim);font-size:14px}}
dl{{display:grid;grid-template-columns:auto 1fr;gap:3px 10px;margin:0;font-size:14px}}
dt{{color:var(--gold);font-weight:600}}
dd{{margin:0}}
.note{{margin:10px 0 0;padding-top:8px;border-top:1px dashed var(--rule);font-size:13px;color:var(--dim)}}
.foot{{color:var(--dim);font-size:14px;border-top:1px solid var(--rule);margin-top:48px;padding-top:16px}}
</style>
<div class="band"><div class="wrap">
<div class="top"><div><h1>Siriya Thirumadal<br>The Palmyra Horse</h1>
<p class="sub">Storyboard draft v1 for Thirumangai Alvar's poem, in Style C (ink and watercolour), 16:9 at 24 fps. Thumbnails show palette and shot size only, not keyframes.</p></div>
<div class="figs"><b>{len(shots)}</b><b>{tc(total)}</b><b>9</b><span>shots</span><span>running time</span><span>scenes</span></div></div>
<div class="strip" aria-label="Colour script, one bar per shot">{"".join(strip)}</div>
<div class="ticks"><span>0:00</span><span>Prologue → madal → turn → four goals → seeing Him → deeds → shrines → vow → coda</span><span>{tc(total)}</span></div>
{"".join(secs)}
<p class="foot">All shots are draft. New characters (Parakala Nayaki, her mother and friends, the madal youth, street folk, child Krishna, Yashoda) need exploration and the director's lock before keyframes. Source: films/siriya-thirumadal/shots.yaml.</p>
</div></div>
'''
out = Path(sys.argv[1]) if len(sys.argv) > 1 else FILM / "storyboard" / "storyboard-v1.html"
out.write_text(page)
print(out, len(page))
