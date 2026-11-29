#!/usr/bin/env python3
"""S05-080 QA: full-frame residue scan of the fixed take against the raw take.
For every frame: (a) glow-zone means (x 300-750, y 250-800; far road x 380-620, y 300-420; banyan x 0-600, y 0-300;
cloth x 500-800, y 800-1000) in the raw and fixed take; (b) in the background left of the couple (x < 790 for all
frames, x < 940 from frame 94 when the elder sits at x >= 975) the largest connected blob that is > 12 grey levels
brighter than the clean plate (_glowfix/plate.png; a residue of the glow would show up as a bright blob), and
the mean / p99 absolute difference to the plate there;
(c) outside the glow zone (x >= 1100) the max per-pixel difference fixed vs raw (must be re-encode noise only)."""
import sys, json
import numpy as np, cv2
sys.path.insert(0, '_glowfix')
from glowlib import read_all
A = read_all(sys.argv[1]).astype(np.int16); B = read_all(sys.argv[2]).astype(np.int16)
regs = {'glow': (300, 250, 750, 800), 'far_road': (380, 300, 620, 420), 'banyan': (0, 0, 600, 300), 'cloth': (500, 800, 800, 1000)}
ref = cv2.imread('_glowfix/plate.png').astype(np.float32).mean(2)
rows = []
for t in range(len(B)):
    r = {'t': t}
    for k, (x0, y0, x1, y1) in regs.items():
        r[k] = (round(float(A[t, y0:y1, x0:x1].mean()), 1), round(float(B[t, y0:y1, x0:x1].mean()), 1))
    xm = 940 if t >= 94 else 790
    d = cv2.GaussianBlur((B[t].mean(2) - ref).astype(np.float32), (0, 0), 2)[:, :xm]
    m = (d > 12).astype(np.uint8)
    k, lab, st, _ = cv2.connectedComponentsWithStats(m)
    r['blob'] = int(st[1:, 4].max()) if k > 1 else 0
    ad = np.abs(B[t].mean(2) - ref)[:, :xm]
    r['vs_plate_mean'] = round(float(ad.mean()), 2); r['vs_plate_p99'] = round(float(np.percentile(ad, 99)), 1)
    r['right_maxdiff'] = int(np.abs(A[t, :, 1100:] - B[t, :, 1100:]).max())
    r['right_p999'] = float(np.percentile(np.abs(A[t, :, 1100:] - B[t, :, 1100:]), 99.9))
    rows.append(r)
for r in rows[::6] + [rows[-1]]: print(json.dumps(r))
print('max bright blob (px) frames 61+:', max(r['blob'] for r in rows[61:]), ' frames 0-60 (elder hand/arm vs plate):', max(r['blob'] for r in rows[:61]))
print('vs plate (background left of couple) frames 61+: mean max', max(r['vs_plate_mean'] for r in rows[61:]), ' p99 max', max(r['vs_plate_p99'] for r in rows[61:]))
print('right side (x>=1100) max abs diff:', max(r['right_maxdiff'] for r in rows), ' p99.9 max:', max(r['right_p999'] for r in rows))
