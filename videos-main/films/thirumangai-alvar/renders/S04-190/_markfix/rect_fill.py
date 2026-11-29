#!/usr/bin/env python3
"""S04-190: paint out the namam drawn in the middle of the back (director 2026-11-23, S04-v001 @1:19).
Locked camera, near-still body: a fixed rectangle over the mark (bbox at frame 0 + margin) is inpainted from the
surrounding skin every frame (OpenCV TELEA), then the watercolour texture of a clean skin tile left of the mark
(high-pass, same frame, mirror-tiled) is added back so the patch is not smooth. Feathered edge. Output is a new file."""
import subprocess, sys, numpy as np, cv2
src, dst = sys.argv[1], sys.argv[2]
X0, Y0, X1, Y1 = 935, 676, 984, 744          # mark bbox (942,683)-(977,736) + 7 px
TC = (900, 715)                               # texture source: a clean 24 px skin tile left of the mark (no ink, no marks)
W, H, FPS = 1918, 1080, 30
rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p",
                       "-c:a", "copy", dst], stdin=subprocess.PIPE)
m = np.zeros((H, W), np.uint8); m[Y0:Y1, X0:X1] = 255
soft = cv2.GaussianBlur((m > 0).astype(np.float32), (0, 0), 2.0); soft = np.maximum(soft, (m > 0) * 1.0)[..., None]
n = 0
while True:
    b = rd.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
    inp = cv2.inpaint(f, m, 9, cv2.INPAINT_TELEA).astype(np.float32)
    t = f[TC[1] - 22:TC[1] + 22, TC[0] - 22:TC[0] + 22].astype(np.float32)
    tile = (t - cv2.GaussianBlur(t, (0, 0), 4))[10:-10, 10:-10]                   # 24x24 high-pass
    tile = np.concatenate([tile, tile[:, ::-1]], 1); tile = np.concatenate([tile, tile[::-1]], 0)   # mirror-tile, no seams
    hp = np.tile(tile, ((Y1 - Y0) // tile.shape[0] + 1, (X1 - X0) // tile.shape[1] + 1, 1))[:Y1 - Y0, :X1 - X0]
    inp[Y0:Y1, X0:X1] += hp
    out = f.astype(np.float32) * (1 - soft) + inp * soft
    wr.stdin.write(np.clip(out, 0, 255).astype(np.uint8).tobytes()); n += 1
wr.stdin.close(); wr.wait(); print("frames", n)
