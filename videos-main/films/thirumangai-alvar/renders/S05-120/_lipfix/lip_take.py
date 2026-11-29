#!/usr/bin/env python3
"""S05-120 lip fix, step 2: composite the Codex mouth drawings into the raw Wan take so the bridegroom says
"Nam Kaliyano" (narration N05-012, shot time 3.47-4.39 s; voiced 3.44-4.40 s by its energy envelope).
Director note 2026-11-23 on S05-v004 @0:57: "after perumal laughs, he should say 'nam kaliyan', atleast lips should
move like talking". No generation beyond the free Codex drawings.

Base = take frame 114 (3.80 s; the head has settled after the laugh and holds still 114-135). Drawings are Codex
edits of crop-f114.png (x 700-1212, y 40-552 of frame 114, upscaled 2x), aligned back with seq_clean's SIFT homography
(aligned/*.png, residual <= 0.9 px). Per frame in the window:
  1. track: affine ECC of the frame to the base on the face (x 760-1160, y 70-470) with the mouth/chin zone
     (x 835-1025, y 300-445) masked out, initialised from the previous frame;
  2. warp the drawing patch and the mouth mask into the frame;
  3. colour, two stages per channel: (a) drawing -> base, gain + offset fitted once on the skin ring 4-28 px around the
     mask in base coordinates (Codex's slight colour shift); (b) base -> this frame, gain (limited to 0.85-1.15) +
     offset fitted on the same ring warped into the frame (the frame's own torch flicker and grade);
  4. sharpness: high-pass (sigma 1.2) of the patch scaled to the frame's own level on the ring (ratio 0.6-1.6);
  5. out = frame * (1 - m) + patch * m, m = the mouth mask feathered (sigma 3 px).
The mask (mask-mouth.png, base coordinates) = pixels where any used drawing differs strongly from the base (> 35
levels after a sigma-2 blur: lips, teeth, mouth interior, the smile corners), inside an ellipse along the mouth line
(centre 928,372, 80 x 42 px, tilted -20 deg) and OUTSIDE a protected ellipse over the nose and the tip of the namam
stem (centre 903,343, 40 x 22 px); closed, holes filled, dilated 7 px, feathered sigma 2.5. (A first version that took
every change > 14 levels in the whole mouth zone swallowed the nose, the namam stem tip and an eye corner, because
Codex repaints all of its picture slightly; rejected.) Per frame the mask is extended by the take's OWN mouth where it
differs strongly from the base (frame warped back to the base, > 35 levels, inside a larger mouth ellipse 92 x 50 px,
nose protected, dilated 7 px): at 3.40-3.55 s the end of the laugh is a wider, higher open smile whose right corner
otherwise showed beside the drawn mouth. Everything outside the mask is the take, untouched.
Schedule (shot seconds -> drawing; the shape leads the sound by ~1 frame; on twos after post_look):
  3.40 n | 3.50 a | 3.66 m | 3.80 ka | 3.96 li | 4.06 a (ya) | 4.16 no | 4.36 m (settle) | 4.46 the take's own smile.
Usage: lip_take.py <in.mp4> <out.mp4> | lip_take.py <in.mp4> --preview f1,f2,... <dir>"""
import json, os, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from glowlib import read_all, writer

FPS = 30
CROP = (700, 40, 512)                       # x0, y0, size of crop-f114.png in take pixels (upscaled 2x for Codex)
BASE_T = 114
SHAPES = {'n': 'mouth-01-n.png', 'a': 'mouth-02-a.png', 'm': 'mouth-07-m2.png', 'ka': 'mouth-08-ka2.png',
          'li': 'mouth-05-li.png', 'no': 'mouth-09-no2.png'}
SCHED = [(3.40, 'n'), (3.50, 'a'), (3.66, 'm'), (3.80, 'ka'), (3.96, 'li'), (4.06, 'a'), (4.16, 'no'), (4.36, 'm'),
         (4.46, None)]
FACE = (760, 70, 1160, 470)
MZONE = (835, 300, 1025, 445)


