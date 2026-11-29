#!/usr/bin/env python3
"""Fix a wrong body/forehead mark in a video take, frame by frame (no generation).

The mark is followed with template tracking (OpenCV matchTemplate on a patch of the surrounding face/arm, updated
slowly), so it follows head turns and arm movement. Inside a small window at the tracked spot:
  remove   near-white mark pixels are painted out (harmonic fill + grain, feathered)
  women    the old mark (red + white pixels) is painted out and the Srivaishnava women's mark is drawn instead
           (film gita, director 2026-11-22): a thin vertical red-orange line between the brows with, just below
           it, a very small short horizontal white line; drawn along the old mark's axis (follows head tilt).
  bands    broad pale bands painted ACROSS a limb (e.g. white stripes on a wrist/forearm, S04-030): no tracking;
           inside each --box the pale strokes are found on the very dark skin by their blue channel (component
           tests: elongated, ringed by skin, not the painted paper fringe, not pale paint already there in the clean
           frames before --t0; small spatter within 25 px of a band is taken too), then filled by interpolating
           ALONG THE LIMB (across each band, along its local normal, bent toward the limb's own outline / lit-rim /
           shadow edges where those are strong) from the skin just beyond both edges, with the watercolour texture of
           the neighbouring skin copied back in (luminance only); ink outlines are kept and never sampled across, the
           static deckled paper border is never touched or sampled.
Frames before --t0 are left untouched (the mark is not visible yet). Output is a new file (never overwrites).

Usage
  tools/mark_fix_video.py in.mp4 out.mp4 women  --at X,Y [--t0 0] [--len 22] [--win 18] [--preview p.png]
  tools/mark_fix_video.py in.mp4 out.mp4 remove --at X,Y [--t0 1.0] [--win 22] [--preview p.png]
  tools/mark_fix_video.py in.mp4 out.mp4 bands  --box X0,Y0,X1,Y1 [--box ...] [--t0 0.5] [--preview p.png]
  (--at = the mark's centre in the frame at --t0, full-resolution pixels; --box = a fixed search region per limb)
"""
import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def probe(p):
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                                   "stream=width,height,r_frame_rate", "-of", "json", p],
                                  capture_output=True, text=True, check=True).stdout)["streams"][0]
    n, d = s["r_frame_rate"].split("/")
    return s["width"], s["height"], s["r_frame_rate"], float(n) / float(d)


def dilate(m, r):
    return cv2.dilate(m.astype(np.uint8), np.ones((r, r), np.uint8)) > 0


def skin_mask(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    return (R > 150) & (G > 70) & (G < 185) & (B < 135) & (R - B > 70)


def fill(a, m, seed=0, skinfill=False):
    """inpaint mask m in float RGB image a (in place): OpenCV inpaint (or flat skin colour) + grain, feathered"""
    if m.sum() == 0:
        return a
    img = np.clip(a, 0, 255).astype(np.uint8)
    if skinfill:
        ring = dilate(m, 15) & ~m & skin_mask(a)
        col = np.median(a[ring], axis=0) if ring.sum() > 20 else a[~m].mean(0)
        out = a.copy()
        out[m] = col
    else:
        out = cv2.inpaint(img, m.astype(np.uint8) * 255, 3, cv2.INPAINT_NS).astype(np.float32)
    rng = np.random.default_rng(seed)
    out += rng.normal(0, 2.5, out.shape[:2])[..., None] * m[..., None]
    soft = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0)[..., None]
    a[:] = out * soft + a * (1 - soft)
    return a


def white_mask(a):
    mn, mx = a.min(2), a.max(2)
    return (mn > 195) & (mx - mn < 55)


def red_mask(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    return (R > 170) & (G < 85) & (B < 75) & (R - G > 110)   # mark vermilion; not the orange/brown wood or skin


def ndi_close(m, r=2):
    """Close small gaps (e.g. between the red line and the white bars) so the mark is one blob."""
    import scipy.ndimage as ndi
    return ndi.binary_closing(m, structure=np.ones((2 * r + 1, 2 * r + 1), bool))


def ell(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r))


def edil(m, r):
    return cv2.dilate(m.astype(np.uint8), ell(r)) > 0


