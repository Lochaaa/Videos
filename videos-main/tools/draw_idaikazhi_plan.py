#!/usr/bin/env python3
"""Draw the idaikazhi layout reference: top-down plan + master-shot cutaway view.

Writes two files:
  <out_dir>/floorplan.png         labelled (for the director and storyboard)
  <out_dir>/floorplan-ref.png     same drawing with no text (image-model reference)

Scale: 1 m = 100 px in the plan. Passage 2.0 m long x 1.0 m wide.
Usage: tools/draw_idaikazhi_plan.py <out_dir>
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BG = (242, 233, 214)
WALL = (150, 84, 52)
WALL_IN = (196, 120, 78)
LIME = (232, 226, 210)
FLOOR = (92, 66, 48)
THATCH = (176, 140, 80)
RAFTER = (110, 82, 48)
WOOD = (96, 58, 32)
DOOR = (120, 74, 40)
THINNAI = (170, 104, 66)
GREEN = (78, 112, 60)
INK = (40, 30, 24)
FIG = (60, 90, 140)


def font(size):
    for f in ["/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc"]:
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def draw(labels: bool) -> Image.Image:
    W, H = 1900, 900
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    f, fs = font(22), font(17)

    # ---------- panel 1: top-down plan (hut 6 m wide x 5 m deep) ----------
    ox, oy, m = 120, 120, 100            # origin (top-left of hut), 1 m = 100 px
    hw, hd, t = 6 * m, 5 * m, 22          # hut width, depth, wall thickness
    d.rectangle((ox, oy, ox + hw, oy + hd), fill=WALL)                     # outer walls
    d.rectangle((ox + t, oy + t, ox + hw - t, oy + hd - t), fill=WALL_IN)  # interior
    cx = ox + hw // 2
    # passage: 1 m wide, 2 m long, running in from the front door (bottom wall)
    px0, px1 = cx - m // 2, cx + m // 2
    py1 = oy + hd - t                     # inner face of front wall
    py0 = py1 - int(1.8 * m)              # inner door end (1.8 m: one body length)
    d.rectangle((px0 - t, py0, px0, py1), fill=WALL)                        # passage west wall
    d.rectangle((px1, py0, px1 + t, py1), fill=WALL)                        # passage east wall
    d.rectangle((px0, py0, px1, py1), fill=FLOOR)                           # passage floor
    d.rectangle((px0 - t, py0 - t, px1 + t, py0), fill=WALL)               # wall with inner door
    d.rectangle((px0 + 20, py0 - t, px1 - 20, py0), fill=DOOR)             # inner door
    d.rectangle((px0 + 15, oy + hd - t, px1 - 15, oy + hd), fill=DOOR)     # front door
    d.rectangle((px0 - t - 8, py0 + 70, px0 - t + 4, py0 + 110), fill=(255, 200, 90))  # niche (west wall)
    # thinnai either side of the door, outside
    d.rectangle((ox + 40, oy + hd, px0 - 25, oy + hd + 45), fill=THINNAI)
    d.rectangle((px1 + 25, oy + hd, ox + hw - 40, oy + hd + 45), fill=THINNAI)
    # tulasi madam in the yard
    d.rectangle((cx + 130, oy + hd + 110, cx + 180, oy + hd + 160), fill=(160, 90, 60))
    d.ellipse((cx + 140, oy + hd + 98, cx + 170, oy + hd + 125), fill=GREEN)
    # scale figures inside the passage: three standing (circles)
    # three standing in a small circle, the presence in the centre
    pc = (cx, (py0 + py1) // 2)
    d.ellipse((pc[0] - 14, pc[1] - 14, pc[0] + 14, pc[1] + 14), fill=(255, 196, 70))
    # approved positions: Poigai inner-door side, Bhoothathalvar back (niche wall, west), Peyalvar front-door side
    circ = {"POIGAI": (cx + 16, py0 + 38), "BHOOTHAM": (cx - 24, pc[1]), "PEY": (cx + 16, py1 - 38)}
    for nm, (fx_, fy_) in circ.items():
        d.ellipse((fx_ - 21, fy_ - 21, fx_ + 21, fy_ + 21), outline=FIG, width=4)
        if labels:
            d.text((fx_ + 48, fy_ - 9), nm, fill=INK, font=fs)
    # camera for the master shot: east of the passage, looking west at the niche wall
    camx, camy = px1 + 95, (py0 + py1) // 2
    d.polygon([(camx, camy), (camx + 46, camy - 26), (camx + 46, camy + 26)], fill=INK)
    d.line([(camx, camy - 30), (px0 + 10, py0 + 5)], fill=INK, width=2)
    d.line([(camx, camy + 30), (px0 + 10, py1 - 5)], fill=INK, width=2)

    # ---------- panel 2: master-shot cutaway view of the passage ----------
    vx, vy, vw, vh = 960, 120, 820, 600
    d.rectangle((vx, vy, vx + vw, vy + vh), fill=WALL_IN)                  # far wall (niche wall)
    d.rectangle((vx, vy + vh - 110, vx + vw, vy + vh), fill=LIME)          # lime-washed lower band
    d.polygon([(vx - 40, vy + vh), (vx + vw + 40, vy + vh), (vx + vw + 90, vy + vh + 80), (vx - 90, vy + vh + 80)], fill=FLOOR)  # floor
    # thatch + rafters overhead
    d.polygon([(vx - 60, vy), (vx + vw + 60, vy), (vx + vw + 20, vy - 70), (vx - 20, vy - 70)], fill=THATCH)
    for i in range(9):
        x = vx + i * vw // 8
        d.line([(x, vy - 66), (x, vy + 6)], fill=RAFTER, width=7)
    # front door at LEFT end, inner door at RIGHT end (end walls seen in perspective)
    d.polygon([(vx - 60, vy - 10), (vx, vy), (vx, vy + vh), (vx - 60, vy + vh + 40)], fill=WALL)
    d.polygon([(vx - 52, vy + 150), (vx - 6, vy + 160), (vx - 6, vy + vh - 4), (vx - 52, vy + vh + 30)], fill=DOOR)
    d.polygon([(vx + vw, vy), (vx + vw + 60, vy - 10), (vx + vw + 60, vy + vh + 40), (vx + vw, vy + vh)], fill=WALL)
    d.polygon([(vx + vw + 6, vy + 160), (vx + vw + 52, vy + 150), (vx + vw + 52, vy + vh + 30), (vx + vw + 6, vy + vh - 4)], fill=DOOR)
    # arched niche with a clay lamp, centre-right, shoulder height
    nx, ny = vx + vw * 0.62, vy + 230
    d.rectangle((nx - 42, ny, nx + 42, ny + 70), fill=(110, 60, 36))
    d.pieslice((nx - 42, ny - 42, nx + 42, ny + 42), 180, 360, fill=(110, 60, 36))
    d.ellipse((nx - 22, ny + 48, nx + 22, ny + 66), fill=(150, 70, 40))
    # three standing figure OUTLINES for scale: they fill the passage, heads just below the rafters
    # three in a tight circle: two near the camera at the sides, one behind in the middle; the presence glows in the centre
    for gx_ in range(4, 0, -1):
        r_ = 30 * gx_
        d.ellipse((vx + 410 - r_, vy + 430 - r_, vx + 410 + r_, vy + 430 + r_), fill=(min(255, 200 + 12 * (4 - gx_)), min(255, 150 + 20 * (4 - gx_)), 60))
    for fx, top, w_ in ((vx + 410, vy + 40, 90), (vx + 190, vy + 20, 110), (vx + 630, vy + 20, 110)):
        d.ellipse((fx - w_ // 2, top, fx + w_ // 2, top + 100), outline=FIG, width=6)
        d.rounded_rectangle((fx - w_, top + 105, fx + w_, vy + vh + 10), radius=50, outline=FIG, width=6)

    if labels:
        d.text((ox, 8), "PLAN. Idaikazhi about 1.7 m x 0.9 m, very low ceiling, low doors.", fill=INK, font=f)
        d.text((px0 - 70, oy + hd + 50), "FRONT DOOR", fill=INK, font=fs)
        d.text((px0 - 50, py0 - 50), "INNER DOOR", fill=INK, font=fs)
        d.text((ox + 45, oy + hd + 12), "thinnai", fill=INK, font=fs)
        d.text((px1 + 30, oy + hd + 12), "thinnai", fill=INK, font=fs)
        d.text((cx + 190, oy + hd + 120), "tulasi madam", fill=INK, font=fs)
        d.text((px0 - 130, py0 + 75), "niche", fill=INK, font=fs)
        d.text((camx + 55, camy - 12), "MASTER CAMERA", fill=INK, font=fs)
        d.text((ox + 60, oy + 60), "inner rooms (west)", fill=INK, font=fs)
        d.text((px1 + 50, oy + 60), "inner rooms (east)", fill=INK, font=fs)
        d.text((vx, 8), "MASTER SHOT (cutaway, looking at the niche wall)", fill=INK, font=f)
        d.text((vx - 95, vy + vh + 90), "FRONT DOOR (arrivals)", fill=INK, font=fs)
        d.text((vx + vw - 230, vy + vh + 90), "INNER DOOR", fill=INK, font=fs)
        d.text((nx - 30, ny - 70), "niche + lamp", fill=INK, font=fs)
        d.text((vx + 200, vy + vh + 120), "1 lies · 2 sit facing · 3 stand in a circle, presence at centre", fill=INK, font=fs)
    return im


def main(out_dir: str) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    draw(True).save(out / "floorplan.png")
    draw(False).save(out / "floorplan-ref.png")
    print(out / "floorplan.png", out / "floorplan-ref.png")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
