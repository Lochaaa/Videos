#!/usr/bin/env python3
"""S08-090: find and paint out the tripundra (three white bands, red dot, short stem) on the sculptor's forehead in
one frame, pose-independently (no reference frame). Used by markfix_forehead.py for the frames where the head has
turned. Detection per frame, anchored on the red dot:
  dot     = the bright-red blob (R>170, G<90, B<80) of 40-260 px nearest the previous dot position (the turban's
            darker reds fail the test or are far bigger);
  bands   = pale components (B>140, R>200, G>170) near the dot: (a) top and middle band halves: centroid between
            35 px above and 9 px below the dot centre, within 62 px left/right, width >= 15, height <= 26 px; (b) the bottom band
            (with its stem): the first pale component under the dot whose x-range contains the dot's column.
            The eyebrows are separate components left and right of centre and never pass under the dot.
  mask    = those components + the dot + its dark-red rim, dilated 2 px, plus any half-pale pixel (B>95) inside
            that dilation (the bands' soft edges).
Fill: each masked column run is filled by linear interpolation between the nearest TRUE skin pixels above and below
(skin test R>150, B<125, R-B>60, not pale; searched up to 8 px; a missing side, e.g. eyebrow right under the band,
falls back to the other side), smoothed along x (sigma 1.5) inside the mask, plus the skin's own high-pass texture
mirrored from just above the run (clipped +-10); 1 px feather."""
import numpy as np, cv2

SEARCH = 90          # half-size of the search window around the previous dot position


def skin(px):
    B, G, R = px[..., 0].astype(int), px[..., 1].astype(int), px[..., 2].astype(int)
    return (R > 150) & (B < 125) & (R - B > 60)


def detect(f, prev_dot):
    H, W = f.shape[:2]
    cx, cy = prev_dot
    x0, y0 = int(max(cx - SEARCH, 0)), int(max(cy - SEARCH, 0))
    x1, y1 = int(min(cx + SEARCH, W)), int(min(cy + SEARCH, H))
    r = f[y0:y1, x0:x1].astype(int); B, G, R = r[..., 0], r[..., 1], r[..., 2]
    red = ((R > 170) & (G < 90) & (B < 80) & (R - G > 110)).astype(np.uint8)
    k, lab, st, cen = cv2.connectedComponentsWithStats(red)
    best = None
    for i in range(1, k):
        if 40 <= st[i, 4] <= 260 and st[i, 2] <= 24 and st[i, 3] <= 26:
            d = np.hypot(cen[i][0] + x0 - cx, cen[i][1] + y0 - cy)
            if d < 40 and (best is None or d < best[0]):
                best = (d, i)
    if best is None:
        return None
    di = best[1]
    dcx, dcy = cen[di][0], cen[di][1]                      # window coords
    dbot = st[di, 1] + st[di, 3]
    pale = ((B > 140) & (R > 200) & (G > 170)).astype(np.uint8)
    kp, lp, sp, cp = cv2.connectedComponentsWithStats(pale)
    sel = np.zeros_like(pale, bool); picked = []
    # bottom band (+ stem): the first pale component met scanning down the dot's own columns from its bottom edge
    bottom = None
    for dx in (0, -2, 2, -4, 4):
        xc = int(round(dcx)) + dx
        if not (0 <= xc < pale.shape[1]): continue
        for y in range(int(dbot), min(int(dbot) + 16, pale.shape[0])):
            if lp[y, xc] > 0 and sp[lp[y, xc], 4] >= 15:
                bottom = lp[y, xc]; break
        if bottom is not None: break
    for i in range(1, kp):
        x, y, w, h, a = sp[i]
        if a < 15 or i == bottom: continue
        ccx, ccy = cp[i]
        if -35 <= ccy - dcy <= 9 and abs(ccx - dcx) <= 62 and w >= 15 and h <= 26 and x >= dcx - 70 and x + w <= dcx + 75:
            sel |= lp == i; picked.append(('band', int(x + x0), int(y + y0), int(w), int(h)))
    if bottom is not None:
        sel |= lp == bottom
        x, y, w, h, a = sp[bottom]; picked.append(('bottom', int(x + x0), int(y + y0), int(w), int(h)))
    dot = lab == di
    rim = cv2.dilate(dot.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    rim &= (R > 120) & (G < 120) & (B < 110)                 # dark-red outline of the dot
    core = sel | dot | rim
    # one solid region: close the gaps between the bands, then grow 3 px over the bands' darker shaded edges
    hull = cv2.morphologyEx(core.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 13))) > 0
    hull = cv2.dilate((hull | core).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    # protect every OTHER pale component (eyebrows, hair): never painted, never used as a fill source
    other = (pale > 0) & ~sel & ~dot
    protect = cv2.dilate(other.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    hull &= ~protect
    full = np.zeros((H, W), bool); full[y0:y1, x0:x1] = hull
    prot = np.zeros((H, W), bool); prot[y0:y1, x0:x1] = protect
    return (full, prot), (dcx + x0, dcy + y0), picked


def fill(f, mm):
    """mm = (hull, protect). Smooth inpaint (Navier-Stokes) of the hull from the surrounding skin, with protected
    pale pixels (eyebrows, hair) also marked unknown so they never feed the fill; then the skin's own texture
    (high-pass sigma 2.5, mirrored per column from just above the hull, clipped +-10) is added; 1.2 px feather."""
    m, prot = mm
    ys, xs = np.where(m)
    if not len(xs):
        return f, m
    H, W = m.shape
    x0, x1 = max(xs.min() - 30, 0), min(xs.max() + 31, W); y0, y1 = max(ys.min() - 30, 0), min(ys.max() + 31, H)
    crop = f[y0:y1, x0:x1]; mc = m[y0:y1, x0:x1]; pc = prot[y0:y1, x0:x1]
    unknown = ((mc | pc) * 255).astype(np.uint8)
    sm = cv2.inpaint(crop, unknown, 6, cv2.INPAINT_NS).astype(np.float32)
    cf = crop.astype(np.float32)
    hp = cf - cv2.GaussianBlur(cf, (0, 0), 2.5)
    sk = skin(crop) & ~mc & ~pc
    tex = np.zeros_like(cf)
    for x in range(mc.shape[1]):
        yy = np.where(mc[:, x])[0]
        if not len(yy): continue
        ya = yy[0]
        for y in yy:
            src = ya - 1 - ((y - ya) % max(ya - 1, 1))
            if 0 <= src < mc.shape[0] and sk[src, x]:
                tex[y, x] = np.clip(hp[src, x], -10, 10)
    fillc = sm + tex
    a = cv2.GaussianBlur(mc.astype(np.float32), (0, 0), 1.2)
    a = np.maximum(a, cv2.erode(mc.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32))[..., None]
    out = f.copy()
    out[y0:y1, x0:x1] = np.clip(cf * (1 - a) + fillc * a, 0, 255).astype(np.uint8)
    return out, m
