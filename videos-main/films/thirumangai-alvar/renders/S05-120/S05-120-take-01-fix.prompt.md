# S05-120 take-01-fix: the bridegroom speaks "Nam Kaliyano" after his laugh (lip shapes; free: Codex + compositing)

Director note 2026-11-23 on the §5 cut S05-v004 @0:57: "after perumal laughs, he should say 'nam kaliyan' atleast
lips should move like talking". The narration line N05-012 "నం కలియనో" sits at 3.47-4.39 s of the shot
(S05-v004 59.26-60.18 s). Its energy envelope shows voicing from 3.44 s, the "k" closure dip at 3.80-3.84 s and the
end at 4.40 s. The take ends the laugh at about 3.6 s and then holds a closed-lip loving smile, so in the window the
mouth is replaced by six hand-drawn mouth shapes. Everything else is the take: face, eyes, namam, marks, head motion,
the laugh before 3.40 s, and the smile from 4.47 s.

USE: `S05-120-take-01-fix-post.mp4` (Style C look). `S05-120-take-01-fix.mp4` is the raw-rate fixed take (30 fps).
Source: `S05-120-take-01.mp4` (raw Wan, 1918x1080, 30 fps, 150 frames), not modified. Old `S05-120-take-01-post.mp4` kept.

## Drawings (Codex image edits, free; all in `_lipfix/`, each with `.prompt.md`, `.log`, `.last.txt`; also `prompts/S05-120-lipfix-mouth-NN-*.md`)
- Base: take frame 114 (3.80 s), `base-f114.png`, crop x 700-1212, y 40-552 upscaled 2x, `crop-f114.png`.
  - Not 3.4 s: the head is still settling down after the laugh until about 3.8 s (about 20 px, 2.3 deg) and then holds,
    so a 3.8 s base matches the face for most of the window. Earlier frames are reached by tracking.
- References: image 1 = the crop. The LAST reference = `style/refs/tiruman-thenkalai-diagram.png` (marks shape and
  placement only).
- Prompt: change only the mouth (and the chin only if the shape needs it); warm, loving, dignified, never comic.
- Drawings: 01 n, 02 a, 03 m, 04 ka, 05 li, 06 no (`jobs.txt`), then gentler alternates 07 m2, 08 ka2, 09 no2 (`jobs2.txt`).
  - USED: 01 n, 02 a (also for "ya"), 05 li, 07 m2, 08 ka2, 09 no2.
  - NOT used: 03 m (fuller, lipstick-red glossy lips), 04 ka (too wide, laugh-like), 06 no (a pout).
- Alignment back to the crop: `align_mouths.py` (tools/seq_clean.py SIFT + RANSAC homography, median residual
  0.61-0.86 px) writes `aligned/*.png`.

## Compositing (`_lipfix/lip_take.py`; full description in its docstring)
Schedule (shot seconds -> shape; leads the sound by about 1 frame):
3.40 n | 3.50 a | 3.66 m | 3.80 ka | 3.96 li | 4.06 a (ya) | 4.16 no | 4.36 m (settle) | 4.46 the take's own smile.
Raw frames 102-133 are changed. After post_look on twos, the post shows one drawing per 1/12 s:
n, a, a, m, m, ka, ka, li, ya, no, no, no, m, then the smile (see the face sheets).

Per frame:
- Track: affine ECC of the face (x 760-1160, y 70-470, mouth zone masked out) to the base. cc 0.83 (3.40 s, end of the
  laugh) to 1.00.
- Warp the drawing and the mask into the frame.
- Colour in two stages: drawing -> base on the skin ring 4-28 px around the mask, then base -> frame (gain 0.85-1.15 +
  median offset).
- Match high-pass sharpness to the frame (ratio 1.03-1.21).
- Feathered composite.

Mouth mask (`mask-mouth.png`):
- Strong changes only: > 35 levels after a sigma-2 blur, i.e. lips, teeth, mouth interior and smile corners.
- Confined to a tilted ellipse along the mouth line, minus a protected ellipse over the nose and the namam stem tip.
- Closed, filled, dilated 7 px, feathered sigma 2.5.
- Per frame it also covers the take's own wider laugh-tail mouth at 3.40-3.67 s, whose right corner otherwise showed
  beside the drawn mouth.
- Rejected first version (never delivered): every change > 14 levels in the whole mouth zone, which took the nose,
  namam stem tip and an eye corner from Codex.

## Commands (from renders/S05-120/; Codex jobs from the repo root)
    bash tools/run_jobs.sh films/thirumangai-alvar/renders/S05-120/_lipfix/jobs.txt 6
    bash tools/run_jobs.sh films/thirumangai-alvar/renders/S05-120/_lipfix/jobs2.txt 3
    python3 _lipfix/align_mouths.py
    python3 _lipfix/lip_take.py S05-120-take-01.mp4 S05-120-take-01-fix.mp4 </dev/null > _lipfix/lip_take.log 2>&1
    python3 _lipfix/qa_scan.py S05-120-take-01.mp4 S05-120-take-01-fix.mp4 > _lipfix/qa_scan.log 2>&1
    python3 ../../../../tools/post_look.py S05-120-take-01-fix.mp4 S05-120-take-01-fix-post.mp4 \
        --twos --boil 1 --texture 0.22 --offset 1 </dev/null
    python3 _lipfix/ba_sheet.py S05-120-take-01-post.mp4 S05-120-take-01-fix-post.mp4 _lipfix/qa-before-after-face-a.png 3.34,3.42,3.50,3.59,3.67,3.75,3.84,3.92 780,180,1140,500 480
    python3 _lipfix/ba_sheet.py S05-120-take-01-post.mp4 S05-120-take-01-fix-post.mp4 _lipfix/qa-before-after-face-b.png 4.00,4.09,4.17,4.25,4.34,4.42,4.50,4.59 780,180,1140,500 480
    python3 _lipfix/ba_sheet.py S05-120-take-01-post.mp4 S05-120-take-01-fix-post.mp4 _lipfix/qa-before-after-full.png 1.0,3.0,3.59,4.00,4.25,4.75
Outputs: -fix.mp4 1918x1080, 30 fps, 150 frames, 5.00 s. -fix-post.mp4 1918x1080, 24 fps, 120 frames, 5.00 s (same as the old -post).

## QA (`_lipfix/qa_scan.log` and the sheets)
- Where the picture changed (|fixed - raw| > 10 levels): only frames 102-133, and only inside x 828-993, y 314-427 (the mouth).
- Forehead namam and eyes box, neck/chest marks box, and the nose / namam-stem-tip box: in the window they differ from
  the raw only by re-encode noise, the same as untouched frames (max 38 / 37; nose p99 11 in both).
- Transitions: mean mouth change 101->102 is 14.8 levels (the take's own laugh changes by 16-24 per frame there) and
  133->134 is 7.1. In the window the mean is 5.1 and the max 15.3. No pop larger than the take's own motion.
- Sheets:
  - `qa-before-after-face-a.png` / `-face-b.png`: every drawing on twos, 3.34-4.59 s, old -post vs new -fix-post.
  - `qa-before-after-full.png`: full frame at 1.0, 3.0, 3.59, 4.0, 4.25, 4.75 s.
  - The mouth reads n-a-m / ka-li / ya-no and settles into the loving smile. One mouth only (no ghost corners), the
    face and marks are unchanged, and there is no visible patch edge at 2x.
- Limits:
  - The drawn lips of n, a and li are a little redder and glossier than the take's thin brownish lips. This is visible
    at 2x and softened by the look.
  - Lip sync follows the narration envelope by eye, not a phoneme aligner. Check it in the cut.
