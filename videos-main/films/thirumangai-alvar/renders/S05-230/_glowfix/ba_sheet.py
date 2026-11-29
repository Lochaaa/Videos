#!/usr/bin/env python3
"""Before/after QA sheet: ba_sheet.py <old.mp4> <new.mp4> <out.png> <t1,t2,...> [x0,y0,x1,y1 crop] [tile width]."""
import subprocess, sys, numpy as np, cv2
def grab(path, t):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ss', f'{t:.3f}', '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'],
                         capture_output=True, stdin=subprocess.DEVNULL).stdout
    return cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
def sheet(old, new, times, out, labels=('before: take-01-post', 'after: take-01-fix-post'), w=800, crop=None):
    rows = []
    for t in times:
        pair = []
        for p, lab in zip((old, new), labels):
            im = grab(p, t)
            if crop: x0, y0, x1, y1 = crop; im = im[y0:y1, x0:x1]
            im = cv2.resize(im, (w, int(im.shape[0] * w / im.shape[1])))
            cv2.rectangle(im, (0, 0), (w, 34), (0, 0, 0), -1)
            cv2.putText(im, f'{lab}  t={t:.2f}s', (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            pair.append(im)
        rows.append(np.hstack([pair[0], np.full((pair[0].shape[0], 6, 3), 255, np.uint8), pair[1]]))
    cv2.imwrite(out, np.vstack([np.vstack([r, np.full((6, r.shape[1], 3), 255, np.uint8)]) for r in rows]))
    print('wrote', out)
if __name__ == '__main__':
    old, new, out = sys.argv[1:4]; times = [float(x) for x in sys.argv[4].split(',')]
    crop = tuple(int(v) for v in sys.argv[5].split(',')) if len(sys.argv) > 5 else None
    w = int(sys.argv[6]) if len(sys.argv) > 6 else 800
    sheet(old, new, times, out, crop=crop, w=w)