def shape_at(t):
    cur = None
    if t < SCHED[0][0] - 1e-6: return None
    for s, k in SCHED:
        if t >= s - 1e-6: cur = k
    return cur


src = sys.argv[1]
prev = None
if sys.argv[2] == '--preview':
    prev = ([int(x) for x in sys.argv[3].split(',')], sys.argv[4]); os.makedirs(prev[1], exist_ok=True)
elif os.path.exists(sys.argv[2]):
    sys.exit('REFUSING to overwrite ' + sys.argv[2])
F = read_all(src); N, H, W, _ = F.shape
base = F[BASE_T].astype(np.float32)
x0, y0, sz = CROP


def patch_full(p):
    """aligned 1024 drawing -> base frame with the crop region replaced (take pixels elsewhere)."""
    d = cv2.resize(cv2.imread(os.path.join(HERE, 'aligned', p)), (sz, sz), interpolation=cv2.INTER_AREA).astype(np.float32)
    full = base.copy(); full[y0:y0 + sz, x0:x0 + sz] = d
    return full


D = {k: patch_full(p) for k, p in SHAPES.items()}


def grey(a): return cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)


# ---- tracking: base -> frame t (ECC on the face minus the mouth zone)
fx0, fy0, fx1, fy1 = FACE
emask = np.full((fy1 - fy0, fx1 - fx0), 255, np.uint8)
emask[MZONE[1] - fy0:MZONE[3] - fy0, MZONE[0] - fx0:MZONE[2] - fx0] = 0
Tb = cv2.GaussianBlur(grey(base)[fy0:fy1, fx0:fx1], (0, 0), 1.2)


def to_full(w):
    A, t = w[:, :2], w[:, 2]
    o = np.array([fx0, fy0], np.float32)
    return np.hstack([A, (t + o - A @ o)[:, None]]).astype(np.float32)


win = [f for f in range(N) if shape_at(f / FPS) is not None]
warps, ccs = {}, {}
w = np.eye(2, 3, dtype=np.float32)
for f in sorted(win, key=lambda f: abs(f - BASE_T)):      # start at the base frame and walk outwards
    nb = min(warps, key=lambda g: abs(g - f)) if warps else None
    w0 = warps[nb][1].copy() if nb is not None else np.eye(2, 3, dtype=np.float32)
    I = cv2.GaussianBlur(grey(F[f])[fy0:fy1, fx0:fx1], (0, 0), 1.2)
    try:
        cc, ww = cv2.findTransformECC(Tb, I, w0, cv2.MOTION_AFFINE,
                                      (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-7), emask, 5)
    except cv2.error:
        cc, ww = -1.0, w0
    warps[f] = (to_full(ww), ww); ccs[f] = float(cc)

# ---- mouth mask in base coordinates
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def ellipse(cx, cy, ax, ay, ang):
    a = np.deg2rad(ang); u = (xx - cx) * np.cos(a) + (yy - cy) * np.sin(a); v = -(xx - cx) * np.sin(a) + (yy - cy) * np.cos(a)
    return (u / ax) ** 2 + (v / ay) ** 2 <= 1
MOUTH_E = ellipse(928, 372, 80, 42, -20)
MOUTH_E2 = ellipse(928, 368, 92, 50, -20)
NOSE_E = ellipse(903, 343, 40, 22, 0)
acc = np.zeros((H, W), np.float32)
for k, d in D.items():
    acc = np.maximum(acc, cv2.GaussianBlur(np.abs(d - base).max(2), (0, 0), 2))