def band_mask(reg, pap, pre, a, dbg=None):
    """bands: mask of pale strokes painted across a dark-skinned limb inside one box (reg: float RGB crop).
    pap = static paper border, pre = pale paint already present in the clean frames (both crops, bool)."""
    import scipy.ndimage as ndi
    R, G, B = reg[..., 0], reg[..., 1], reg[..., 2]
    near = edil(pap, 2 * a.near + 1)
    bleed = near & (G - B >= 38)                       # the painted paper fringe (warm, pale): never part of a mark
    hi = (B > a.bthr) & (R > 140) & ~pap & ~bleed      # the mark: pale (high blue) on skin whose blue is near 0
    skin = (R > 80) & (R - B > 60) & (B < a.bthr)
    lab, n = ndi.label(hi)
    seed = np.zeros_like(hi)
    small = []
    for k in range(1, n + 1):
        b = lab == k
        s = b.sum()
        if s < 20:
            continue
        ys, xs = np.where(b)
        ev = np.linalg.eigvalsh(np.cov(np.vstack([xs, ys])))
        el = ev[1] / max(ev[0], 1e-6)
        ring = edil(b, 11) & ~b
        rs = (skin & ring).sum() / max(ring.sum(), 1)
        nf = (near & b).sum() / s
        pf = (pre & b).sum() / s
        ok = s >= 150 and el >= 2.0 and rs >= a.ring and nf < 0.5 and pf < 0.5
        if dbg is not None:
            dbg.append((int(s), int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()), round(el, 1), round(rs, 2),
                        round(nf, 2), round(pf, 2), ok))
        if ok:
            seed |= b
        elif rs >= min(0.5, a.ring) and nf < 0.5 and pf < 0.5:
            small.append(b)
    if not seed.any():
        return seed
    close = edil(seed, 51)                             # loose spatter of the same strokes, within 25 px of a band
    for b in small:
        if (b & close).any():
            seed |= b
    jump = (B > 65) & (R > 120) & (G - B < 32) & ~pap & ~bleed    # stroke pieces cut off by a thin ink line
    soft = (B > 48) & (R > 110) & (G - B < 44) & ~pap & ~bleed     # the stroke's soft edge
    m = seed.copy()
    for _ in range(2):
        m |= edil(m, 9) & jump
        for _ in range(8):
            m = edil(m, 3) & (soft | m)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, ell(9)) > 0   # dry-brush ink scratches inside
    m = ndi.binary_fill_holes(m)
    m = edil(m, 5) & ~pap & ~(bleed & ~edil(seed, 9))
    m |= edil(m, 13) & (B > 28) & ~pap & ~bleed        # the stroke's feathered fringe (paler skin / rim next to it)
    m &= ~(reg.max(2) < 60)                            # keep the ink outline
    return m


