#!/usr/bin/env python3
"""S05-080 glow removal, step 1: build the clean plate of the static background (no generation, free).
Director note 2026-11-23 on S05-v004 @0:42: "remove the faint glow". From frame T0 (~2.0 s) of the raw Wan take a
glowing white human figure of light grows on the road at frame left and washes the left half of the picture (banyan,
road, canal, paddy, the cloth and jewel chest) with warm light. Camera locked; the left background never moves.
  T0     first frame whose far road under the figure (x 380-620, y 300-420) is > 0.6 grey level above its own
         frames 45-55 (= frame 61; the plate uses frames <= T0-1 only).
  L      median of frames 120-149 (couple static, glow at full strength).
  ML     the couple in L (GrabCut seeded with NCC(E, L): low NCC = person in either plate; sure-background seeds only
         15 px away from any outline), closed with a 21 px ellipse, holes filled, dilated 2 px (the ink outline).
  plate  frame T0-1 wherever it is background: x < 825 (the elder's hand is at x >= 832 then) or NCC(frame, L) > 0.65
         (eroded 4 px); then, per pixel, the LATEST earlier frame in which it is background (same test). Pixels never
         seen clean before T0 (behind the elder's early pose, open in L) are taken from the FIRST frame t in T0..110 in
         which they are open background (structure stable over the next 4 and 8 frames: NCC > 0.8 / 0.75, and NCC with
         L > 0.4; eroded 4 px), de-glowed by a local linear colour map frame_t -> plate fitted on the pixels already
         known around them (the glow is still weak when the elder's hand lifts, so the map is near identity). Any pixel
         still unknown after that: L de-glowed the same way. Pixels of the couple in L (ML) stay empty (never pasted).
         In the 15 px band around ML (GrabCut can leave a few px of the elder's outline outside ML, e.g. the dhoti's red
         border corner, and an outline of the moving elder can line up with his late outline and fool NCC) a pixel
         gets plate data only from an early frame whose colour is also within 25 levels of de-glowed L, or from the
         stability test in frames T0..90 while the elder is still moving (from ~93 he holds still and would pass it);
         band pixels never seen as background get de-glowed L like the rest. (Where that is a sliver of the elder's
         own outline, render_fix.py's pixel matte only pastes it in frames that show that same outline.)
Writes plate.png, plate-valid.png, plate-src.png (source frame per pixel; >= T0 = de-glowed from that frame, 255 = de-glowed L), ML.png, build.json."""
import json, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glowlib import read_all, ncc, local_linear, fill_holes

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'S05-080-take-01.mp4')
ZX1 = 1100                                    # the glow spill ends before x ~1050; nothing right of this is touched
for f in ('plate.png', 'ML.png', 'plate-src.png', 'plate-valid.png'):
    if os.path.exists(os.path.join(HERE, f)): sys.exit('REFUSING to overwrite ' + f)
F = read_all(SRC); N, H, W, _ = F.shape
g = F[:, 300:420, 380:620].mean(axis=(1, 2, 3))
base = np.median(g[45:56])
T0 = int(next(t for t in range(50, N) if g[t] > base + 0.6))
L = np.median(F[120:150], axis=0).astype(np.uint8)
E = np.median(F[T0 - 12:T0], axis=0).astype(np.uint8)
xx = np.arange(W)[None, :].repeat(H, 0)

# couple in L: GrabCut on x 700-1600 seeded by NCC(E, L)
nEL = ncc(E, L, 10)
X0, X1 = 700, 1600
m = np.full((H, X1 - X0), cv2.GC_PR_BGD, np.uint8)
nc = nEL[:, X0:X1]; xc = xx[:, X0:X1]
low = cv2.erode((nc < 0.5).astype(np.uint8), np.ones((5, 5), np.uint8))
m[low > 0] = cv2.GC_PR_FGD
m[cv2.erode((nc > 0.8).astype(np.uint8), np.ones((31, 31), np.uint8)) > 0] = cv2.GC_BGD   # sure background only far from any outline
m[xc < 830] = cv2.GC_BGD
m[(xc > 1150) & (low > 0)] = cv2.GC_FGD
bgm, fgm = np.zeros((1, 65)), np.zeros((1, 65))
cv2.grabCut(np.ascontiguousarray(L[:, X0:X1]), m, None, bgm, fgm, 6, cv2.GC_INIT_WITH_MASK)
ML = np.zeros((H, W), np.uint8); ML[:, X0:X1] = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)); ML[:, X1:] = 1
ML = cv2.morphologyEx(ML, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
ML = fill_holes(ML)
ML = cv2.dilate(ML, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))      # include the outer half of the ink line
MLd = cv2.dilate(ML, np.ones((7, 7), np.uint8))
BAND = (cv2.dilate(ML, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))) > 0) & (ML == 0)