mz = ((acc > 35) & MOUTH_E & ~NOSE_E).astype(np.uint8)
mz = cv2.morphologyEx(mz, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
from glowlib import fill_holes
mz = fill_holes(mz)
k_, lab, st, _ = cv2.connectedComponentsWithStats(mz)
mz = np.isin(lab, [i for i in range(1, k_) if st[i, 4] > 150]).astype(np.uint8)
mz = cv2.dilate(mz, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
mz = (mz.astype(bool) & ~NOSE_E).astype(np.float32)
msoft = np.clip(cv2.GaussianBlur(mz, (0, 0), 2.5), 0, 1)
cv2.imwrite(os.path.join(prev[1] if prev else HERE, 'mask-mouth.png'), (msoft * 255).astype(np.uint8))
ring_in = cv2.dilate(mz.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
ring_out = cv2.dilate(mz.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (57, 57)))
RING = (ring_out > 0) & (ring_in == 0)
# stage (a): drawing -> base colour fit on the ring (same geometry, static)
D2B = {}
for k, d in D.items():
    D2B[k] = []
    for c in range(3):
        g, o = np.polyfit(d[..., c][RING], base[..., c][RING], 1)
        D2B[k].append((float(g), float(o)))


def hp(a, s=1.2): return a - cv2.GaussianBlur(a, (0, 0), s)


wr = None if prev else writer(sys.argv[2], W, H, FPS, src)
log = []
ys, xs = np.where(ring_out > 0)
bx0, by0, bx1, by1 = xs.min() - 40, ys.min() - 40, xs.max() + 40, ys.max() + 40
for f in range(N):
    fr = F[f]
    k = shape_at(f / FPS)
    if k is None:
        out = fr
    else:
        M = warps[f][0]
        dk = D[k].copy()
        for c in range(3): dk[..., c] = dk[..., c] * D2B[k][c][0] + D2B[k][c][1]
        pw = cv2.warpAffine(dk, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        bw = cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        back = cv2.warpAffine(F[f].astype(np.float32), M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
        own = ((cv2.GaussianBlur(np.abs(back - base).max(2), (0, 0), 2) > 35) & MOUTH_E2 & ~NOSE_E).astype(np.uint8)
        k2, lab2, st2, _ = cv2.connectedComponentsWithStats(own)
        own = np.isin(lab2, [i for i in range(1, k2) if st2[i, 4] > 60]).astype(np.uint8)
        own = (cv2.dilate(own, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))).astype(bool) & ~NOSE_E).astype(np.float32)
        mf = np.maximum(msoft, np.clip(cv2.GaussianBlur(own, (0, 0), 2.5), 0, 1))
        mw = cv2.warpAffine(mf, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
        rw = cv2.warpAffine(RING.astype(np.uint8), M, (W, H), flags=cv2.INTER_NEAREST, borderValue=0) > 0
        ff = fr.astype(np.float32)
        sub = (slice(by0 - 30, by1 + 30), slice(bx0 - 30, bx1 + 30))
        fits = []
        matched = pw[sub].copy()
        for c in range(3):
            a = bw[sub][..., c][rw[sub]]; t_ = ff[sub][..., c][rw[sub]]
            g, o = np.polyfit(a, t_, 1)
            g = float(np.clip(g, 0.85, 1.15)); o = float(np.median(t_ - g * a))
            matched[..., c] = pw[sub][..., c] * g + o
            fits.append((round(g, 3), round(o, 1)))
        r1 = hp(ff[sub])[rw[sub]].std(); r2 = hp(matched)[rw[sub]].std()
        ratio = float(np.clip(r1 / max(r2, 1e-3), 0.6, 1.6))
        matched = matched + (ratio - 1.0) * hp(matched)
        o_ = ff.copy()
        m3 = mw[sub][..., None]
        o_[sub] = ff[sub] * (1 - m3) + np.clip(matched, 0, 255) * m3
        out = np.clip(np.round(o_), 0, 255).astype(np.uint8)
        log.append(dict(f=f, t=round(f / FPS, 3), shape=k, own_mouth_px=int(own.sum()), cc=round(ccs[f], 4), dx=round(float(M[0, 2]), 2),
                        dy=round(float(M[1, 2]), 2), fit=fits, sharp=round(ratio, 3),
                        leak=round(float(mw.sum() - mw[sub].sum()), 3)))
    if prev and f in prev[0]:
        cv2.imwrite(os.path.join(prev[1], f'f{f:03d}.png'), out)
    if wr: wr.stdin.write(np.ascontiguousarray(out).tobytes())
if wr: wr.stdin.close(); wr.wait()
print('frames', N, 'window', win[0], '-', win[-1], 'ECC cc min', round(min(ccs.values()), 4))
for l in log: print(json.dumps(l))
