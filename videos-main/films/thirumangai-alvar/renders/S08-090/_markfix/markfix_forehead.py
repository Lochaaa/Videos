#!/usr/bin/env python3
"""S08-090: remove the Shaivite tripundra (three white bands, red dot, short stem) that the Wan take paints on the
sculptor's forehead from frame 15 on (frames 0-14 are clean, as is the approved key-v1b). Director 2026-11-23:
"section 8 remove forehead marks on sculptor at 0:44 for continuity".

Two methods, crossfaded by alignment quality:
  A  (frames 15 to the start of the head turn; from the coordinator's paste_forehead.py): affine ECC of the frame to
     frame 0 (gradient magnitude, box ALIGN, the mark region masked out of the template), frame 0's clean forehead
     warped in and colour-matched (per channel gain+offset fitted on a ring of skin around the mark). Mask = the
     coordinator's oval (warped) united with the detected mark region, MINUS the eyebrows/hair (they stay live, so
     the brow acting is kept). Keeps frame 0's wrinkled forehead, so there is no pop at frame 15.
  B  (the head turn and after, where an affine cannot follow the 3D turn): tripundra_fill.py, pose-independent:
     the mark is found in the frame itself (anchored on the red dot) and filled by Navier-Stokes inpainting from
     the surrounding skin (eyebrows and hair protected: never painted, never used as a source) plus the skin's own
     texture.
  Weight w(n) for A: from the alignment residual r(n) (mean grey difference between colour-matched warped frame 0
  and the frame on a ring of forehead skin around the mark), 9-frame running median: w = 1 below R_LO, 0 above
  R_HI, linear between; then
  made non-increasing and look-ahead eased (minimum over the next RAMP frames, then a RAMP-frame moving average),
  so the crossfade to B is finished before A misaligns. out = B(frame) * (1 - w*mA) + A * w*mA.
Pass 1 computes transforms/residuals/weights (written to <out>.weights.json), pass 2 renders.
Usage: markfix_forehead.py in.mp4 out.mp4 [--preview N1,N2,... outdir]   (output never overwritten)"""
import os, sys, json, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tripundra_fill as T

W, H, FPS = 1918, 1080, 30
ALIGN = (1150, 120, 1460, 330)
OVAL = ((1280, 238), (60, 36))           # coordinator's oval in frame-0 pixels
R_LO, R_HI, RAMP = 13.0, 20.0, 12       # residual levels (grey levels): A at full weight below R_LO, gone above R_HI
# (chosen by inspection 2026-11-23: method A stays clean to ~frame 128 (res ~19.6); the brow/eye acting alone gives
# 9-13 in frames 40-110; A's frame-0 wrinkles visibly keep the old slant from ~frame 134 (res ~25))
FIRST_DOT = (1278, 233)

src, dst = sys.argv[1], sys.argv[2]
prev = None
if '--preview' in sys.argv:
    k = sys.argv.index('--preview'); prev = ([int(v) for v in sys.argv[k + 1].split(',')], sys.argv[k + 2])
    os.makedirs(prev[1], exist_ok=True)
elif os.path.exists(dst):
    sys.exit('REFUSING to overwrite ' + dst)


def frames():
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                          stdout=subprocess.PIPE, stdin=subprocess.DEVNULL)
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
    rd.stdout.close(); rd.wait()


def grad(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 1.0)
    return cv2.magnitude(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))


ax0, ay0, ax1, ay1 = ALIGN
Tsh = np.array([[1, 0, ax0], [0, 1, ay0], [0, 0, 1]], np.float64)


def full_M(warp):
    A = np.vstack([warp, [0, 0, 1]]).astype(np.float64)
    return (Tsh @ A @ np.linalg.inv(Tsh))[:2]


def colour_fit(patch, f, sel):
    out = patch.astype(np.float32).copy(); fits = []
    for c in range(3):
        a = patch[..., c][sel].astype(np.float32); b = f[..., c][sel].astype(np.float32)
        g, o = np.polyfit(a, b, 1)
        out[..., c] = out[..., c] * g + o; fits.append((round(float(g), 3), round(float(o), 1)))
    return out, fits


def analyse(f0, f, warp, hull_prev, Mprev):
    """ECC of f to f0 with the (previous) mark region excluded from the template; returns warp, M, residual."""
    tmask = np.ones((ay1 - ay0, ax1 - ax0), np.uint8)
    if hull_prev is not None and Mprev is not None:
        back = cv2.warpAffine(hull_prev.astype(np.uint8), Mprev, (W, H), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP)
        back = cv2.dilate(back, np.ones((15, 15), np.uint8))
        tmask[back[ay0:ay1, ax0:ax1] > 0] = 0
    g0 = grad(f0)[ay0:ay1, ax0:ax1]; g = grad(f)[ay0:ay1, ax0:ax1]
    try:
        cc, warp = cv2.findTransformECC(g0, g, warp, cv2.MOTION_AFFINE,
                                        (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 100, 1e-5), tmask, 5)
    except cv2.error:
        cc = -1.0
    return warp, full_M(warp), float(cc)


