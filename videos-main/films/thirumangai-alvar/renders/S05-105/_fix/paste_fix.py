#!/usr/bin/env python3
"""Paste one or more Codex crop edits back into a keyframe (method of renders/S04-320/key-v1b.prompt.md and
renders/S05-100/key-v1b.prompt.md, extended to several boxes applied in order).

Usage: paste_fix.py <config.json> [--dry OUTDIR] [--analyse OUTDIR]
config: {"key": ..., "out": ..., "diff_out": ...,
         "fixes": [{"name": ..., "box_file": ..., "edit": ..., "mask_out": ...,
                    "polys": [[[x,y],...], ...]   (mask polygons in BOX coordinates, key pixel scale),
                    "feather": 5, "border": 12}, ...]}
--analyse: per fix, writes a diff heat map (edit vs crop, after mean colour offset) and an alignment search; no paste.
--dry: writes the result, masks and diff into OUTDIR only.
Without --dry/--analyse writes <out>, each <mask_out> and <diff_out>, refusing to overwrite."""
import sys, os, ast, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def read_box(path):
    return tuple(ast.literal_eval(open(path).read().strip()))


def poly_mask(w, h, polys, feather, border):
    m = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(m)
    for p in polys:
        d.polygon([tuple(q) for q in p], fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(feather)), float) / 255.0

    def ramp(n):
        r = np.ones(n); k = np.arange(border)
        r[:border] = 0.5 - 0.5 * np.cos(np.pi * k / border); r[n - border:] = r[:border][::-1]
        return r
    return m * ramp(h)[:, None] * ramp(w)[None, :]


def smooth_diff(a, b, sigma=2.0):
    d = np.abs((a - a.mean((0, 1))) - (b - b.mean((0, 1)))).mean(2)
    im = Image.fromarray(np.clip(d, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(sigma))
    return np.asarray(im, float)


def analyse(key, fx, od):
    box = read_box(fx['box_file']); x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    edit_full = Image.open(fx['edit']).convert('RGB')
    crop_up = np.asarray(key.crop(box).resize(edit_full.size, Image.LANCZOS), float)
    ef = np.asarray(edit_full, float)
    H, W = crop_up.shape[:2]; bw = int(0.15 * min(H, W))
    frame = np.zeros((H, W), bool); frame[:bw] = frame[-bw:] = True; frame[:, :bw] = frame[:, -bw:] = True
    best = None
    for dy in range(-12, 13, 2):
        for dx in range(-12, 13, 2):
            a = crop_up[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)]
            b = ef[max(0, -dy):H + min(0, -dy), max(0, -dx):W + min(0, -dx)]
            f = frame[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)]
            e = np.abs((a - a[f].mean(0)) - (b - b[f].mean(0))).mean(2)[f].mean()
            if best is None or e < best[0]:
                best = (e, dx, dy)
    print(fx['name'], 'alignment best (err, dx, dy) at crop scale:', tuple(round(float(v), 2) for v in best))
    orig = np.asarray(key.crop(box), float)
    edit = np.asarray(edit_full.resize((w, h), Image.LANCZOS), float)
    d = smooth_diff(edit, orig)
    print(fx['name'], 'mean colour (orig, edit):', orig.mean((0, 1)).round(1), edit.mean((0, 1)).round(1))
    heat = np.clip(d * 4, 0, 255).astype('uint8')
    Image.fromarray(heat).resize((w * 3, h * 3), Image.NEAREST).save(os.path.join(od, fx['name'] + '-diffheat.png'))
    ys, xs = np.where(d > 18)
    if len(xs):
        print(fx['name'], 'changed (smoothed diff>18) bbox in box coords:', xs.min(), ys.min(), xs.max(), ys.max())


