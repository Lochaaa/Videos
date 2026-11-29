#!/usr/bin/env python3
"""S06-120: the lower back shows TWO namams side by side; the director wants only one (2026-11-23, S06-v001 @1:17).
Per frame (push-in camera, the figure grows): find the pair of pale U marks near the predicted spot, paint both out
(filled by mirroring the back skin just above them, feathered), then paste a copy of the LEFT mark (its own pixels, incl. its red line)
centred between the two, i.e. on the spine. Output is a new file; frames where the pair is not found are reported."""
import subprocess, sys, numpy as np, cv2
src, dst = sys.argv[1], sys.argv[2]
W, H, FPS = 1918, 1080, 30
cx, cy = 947.0, 762.0                      # pair centre at frame 0 (found by inspection)
rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", "-c:a", "copy", dst],
                      stdin=subprocess.PIPE)
n, miss, log = 0, [], []
while True:
    b = rd.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
    r = 90
    x0, y0, x1, y1 = int(cx - r), int(cy - r), int(cx + r), int(cy + r)
    reg = f[y0:y1, x0:x1].astype(int); B, G, R = reg[..., 0], reg[..., 1], reg[..., 2]
    pale = ((B > 140) & (R > 185) & (G > 165)).astype(np.uint8)
    k, lab, st, cen = cv2.connectedComponentsWithStats(pale)
    c = [(st[i, 4], i) for i in range(1, k) if st[i, 4] >= 12 and st[i, 3] >= st[i, 2] * 1.2
         and abs(cen[i][0] + x0 - cx) < 60 and abs(cen[i][1] + y0 - cy) < 45]
    c.sort(reverse=True)
    pair = None
    if len(c) >= 2:
        a, bb = c[0][1], c[1][1]
        if abs(cen[a][1] - cen[bb][1]) < max(st[a, 3], st[bb, 3]) * 0.5:
            L, Rt = (a, bb) if cen[a][0] < cen[bb][0] else (bb, a)
            pair = (L, Rt)
    if pair is None:
        miss.append(n); wr.stdin.write(f.tobytes()); n += 1; continue
    L, Rt = pair
    def box(i, pad):
        return st[i, 0] - pad, st[i, 1] - pad, st[i, 0] + st[i, 2] + pad, st[i, 1] + st[i, 3] + pad
    m = np.zeros((H, W), np.uint8)
    keep = {}
    for i in (L, Rt):
        bx0, by0, bx1, by1 = box(i, 3)
        sub = reg[by0:by1, bx0:bx1]
        red = (sub[..., 2] > 150) & (sub[..., 1] < 110) & (sub[..., 0] < 110)
        mk = ((lab[by0:by1, bx0:bx1] == i) | red).astype(np.uint8)
        mk = cv2.dilate(mk, np.ones((3, 3), np.uint8), iterations=2)
        m[y0 + by0:y0 + by1, x0 + bx0:x0 + bx1] |= mk * 255
        keep[i] = (bx0, by0, bx1, by1, mk)
    src_patch = f.copy()
    # fill: mirror the back skin ABOVE the marks downward (TELEA pulled white from the waistband just below)
    out = f.copy()
    ys, xs = np.where(m > 0)
    mb = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=2)
    ys, xs = np.where(mb > 0)
    ytop = ys.min() - 1
    sy = np.clip(2 * ytop - ys, 0, H - 1)
    out[ys, xs] = f[sy, xs]
    soft = cv2.GaussianBlur((mb > 0).astype(np.float32), (0, 0), 1.2)[..., None]
    out = np.clip(f.astype(np.float32) * (1 - soft) + out.astype(np.float32) * soft, 0, 255).astype(np.uint8)
    bx0, by0, bx1, by1, mk = keep[L]
    pcx = (cen[L][0] + cen[Rt][0]) / 2; dx = int(round(pcx - cen[L][0]))
    alpha = cv2.GaussianBlur(mk.astype(np.float32), (0, 0), 0.8)[..., None]
    alpha = np.clip(alpha * 1.3, 0, 1)
    sp = src_patch[y0 + by0:y0 + by1, x0 + bx0:x0 + bx1].astype(np.float32)
    ty0, tx0 = y0 + by0, x0 + bx0 + dx
    dstp = out[ty0:ty0 + sp.shape[0], tx0:tx0 + sp.shape[1]].astype(np.float32)
    out[ty0:ty0 + sp.shape[0], tx0:tx0 + sp.shape[1]] = np.clip(dstp * (1 - alpha) + sp * alpha, 0, 255).astype(np.uint8)
    cx, cy = x0 + pcx, y0 + (cen[L][1] + cen[Rt][1]) / 2
    log.append((n, round(cx), round(cy), int(st[L, 2]), int(st[L, 3])))
    wr.stdin.write(out.tobytes()); n += 1
wr.stdin.close(); wr.wait()
print("frames", n, "missed", len(miss), miss[:20]); print("track", log[::20])
