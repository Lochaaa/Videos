#!/usr/bin/env python3
"""S05-120 lip fix, step 1: align each Codex mouth drawing (mouth-NN-*.png, 1254 px) to crop-f114.png (1024 px,
= take frame 114, x 700-1212, y 40-552, upscaled 2x) with tools/seq_clean.py's SIFT + RANSAC homography.
Writes aligned/mouth-NN-*.png (1024 px) and prints the alignment numbers and the drift outside the mouth.
Existing aligned files are skipped (never overwritten): run once after jobs.txt (01-06), again after jobs2.txt (07-09)."""
import sys, glob, os
from pathlib import Path
import numpy as np, cv2
sys.path.insert(0, str(Path(__file__).resolve().parents[5] / 'tools'))
from seq_clean import align
here = Path(__file__).resolve().parent
key = cv2.cvtColor(cv2.imread(str(here / 'crop-f114.png')), cv2.COLOR_BGR2RGB)
os.makedirs(here / 'aligned', exist_ok=True)
for p in sorted(glob.glob(str(here / 'mouth-0*.png'))):
    out = here / 'aligned' / Path(p).name
    if out.exists():
        print('skip (exists)', out.name); continue
    d = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
    a, msg = align(key, d)
    cv2.imwrite(str(out), cv2.cvtColor(a, cv2.COLOR_RGB2BGR))
    g1 = cv2.cvtColor(key, cv2.COLOR_RGB2GRAY).astype(float); g2 = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(float)
    eyes = np.abs(g1[380:540, 380:720] - g2[380:540, 380:720]).mean()
    nam = np.abs(g1[180:600, 200:400] - g2[180:600, 200:400]).mean()
    mouth = np.abs(g1[580:720, 320:600] - g2[580:720, 320:600]).mean()
    print(Path(p).name, msg, f'| drift eyes {eyes:.1f} namam {nam:.1f} mouth {mouth:.1f}')