def apply_fix(cur, fx):
    box = read_box(fx['box_file']); x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    orig = np.asarray(cur.crop(box), float)
    edit = np.asarray(Image.open(fx['edit']).convert('RGB').resize((w, h), Image.LANCZOS), float)
    m = poly_mask(w, h, fx['polys'], fx.get('feather', 6), fx.get('border', 12))
    bg = m < 0.01
    matched = np.empty_like(edit); fits = []
    for c in range(3):
        g, o = np.polyfit(edit[..., c][bg], orig[..., c][bg], 1)
        matched[..., c] = edit[..., c] * g + o
        fits.append((round(float(g), 4), round(float(o), 2)))
    matched = np.clip(matched, 0, 255)
    out_crop = orig * (1 - m[..., None]) + matched * m[..., None]
    res = cur.copy()
    res.paste(Image.fromarray(np.round(out_crop).astype('uint8')), (x0, y0))
    print(fx['name'], 'box', box, 'colour fits (gain, offset) R,G,B:', fits)
    print(fx['name'], 'mask max at box border', round(float(max(m[0].max(), m[-1].max(), m[:, 0].max(), m[:, -1].max())), 4))
    d = smooth_diff(matched, orig); ch = d > 18
    print(fx['name'], 'changed px (diff>18):', int(ch.sum()), ' of them with mask<0.95:', int((ch & (m < 0.95)).sum()),
          ' with mask<0.5:', int((ch & (m < 0.5)).sum()))
    full = np.zeros((cur.height, cur.width)); full[y0:y1, x0:x1] = m
    return res, full, box


def bbox_str(mask):
    ys, xs = np.where(mask)
    if not len(xs):
        return 'none'
    return 'n=%d x %d-%d, y %d-%d' % (len(xs), xs.min(), xs.max(), ys.min(), ys.max())


def main():
    cfg = json.load(open(sys.argv[1]))
    key = Image.open(cfg['key']).convert('RGB')
    if '--analyse' in sys.argv:
        od = sys.argv[sys.argv.index('--analyse') + 1]
        for fx in cfg['fixes']:
            analyse(key, fx, od)
        return
    cur = key; masks = []; boxes = []
    for fx in cfg['fixes']:
        cur, full, box = apply_fix(cur, fx); masks.append(full); boxes.append(box)
    a = np.asarray(cur, int); b = np.asarray(key, int)
    dd = np.abs(a - b).max(2)
    print('full-frame changed pixels (any):', bbox_str(dd > 0))
    print('full-frame changed pixels (>8 levels):', bbox_str(dd > 8))
    inside = np.zeros(dd.shape, bool)
    for (x0, y0, x1, y1), fx in zip(boxes, cfg['fixes']):
        sub = np.zeros(dd.shape, bool); sub[y0:y1, x0:x1] = True; inside |= sub
        print('  in %s box: any %s; >8 %s' % (fx['name'], bbox_str((dd > 0) & sub), bbox_str((dd > 8) & sub)))
    print('max change outside the boxes:', int(dd[~inside].max()))
    diff_img = Image.fromarray(np.clip(dd * 4, 0, 255).astype('uint8'))
    if '--dry' in sys.argv:
        od = sys.argv[sys.argv.index('--dry') + 1]
        cur.save(os.path.join(od, 'dry.png')); diff_img.save(os.path.join(od, 'dry-diff.png'))
        for fx, full in zip(cfg['fixes'], masks):
            Image.fromarray(np.round(full * 255).astype('uint8')).save(os.path.join(od, 'dry-mask-%s.png' % fx['name']))
        return
    outs = [cfg['out'], cfg['diff_out']] + [fx['mask_out'] for fx in cfg['fixes']]
    for p in outs:
        if os.path.exists(p):
            sys.exit('REFUSING to overwrite ' + p)
    cur.save(cfg['out']); diff_img.save(cfg['diff_out'])
    for fx, full in zip(cfg['fixes'], masks):
        Image.fromarray(np.round(full * 255).astype('uint8')).save(fx['mask_out'])
    print('wrote', *outs)


if __name__ == '__main__':
    main()
