#!/usr/bin/env python3
"""S07-460: paint out the stem that hangs below the chest tiruman (director 2026-11-23, S07-v001 @4:50:
"remove exntended protrusion of thiruman on chest").

The chest mark must be a broad, nearly rectangular patch with a flat bottom (cast rules, mark 4). In the keyframe and
in every frame of the Seedance take the patch has a tapered white stem (~17 x 28 px) hanging from the centre of its base
(x ~854-871, y ~684-712), like the forehead namam's padam. Only that stem is removed; the patch, its red line, the
beads and the skin around are untouched.

Per frame (the body is near-still, the mark moves 1-2 px): the base line of the patch is measured on the columns
just left and right of the stem and interpolated across it; pale clay pixels (blue channel high on the orange skin)
BELOW that line inside a small box are the stem (dilated 2 px for the soft edge). Each masked row is filled by linear
interpolation between the skin just left and right of the stem (never from the white patch above), and the skin's
own watercolour texture (high-pass, clipped) is mirrored in from both sides and cross-faded. ~1.5 px feathered edge.
Output is a new file. Usage: stem_out.py in.mp4 out.mp4 [--preview frame_index out.png]"""
import subprocess, sys, json
import numpy as np, cv2

src, dst = sys.argv[1], sys.argv[2]
W, H, FPS = 1920, 1080, 24
BX0, BX1, BY0, BY1 = 844, 882, 668, 724      # search box for the stem (bead chain starts below/at the sides)
SX0, SX1 = 852, 874                           # stem columns (measured 854-871 in all 169 frames) +-2
LCOL, RCOL = range(838, 851), range(875, 885)  # base-line reference columns left / right of the stem
PALE = 58                                     # blue level: skin ~20-40, clay ~130-155, soft edge in between


def base_bottom(b, cols):
    ys = []
    for x in cols:
        c = np.where(b[650:700, x] > 80)[0]
        if len(c):
            ys.append(650 + c.max())
    return float(np.median(ys))


def fix(f, info=None):
    b = f[..., 0].astype(int)                         # BGR: channel 0 = blue
    yl, yr = base_bottom(b, LCOL), base_bottom(b, RCOL)
    xl, xr = np.mean(list(LCOL)), np.mean(list(RCOL))
    m = np.zeros((H, W), bool)
    for x in range(BX0, BX1):
        yb = yl + (yr - yl) * (x - xl) / (xr - xl)     # interpolated base line at this column
        y0 = int(np.floor(yb)) + 1
        col = b[y0:BY1, x] > PALE
        m[y0:BY1, x] = col
    # keep only the component(s) touching the stem columns (not bead highlights at the box edge)
    k, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    keep = np.zeros_like(m)
    for i in range(1, k):
        x, y, w, h, a = st[i]
        if x < SX1 and x + w > SX0 and a >= 6:
            keep |= lab == i
    m = cv2.dilate(keep.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    # never touch the patch: clip the dilation to strictly below the base line
    for x in range(BX0 - 3, BX1 + 3):
        yb = yl + (yr - yl) * (x - xl) / (xr - xl)
        m[:int(np.floor(yb)) + 1, x] = False
    if not m.any():
        if info is not None: info.update(px=0, yl=yl, yr=yr)
        return f
    out = f.astype(np.float32)
    ff = f.astype(np.float32)
    hp = ff - cv2.GaussianBlur(ff, (0, 0), 3.0)
    hp = np.clip(hp, -14, 14)
    ys = np.where(m.any(1))[0]
    for y in ys:
        xs = np.where(m[y])[0]
        a0, a1 = xs.min(), xs.max()
        L = ff[y, a0 - 4:a0].mean(0); R = ff[y, a1 + 1:a1 + 5].mean(0)
        n = a1 - a0 + 1
        for x in range(a0, a1 + 1):
            t = (x - a0 + 0.5) / n
            base = L * (1 - t) + R * t
            d = x - a0
            tl = hp[y, max(a0 - 1 - d, 0)]; tr = hp[y, min(a1 + 1 + (a1 - x), W - 1)]
            out[y, x] = base + tl * (1 - t) + tr * t
    soft = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.4)
    soft = np.maximum(soft, cv2.erode(m.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32))[..., None]
    res = ff * (1 - soft) + out * soft
    if info is not None: info.update(px=int(m.sum()), yl=yl, yr=yr)
    return np.clip(res, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    prev = None
    if "--preview" in sys.argv:
        k = sys.argv.index("--preview"); prev = (int(sys.argv[k + 1]), sys.argv[k + 2])
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                          stdout=subprocess.PIPE, stdin=subprocess.DEVNULL)
    wr = None
    if prev is None:
        wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", dst],
                              stdin=subprocess.PIPE)
    n, log = 0, []
    while True:
        buf = rd.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
        info = {}
        o = fix(f, info)
        log.append((n, info.get("px"), round(info.get("yl", 0), 1), round(info.get("yr", 0), 1)))
        if prev is not None and n == prev[0]:
            crop = np.concatenate([f[600:740, 790:930], o[600:740, 790:930]], 1)
            cv2.imwrite(prev[1], cv2.resize(crop, None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST)); break
        if wr: wr.stdin.write(o.tobytes())
        n += 1
    if wr: wr.stdin.close(); wr.wait()
    rd.kill()
    px = [l[1] for l in log]
    print("frames", len(log), "masked px min/max", min(px), max(px), "zero-mask frames", [l[0] for l in log if not l[1]])
    print("sample", log[::24])