def fill_bands(f, M, paper, a):
    """fill mask M in float RGB frame f (in place): interpolate along each band's local normal (= along the limb)
    between the skin just beyond its two edges, smooth lightly, add back the neighbouring skin's texture."""
    import scipy.ndimage as ndi
    H, W, _ = f.shape
    orig = f.copy()
    bl = cv2.GaussianBlur(orig, (0, 0), 1.5)
    # paper/brush texture of the skin: luminance high-pass, strong edges (outline, rim) left out, applied
    # multiplicatively so it never shifts the hue of the fill
    L = orig.mean(2)
    hp = L - cv2.GaussianBlur(L, (0, 0), 2.5)
    hp = hp * np.clip(1 - (np.abs(hp) - 8) / 8, 0, 1)
    ink = edil(orig.max(2) < 70, 5)                    # the ink outline and its soft edge: never a colour source
    invalid = M | paper | ink
    low = np.zeros_like(f)
    tex = np.zeros((H, W, 1), np.float32)
    filled = np.zeros((H, W), bool)
    lab, n = ndi.label(M)
    S = a.nsig
    # the limb's own drawing (outline, lit rim, shadow edges) runs along the limb; where it is strong and coherent
    # just outside the band, follow it instead of the band's normal (a band curving round the wrist is not square
    # to the rim at its ends). Structure tensor of the surrounding picture, the band and its edges left out.
    lum = bl.mean(2)
    gx = cv2.Sobel(lum, cv2.CV_32F, 1, 0, ksize=3) / 8
    gy = cv2.Sobel(lum, cv2.CV_32F, 0, 1, ksize=3) / 8
    wt = (~edil(M, 9) & ~paper).astype(np.float32)
    gw = lambda z: cv2.GaussianBlur(z, (0, 0), a.rho)
    w0 = gw(wt) + 1e-6
    Jxx, Jxy, Jyy = gw(wt * gx * gx) / w0, gw(wt * gx * gy) / w0, gw(wt * gy * gy) / w0
    tr = Jxx + Jyy
    disc = np.sqrt(((Jxx - Jyy) / 2) ** 2 + Jxy ** 2)
    l1, l2 = tr / 2 + disc, tr / 2 - disc
    coh = ((l1 - l2) / (l1 + l2 + 1e-6)) ** 2
    iso_t = 0.5 * np.arctan2(2 * Jxy, Jxx - Jyy) + np.pi / 2          # isophote (edge) direction
    alpha = np.clip((coh - 0.35) / 0.3, 0, 1) * np.clip((np.sqrt(np.maximum(l1, 0)) - a.edge0) / a.edge0, 0, 1)
    for k in range(1, n + 1):
        ys, xs = np.where(lab == k)
        if len(ys) < 10:
            continue
        # local band direction per pixel: Gaussian-weighted principal axis of this component's own pixels, so a
        # curved band keeps its true normal right to its ends
        pad = int(3 * S)
        bx0, by0 = max(xs.min() - pad, 0), max(ys.min() - pad, 0)
        bx1, by1 = min(xs.max() + pad + 1, W), min(ys.max() + pad + 1, H)
        cm = (lab[by0:by1, bx0:bx1] == k).astype(np.float32)
        yy, xx = np.mgrid[by0:by1, bx0:bx1].astype(np.float32)
        xx -= xs.mean(); yy -= ys.mean()
        g = lambda z: cv2.GaussianBlur(z, (0, 0), S)
        m0 = g(cm) + 1e-6
        mx, my = g(cm * xx) / m0, g(cm * yy) / m0
        cxx = g(cm * xx * xx) / m0 - mx * mx
        cyy = g(cm * yy * yy) / m0 - my * my
        cxy = g(cm * xx * yy) / m0 - mx * my
        ang = 0.5 * np.arctan2(2 * cxy, cxx - cyy)[ys - by0, xs - bx0]
        nx, ny = -np.sin(ang), np.cos(ang)
        if a.rho > 0:
            ix, iy = np.cos(iso_t[ys, xs]), np.sin(iso_t[ys, xs])
            dot = ix * nx + iy * ny
            al = alpha[ys, xs] * (np.abs(dot) > 0.5)                  # only if it still crosses the band
            sg = np.sign(dot)
            nx, ny = (1 - al) * nx + al * sg * ix, (1 - al) * ny + al * sg * iy
            nn = np.hypot(nx, ny) + 1e-6
            nx, ny = nx / nn, ny / nn

        def march(px, py, ux, uy):
            """first pixel outside the mask along (ux,uy): distance (-2 = dead end: paper, outline, frame edge)
            and the mean colour of a few px just beyond it"""
            d = np.full(len(px), -1.0)
            v = np.zeros((len(px), 3), np.float32)
            for st in range(1, 90):
                todo = np.where(d == -1)[0]
                if not len(todo):
                    break
                qx = np.round(px[todo] + ux[todo] * st).astype(int)
                qy = np.round(py[todo] + uy[todo] * st).astype(int)
                inside = (qx >= 0) & (qx < W) & (qy >= 0) & (qy < H)
                qxc, qyc = np.clip(qx, 0, W - 1), np.clip(qy, 0, H - 1)
                dead = inside & (paper[qyc, qxc] | ink[qyc, qxc])      # never sample paper or across an outline
                ok = inside & ~M[qyc, qxc] & ~dead
                acc = np.zeros((len(todo), 3), np.float32)
                cnt = np.zeros(len(todo), np.float32)
                for e in range(3, 9):                                    # average a few px just beyond the edge
                    sx = np.round(qx + ux[todo] * e).astype(int)
                    sy = np.round(qy + uy[todo] * e).astype(int)
                    ins = (sx >= 0) & (sx < W) & (sy >= 0) & (sy < H)
                    sxc, syc = np.clip(sx, 0, W - 1), np.clip(sy, 0, H - 1)
                    good = ins & ~invalid[syc, sxc]
                    acc[good] += bl[syc[good], sxc[good]]
                    cnt[good] += 1
                ok2 = ok & (cnt >= 2)
                d[todo[ok2]] = st
                v[todo[ok2]] = acc[ok2] / cnt[ok2][:, None]
                d[todo[(~inside) | dead | (ok & ~ok2)]] = -2
            return d, v

        da, va = march(xs, ys, nx, ny)
        db, vb = march(xs, ys, -nx, -ny)
        # one side blocked (an outline or the paper edge cuts the limb axis, e.g. where a band crosses the lit rim):
        # try the limb axis tilted by up to 40 degrees and take the first tilt that reaches skin on both sides
        for dg in (15, -15, 30, -30, 40, -40):
            one = np.where((da > 0) != (db > 0))[0]
            if not len(one):
                break
            c, s = math.cos(math.radians(dg)), math.sin(math.radians(dg))
            rx, ry = nx[one] * c - ny[one] * s, nx[one] * s + ny[one] * c
            d1, v1 = march(xs[one], ys[one], rx, ry)
            d2, v2 = march(xs[one], ys[one], -rx, -ry)
            fix = (d1 > 0) & (d2 > 0)
            j = one[fix]
            da[j], va[j], db[j], vb[j] = d1[fix], v1[fix], d2[fix], v2[fix]
        okA, okB = da > 0, db > 0
        both = okA & okB
        out = np.zeros((len(ys), 3), np.float32)
        wa = db[both] / (da[both] + db[both])
        out[both] = va[both] * wa[:, None] + vb[both] * (1 - wa[:, None])
        out[okA & ~okB] = va[okA & ~okB]
        out[okB & ~okA] = vb[okB & ~okA]
        got = okA | okB
        # texture: a copy of the skin band just beyond the stroke, shifted along the limb by the stroke's width
        T = np.where(both, da + db, np.where(okA, da, db)) + 3
        t = np.zeros(len(ys), np.float32)
        gt = np.zeros(len(ys), bool)
        for sgn in (1, -1):
            tx = np.round(xs + sgn * nx * T).astype(int)
            ty = np.round(ys + sgn * ny * T).astype(int)
            ins = (tx >= 0) & (tx < W) & (ty >= 0) & (ty < H)
            txc, tyc = np.clip(tx, 0, W - 1), np.clip(ty, 0, H - 1)
            okt = ins & ~invalid[tyc, txc] & ~gt
            t[okt] = hp[tyc[okt], txc[okt]]
            gt |= okt
        low[ys[got], xs[got]] = out[got]
        tex[ys[got], xs[got], 0] = t[got]
        filled[ys[got], xs[got]] = True
    w = filled.astype(np.float32)
    num = cv2.GaussianBlur(low * w[..., None], (0, 0), 1.5)
    den = cv2.GaussianBlur(w, (0, 0), 1.5)[..., None]
    low = np.where(den > 1e-3, num / np.maximum(den, 1e-3), low)
    res = np.where(filled[..., None], low * (1 + tex / np.maximum(low.mean(2, keepdims=True), 25)), orig)
    rest = M & ~filled
    if rest.any():                                       # nothing to sample on either side: plain inpaint
        res = cv2.inpaint(np.clip(res, 0, 255).astype(np.uint8), rest.astype(np.uint8) * 255, 3,
                          cv2.INPAINT_NS).astype(np.float32)
    soft = cv2.GaussianBlur(M.astype(np.float32), (0, 0), 1.0)[..., None]
    f[:] = res * soft + orig * (1 - soft)
    return f