def ring_of(hull, protect):
    big = cv2.dilate(hull.astype(np.uint8), np.ones((31, 31), np.uint8)) > 0
    small = cv2.dilate(hull.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    return big & ~small & ~protect


def residual(pw, f, ring):
    fitted, _ = colour_fit(pw, f, ring)
    gA = cv2.cvtColor(np.clip(fitted, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    gB = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
    return float(np.abs(gA - gB)[ring].mean())


# ---------------- pass 1 ----------------
it = frames(); f0 = next(it)
mask0 = np.zeros((H, W), np.float32); cv2.ellipse(mask0, OVAL[0], OVAL[1], 0, 0, 360, 1.0, -1)
mask0 = cv2.GaussianBlur(mask0, (0, 0), 4.0)
warp = np.eye(2, 3, dtype=np.float32); dot = FIRST_DOT
rec = [dict(n=0, mark=False)]
hull_prev, Mprev = None, None
for n, f in enumerate(it, start=1):
    det = T.detect(f, dot)
    warp, M, cc = analyse(f0, f, warp, hull_prev, Mprev)
    r = dict(n=n, mark=det is not None, cc=round(cc, 4), M=M.tolist())
    if det is not None:
        (hull, protect), dot, picked = det
        pw = cv2.warpAffine(f0, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
        r['res'] = round(residual(pw, f, ring_of(hull, protect)), 3)
        r['dot'] = [round(dot[0], 1), round(dot[1], 1)]
        hull_prev, Mprev = hull, M
    rec.append(r)
N = len(rec)
marks = [r['n'] for r in rec if r['mark']]
res = np.array([r.get('res', np.nan) for r in rec])
# residual smoothed with a 9-frame running median (isolated spikes from the brow/eye acting do not count)
rs = res.copy()
for i in range(marks[0], N):
    win = res[max(marks[0], i - 4):i + 5]
    rs[i] = np.nanmedian(win)
for i in range(N): rec[i]['res_med9'] = None if np.isnan(rs[i]) else round(float(rs[i]), 3)
tgt = np.where(np.isnan(rs), 1.0, np.clip((R_HI - rs) / (R_HI - R_LO), 0, 1))
for i in range(1, N): tgt[i] = min(tgt[i], tgt[i - 1]) if i > marks[0] else tgt[i]   # non-increasing
look = np.array([tgt[i:i + RAMP].min() for i in range(N)])                              # finish before the drop
w = np.convolve(np.pad(look, (RAMP // 2, RAMP - 1 - RAMP // 2), mode='edge'), np.ones(RAMP) / RAMP, mode='valid')
for i in range(1, N): w[i] = min(w[i], w[i - 1]) if i > marks[0] else w[i]
for i in range(N): rec[i]['w'] = round(float(w[i]), 3)
info = dict(R_LO=round(R_LO, 3), R_HI=round(R_HI, 3), RAMP=RAMP, first_mark=marks[0], frames=N,
            missing_dot=[r['n'] for r in rec if r['n'] >= marks[0] and not r['mark']], rec=rec)
json.dump(info, open((dst if prev is None else os.path.join(prev[1], 'preview')) + '.weights.json', 'w'), indent=0)
print('first mark frame', marks[0], 'R_LO/R_HI', round(R_LO, 2), round(R_HI, 2), 'frames without dot after start', info['missing_dot'])
print('w at', {i: round(float(w[i]), 2) for i in range(0, N, 10)})

# ---------------- pass 2 ----------------
wr = None
if prev is None:
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-n', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '12',
                           '-pix_fmt', 'yuv420p', '-c:a', 'copy', dst], stdin=subprocess.PIPE)

dot = FIRST_DOT
for n, f in enumerate(frames()):
    r = rec[n]
    out = f
    if n >= marks[0]:
        det = T.detect(f, dot)
        if det is not None:
            (hull, protect), dot, _ = det
            outB, _ = T.fill(f, (hull, protect))
            wa = r['w']
            if wa > 0.001:
                M = np.array(r['M'])
                pw = cv2.warpAffine(f0, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
                ring = ring_of(hull, protect)
                pA, _ = colour_fit(pw, f, ring)
                mo = cv2.warpAffine(mask0, M, (W, H), flags=cv2.INTER_LINEAR)
                hs = cv2.GaussianBlur(cv2.dilate(hull.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 2.0)
                mA = np.maximum(mo, hs)
                keep = cv2.GaussianBlur(cv2.dilate(protect.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.0)
                mA = mA * (1 - keep)
                mA = np.maximum(mA, hull.astype(np.float32) * (1 - keep))          # the mark itself always fully covered
                al = (wa * mA)[..., None]
                out = np.clip(outB.astype(np.float32) * (1 - al) + pA * al, 0, 255).astype(np.uint8)
            else:
                out = outB
    if prev is not None and n in prev[0]:
        crop = lambda x: x[150:340, 1150:1460]
        cv2.imwrite(os.path.join(prev[1], f'prev-{n:03d}.png'), np.concatenate([crop(f), crop(out)], 1))
        if n >= max(prev[0]): break
    if wr: wr.stdin.write(out.tobytes())
if wr: wr.stdin.close(); wr.wait()
