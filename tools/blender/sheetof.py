"""contact sheet of captured views: python sheetof.py out.png cols name name ..."""
import cv2, sys, numpy as np
S = '~/AppData/Local/Temp/claude/s/622770960702/scratchpad/'; o, c, *n = sys.argv[1:]; c = int(c); im = []
for k in n: a = cv2.imread(S + 'cap/t_' + k + '.png'); cv2.putText(a, k, (8, 24), 0, .7, (255, 255, 255), 2); im.append(a)
while len(im) % c: im.append(im[0] * 0)
cv2.imwrite(S + o, np.vstack([np.hstack(im[i:i + c]) for i in range(0, len(im), c)]))
