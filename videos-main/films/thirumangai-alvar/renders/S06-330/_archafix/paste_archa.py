#!/usr/bin/env python3
"""Paste the Codex archa edit (S06-330 _archafix/crop-edit-vN.png) back into key-v1c.png -> key-v1d.png.
Mask: a rounded rectangle over the sanctum opening only (box coords), feathered, x a cosine taper at the box border.
Colour match: per-channel least-squares gain+offset fitted on pixels OUTSIDE the mask (the unchanged surroundings).
usage: paste_archa.py <edit.png> <out.png> <mask_out.png> X0 Y0 X1 Y1 [--feather S] [--dry]"""
import sys, os, ast, argparse
import numpy as np
from PIL import Image, ImageFilter

R = '/Users/srikanthsamudrala/Documents/Projects/video-ai/films/thirumangai-alvar/renders/S06-330/'
ap = argparse.ArgumentParser()
ap.add_argument('edit'); ap.add_argument('out'); ap.add_argument('mask_out')
ap.add_argument('rect', nargs=4, type=float, help='mask rectangle in BOX coords x0 y0 x1 y1')
ap.add_argument('--feather', type=float, default=3.0)
ap.add_argument('--border', type=int, default=8)
ap.add_argument('--dry', action='store_true')
a = ap.parse_args()

box = ast.literal_eval(open(R + '_archafix/box.txt').read().strip())
x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
key = Image.open(R + 'key-v1c.png').convert('RGB')
orig = np.asarray(key.crop(box), float)
edit = np.asarray(Image.open(a.edit).convert('RGB').resize((w, h), Image.LANCZOS), float)

rx0, ry0, rx1, ry1 = a.rect
m = np.zeros((h, w)); m[int(ry0):int(ry1), int(rx0):int(rx1)] = 1.0
m = np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(a.feather)), float) / 255.0
# hard clip: nothing outside the rectangle grown by 2*feather
hard = np.zeros((h, w)); g = int(2 * a.feather + 1)
hard[max(0, int(ry0) - g):int(ry1) + g, max(0, int(rx0) - g):int(rx1) + g] = 1
m *= hard
def ramp(n, B):
    r = np.ones(n); k = np.arange(B)
    r[:B] = 0.5 - 0.5 * np.cos(np.pi * k / B); r[n - B:] = r[:B][::-1]
    return r
# taper only at left/right/bottom box borders (the top border is the frame's own top edge; mask starts below it)
m = m * ramp(w, a.border)[None, :] * np.concatenate([np.ones(h - a.border), ramp(h, a.border)[h - a.border:]])[:, None]

# keep the painting's torn paper edge exactly: exclude original paper pixels (bright, unsaturated), dilated and feathered
L = orig.mean(axis=2); sat = orig.max(axis=2) - orig.min(axis=2)
paper = ((L > 200) & (sat < 60)).astype('uint8') * 255
paper[40:, :] = 0                                    # the deckle edge lives only in the top rows of the box
pm = Image.fromarray(paper).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
m = m * (1 - np.asarray(pm, float) / 255.0)
bg = m < 0.01
matched = np.empty_like(edit); fits = []
for c in range(3):
    gn, o = np.polyfit(edit[..., c][bg], orig[..., c][bg], 1)
    matched[..., c] = edit[..., c] * gn + o
    fits.append((round(float(gn), 4), round(float(o), 2)))
matched = np.clip(matched, 0, 255)
resid = np.abs(matched - orig)[bg].mean()
out_crop = orig * (1 - m[..., None]) + matched * m[..., None]
res = key.copy()
res.paste(Image.fromarray(np.round(out_crop).astype('uint8')), (x0, y0))
print('box', box, 'rect', a.rect, 'fits R,G,B', fits, 'bg residual after match %.2f' % resid)
diff = np.abs(np.asarray(res, int) - np.asarray(key, int)).max(axis=2)
ys, xs = np.nonzero(diff)
print('changed pixels', len(xs), 'bbox x %d-%d y %d-%d' % (xs.min(), xs.max(), ys.min(), ys.max()) if len(xs) else 'none')
for p in ([a.out, a.mask_out] if not a.dry else []):
    if os.path.exists(p):
        sys.exit('REFUSING to overwrite ' + p)
res.save(a.out)
if not a.dry:
    full = np.zeros((key.height, key.width)); full[y0:y1, x0:x1] = m
    Image.fromarray(np.round(full * 255).astype('uint8')).save(a.mask_out)
print('wrote', a.out, '' if a.dry else a.mask_out)