def bands_prepass(src, W, H, t0f, bthr):
    """static paper border (bright in every frame) and pale paint already present in the clean frames (< t0f)"""
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          stdout=subprocess.PIPE)
    mn, pre, i = None, np.zeros((H, W), bool), 0
    while True:
        buf = rd.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        m = f.min(2)
        mn = m if mn is None else np.minimum(mn, m)
        if i < t0f:
            fi = f.astype(np.int16)
            pre |= (fi[..., 2] > bthr) & (fi[..., 0] > 140)
        i += 1
    rd.wait()
    paper = edil(mn > 170, 5)
    return paper, edil(pre, 7)


def bands_main(a):
    W, H, rate, fps = probe(a.src)
    t0f, t1f = int(round(a.t0 * fps)), int(round(min(a.t1, 1e6) * fps))
    boxes = []
    for b in a.box:
        x0, y0, x1, y1 = [int(v) for v in b.split(",")]
        boxes.append((max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)))
    paper, pre = bands_prepass(a.src, W, H, t0f, a.bthr)
    reader = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                              stdout=subprocess.PIPE)
    enc = lambda dst, pix: subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", pix, "-s", f"{W}x{H}", "-r", rate, "-i", "-",
         "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
    writer = None if a.preview else enc(a.dst, "rgb24")
    mwriter = enc(a.maskdump, "gray") if (a.maskdump and not a.preview) else None
    step = max(1, int(fps * 0.8))
    i, previews, log = 0, [], []
    ux0, uy0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    ux1, uy1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    while True:
        buf = reader.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
        orig = f.copy()
        M = np.zeros((H, W), bool)
        if t0f <= i <= t1f:
            for (x0, y0, x1, y1) in boxes:
                M[y0:y1, x0:x1] |= band_mask(f[y0:y1, x0:x1], paper[y0:y1, x0:x1], pre[y0:y1, x0:x1], a)
            if M.any():
                fill_bands(f, M, paper, a)
            log.append((i, int(M.sum())))
        out = np.clip(f, 0, 255).astype(np.uint8)
        if a.preview:
            if i >= t0f and (i - t0f) % step == 0:
                ov = orig.astype(np.uint8).copy()
                ov[M] = (ov[M] * 0.45 + np.array([0, 255, 0]) * 0.55).astype(np.uint8)
                crop = (ux0, uy0, ux1, uy1)
                previews.append([Image.fromarray(x).crop(crop) for x in (orig.astype(np.uint8), ov, out)])
            if len(previews) >= 7:
                break
        else:
            writer.stdin.write(out.tobytes())
            if mwriter:
                mwriter.stdin.write((M.astype(np.uint8) * 255).tobytes())
        i += 1
    reader.terminate()
    if writer:
        writer.stdin.close(); writer.wait()
        if mwriter:
            mwriter.stdin.close(); mwriter.wait()
        edited = [n for _, n in log]
        print(a.dst, i, "frames; frames with a mark:", sum(1 for n in edited if n),
              "first", next((j for j, n in log if n), None), "max px", max(edited) if edited else 0)
    else:
        cw, ch = previews[0][0].size
        s = 300 / ch
        tw, th = int(cw * s), 300
        P = Image.new("RGB", (tw * 3 + 20, th * len(previews) + 4 * len(previews)), "white")
        for j, row in enumerate(previews):
            for c, im in enumerate(row):
                P.paste(im.resize((tw, th)), (c * (tw + 10), j * (th + 4)))
        P.save(a.preview); print(a.preview)


