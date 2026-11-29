#!/usr/bin/env python3
"""S07-270 v2: carry the corrected LEFT foot of key-v1c.png (inner side, big toe near, arch) into the existing Wan take.
(v2b: like paste_take_v2.py, but the composite is applied over box PASTE, which contains the whole v2 mask; v2 applied it
only inside FIT, whose top edge (y 760) cut the taller v2 mask and left a hard horizontal seam at y 760. The colour and
sharpness fits are still measured in FIT, exactly as before.)

The Lord's left foot (frame right) is already wrong in key-v1.png and the take keeps it unchanged in every frame;
the foot itself is static on the floor (the take drifts at most ~3-4 px, scale 0.997-1.000). Per frame:
  1. align: affine ECC of the frame to key-v1 (scaled to the take size) on the gradient magnitude of the foot and
     the floor around the toes (box ALIGN, away from the swinging hem and the growing lotus), initialised from the
     previous frame's result;
  2. warp key-v1, key-v1b and the paste mask (_footfix/paste-mask-v1.png) into the frame with that transform;
  3. colour: per channel gain + offset mapping warped key-v1 -> this frame, fitted inside box FIT where the mask is
     < 0.01 (foot skin and floor around the toes), applied to warped key-v1b, so the new toes take the frame's own
     lamp flicker and grade;
  4. sharpness: the patch high-pass (sigma 1.5) is scaled to the frame's own level (ratio of high-pass std, 1-2x);
  5. out = frame * (1 - mask) + matched key-v1b * mask.
Output is a new file (refuses to overwrite). Usage:
  paste_take.py in.mp4 out.mp4 [--preview N out.png]   (preview: before | after crop of frame N, no video)"""
import os, subprocess, sys, json
import numpy as np, cv2

R = os.path.dirname(os.path.abspath(__file__)) + '/../'
KEY, KEYB, MASK = R + 'key-v1.png', R + 'key-v1c.png', R + '_footfix/paste-mask-v2.png'
W, H, FPS = 1918, 1080, 30
ALIGN = (1100, 740, 1640, 1060)     # x0, y0, x1, y1 in take pixels
FIT = (1080, 760, 1640, 1060)
PASTE = (1040, 700, 1660, 1060)   # contains the whole warped v2 mask (bbox ~x 1076-1614, y 733-1021)

src, dst = sys.argv[1], sys.argv[2]
prev = None
if '--preview' in sys.argv:
    k = sys.argv.index('--preview'); prev = (int(sys.argv[k + 1]), sys.argv[k + 2])
elif os.path.exists(dst):
    sys.exit('REFUSING to overwrite ' + dst)

def load(p, interp=cv2.INTER_LANCZOS4):
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    return cv2.resize(im, (W, H), interpolation=interp)

key = load(KEY).astype(np.float32)
keyb = load(KEYB).astype(np.float32)
mask = load(MASK, cv2.INTER_LINEAR).astype(np.float32) / 255.0
if mask.ndim == 3: mask = mask[..., 0]

def grad(im):
    x0, y0, x1, y1 = ALIGN
    g = cv2.cvtColor(np.clip(im[y0:y1, x0:x1], 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 2)
    return cv2.magnitude(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))

T = grad(key)
# the paste area itself is excluded from the alignment (old toes there differ from the new ones by design)
x0, y0, x1, y1 = ALIGN
emask = ((mask[y0:y1, x0:x1] < 0.02) * 255).astype(np.uint8)

def to_full(w):
    A, t = w[:, :2], w[:, 2]
    o = np.array([x0, y0], np.float32)
    return np.hstack([A, (t + o - A @ o)[:, None]]).astype(np.float32)

rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                      stdout=subprocess.PIPE, stdin=subprocess.DEVNULL)
wr = None
if prev is None:
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-n', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '12',
                           '-pix_fmt', 'yuv420p', '-c:a', 'copy', dst], stdin=subprocess.PIPE)
warp = np.eye(2, 3, dtype=np.float32)
n, log = 0, []
while True:
    b = rd.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    ff = f.astype(np.float32)
    try:
        cc, warp = cv2.findTransformECC(T, grad(ff), warp, cv2.MOTION_AFFINE,
                                        (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), emask, 5)
    except cv2.error:
        cc = -1
    M = to_full(warp)
    # ECC: frame(M x) ~ key(x)  ->  key content in frame coordinates = warpAffine(key, M)
    wk = cv2.warpAffine(key, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    wkb = cv2.warpAffine(keyb, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    wm = cv2.warpAffine(mask, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    fx0, fy0, fx1, fy1 = FIT
    sel = wm[fy0:fy1, fx0:fx1] < 0.01
    out = ff.copy()
    fits = []
    px0, py0, px1, py1 = PASTE
    matched = np.empty_like(wkb[py0:py1, px0:px1])
    for c in range(3):
        a = wk[fy0:fy1, fx0:fx1, c][sel]; t = ff[fy0:fy1, fx0:fx1, c][sel]
        g, o = np.polyfit(a, t, 1)
        matched[..., c] = wkb[py0:py1, px0:px1, c] * g + o
        fits.append((round(float(g), 3), round(float(o), 1)))
    # sharpness: the take is crisper than the (upscaled) still; scale the patch's high-pass (sigma 1.5) by the ratio
    # of the frame's to warped key-v1's high-pass std, measured on the same pixels outside the mask
    def hpf(x): return x - cv2.GaussianBlur(x, (0, 0), 1.5)
    hf, hk = hpf(ff[fy0:fy1, fx0:fx1]), hpf(wk[fy0:fy1, fx0:fx1])
    ratio = float(np.clip(hf[sel].std() / max(hk[sel].std(), 1e-3), 1.0, 2.0))
    matched = matched + (ratio - 1.0) * hpf(matched)
    m3 = wm[py0:py1, px0:px1, None]
    leak = float(wm.sum() - m3.sum())            # mask weight outside PASTE (must be 0)
    out[py0:py1, px0:px1] = ff[py0:py1, px0:px1] * (1 - m3) + np.clip(matched, 0, 255) * m3
    o8 = np.clip(np.round(out), 0, 255).astype(np.uint8)
    log.append(dict(n=n, cc=round(float(cc), 4), dx=round(float(M[0, 2]), 2), dy=round(float(M[1, 2]), 2), fit=fits, sharp=round(ratio, 3), leak=round(leak, 3)))
    if prev is not None and n == prev[0]:
        crop = np.concatenate([f[700:1060, 1060:1660], o8[700:1060, 1060:1660]], 1)
        cv2.imwrite(prev[1], crop); break
    if wr: wr.stdin.write(o8.tobytes())
    n += 1
if wr: wr.stdin.close(); wr.wait()
rd.kill()
ccs = [l['cc'] for l in log]
print('frames', len(log), 'ECC cc min/mean', min(ccs), round(float(np.mean(ccs)), 4))
for l in log[::15]: print(json.dumps(l))
