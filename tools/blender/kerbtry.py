import json,pickle,shapely,time,cv2,numpy as np
from kerbplot import *; import shots_fit as F, city_kerbs
s=open('../../js/data/london-se1.js',encoding='utf8').read(); D=json.loads(s[s.index('{'):].rstrip().rstrip(';'))
CL=shapely.box(-1004.7,-1077.8,1004.7,1077.8)
for r in D['roads']: r['p']=[F.snap(p) for p in r['p']]
t=time.time(); q=city_kerbs.carriageway(D['roads'],K['B'],CL); print('time',round(time.time()-t,1)); lo=K['low_'].buffer(.3); q=q.difference(lo)
def tidy(road):
    KM,SREG,CORR,ADD=K['KM'],K['SREG'],K['CORR'],K['ADD']
    road=shapely.union_all([Polygon(q.exterior,[h for h in q.interiors if Polygon(h).area>14]) for q in parts(road) if q.area>25]).difference(lo)
    return shapely.union_all([road.difference(CORR),KM]).difference(SREG.buffer(-.01)).difference(ADD.buffer(.5))
q=tidy(q); pickle.dump(q,open('kerb_new.pkl','wb'))
n,t_,S=wob(road); print('before',n,t_); print('after',wob(q)[:2],'area',round(road.area),round(q.area),'sym',round(road.symmetric_difference(q).area),'parts',len(parts(road)),len(parts(q)))
B=[(-720,-60),(-880,-60),(-320,-960),(-720,-540),(-300,440),(60,400)]
for i,(a,b) in enumerate(B): draw([road,q],(a,b,a+80,b+60),f'cap/k{i}.png',7)
im=[cv2.imread(f'cap/k{i}.png') for i in range(6)]; cv2.imwrite('cap/k.jpg',np.vstack([np.hstack(im[i:i+2]) for i in (0,2,4)]))
