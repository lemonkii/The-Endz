"""Plan pictures of bridges. python bridgepic.py out.png x,z,halfwidth ..."""
import sys, pickle, cv2, numpy as np
sys.path.insert(0,'../osm'); import grid
P={}; T=[]
COLR=np.array([[170,150,140],[60,58,62],[150,95,40],[90,110,150],[60,110,60],[150,95,40]],np.uint8)
def plan(i,j):
    k=(i,j)
    if k not in P: P[k]=pickle.load(open('plan_dump.pkl' if k==(0,0) else f'../osm/blocks/plan_{i}_{j}.pkl','rb'))
    return P[k]
for a in sys.argv[2:]:
    x,z,h=map(float,a.split(',')); n=560; im=np.zeros((n,n,3),np.uint8); s=2*h/n
    X,Z=np.meshgrid(x-h+np.arange(n)*s,z-h+np.arange(n)*s); W,H=2009.4,2155.6; I=np.floor(X/W+.5).astype(int); J=np.floor(Z/H+.5).astype(int)
    for k in set(zip(I.ravel(),J.ravel())):
        q=plan(*k); m=(I==k[0])&(J==k[1]); C=q['CLS']; v=np.clip(((Z[m]-q['Z0'])*q['PX']).astype(int),0,C.shape[0]-1); u=np.clip(((X[m]-q['X0'])*q['PX']).astype(int),0,C.shape[1]-1); im[m]=COLR[C[v,u]]
        for c in q['COL']:
            if abs(c[0]-x)<h+10 and abs(c[1]-z)<h+10:
                ca,sa=np.cos(c[4]),np.sin(c[4]); r=[(c[0]+p*c[2]/2*ca+t*c[3]/2*sa,c[1]-p*c[2]/2*sa+t*c[3]/2*ca) for p,t in ((-1,-1),(1,-1),(1,1),(-1,1))]; cv2.polylines(im,[np.array([((a_-x+h)/s,(b_-z+h)/s) for a_,b_ in r],np.int32)],True,(0,0,230) if c[5]<1 else (0,200,200),1)
        for l in q['LAMPS']:
            if abs(l[0]-x)<h and abs(l[2]-z)<h: cv2.circle(im,(int((l[0]-x+h)/s),int((l[2]-z+h)/s)),2,(0,255,255),-1)
    cv2.putText(im,a,(4,16),0,.5,(255,255,255),1); T.append(im)
c=4; T+= [np.zeros_like(T[0])]*(-len(T)%c); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[i:i+c]) for i in range(0,len(T),c)]))
