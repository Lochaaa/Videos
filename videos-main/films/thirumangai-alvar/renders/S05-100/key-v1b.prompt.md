# S05-100 key-v1b: the Lord's foot redrawn with FIVE toes (crop edit pasted back)

Made 2026-11-23 for the director's note on S05-100 (2026-11-23): the bridegroom's foot had SIX toes (the stretched
ringed toe plus five toes on the ground). key-v1.png (approved 2026-11-22, event 20261122-222757-3154) is untouched;
this file is a NEW version. Method copied from renders/S04-320/key-v1b.prompt.md. Free (Codex); no Higgsfield.

## Sources
- Base frame: renders/S05-100/key-v1.png (1672 x 941).
- Crop box: _toefix/box.txt = (880, 640, 1300, 920) in key-v1 pixels (420 x 280).
  _toefix/crop-v1.png (1536 x 1024) is that box upscaled with Lanczos.
- Toe edit: _toefix/crop-edit-v1.png (1536 x 1024), a Codex image edit of crop-v1.png (crop attached as image 1, no
  other refs; the crop shows only the Alvar's hand and the foot, no face or torso, so no tiruman diagram) with the
  prompt in _toefix/crop-edit-v1.prompt.md (= prompts/S05-100-toefix-v1.md).

## What was done (script and config below; python3 + Pillow + numpy)
1. Checked the edit before pasting: the foot now has exactly five toes: on the ground the big toe (front, largest,
   broad nail) and three smaller toes stepping back to the little toe, plus the lifted second toe with the silver ring
   still pinched by his fingers. The old extra toe under his fingers is replaced by dust in shadow. The Alvar's
   fingers and the ring are unchanged in the edit; the background is pixel-aligned (best shift 0,0).
2. Resized crop-edit-v1.png to the box size (420 x 280) with Lanczos.
3. Colour match: per channel least-squares gain + offset fitted OUTSIDE the mask (mask < 0.01) and applied to the
   whole edit: R x0.9709 -4.81, G x1.0241 -0.88, B x0.8273 +16.21.
4. Mask: one polygon in box coordinates around the toe row, the toe bases and the old extra toe (config "polys"),
   raised at the top-left to just under the ring and his fingers so no trace of the old toe remains; Gaussian feather
   sigma 5 px, times a 12 px cosine taper to 0 at the box border. Saved full-frame as _toefix/paste-mask-v1.png.
5. Blend: out = key-v1 * (1 - mask) + colour-matched edit * mask, inside the box only; saved as key-v1b.png (the
   script refuses to overwrite).

## Checks (100 %, 200-300 % zoom; diff mask saved as _toefix/diff-vs-key-v1.png)
- Changed pixels vs key-v1: any change x 887-1266, y 732-893 (48,130 px, 3.1 % of the frame); > 8 levels x 893-1257,
  y 736-885. Max change outside the box: 0. The ring and the ringed toe tip (930-1005, 700-760): max 6 levels, 0 px
  over 8; the Alvar's fingers and thumb: max 3 levels.
- Five toes, natural spacing, rounded tips and nails, same warm brown skin as the instep and heel; the silk hem, heel,
  hand, ring, torch and night background are unchanged. No seam at the feather or the box edge.
- The new toes are slightly smoother in fine texture than the untouched foot (high-pass std 6.3 vs 8.6); not visible
  at 100 %, and the motion post-look adds paper texture over the whole frame.

## Config (as run)
```json
{
 "key": "/Users/srikanthsamudrala/Documents/Projects/video-ai/films/thirumangai-alvar/renders/S05-100/key-v1.png",
 "box_file": "/Users/srikanthsamudrala/Documents/Projects/video-ai/films/thirumangai-alvar/renders/S05-100/_toefix/box.txt",
 "edit": "/Users/srikanthsamudrala/Documents/Projects/video-ai/films/thirumangai-alvar/renders/S05-100/_toefix/crop-edit-v1.png",
 "out": "/Users/srikanthsamudrala/Documents/Projects/video-ai/films/thirumangai-alvar/renders/S05-100/key-v1b.png",
 "mask_out": "/Users/srikanthsamudrala/Documents/Projects/video-ai/films/thirumangai-alvar/renders/S05-100/_toefix/paste-mask-v1.png",
 "polys": [
  [
   [
    16.4,
    164.1
   ],
   [
    27.3,
    136.7
   ],
   [
    54.7,
    128.0
   ],
   [
    87.5,
    127.4
   ],
   [
    117.6,
    126.3
   ],
   [
    136.7,
    120.3
   ],
   [
    153.1,
    113.5
   ],
   [
    175.0,
    106.6
   ],
   [
    207.8,
    102.5
   ],
   [
    246.1,
    108.0
   ],
   [
    287.1,
    117.6
   ],
   [
    328.1,
    131.2
   ],
   [
    358.2,
    153.1
   ],
   [
    374.6,
    177.7
   ],
   [
    377.3,
    207.8
   ],
   [
    360.9,
    237.9
   ],
   [
    300.8,
    244.7
   ],
   [
    246.1,
    244.7
   ],
   [
    191.4,
    243.4
   ],
   [
    136.7,
    240.6
   ],
   [
    82.0,
    233.8
   ],
   [
    41.0,
    222.9
   ],
   [
    15.0,
    199.6
   ]
  ]
 ],
 "feather": 5,
 "border": 12
}
```

## Script (as run: python3 paste_fix.py cfg.json)
```python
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
```
