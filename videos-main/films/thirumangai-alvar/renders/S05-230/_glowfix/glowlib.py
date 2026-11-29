"""Shared helpers for the S05-080 / S05-230 glow removal (clean plate + per-frame matte). No generation, free.
NCC = local normalised cross-correlation of grey images in a (2r+1)^2 box: invariant to the local gain/offset a glow
adds, so the static background scores high even under the glow while a moving person scores low."""
import subprocess
import numpy as np, cv2

# accurate swscale rounding on both sides of the RGB round trip: the default flags shift B and R by ~-1.4 levels
SWS = ['-sws_flags', 'accurate_rnd+full_chroma_int+bitexact']


def probe(src):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                          '-of', 'csv=p=0', src], capture_output=True, text=True, check=True).stdout.strip()
    w, h = map(int, out.split(',')[:2])
    return w, h


def read_all(src):
    w, h = probe(src)
    raw = subprocess.run(['ffmpeg', '-v', 'error'] + SWS + ['-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                         capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def writer(dst, w, h, fps, src_audio=None):
    cmd = ['ffmpeg', '-v', 'error', '-n', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-']
    if src_audio:
        cmd += ['-i', src_audio, '-map', '0:v', '-map', '1:a?', '-c:a', 'copy']
    cmd += SWS + ['-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', dst]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def grey(im):
    return cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)


def ncc(a, b, r=10):
    a, b = grey(a), grey(b)
    k = (2 * r + 1, 2 * r + 1)
    ma, mb = cv2.blur(a, k), cv2.blur(b, k)
    va = cv2.blur(a * a, k) - ma * ma
    vb = cv2.blur(b * b, k) - mb * mb
    cab = cv2.blur(a * b, k) - ma * mb
    return cab / np.sqrt(np.maximum(va, 4.0) * np.maximum(vb, 4.0))


def local_linear(src, dst, valid, radii=(40, 90, 200, 450), eps=25.0):
    """Per channel dst ~ a*src + b with a, b from masked box statistics (guided-filter style) over `valid` pixels.
    Where a window has too few valid pixels the next larger radius is used (extrapolation into unknown areas).
    Returns a, b (H, W, 3) float32; a is clipped to 0.2..3."""
    h, w = valid.shape
    v = valid.astype(np.float32)
    A = np.zeros((h, w, 3), np.float32); B = np.zeros((h, w, 3), np.float32)
    done = np.zeros((h, w), bool)
    for r in radii:
        k = (2 * r + 1, 2 * r + 1)
        n = cv2.boxFilter(v, -1, k, normalize=False)
        ok = (n > 0.15 * k[0] * k[1]) & ~done
        if r == radii[-1]:
            ok = ~done & (n > 20)
        for c in range(3):
            s = src[..., c].astype(np.float32); d = dst[..., c].astype(np.float32)
            ns = np.maximum(n, 1)
            ms = cv2.boxFilter(s * v, -1, k, normalize=False) / ns
            md = cv2.boxFilter(d * v, -1, k, normalize=False) / ns
            vs = cv2.boxFilter(s * s * v, -1, k, normalize=False) / ns - ms * ms
            cv_ = cv2.boxFilter(s * d * v, -1, k, normalize=False) / ns - ms * md
            a = np.clip(cv_ / (vs + eps), 0.2, 3.0)
            b = md - a * ms
            A[..., c][ok] = a[ok]; B[..., c][ok] = b[ok]
        done |= ok
    # smooth the coefficient fields (box statistics leave blocky steps between radii)
    A = cv2.GaussianBlur(A, (0, 0), 12); B = cv2.GaussianBlur(B, (0, 0), 12)
    return A, B


def fill_holes(m):
    m = np.pad(m.astype(np.uint8), 1)
    h, w = m.shape
    ff = m.copy(); msk = np.zeros((h + 2, w + 2), np.uint8)
    cv2.floodFill(ff, msk, (0, 0), 1)
    return (m | (1 - ff))[1:-1, 1:-1]