# plate: latest clean observation before T0
plate = np.zeros((H, W, 3), np.uint8); src = np.full((H, W), 254, np.uint8); have = np.zeros((H, W), bool)
for f in range(T0 - 1, -1, -1):
    bg = (ncc(F[f], L, 10) > 0.65) & (ML == 0)
    bg = cv2.erode(bg.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    if f == T0 - 1:
        bg |= xx < 825
    new = bg & ~have & ~BAND
    plate[new] = F[f][new]; src[new] = f; have |= new
zone = (xx < ZX1) & (ML == 0)
TL = 110
stage2 = 0
for t in range(T0, TL):
    need = zone & ~have
    if not need.any(): break
    stab = (ncc(F[t], F[t + 4], 10) > 0.8) & (ncc(F[t], F[t + 8], 10) > 0.75) & (ncc(F[t], L, 10) > 0.4)
    bg = cv2.erode((stab & (ML == 0)).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    new = bg & need & (~BAND if t > 90 else True)
    if new.sum() < 50: continue
    fitp = have & bg & (ncc(F[t], plate, 7) > 0.85) & (xx < ZX1 + 200)
    a2, b2 = local_linear(F[t], plate, fitp, radii=(40, 90, 200))
    v = np.clip(a2 * F[t].astype(np.float32) + b2, 0, 255).astype(np.uint8)
    plate[new] = v[new]; src[new] = t; have |= new; stage2 += int(new.sum())
known = have & (MLd == 0) & (xx < ZX1 + 200)
# de-glow L where the plate is still unknown: plate ~ a*L + b, fitted on the pixels known in both
a, b = local_linear(L, plate, known & ~(xx < 760) | (known & (xx >= 600)))
dg = np.clip(a * L.astype(np.float32) + b, 0, 255).astype(np.uint8)
dgb = cv2.GaussianBlur(dg.astype(np.float32), (0, 0), 2)
band_early = 0
for f in range(T0 - 1, -1, -1):
    need = BAND & zone & ~have
    bg = (ncc(F[f], L, 10) > 0.65) & (ML == 0)
    bg = cv2.erode(bg.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    close = np.abs(cv2.GaussianBlur(F[f].astype(np.float32), (0, 0), 2) - dgb).mean(2) < 25
    new = bg & close & need
    plate[new] = F[f][new]; src[new] = f; have |= new; band_early += int(new.sum())
unk = zone & ~have
plate[unk] = dg[unk]; src[unk] = 255
# check the de-glow model where the truth is known (x 760-1100, known pixels): residual grey error
chk = known & (xx >= 760) & (xx < ZX1)
err = np.abs(grey_err := (dg.astype(np.float32) - plate.astype(np.float32)).mean(2))[chk]
cv2.imwrite(os.path.join(HERE, 'plate.png'), plate)
cv2.imwrite(os.path.join(HERE, 'plate-src.png'), src)
cv2.imwrite(os.path.join(HERE, 'ML.png'), ML * 255)
cv2.imwrite(os.path.join(HERE, 'plate-valid.png'), ((have | unk) * 255).astype(np.uint8))
band_empty = int((BAND & zone & ~have).sum())
cv2.imwrite(os.path.join(HERE, 'deglow-L.png'), dg)
info = dict(T0=T0, stage2_px=stage2, band_px=int((BAND & zone).sum()), band_early_px=band_early, band_empty_px=band_empty, glow_zone_means=[round(float(x), 2) for x in g[T0 - 4:T0 + 6]], base=round(float(base), 2),
            unknown_px=int(unk.sum()), zone_px=int(zone.sum()),
            deglow_check_mean_abs_err=round(float(err.mean()), 2), deglow_check_p95=round(float(np.percentile(err, 95)), 2),
            src_hist={int(k): int(v) for k, v in zip(*np.unique(src[zone], return_counts=True))})
json.dump(info, open(os.path.join(HERE, 'build.json'), 'w'), indent=1)
print(json.dumps(info)[:1500])
