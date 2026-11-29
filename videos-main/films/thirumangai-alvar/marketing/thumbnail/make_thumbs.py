#!/usr/bin/env python3
# Title overlay used for thumb-N-1280x720.jpg (2026-11-23). Params used:
#   1: {"box":[34,46,560,480],"scrim":0.30,"scrim_rgb":[34,14,40]}
#   2: {"box":[24,24,370,320],"scrim":0.0}
#   3: {"box":[40,40,560,400],"scrim":0.28,"scrim_rgb":[40,16,44]}
# Contact sheet made with a sibling script (full size + 320x180 + 168x94 with a mock duration badge).
"""Add the title to a clean thumbnail concept (post, never generated) and write a 1280x720 JPG under 2 MB.

Telugu is shaped with Pillow's RAQM layout (HarfBuzz + FriBiDi); checked glyph for glyph against pango-view.
Usage: make_thumbs.py <concept.png> <out.jpg> <json-params>   (never overwrites)
params: box [x, y, w, h] in 1280x720 px (title area), align "left"|"center"|"right", font "kohinoor"|"sangam",
        scrim 0..1 (soft dark wash behind the title), english true|false, lines 1|2, crop_dx (-1..1 horizontal crop bias)
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

assert features.check("raqm"), "Pillow lacks raqm: Telugu would not shape correctly"
W, H = 1280, 720
TE = "తిరుమంగై ఆళ్వార్"
EN = "THIRUMANGAI  ALVAR"
FONTS = {"kohinoor": ("/System/Library/Fonts/KohinoorTelugu.ttc", 3),
         "sangam": ("/System/Library/Fonts/Supplemental/Telugu Sangam MN.ttc", 1)}
EN_FONT = ("/System/Library/Fonts/Optima.ttc", 1)  # Optima Bold
RAQM = ImageFont.Layout.RAQM


def cover(im, dx=0.0):
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = (im.width - W) / 2 * (1 + dx)
    y = (im.height - H) / 2
    return im.crop((round(x), round(y), round(x) + W, round(y) + H))


def font(name, size):
    """name: a key of FONTS, or a list [path, face_index, variation_name_or_null] for any installed font
    (e.g. ["/System/Library/Fonts/Supplemental/Telugu Sangam MN.ttc", 1, null]); see fonts/fonts-contact.jpg."""
    f, i, var = (FONTS[name] + (None,)) if isinstance(name, str) else tuple(name)
    ft = ImageFont.truetype(f, size, index=i, layout_engine=RAQM)
    if var:
        ft.set_variation_by_name(var)
    return ft


def fit_size(lines, name, maxw, maxh_line):
    size = 300
    while size > 20:
        ft = font(name, size)
        ws = [ft.getbbox(l)[2] - ft.getbbox(l)[0] for l in lines]
        hs = [ft.getbbox(l)[3] - ft.getbbox(l)[1] for l in lines]
        if max(ws) <= maxw and max(hs) <= maxh_line:
            return size
        size -= 2
    return size


def gradient(w, h, top, bottom):
    g = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        g.putpixel((0, y), tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)))
    return g.resize((w, h))


def draw_text_layer(canvas, items, stroke_rgb, fill_top, fill_bot):
    """items: list of (text, font, (x, y), stroke_w). Shadow, stroke, gradient fill, all RAQM-shaped."""
    shadow = Image.new("L", (W, H), 0)
    stroke = Image.new("L", (W, H), 0)
    fill = Image.new("L", (W, H), 0)
    ds, dk, df = ImageDraw.Draw(shadow), ImageDraw.Draw(stroke), ImageDraw.Draw(fill)
    for text, ft, (x, y), sw in items:
        ds.text((x + max(3, sw // 2), y + max(4, sw)), text, font=ft, fill=255, stroke_width=sw + 4, stroke_fill=255)
        dk.text((x, y), text, font=ft, fill=255, stroke_width=sw, stroke_fill=255)
        df.text((x, y), text, font=ft, fill=255)
    shadow = shadow.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.70))
    canvas.paste(Image.new("RGB", (W, H), (12, 6, 18)), (0, 0), shadow)
    canvas.paste(Image.new("RGB", (W, H), stroke_rgb), (0, 0), stroke)
    canvas.paste(gradient(W, H, fill_top, fill_bot), (0, 0), fill)


def place(lines, ft, box, align, gap):
    x0, y0, bw, bh = box
    bbs = [ft.getbbox(l) for l in lines]
    hs = [b[3] - b[1] for b in bbs]
    total = sum(hs) + gap * (len(lines) - 1)
    y = y0 + (bh - total) / 2
    out = []
    for l, b, h in zip(lines, bbs, hs):
        w = b[2] - b[0]
        x = x0 + {"left": 0, "center": (bw - w) / 2, "right": bw - w}[align]
        out.append((l, (round(x - b[0]), round(y - b[1])), (round(x), round(y), round(w), round(h))))
        y += h + gap
    return out


def main():
    src, out, p = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    im = cover(Image.open(src).convert("RGB"), p.get("crop_dx", 0.0))
    x0, y0, bw, bh = p["box"]
    # optional soft scrim (a blurred dark ellipse) behind the title for legibility
    if p.get("scrim", 0) > 0:
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).ellipse((x0 - bw * 0.15, y0 - bh * 0.10, x0 + bw * 1.15, y0 + bh * 1.10), fill=int(255 * p["scrim"]))
        m = m.filter(ImageFilter.GaussianBlur(70))
        im.paste(Image.new("RGB", (W, H), tuple(p.get("scrim_rgb", (20, 10, 30)))), (0, 0), m)
    te_lines = TE.split(" ") if p.get("lines", 2) == 2 else [TE]
    en_h = 0.16 * bh if p.get("english", True) else 0
    te_box = (x0, y0, bw, bh - en_h)
    size = fit_size(te_lines, p.get("font", "kohinoor"), bw, (bh - en_h) / len(te_lines) * 0.92)
    ft = font(p.get("font", "kohinoor"), size)
    gap = round(size * p.get("gap", 0.12))
    placed = place(te_lines, ft, te_box, p.get("align", "center"), gap)
    sw = max(4, round(size * 0.055))
    items = [(l, ft, xy, sw) for l, xy, _ in placed]
    if p.get("english", True):
        last = placed[-1][2]
        tx0, tw = min(r[2][0] for r in placed), max(r[2][0] + r[2][2] for r in placed) - min(r[2][0] for r in placed)
        efs = 60
        while efs > 10:
            ef = ImageFont.truetype(EN_FONT[0], efs, index=EN_FONT[1])
            eb = ef.getbbox(EN)
            if eb[2] - eb[0] <= tw * p.get("en_width", 0.92) and eb[3] - eb[1] <= en_h * 0.62:
                break
            efs -= 1
        ew = eb[2] - eb[0]
        ey = last[1] + last[3] + max(14, round(size * 0.14))
        ex = {"left": tx0, "center": tx0 + (tw - ew) / 2, "right": tx0 + tw - ew}[p.get("align", "center")]
        items.append((EN, ef, (round(ex - eb[0]), round(ey - eb[1])), max(2, round(efs * 0.09))))
    draw_text_layer(im, items, tuple(p.get("stroke", (40, 18, 34))), tuple(p.get("fill_top", (255, 246, 214))),
                    tuple(p.get("fill_bot", (247, 190, 82))))
    q = 92
    while True:
        im.save(out, "JPEG", quality=q, optimize=True, progressive=True, subsampling=0)
        if os.path.getsize(out) < 1_900_000 or q <= 70:
            break
        q -= 4
    print(out, f"{os.path.getsize(out)/1e6:.2f} MB", f"q={q}", f"te_size={size}")


if __name__ == "__main__":
    main()
