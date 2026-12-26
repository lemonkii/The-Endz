"""quick look at painted heads: python facesheet.py name name ..."""
import sys,cv2,numpy as np
T=[]
for n in sys.argv[1:]: a=cv2.imread(f'tex/person_{n}.png')[160:416,256:]; T.append(cv2.resize(a,(480,480),interpolation=0))
while len(T)%4: T.append(T[0]*0)
cv2.imwrite('cap/x_heads.png',np.vstack([np.hstack(T[i:i+4]) for i in range(0,len(T),4)]))
