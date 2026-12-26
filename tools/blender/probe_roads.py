"""quick check (25 s) of the driving network after changing a plot: runs city.py only as far as the road step, then prunes the routes"""
import re, subprocess, sys
s=open('city.py',encoding='utf8').read(); a="exec(open(HERE + '/city_roads.py', encoding='utf8').read());"; i=s.index(a)+len(a); r=open('city_routes.py',encoding='utf8').read()
open('_probe.py','w',encoding='utf8').write(s[:i]+"\nJ = {}\n"+r[:r.index('WALK = []')]+"""
import json,struct
b=open('backup_v1/city.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; O=json.loads(b[20:20+n])['extras']['roads']; g=lambda R:{tuple(sorted([(round(F.snap(e[7][:2])[0]),round(F.snap(e[7][:2])[1])),(round(F.snap(e[7][-2:])[0]),round(F.snap(e[7][-2:])[1]))])):e[2] for e in R}
o,w=g(O),g(J['roads']); print('roads before',len(o),'now',len(w),'lost',sorted(set(o)-set(w))); print([e[:7]+e[7][:2]+e[7][-2:] for e in J['roads'] if -120<e[7][0]<20 and 660<e[7][1]<960])
from shapely.geometry import Polygon
for r_ in D['roads']:
    if r_['n'] in ('Tower Bridge Road','Druid Street','Crucifix Lane','College Hill') and LineString(r_['p']).distance(F.SREG)<60: print(r_['n'],r_['w'],[round(v) for p in (r_['p'][0],r_['p'][-1]) for v in p])
raise SystemExit
""")
