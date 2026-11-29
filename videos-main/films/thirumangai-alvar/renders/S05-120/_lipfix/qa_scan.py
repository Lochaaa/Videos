#!/usr/bin/env python3
"""S05-120 QA: where did the lip fix change the take? Per frame: bbox of pixels whose |fixed - raw| (grey, blurred
sigma 1) > 10; max difference in the forehead namam + eyes box (x 800-1120, y 60-260, above the nose tip in every
frame), in the nose / namam stem tip box (x 860-950, y 290-335 at the base; tracked by the logged head shift) and in
the neck/chest marks box (x 780-1200, y 480-1080): all must be re-encode noise only; and the mean frame-to-frame change inside the mouth box (x 850-1010,
y 320-430) to check for pops at the window edges (frames 101->102 and 133->134) against the take's own changes."""
import sys, json
import numpy as np, cv2
sys.path.insert(0, '_lipfix')
from glowlib import read_all
A = read_all(sys.argv[1]).astype(np.float32); B = read_all(sys.argv[2]).astype(np.float32)
ga = A.mean(3); gb = B.mean(3)
out = []
for t in range(len(A)):
    d = cv2.GaussianBlur(np.abs(gb[t] - ga[t]), (0, 0), 1)
    ys, xs = np.where(d > 10)
    r = dict(t=t, changed_px=int(len(xs)), bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None,
             namam_eyes_max=round(float(np.abs(B[t, 60:260, 800:1120] - A[t, 60:260, 800:1120]).max()), 1),
             nose_p99=round(float(np.percentile(np.abs(B[t, 270:335, 860:950] - A[t, 270:335, 860:950]), 99)), 1),
             marks_max=round(float(np.abs(B[t, 480:1080, 780:1200] - A[t, 480:1080, 780:1200]).max()), 1))
    if t:
        r['mouth_change_raw'] = round(float(np.abs(ga[t, 320:430, 850:1010] - ga[t - 1, 320:430, 850:1010]).mean()), 2)
        r['mouth_change_fix'] = round(float(np.abs(gb[t, 320:430, 850:1010] - gb[t - 1, 320:430, 850:1010]).mean()), 2)
    out.append(r)
for r in out[96:140]: print(json.dumps(r))
win = [r for r in out if r['changed_px'] > 0]
print('frames with changes (>10 levels):', [r['t'] for r in win][:3], '...', [r['t'] for r in win][-3:], 'count', len(win))
print('union bbox of changes:', [min(r['bbox'][0] for r in win), min(r['bbox'][1] for r in win), max(r['bbox'][2] for r in win), max(r['bbox'][3] for r in win)])
print('namam/eyes max diff all frames:', max(r['namam_eyes_max'] for r in out), ' neck/chest marks max diff:', max(r['marks_max'] for r in out))
print('nose/namam-stem box p99 diff: window frames max', max(r['nose_p99'] for r in out[102:134]), ' outside window max', max(r['nose_p99'] for r in out[:102] + out[134:]))
