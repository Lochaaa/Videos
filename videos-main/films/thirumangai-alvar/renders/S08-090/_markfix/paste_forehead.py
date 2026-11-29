#!/usr/bin/env python3
"""S08-090: the Wan take paints a Shaivite tripundra (three white lines + red dot) on the sculptor's forehead; the
approved key-v1b has none, and frame 0 of the take is still clean. Director 2026-11-23: "remove forehead marks on
sculptor at 0:44 for continuity". Per frame:
  1. align: affine ECC of the frame to frame 0 on the gradient magnitude of box ALIGN (turban edge, forehead, brows,
     eyes), initialised from the previous frame's result;
  2. warp frame 0 and the oval mask (frame-0 coordinates, feathered) into the frame;
  3. colour: per channel gain + offset mapping warped frame 0 -> this frame, fitted in box FIT where the mask < 0.02
     (skin and turban around the forehead), applied to the warped patch (keeps the frame's own light);
  4. out = frame * (1 - mask) + matched patch * mask.
Output is a new file (refuses to overwrite). Usage: paste_forehead.py in.mp4 out.mp4 [--preview N out.png]"""
import os, subprocess, sys
import numpy as np, cv2
W, H, FPS = 1918, 1080, 30
ALIGN = (1150, 120, 1460, 330)
FIT = (1190, 170, 1420, 310)
PASTE = (1170, 150, 1440, 320)
OVAL = ((1280, 238), (60, 36))          # centre, semi-axes in frame-0 pixels (covers the lines and the dot)
src, dst = sys.argv[1], sys.argv[2]
prev = None
if '--preview' in sys.argv:
    k = sys.argv.index('--preview'); prev = (int(sys.argv[k + 1]), sys.argv[k + 2])
elif os.path.exists(dst):
    sys.exit('REFUSING to overwrite ' + dst)
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
def frames():
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: return
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
it = frames(); f0 = next(it)
mask0 = np.zeros((H, W), np.float32); cv2.ellipse(mask0, OVAL[0], OVAL[1], 0, 0, 360, 1.0, -1)
mask0 = cv2.GaussianBlur(mask0, (0, 0), 4.0)
def grad(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    return cv2.magnitude(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))
x0, y0, x1, y1 = ALIGN
g0 = grad(f0)[y0:y1, x0:x1]
warp = np.eye(2, 3, dtype=np.float32)
crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 100, 1e-5)
wr = None
if not prev:
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', src, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', '-c:a', 'copy', dst],
                          stdin=subprocess.PIPE)
    wr.stdin.write(f0.tobytes())
log = []
for n, f in enumerate(it, start=1):
    g = grad(f)[y0:y1, x0:x1]
    try:
        _, warp = cv2.findTransformECC(g0, g, warp, cv2.MOTION_AFFINE, crit, None, 5)
    except cv2.error:
        log.append((n, 'ECC failed, kept previous'))
    # warp maps frame0-crop coords -> frame-crop coords; build full-frame transform
    A = np.vstack([warp, [0, 0, 1]]).astype(np.float64)
    T = np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1]], np.float64)
    M = (T @ A @ np.linalg.inv(T))[:2]
    pw = cv2.warpAffine(f0, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    mw = cv2.warpAffine(mask0, M, (W, H), flags=cv2.INTER_LINEAR)
    fx0, fy0, fx1, fy1 = FIT
    sel = mw[fy0:fy1, fx0:fx1] < 0.02
    out = f.copy().astype(np.float32); patch = pw.astype(np.float32)
    for c in range(3):
        a_ = patch[fy0:fy1, fx0:fx1, c][sel]; b_ = out[fy0:fy1, fx0:fx1, c][sel]
        gain, off = np.polyfit(a_, b_, 1)
        patch[..., c] = patch[..., c] * gain + off
    px0, py0, px1, py1 = PASTE
    m = mw[py0:py1, px0:px1, None]
    out[py0:py1, px0:px1] = out[py0:py1, px0:px1] * (1 - m) + patch[py0:py1, px0:px1] * m
    out = np.clip(out, 0, 255).astype(np.uint8)
    if prev and n == prev[0]:
        cv2.imwrite(prev[1], np.hstack([f[py0:py1, px0:px1], out[py0:py1, px0:px1]])); sys.exit(0)
    if wr: wr.stdin.write(out.tobytes())
    if n % 30 == 0: log.append((n, round(float(M[0, 2]), 1), round(float(M[1, 2]), 1)))
if wr: wr.stdin.close(); wr.wait()
print('frames', n + 1, 'log', log)
