#!/usr/bin/env python3
"""S05-080 glow removal, step 2: composite the clean plate (build_plate.py) behind the couple in every frame >= T0.
Per frame t >= T0, inside the zone x < 1100 (nothing right of it is touched; the replacement fades out over x 1040-1100):
  1. n = NCC(frame, plate, r=7): the background scores high (the glow only changes its local gain/offset);
  2. Q = plate mapped to the frame's own glow-lit colours by a local linear colour map fitted on confident
     background (n > 0.85, eroded), so |frame - Q| is small on background and large on a person, pixel-sharp;
  3. couple matte C = pixels with |frame - Q| > 28 within 25 px of a low-NCC core (n < 0.5, x >= 790), closed,
     holes filled, only components connected to the couple's late silhouette ML (strong glow near the figure's feet
     alters the road's structure and made false "person" blobs there); from frame 94 on, when the elder holds still
     (his left edge stops moving at ~92), C is also limited to within 15 px of ML; feathered (sigma 0.8, NOT
     dilated: a dilated matte kept a halo of glow-lit background around the elder); where the plate has no data
     (the couple in L) C = 1;
  4. out = frame * C + plate * (1 - C).
Frames < T0 are passed through untouched (decode + re-encode only). Output is a new file (refuses to overwrite).
Usage: render_fix.py <in.mp4> <out.mp4> | render_fix.py <in.mp4> --preview f1,f2,... <dir>"""
import json, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glowlib import read_all, writer, ncc, local_linear, fill_holes

HERE = os.path.dirname(os.path.abspath(__file__))
ZX1, FADE0, CORE_X = 1100, 1040, 790
info = json.load(open(os.path.join(HERE, 'build.json'))); T0 = info['T0']
plate = cv2.imread(os.path.join(HERE, 'plate.png'))
ML = cv2.imread(os.path.join(HERE, 'ML.png'), 0) > 0
VALID = cv2.imread(os.path.join(HERE, 'plate-valid.png'), 0) > 0
src = sys.argv[1]
prev = None
if sys.argv[2] == '--preview':
    prev = ([int(x) for x in sys.argv[3].split(',')], sys.argv[4]); os.makedirs(prev[1], exist_ok=True)
elif os.path.exists(sys.argv[2]):
    sys.exit('REFUSING to overwrite ' + sys.argv[2])
F = read_all(src); N, H, W, _ = F.shape
X1 = ZX1
xx = np.arange(X1)[None, :].repeat(H, 0)
fade = np.clip((ZX1 - xx) / float(ZX1 - FADE0), 0, 1).astype(np.float32)        # 1 left of 1040 -> 0 at 1100
P = plate[:, :X1].astype(np.float32)
MLc = ML[:, :X1]
INV = ~VALID[:, :X1]
near_k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (51, 51))
ML15 = cv2.dilate(MLc.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))) > 0
STILL = 94
fill_k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))


def matte(f, t):
    fz = f[:, :X1]
    n = ncc(fz, plate[:, :X1], 7)
    conf = (n > 0.85) & ~INV
    conf = cv2.erode(conf.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    a, b = local_linear(plate[:, :X1], fz, conf, radii=(40, 90, 200))
    Q = a * P + b
    diff = cv2.GaussianBlur(np.abs(fz.astype(np.float32) - Q).max(2), (0, 0), 1.0)
    core = (n < 0.5) & (xx >= CORE_X)
    core = cv2.morphologyEx(core.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    seed = core | INV.astype(np.uint8)
    near = cv2.dilate(seed, near_k) > 0
    C = ((diff > 28) & near & (xx >= CORE_X - 20)) | (cv2.erode(core, fill_k) > 0) | INV
    C = cv2.morphologyEx(C.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    C = fill_holes(C)
    k, lab = cv2.connectedComponents(C)
    keep = np.unique(lab[INV & (C > 0)]); keep = keep[keep > 0]
    C = np.isin(lab, keep).astype(np.uint8)
    if t >= STILL:
        C &= ML15.astype(np.uint8)
    al = np.clip(cv2.GaussianBlur(C.astype(np.float32), (0, 0), 0.8), 0, 1)
    al = np.maximum(al, INV.astype(np.float32))           # never paste where the plate has no data
    return al, n, diff


wr = None if prev else writer(sys.argv[2], W, H, 30, src)
log = []
for t in range(N):
    f = F[t]
    if t < T0:
        out = f
        if prev and t in prev[0]:
            cv2.imwrite(os.path.join(prev[1], f'f{t:03d}-after.png'), out)
    else:
        al, n, diff = matte(f, t)
        w = (1 - al) * fade                                  # weight of the plate
        o = f.astype(np.float32).copy()
        o[:, :X1] = f[:, :X1] * (1 - w[..., None]) + P * w[..., None]
        out = np.clip(np.round(o), 0, 255).astype(np.uint8)
        log.append(dict(t=t, couple_px=int((al > 0.5).sum()), plate_px=int((w > 0.5).sum())))
        if prev and t in prev[0]:
            cv2.imwrite(os.path.join(prev[1], f'f{t:03d}-after.png'), out)
            cv2.imwrite(os.path.join(prev[1], f'f{t:03d}-matte.png'), (al * 255).astype(np.uint8))
    if wr: wr.stdin.write(np.ascontiguousarray(out).tobytes())
    if prev and t >= max(prev[0]): break
if wr: wr.stdin.close(); wr.wait()
print('frames', N, 'T0', T0)
for l in log[::10]: print(json.dumps(l))
