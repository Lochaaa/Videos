# S04-160 key-v1b: whispering hand redrawn as his RIGHT hand (crop edit pasted back)

Made 2026-11-23 for the director's note on S04-160 (2026-11-23: "persons hand ... should be right hand but it is left
hand (hand close to mouth)"). key-v1.png (approved 2026-11-22, event 20261122-221741-cd04) is untouched; this file is a
NEW version. Method copied from renders/S04-320/key-v1b.prompt.md (crop, Codex-edit only the crop, colour-match,
feathered paste). Free (Codex); no Higgsfield.

## Diagnosis
In key-v1 the lean minister (chola-ministers:A, frame left, facing right, his RIGHT side toward camera) cups a hand at
his mouth with the back of the hand and the four fingernails toward us, but NO thumb is drawn, so the hand reads as a
left hand (it can be read as a left palm, and the forearm rises along the far side of his chest). Fix: the same hand,
back toward us, with the thumb clearly on the LEFT edge (the face/chin side). Back of hand toward the viewer + fingers
up + thumb on the viewer's left = a RIGHT hand.

## Sources
- Base frame: renders/S04-160/key-v1.png (1672 x 941).
- Crop box: _handfix/box.txt = (690, 330, 930, 690) in key-v1 pixels (240 x 360, portrait).
  _handfix/crop-v1.png (1024 x 1536) is that box upscaled with Lanczos.
- Hand edit: _handfix/crop-edit-v1.png (1024 x 1536), a Codex image edit of crop-v1.png (crop attached as image 1, no
  other refs; the ministers wear no marks, so no tiruman diagram) with the prompt in _handfix/crop-edit-v1.prompt.md
  (= prompts/S04-160-handfix-v1.md).

## What was done (script and config below; python3 + Pillow + numpy)
1. Checked the edit before pasting: five digits (thumb on the face side, tip just under the lower lip at the mouth
   corner; then index at the nose, middle, ring, little finger furthest from the face), back of the hand and nails
   toward us: a RIGHT hand. Background is pixel-aligned with the crop (best shift 0,0 over +-12 px at crop scale).
   Codex also drew the wrist and forearm slimmer (right contour up to ~24 px further left at y 600-650); the mask
   therefore runs down the forearm to where both contours meet again (y ~670), so there is no double contour.
2. Resized crop-edit-v1.png to the box size (240 x 360) with Lanczos.
3. Colour match: per channel least-squares gain + offset (edit -> key-v1) fitted on the pixels OUTSIDE the mask
   (mask < 0.01) and applied to the whole edit: R x0.9747 -5.51, G x1.0261 +0.82, B x0.8972 +8.90 (the edit came back
   a little warmer).
4. Mask: one polygon in box coordinates around the union of the old and the new hand + forearm (config "polys"),
   kept off the nose, the mouth and the upper lip; Gaussian feather sigma 4 px, times a 12 px cosine taper to 0 at the
   box border. Saved full-frame as _handfix/paste-mask-v1.png.
5. Blend: out = key-v1 * (1 - mask) + colour-matched edit * mask, inside the box only; saved as key-v1b.png (the
   script refuses to overwrite).

## Checks (100 %, 300-500 % zoom; diff mask saved as _handfix/diff-vs-key-v1.png)
- Changed pixels vs key-v1: any change x 719-917, y 361-678 (36,474 px, 2.3 % of the frame); > 8 levels x 722-910,
  y 367-675. Max change outside the box: 0. Upper lip + teeth: 0 change; nose: 0 change; listener's face: 0; lamp: 0.
  The only face pixels touched are 56 px of the lower lip's bottom edge (x 782-799, y 410-419) where the new thumb tip
  meets it.
- No seam at the feather or the box edge; no ghost of the old hand or fingers; the forearm joins the original lower
  forearm cleanly. Fine texture comparable (high-pass std: forearm 7.07 -> 7.30, back of hand 10.3 -> 8.6, the old
  value including the old ink strokes).
- Note: like the S04-320 fix, the new hand has a little more knuckle/vein detail than the rest of the Style C frame.
- Caveat for the director: the elbow is off frame and the forearm still rises along the far (left) side of his
  chest, where a left arm would be; the hand itself now clearly reads as a right hand (thumb on the face side). If the
  arm should also come from his right shoulder, that is a larger repaint (forearm across the chest, book hand).

## Config (as run)
```json
{
 "key": "/Users/srikanthsamudrala/Documents/Projects/video-ai/films/thirumangai-alvar/renders/S04-160/key-v1.png",
 "box_file": "/Users/srikanthsamudrala/Documents/Projects/video-ai/films/thirumangai-alvar/renders/S04-160/_handfix/box.txt",
 "edit": "/Users/srikanthsamudrala/Documents/Projects/video-ai/films/thirumangai-alvar/renders/S04-160/_handfix/crop-edit-v1.png",
 "out": "/Users/srikanthsamudrala/Documents/Projects/video-ai/films/thirumangai-alvar/renders/S04-160/key-v1b.png",
 "mask_out": "/Users/srikanthsamudrala/Documents/Projects/video-ai/films/thirumangai-alvar/renders/S04-160/_handfix/paste-mask-v1.png",
 "polys": [
  [
   [
    162.9,
    38.7
   ],
   [
    182.8,
    38.7
   ],
   [
    206.2,
    39.8
   ],
   [
    216.8,
    59.8
   ],
   [
    221.5,
    93.8
   ],
   [
    218.0,
    117.2
   ],
   [
    209.8,
    132.4
   ],
   [
    180.5,
    174.6
   ],
   [
    164.1,
    210.9
   ],
   [
    155.9,
    248.4
   ],
   [
    147.7,
    281.2
   ],
   [
    139.5,
    307.0
   ],
   [
    127.7,
    328.1
   ],
   [
    117.2,
    338.7
   ],
   [
    35.2,
    338.7
   ],
   [
    41.0,
    311.7
   ],
   [
    50.4,
    269.5
   ],
   [
    56.2,
    222.7
   ],
   [
    58.6,
    187.5
   ],
   [
    62.1,
    159.4
   ],
   [
    75.0,
    138.3
   ],
   [
    90.2,
    110.2
   ],
   [
    93.8,
    86.7
   ],
   [
    106.6,
    82.0
   ],
   [
    126.6,
    82.5
   ],
   [
    135.5,
    77.3
   ],
   [
    145.3,
    69.1
   ],
   [
    159.4,
    58.6
   ]
  ]
 ],
 "feather": 4,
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
