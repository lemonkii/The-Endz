"""Contact sheet of tex/*.png: python preview_tex.py out.png"""
import cv2, glob, os, sys, numpy as np
c = []; pat = sys.argv[2:] or ["*"]
for f in [f for q in pat for f in sorted(glob.glob(f"tex/{q}.png"))]:
    im = cv2.imread(f, -1)
    if os.path.basename(f).startswith('lit_'): im = im[..., :3]
    if im.shape[2] == 4: a = im[..., 3:] / 255; im = (im[..., :3] * a + np.array([200, 120, 200]) * (1 - a)).astype(np.uint8)
    k = 460 / max(im.shape[:2]); im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST)
    p = np.zeros((470, 470, 3), np.uint8); p[:im.shape[0], :im.shape[1]] = im; cv2.putText(p, os.path.basename(f), (5, 465), 0, .5, (0, 255, 255), 1); c.append(p)
while len(c) % 4: c.append(c[0] * 0)
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(c[i:i+4]) for i in range(0, len(c), 4)]))
