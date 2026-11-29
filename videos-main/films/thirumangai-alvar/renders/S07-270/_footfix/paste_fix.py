#!/usr/bin/env python3
"""Paste a Codex crop edit back into an approved keyframe (method of renders/S04-320/key-v1b.prompt.md).

Usage: paste_fix.py <config.json> [--dry OUTDIR] [--analyse OUTDIR]
config: {"key": ..., "box_file": ..., "edit": ..., "out": ..., "mask_out": ...,
         "polys": [[[x,y],...], ...]   (mask polygons in BOX coordinates, key-v1 pixel scale),
         "feather": 6, "border": 12}
--analyse: writes a diff heat map (edit vs crop, after mean colour offset) and an alignment search, no paste.
Without --dry/--analyse writes <out> and <mask_out>, refusing to overwrite."""
import sys, os, ast, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def load(cfg):
    box = ast.literal_eval(open(cfg['box_file']).read().strip())
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    key = Image.open(cfg['key']).convert('RGB')
    orig = np.asarray(key.crop(box), float)
    edit_full = Image.open(cfg['edit']).convert('RGB')
    edit = np.asarray(edit_full.resize((w, h), Image.LANCZOS), float)
    return box, key, orig, edit, edit_full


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


def main():
    cfg = json.load(open(sys.argv[1]))
    box, key, orig, edit, edit_full = load(cfg)
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    if '--analyse' in sys.argv:
        od = sys.argv[sys.argv.index('--analyse') + 1]
        # alignment: shift the edit at crop scale over +-12 px, compare on the 15% border frame of the crop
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
        print('alignment best (err, dx, dy) at crop scale:', tuple(round(float(v), 2) for v in best))
        d = smooth_diff(edit, orig)
        print('mean colour (orig, edit):', orig.mean((0, 1)).round(1), edit.mean((0, 1)).round(1))
        heat = np.clip(d * 4, 0, 255).astype('uint8')
        Image.fromarray(heat).resize((w * 3, h * 3), Image.NEAREST).save(os.path.join(od, 'diffheat.png'))
        ys, xs = np.where(d > 18)
        if len(xs):
            print('changed (smoothed diff>18) bbox in box coords:', xs.min(), ys.min(), xs.max(), ys.max())
        return
    m = poly_mask(w, h, cfg['polys'], cfg.get('feather', 6), cfg.get('border', 12))
    bg = m < 0.01
    matched = np.empty_like(edit); fits = []
    for c in range(3):
        g, o = np.polyfit(edit[..., c][bg], orig[..., c][bg], 1)
        matched[..., c] = edit[..., c] * g + o
        fits.append((round(float(g), 4), round(float(o), 2)))
    matched = np.clip(matched, 0, 255)
    out_crop = orig * (1 - m[..., None]) + matched * m[..., None]
    res = key.copy()
    res.paste(Image.fromarray(np.round(out_crop).astype('uint8')), (x0, y0))
    print('box', box, 'colour fits (gain, offset) R,G,B:', fits)
    print('mask max at box border', round(float(max(m[0].max(), m[-1].max(), m[:, 0].max(), m[:, -1].max())), 4))
    # coverage: changed pixels (smoothed diff of colour-matched edit vs orig > 18) not covered by mask >= 0.95
    d = smooth_diff(matched, orig)
    ch = d > 18
    print('changed px (diff>18):', int(ch.sum()), ' of them with mask<0.95:', int((ch & (m < 0.95)).sum()),
          ' with mask<0.5:', int((ch & (m < 0.5)).sum()))
    a = np.asarray(res, int); b = np.asarray(key, int)
    dd = np.abs(a - b).max(2)
    ys, xs = np.where(dd > 0)
    print('full-frame changed pixels: n=%d bbox x %d-%d, y %d-%d' % (len(xs), xs.min(), xs.max(), ys.min(), ys.max()))
    ys, xs = np.where(dd > 8)
    print('full-frame pixels changed >8 levels: n=%d bbox x %d-%d, y %d-%d' % (len(xs), xs.min(), xs.max(), ys.min(), ys.max()))
    outside = dd.copy(); outside[y0:y1, x0:x1] = 0
    print('max change outside box:', int(outside.max()))
    if '--dry' in sys.argv:
        od = sys.argv[sys.argv.index('--dry') + 1]
        res.save(os.path.join(od, 'dry.png'))
        full = np.zeros((key.height, key.width)); full[y0:y1, x0:x1] = m
        Image.fromarray(np.round(full * 255).astype('uint8')).save(os.path.join(od, 'dry-mask.png'))
        Image.fromarray(np.round(m * 255).astype('uint8')).save(os.path.join(od, 'dry-mask-box.png'))
        return
    for p in (cfg['out'], cfg['mask_out']):
        if os.path.exists(p):
            sys.exit('REFUSING to overwrite ' + p)
    res.save(cfg['out'])
    full = np.zeros((key.height, key.width)); full[y0:y1, x0:x1] = m
    Image.fromarray(np.round(full * 255).astype('uint8')).save(cfg['mask_out'])
    print('wrote', cfg['out'], cfg['mask_out'])


if __name__ == '__main__':
    main()
