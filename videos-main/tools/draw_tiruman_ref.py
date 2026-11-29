#!/usr/bin/env python3
"""Draw the Thenkalai tiruman shape-and-placement diagram used as a reference image.

Panel 1: forehead namam: a squared U (flat base, sharp corners), short stem onto the nose, red centre line.
Panel 2: front torso: upper arms (broad, from the top of the arm), chest (broad), neck (3 short
         rectangles, side ones tilted in), belly (3 long narrow flat-bottomed U's, close together).
Panel 3: back torso: back of the neck and lower back.
All marks are hand-applied clay with rough edges and a red centre line. No text on purpose
(image models copy lettering).

Usage: tools/draw_tiruman_ref.py <out.png>
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 2450, 900
CREAM = (239, 227, 204)
SKIN = (168, 113, 74)
HAIR = (34, 26, 22)
CLAY = (246, 242, 233)
RED = (205, 72, 40)
DHOTI = (245, 243, 236)
rng = np.random.default_rng(7)


def roughen(mask: Image.Image, amount: float = 0.55, blur: float = 2.2) -> Image.Image:
    """Turn a crisp shape mask into a hand-applied clay edge."""
    a = np.asarray(mask.filter(ImageFilter.GaussianBlur(blur)), dtype=np.float32)
    noise = rng.normal(0, 1, a.shape).astype(np.float32)
    noise = np.asarray(Image.fromarray(((noise * 40) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), dtype=np.float32) - 128
    out = ((a + noise * amount * 3) > 128).astype(np.uint8) * 255
    return Image.fromarray(out).filter(ImageFilter.GaussianBlur(0.8))


def clay_layer(mask: Image.Image) -> Image.Image:
    """White clay with faint texture, alpha from the mask."""
    tex = rng.uniform(0.82, 1.0, (H, W)).astype(np.float32)
    tex = np.asarray(Image.fromarray((tex * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32) / 255
    alpha = (np.asarray(mask, dtype=np.float32) * tex).clip(0, 255).astype(np.uint8)
    layer = Image.new("RGBA", (W, H), CLAY + (0,))
    layer.putalpha(Image.fromarray(alpha))
    return layer


def patch(d: ImageDraw.ImageDraw, cx: float, cy: float, top_w: float, bot_w: float, h: float, angle_deg: float = 0.0):
    """Filled clay patch (rectangle when top_w == bot_w), optionally rotated."""
    t = np.deg2rad(angle_deg)
    pts = [(-top_w / 2, -h / 2), (top_w / 2, -h / 2), (bot_w / 2, h / 2), (-bot_w / 2, h / 2)]
    rot = [(cx + x * np.cos(t) - y * np.sin(t), cy + x * np.sin(t) + y * np.cos(t)) for x, y in pts]
    rot = [(x + rng.normal(0, 1.5), y + rng.normal(0, 1.5)) for x, y in rot]
    d.polygon(rot, fill=255)
    return (cx, cy, h, t)


def flat_u(d: ImageDraw.ImageDraw, cx: float, top: float, h: float, inner_w: float, arm_w: float):
    """U with straight arms, a FLAT horizontal base and sharp corners."""
    left = cx - inner_w / 2 - arm_w
    right = cx + inner_w / 2 + arm_w
    j = lambda: rng.normal(0, 0.8)
    d.polygon([(left + j(), top + j()), (left + arm_w + j(), top + j()), (left + arm_w + j(), top + h - arm_w + j()),
               (right - arm_w + j(), top + h - arm_w + j()), (right - arm_w + j(), top + j()), (right + j(), top + j()),
               (right + j(), top + h + j()), (left + j(), top + h + j())], fill=255)
    return (cx, top + (h - arm_w) / 2, h - arm_w - 6, 0.0)


def red_line(d: ImageDraw.ImageDraw, cx: float, cy: float, h: float, t: float, width: int, extend: bool = False):
    """Red srichurnam line. extend=True: straight, slightly longer than the white mark (body marks)."""
    n = 12
    # body marks: from 20% above the bottom edge up to slightly beyond the top edge (y grows downward)
    y_top, y_bot = (-h / 2 - 0.08 * h, h / 2 - 0.20 * h) if extend else (-h / 2 * 0.82, h / 2 * 0.82)
    pts = []
    for i in range(n + 1):
        yy = y_top + (y_bot - y_top) * i / n
        xx = 0.0 if extend else rng.normal(0, 0.8)
        pts.append((cx + xx * np.cos(t) - yy * np.sin(t), cy + xx * np.sin(t) + yy * np.cos(t)))
    d.line(pts, fill=RED + (235,), width=width, joint="curve")


def torso(base: ImageDraw.ImageDraw, cx: int, back: bool) -> None:
    base.ellipse((cx - 70, 60, cx + 70, 210), fill=HAIR if back else SKIN)                 # head
    if not back:
        base.chord((cx - 72, 52, cx + 72, 170), 180, 360, fill=HAIR)
    else:
        base.ellipse((cx - 30, 40, cx + 30, 90), fill=HAIR)                                  # top-knot
    base.rectangle((cx - 40, 190, cx + 40, 280), fill=SKIN)                                 # neck
    base.polygon([(cx - 175, 270), (cx + 175, 270), (cx + 140, 740), (cx - 140, 740)], fill=SKIN)
    for sx in (-1, 1):
        base.polygon([(cx + sx * 175, 270), (cx + sx * 235, 300), (cx + sx * 262, 640),
                      (cx + sx * 215, 650), (cx + sx * 172, 380)], fill=SKIN)
    if not back:
        base.ellipse((cx - 7, 600, cx + 7, 614), fill=(110, 70, 45))                        # navel
    else:
        base.line([(cx, 290), (cx, 700)], fill=(140, 92, 60), width=3)                      # spine hint
    base.rectangle((cx - 150, 740, cx + 150, 800), fill=DHOTI)                              # dhoti waist


def main(out: str) -> None:
    img = Image.new("RGBA", (W, H), CREAM + (255,))
    base = ImageDraw.Draw(img)

    # ---------- panel 1: face with the forehead namam ----------
    fx, fy = 330, 470
    base.ellipse((fx - 210, fy - 300, fx + 210, fy + 270), fill=SKIN)
    base.chord((fx - 215, fy - 330, fx + 215, fy - 150), 180, 360, fill=HAIR)
    for sx in (-1, 1):
        base.arc((fx + sx * 95 - 55, fy - 40, fx + sx * 95 + 55, fy + 10), 200, 340, fill=HAIR, width=7)
        base.ellipse((fx + sx * 95 - 34, fy + 18, fx + sx * 95 + 34, fy + 40), fill=(40, 30, 25))
    base.line([(fx, fy + 30), (fx - 14, fy + 120), (fx + 6, fy + 128)], fill=(120, 76, 48), width=5)
    base.arc((fx - 45, fy + 150, fx + 45, fy + 190), 20, 160, fill=(110, 50, 40), width=6)

    m = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(m)
    top_y, base_y = fy - 228, fy - 18
    namam = flat_u(md, fx, top_y, base_y - top_y, inner_w=40, arm_w=30)                     # squared U
    md.polygon([(fx - 15, base_y - 4), (fx + 15, base_y - 4), (fx + 10, fy + 72), (fx - 10, fy + 72)], fill=255)  # stem
    img.alpha_composite(clay_layer(roughen(m, 0.7, 1.6)))
    rl = ImageDraw.Draw(img)
    red_line(rl, namam[0], namam[1], namam[2], 0.0, 11)

    # ---------- panel 2: front torso ----------
    cx = 1010
    torso(base, cx, back=False)
    m2 = Image.new("L", (W, H), 0)
    d2 = ImageDraw.Draw(m2)
    marks = [
        patch(d2, cx, 250, 24, 24, 24),               # throat centre: short upright rectangle
        patch(d2, cx - 30, 247, 16, 16, 20, 18),      # neck left: short rectangle, top tilted in
        patch(d2, cx + 30, 247, 16, 16, 20, -18),     # neck right
        patch(d2, cx, 372, 76, 70, 104),              # chest centre: broad
        patch(d2, cx - 228, 362, 42, 38, 110, 9),    # on the OUTER SIDE of the arm: only its edge shows from the front     # upper arm left: broad, from the top of the arm
        patch(d2, cx + 228, 362, 42, 38, 110, -9),    # upper arm right
    ]
    belly = []
    for bx_, top_, h_ in [(cx, 624, 96), (cx - 33, 619, 92), (cx + 33, 619, 92)]:   # centre one slightly lower
        flat_u(d2, bx_, top_, h_, inner_w=8, arm_w=7)
        belly.append((bx_, top_ + h_ / 2, h_, 0.0))

    # ---------- panel 3: back torso ----------
    bx = 1600
    torso(base, bx, back=True)
    back = [
        patch(d2, bx, 238, 26, 26, 30),               # back of the neck
        patch(d2, bx, 650, 60, 54, 92),               # lower back
    ]

    # ---------- panel 4: side view (profile, facing right) ----------
    sx = 2170
    base.ellipse((sx - 70, 60, sx + 70, 210), fill=SKIN)
    base.chord((sx - 72, 52, sx + 72, 170), 180, 360, fill=HAIR)
    base.pieslice((sx - 90, 60, sx + 10, 200), 90, 270, fill=HAIR)            # back of the head
    base.ellipse((sx - 95, 70, sx - 45, 120), fill=HAIR)                        # topknot
    base.rectangle((sx - 40, 190, sx + 35, 280), fill=SKIN)                     # neck
    base.polygon([(sx - 85, 270), (sx + 70, 270), (sx + 80, 420), (sx + 70, 740), (sx - 75, 740), (sx - 95, 420)], fill=SKIN)  # torso in profile
    base.rounded_rectangle((sx - 40, 285, sx + 40, 660), radius=36, fill=(150, 98, 64))  # near arm, hanging
    base.rectangle((sx - 85, 740, sx + 85, 800), fill=DHOTI)
    side = [
        patch(d2, sx, 365, 58, 52, 116, 0),           # outer-side arm mark: fully visible from the side
        patch(d2, sx + 12, 246, 16, 16, 20, -14),     # side-of-neck mark
    ]
    marks = marks + side
    img.alpha_composite(clay_layer(roughen(m2, 1.0, 2.4)))
    d3 = ImageDraw.Draw(img)
    for mx, my, mh, mt in marks + back:
        red_line(d3, mx, my, mh, mt, 4 if mh < 60 else 6, extend=True)
    for mx, my, mh, mt in belly:
        red_line(d3, mx, my, mh, mt, 3, extend=True)

    img.convert("RGB").save(out)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "style/refs/tiruman-thenkalai-diagram.png")
