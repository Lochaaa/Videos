#!/usr/bin/env python3
"""S05-230 QA: residue scan of the fixed take. Per frame: glow-zone mean (x 430-700, y 250-830) raw vs fixed; the
largest connected blob > 8 grey levels brighter than the clean plate (frame T0-1) anywhere in the frame; mean / p99
absolute difference to the plate; and for frames < T0 the max difference fixed vs raw (re-encode only)."""
import sys, json
import numpy as np, cv2
sys.path.insert(0, '_glowfix')
from glowlib import read_all
A = read_all(sys.argv[1]).astype(np.int16); B = read_all(sys.argv[2]).astype(np.int16)
P = cv2.imread('_glowfix/plate.png').astype(np.float32)
T0 = json.load(open('_glowfix/fix_glow.json'))['T0']
rows = []
for t in range(len(B)):
    d = cv2.GaussianBlur((B[t].astype(np.float32) - P).mean(2), (0, 0), 2)
    k, lab, st, _ = cv2.connectedComponentsWithStats((d > 8).astype(np.uint8))
    ad = np.abs(B[t].astype(np.float32) - P).mean(2)
    r = dict(t=t, glow=(round(float(A[t, 250:830, 430:700].mean()), 1), round(float(B[t, 250:830, 430:700].mean()), 1)),
             blob=int(st[1:, 4].max()) if k > 1 else 0, vs_plate_mean=round(float(ad.mean()), 2),
             vs_plate_p99=round(float(np.percentile(ad, 99)), 1), raw_maxdiff=int(np.abs(A[t] - B[t]).max()))
    rows.append(r)
for r in rows[::6] + [rows[-1]]: print(json.dumps(r))
print('frames >= T0 (%d): max blob %d px, vs plate mean max %.2f, p99 max %.1f' % (T0, max(r['blob'] for r in rows[T0:]),
      max(r['vs_plate_mean'] for r in rows[T0:]), max(r['vs_plate_p99'] for r in rows[T0:])))
print('frames < T0: max |fixed - raw| %d (re-encode)' % max(r['raw_maxdiff'] for r in rows[:T0]))
