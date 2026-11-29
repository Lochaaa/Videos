#!/usr/bin/env python3
"""S05-230 glow removal (no generation, free). Director note 2026-11-23 on S05-v004 @1:51: "remove the same glow".
From frame T0 (1.5 s) of the raw Wan take a glowing figure of light grows on the track in the background centre
(x ~440-700) and washes the banyan, track, canal, the hand, the landed sword and the near foot with warm light.
Camera locked; after ~frame 40 NOTHING in the picture moves (hand / sword / legs: phase-correlation shift frame 44 -> 89
<= 0.08 px; only the glow grows and the sword's dust puff fades a little), so the clean plate is simply frame T0-1.
  T0     first frame whose glow zone (x 430-700, y 250-830) is > 1.0 grey level above the mean of the 5 frames before.
  L      median of frames 70-89 (glow at full strength).
  spill  |L - plate| (mean of channels), Gaussian sigma 9: the region R where the glow changed the picture by more
         than 3 levels (incl. the figure), closed, dilated 25 px, feathered (sigma 15) -> weight w.
  out    frames < T0 untouched; frames >= T0: frame * (1 - w) + plate * w.
The hand, the landed sword and the near foot lie inside R: they are taken from frame T0-1 of the take itself (same
drawing, same place, without the glow's light on them). The far parts of the legs, shield and sky (spill < 3 levels)
stay the take's own pixels. Output is a new file (refuses to overwrite).
Usage: fix_glow.py <in.mp4> <out.mp4>"""
import json, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glowlib import read_all, writer

HERE = os.path.dirname(os.path.abspath(__file__))
src, dst = sys.argv[1], sys.argv[2]
if os.path.exists(dst): sys.exit('REFUSING to overwrite ' + dst)
F = read_all(src); N, H, W, _ = F.shape
g = F[:, 250:830, 430:700].mean(axis=(1, 2, 3))
T0 = int(next(t for t in range(30, N) if g[t] > g[t - 5:t].mean() + 1.0))
plate = F[T0 - 1].astype(np.float32)
L = np.median(F[70:90], axis=0).astype(np.float32)
spill = cv2.GaussianBlur(np.abs(L - plate).mean(2), (0, 0), 9)
R = (spill > 3.0).astype(np.uint8)
R = cv2.morphologyEx(R, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
R = cv2.dilate(R, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (51, 51)))
w = np.clip(cv2.GaussianBlur(R.astype(np.float32), (0, 0), 15), 0, 1)
cv2.imwrite(os.path.join(HERE, 'plate.png'), plate.astype(np.uint8))
cv2.imwrite(os.path.join(HERE, 'weight.png'), (w * 255).astype(np.uint8))
cv2.imwrite(os.path.join(HERE, 'spill.png'), np.clip(spill * 4, 0, 255).astype(np.uint8))
wr = writer(dst, W, H, 30, src)
w3 = w[..., None]
for t in range(N):
    if t < T0:
        out = F[t]
    else:
        out = np.clip(np.round(F[t] * (1 - w3) + plate * w3), 0, 255).astype(np.uint8)
    wr.stdin.write(np.ascontiguousarray(out).tobytes())
wr.stdin.close(); wr.wait()
# spill left outside the replaced area (where w < 0.5) at full glow
outside = w < 0.02
info = dict(T0=T0, glow_zone=[round(float(x), 1) for x in g[T0 - 3:T0 + 4]], replaced_px=int((w > 0.5).sum()),
            untouched_px=int(outside.sum()), spill_outside_max=round(float(spill[outside].max()), 2),
            spill_outside_p99=round(float(np.percentile(spill[outside], 99)), 2))
json.dump(info, open(os.path.join(HERE, 'fix_glow.json'), 'w'), indent=1)
print(json.dumps(info))