def draw_women_mark(f, cx, cy, ang, L):
    H, W, _ = f.shape
    S = 4
    ux, uy = math.sin(ang), -math.cos(ang)
    px, py = math.cos(ang), math.sin(ang)
    foot = (cx - ux * L * 0.4, cy - uy * L * 0.4)
    top = (foot[0] + ux * L, foot[1] + uy * L)
    bw = L * 0.2
    b0 = (foot[0] - px * bw - ux * 2.4, foot[1] - py * bw - uy * 2.4)
    b1 = (foot[0] + px * bw - ux * 2.4, foot[1] + py * bw - uy * 2.4)
    pad = int(L * 1.5) + 4
    x0, y0 = int(cx - pad), int(cy - pad)
    if x0 < 0 or y0 < 0 or x0 + 2 * pad > W or y0 + 2 * pad > H:
        return
    lay = Image.new("RGBA", (2 * pad * S, 2 * pad * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    tr = lambda p: ((p[0] - x0) * S, (p[1] - y0) * S)
    d.line([tr(foot), tr(top)], fill=(196, 44, 24, 235), width=int(2.3 * S))
    d.line([tr(b0), tr(b1)], fill=(246, 240, 228, 230), width=int(2.0 * S))
    lay = lay.resize((2 * pad, 2 * pad), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.35))
    la = np.asarray(lay).astype(np.float32)
    al = la[..., 3:4] / 255
    reg = f[y0:y0 + 2 * pad, x0:x0 + 2 * pad]
    f[y0:y0 + 2 * pad, x0:x0 + 2 * pad] = reg * (1 - al) + la[..., :3] * al


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst"); ap.add_argument("mode", choices=["remove", "women", "bands"])
    ap.add_argument("--at", default=None, help="remove/women (required): the mark's centre at --t0")
    ap.add_argument("--t0", type=float, default=0.0)
    ap.add_argument("--box", action="append", default=[], help="bands: X0,Y0,X1,Y1 search region (one per limb, repeatable)")
    ap.add_argument("--bthr", type=float, default=60, help="bands: blue-channel threshold of the pale stroke")
    ap.add_argument("--ring", type=float, default=0.55, help="bands: min share of skin around a stroke (lower for a stroke at the limb's edge)")
    ap.add_argument("--near", type=int, default=25, help="bands: px from the paper border counted as its painted fringe")
    ap.add_argument("--nsig", type=float, default=18, help="bands: radius (sigma, px) for the local band direction")
    ap.add_argument("--rho", type=float, default=14, help="bands: radius (px) for following the limb's own edges (0 = off)")
    ap.add_argument("--edge0", type=float, default=2, help="bands: edge strength (grey levels/px) where that starts")
    ap.add_argument("--maskdump", default="", help="bands: also write the per-frame mask as a grey video here")
    ap.add_argument("--len", type=float, default=22); ap.add_argument("--win", type=int, default=18)
    ap.add_argument("--tpl", type=int, default=46, help="template half-size (px)")
    ap.add_argument("--search", type=int, default=40, help="search radius per frame (px)")
    ap.add_argument("--angle", type=float, default=None, help="fixed mark angle in degrees (0 = vertical); default: follow the old mark")
    ap.add_argument("--up", type=float, default=1.6, help="window height above the centre, in --win units")
    ap.add_argument("--down", type=float, default=1.6, help="window height below the centre, in --win units")
    ap.add_argument("--pale", type=float, default=None, help="remove: also treat pixels with blue > PALE (and bright red) as mark: warm-lit cream clay on dark skin")
    ap.add_argument("--red", action="store_true", help="remove: also paint out the red line inside the mark")
    ap.add_argument("--skin-r", dest="skin_r", type=float, default=150, help="remove: red level above which a blob's ring counts as skin (lower for very dark skin)")
    ap.add_argument("--pink", action="store_true", help="also treat pale pink/cream as mark (old pinkish clay marks)")
    ap.add_argument("--anchor", choices=["red", "white"], default="red", help="women: follow the old red line or the old white bars")
    ap.add_argument("--foot", type=float, default=None, help="women: put the new mark's white bar this many px below the tracked centre")
    ap.add_argument("--skinfill", action="store_true", help="fill with the surrounding skin colour instead of inpainting (marks on a face edge)")
    ap.add_argument("--t1", type=float, default=1e9, help="stop editing after this time (s)")
    ap.add_argument("--notrack", action="store_true", help="keep the window fixed at --at (no template tracking)")
    ap.add_argument("--preview", default="")
    a = ap.parse_args()
    if not a.preview and Path(a.dst).exists():
        sys.exit(f"refusing to overwrite {a.dst}")
    if a.mode == "bands":
        if not a.box:
            sys.exit("bands needs at least one --box X0,Y0,X1,Y1")
        if a.maskdump and Path(a.maskdump).exists():
            sys.exit(f"refusing to overwrite {a.maskdump}")
        return bands_main(a)
    if not a.at:
        sys.exit("--at X,Y is required for remove/women")
    W, H, rate, fps = probe(a.src)
    reader = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                              stdout=subprocess.PIPE)
    writer = None if a.preview else subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", rate, "-i", "-",
         "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", a.dst], stdin=subprocess.PIPE)
    cx, cy = [float(v) for v in a.at.split(",")]
    t0f = int(round(a.t0 * fps))
    tpl = None
    ang = 0.0
    angs = []
    T, w = a.tpl, a.win
    i, previews, track = 0, [], []
    while True:
        buf = reader.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
        orig = f.copy()
        if t0f <= i <= int(round(a.t1 * fps)):
            g = cv2.cvtColor(np.clip(f, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
            if a.notrack:
                pass
            elif tpl is None:
                tpl = g[int(cy - T):int(cy + T), int(cx - T):int(cx + T)].astype(np.float32)
            else:
                sx0, sy0 = int(cx - T - a.search), int(cy - T - a.search)
                sx1, sy1 = int(cx + T + a.search), int(cy + T + a.search)
                sx0, sy0, sx1, sy1 = max(sx0, 0), max(sy0, 0), min(sx1, W), min(sy1, H)
                area = g[sy0:sy1, sx0:sx1].astype(np.float32)
                if area.shape[0] > tpl.shape[0] and area.shape[1] > tpl.shape[1]:
                    r = cv2.matchTemplate(area, tpl, cv2.TM_CCOEFF_NORMED)
                    _, mv, _, ml = cv2.minMaxLoc(r)
                    if mv > 0.35:
                        cx, cy = sx0 + ml[0] + T, sy0 + ml[1] + T
                        new = g[int(cy - T):int(cy + T), int(cx - T):int(cx + T)].astype(np.float32)
                        if new.shape == tpl.shape:
                            tpl = 0.85 * tpl + 0.15 * new
            if a.mode == "women" and a.anchor == "white":
                # refine on the old mark's white bars (between the brows): small white blobs near the last position
                import scipy.ndimage as ndi
                R0 = 45
                qx0, qy0 = max(int(cx - R0), 0), max(int(cy - R0), 0)
                qx1, qy1 = min(int(cx + R0), W), min(int(cy + R0), H)
                wq = white_mask(f[qy0:qy1, qx0:qx1])
                lab, n = ndi.label(wq)
                cands = []
                for k in range(1, n + 1):
                    yy, xx = np.where(lab == k)
                    if not (6 <= len(yy) <= 400):
                        continue
                    bx, by = qx0 + xx.mean(), qy0 + yy.mean()
                    if math.hypot(bx - cx, by - cy) < 22:
                        cands.append((bx, by, len(yy)))
                if cands:
                    wsum = sum(c[2] for c in cands)
                    cx = sum(c[0] * c[2] for c in cands) / wsum
                    cy = sum(c[1] * c[2] for c in cands) / wsum
            elif a.mode == "women":
                # refine on the old mark itself: the vertical red line closest to the last position (max jump 25 px)
                import scipy.ndimage as ndi
                R0 = 55
                qx0, qy0 = max(int(cx - R0), 0), max(int(cy - R0), 0)
                qx1, qy1 = min(int(cx + R0), W), min(int(cy + R0), H)
                rq = red_mask(f[qy0:qy1, qx0:qx1])
                lab, n = ndi.label(rq)
                best = None
                for k in range(1, n + 1):
                    yy, xx = np.where(lab == k)
                    if len(yy) < 6:
                        continue
                    c = np.cov(np.vstack([xx - xx.mean(), yy - yy.mean()]))
                    ev, vec = np.linalg.eigh(c)
                    if ev[1] / max(ev[0], 1e-6) < 3.0 or abs(vec[1, 1]) < 0.6:
                        continue
                    bx, by = qx0 + xx.mean(), qy0 + yy.mean()
                    dd = math.hypot(bx - cx, by - cy)
                    if dd < 25 and (best is None or dd < best[0]):
                        best = (dd, bx, by)
                if best is not None:
                    cx, cy = best[1], best[2]
            x0, y0, x1, y1 = int(cx - w), int(cy - w * a.up), int(cx + w), int(cy + w * a.down)
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
            reg = f[y0:y1, x0:x1]
            if a.mode == "remove":
                mk = white_mask(reg)
                if a.pink:
                    R, G, B = reg[..., 0], reg[..., 1], reg[..., 2]
                    mk |= (R > 215) & (G > 160) & (B > 140) & (R - B < 100)
                if a.pale is not None:   # warm-lit cream clay on very dark skin (S04-190): pale = high blue + bright red
                    R, G, B = reg[..., 0], reg[..., 1], reg[..., 2]
                    mk |= (B > a.pale) & (R > 170) & (G > 120)
                if a.red:                # the vermilion line inside the namam goes too
                    mk |= red_mask(reg)
                    mk = ndi_close(mk)
                # keep only blobs that sit on skin (their ring is mostly skin): never the wall or cloth beside the limb
                import scipy.ndimage as ndi
                R, G, B = reg[..., 0], reg[..., 1], reg[..., 2]
                skin = (R > a.skin_r) & (G > 40) & (G < 180) & (B < 130) & (R - B > 70)
                lab, n = ndi.label(mk)
                keep = np.zeros_like(mk)
                for k in range(1, n + 1):
                    b = lab == k
                    ring = dilate(b, 7) & ~b
                    if ring.sum() and (skin & ring).sum() / ring.sum() > 0.55:
                        keep |= b
                mk = keep
            else:
                rm = red_mask(reg)
                mk = rm | white_mask(reg)
                if a.pink:
                    R, G, B = reg[..., 0], reg[..., 1], reg[..., 2]
                    mk |= (R > 215) & (G > 160) & (B > 150) & (R - B < 90)
                ry, rx = np.where(rm)
                if len(ry) > 8:
                    c = np.cov(np.vstack([rx - rx.mean(), ry - ry.mean()]))
                    ev, vec = np.linalg.eigh(c)
                    vx, vy = vec[:, 1]
                    if vy > 0:
                        vx, vy = -vx, -vy
                    if abs(vy) > 0.6:
                        angs.append(math.atan2(vx, -vy))
                ang = float(np.median(angs[-9:])) if angs else 0.0
                if a.angle is not None:
                    ang = math.radians(a.angle)
            m = np.zeros((H, W), bool)
            m[y0:y1, x0:x1] = mk
            m = dilate(m, 5) & dilate(np.pad(np.ones((y1 - y0, x1 - x0), bool), ((y0, H - y1), (x0, W - x1))), 1)
            if a.skinfill:
                m &= f.max(2) > 95          # never paint over the ink outline
            fill(f, m, seed=i, skinfill=a.skinfill)
            if a.mode == "remove" and m.any():
                # restore an ink contour that the old mark interrupted: fit a line to the dark contour pixels just
                # outside the filled area and redraw it only inside that area
                near = dilate(m, 25) & ~m
                dk = (orig.max(2) < 85) & near
                ys, xs = np.where(dk)
                if len(ys) > 30:
                    vx, vy, x0l, y0l = cv2.fitLine(np.column_stack([xs, ys]).astype(np.float32), cv2.DIST_HUBER, 0, 0.01, 0.01).ravel()
                    d = np.abs((xs - x0l) * vy - (ys - y0l) * vx)
                    if np.median(d) < 2.5:          # the dark pixels really form one straight-ish contour
                        col = np.median(orig[ys, xs], axis=0)
                        lay = np.zeros((H, W), np.uint8)
                        p0 = (int(x0l - vx * 200), int(y0l - vy * 200)); p1 = (int(x0l + vx * 200), int(y0l + vy * 200))
                        cv2.line(lay, p0, p1, 255, 3, cv2.LINE_AA)
                        al = (lay.astype(np.float32) / 255) * dilate(m, 3)
                        f[:] = f * (1 - al[..., None]) + col * al[..., None]
            if a.mode == "women":
                if a.foot is None:
                    draw_women_mark(f, cx, cy, ang, a.len)
                else:   # shift so the foot (white bar) sits a.foot px below the tracked centre
                    ux, uy = math.sin(ang), -math.cos(ang)
                    k = 0.4 * a.len - a.foot
                    draw_women_mark(f, cx + ux * k, cy + uy * k, ang, a.len)
            track.append((i, round(cx, 1), round(cy, 1)))
        out = np.clip(f, 0, 255).astype(np.uint8)
        if a.preview:
            if i >= t0f and (i - t0f) % max(1, int(fps * 0.8)) == 0:
                crop = (int(cx - 70), int(cy - 70), int(cx + 70), int(cy + 70))
                previews.append((Image.fromarray(orig.astype(np.uint8)).crop(crop), Image.fromarray(out).crop(crop)))
            if len(previews) >= 7:
                break
        else:
            writer.stdin.write(out.tobytes())
        i += 1
    reader.terminate()
    if writer:
        writer.stdin.close(); writer.wait()
        print(a.dst, i, "frames; track", track[0], "->", track[-1])
    else:
        P = Image.new("RGB", (200 * len(previews), 400), "white")
        for j, (b, c) in enumerate(previews):
            P.paste(b.resize((200, 200)), (j * 200, 0)); P.paste(c.resize((200, 200)), (j * 200, 200))
        P.save(a.preview); print(a.preview)


if __name__ == "__main__":
    main()
