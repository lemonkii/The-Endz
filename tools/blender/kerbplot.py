import pickle,numpy as np,cv2,shapely,math,sys
from shapely.geometry import Polygon,LineString
K=pickle.load(open('kerb.pkl','rb')); road=K['road']
def parts(g): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>.05]
def rings(g): return [np.array(r.coords) for q in parts(g) for r in [q.exterior,*q.interiors]]
def wob(g):
    # metres of kerb that belong to a wiggle: turns one way then back the other within 14 m, both over 6 degrees, with little change of heading overall
    n=0;tot=0;S=[]
    for r in rings(g):
        d=np.diff(r,axis=0); L=np.hypot(*d.T); a=np.arctan2(d[:,1],d[:,0]); t=(np.diff(np.append(a,a[0]))+math.pi)%(2*math.pi)-math.pi; s=np.cumsum(L); tot+=L.sum(); b=[(s[i],t[i],i) for i in range(len(t)) if abs(t[i])>.10]
        for (s0,t0,i),(s1,t1,j) in zip(b,b[1:]):
            if t0*t1<0 and s1-s0<14 and abs(t0+t1)<.6*max(abs(t0),abs(t1)): n+=1; S.append(tuple(r[j]))
    return n,round(tot),S
def draw(gs,box,out,sc=8):
    x0,z0,x1,z1=box; T=[]
    for g in gs:
        im=np.full((int((z1-z0)*sc),int((x1-x0)*sc),3),200,np.uint8)
        for r in [q for q in rings(g)]: cv2.fillPoly(im,[np.round((r-(x0,z0))*sc*16).astype(int)],(70,70,75),shift=4) if Polygon(r).exterior.is_ccw or 1 else 0
        im[:]=200
        for q in parts(g):
            m=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(m,[np.round((np.array(r.coords)-(x0,z0))*sc*16).astype(int) for r in [q.exterior,*q.interiors]],1,shift=4); im[m>0]=(70,70,75)
        for b in K['B']:
            if b.intersects(shapely.box(*box)): cv2.fillPoly(im,[np.round((np.array(b.exterior.coords)-(x0,z0))*sc*16).astype(int)],(90,130,170),shift=4)
        T.append(im)
    cv2.imwrite(out,np.hstack(T))
def straight(road,tol=.7,r=2.2):
    KM,SREG,CORR,ADD,low=K['KM'],K['SREG'],K['CORR'],K['ADD'],K['low_']
    CL=shapely.box(-1004.7,-1077.8,1004.7,1077.8); keep=shapely.union_all([KM.buffer(3),SREG.buffer(3),CORR.buffer(1),ADD.buffer(1)])
    q=shapely.union_all([p for p in parts(shapely.simplify(road,tol))])
    q=q.buffer(-r,quad_segs=5,join_style='round').buffer(2*r,quad_segs=5).buffer(-r,quad_segs=5)   # corners eased to one radius, inside and out
    q=shapely.union_all([q,K['_main'].difference(low.buffer(1.1,join_style='mitre')).buffer(-.05)]) if 0 else q
    q=q.difference(low.buffer(.9,join_style='mitre'))
    q=q.union(road.intersection(keep)) if 0 else shapely.union_all([q.difference(keep),road.intersection(keep)])
    return q
if __name__=='__main__':
    n,t,S=wob(road); print('before',n,t)
    for tol,r in ((.5,2),(.8,2.5),(1.1,3)):
        q=straight(road,tol,r); print(tol,r,wob(q)[:2],'area',round(road.area),round(q.area),'sym',round(road.symmetric_difference(q).area),'parts',len(parts(road)),len(parts(q)))
    # where wiggles are thickest
    P=np.array(S); c={}
    for x,z in P: c[(int(x//80),int(z//60))]=c.get((int(x//80),int(z//60)),0)+1
    for i,((a,b),k) in enumerate(sorted(c.items(),key=lambda v:-v[1])[:4]): print(a*80,b*60,k); draw([road,straight(road,.8,2.5)],(a*80,b*60,a*80+80,b*60+60),f'cap/k{i}.png',9)
