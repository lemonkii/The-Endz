"""which pictures sit in more than one London file, whether the copies differ, and contact sheets of every building picture (argument: folder for the two sheets)"""
import json,struct,hashlib,collections,sys,cv2,numpy as np
R='../../assets/'; D=collections.defaultdict(dict); P={}; T={}
for f in ('sheets','shots','props','city','landmarks','rooms'):
    b=open(R+f'london/{f}.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); o=28+n; V=J.get('bufferViews',[]); seen=collections.Counter(); tot=0
    for i in J.get('images',[]):
        if 'bufferView' not in i: continue
        v=V[i['bufferView']]; q=b[o+v.get('byteOffset',0):][:v['byteLength']]; h=hashlib.md5(q).hexdigest()[:8]; D[i['name']][f]=(h,len(q)); P[i['name'],f]=q; seen[h]+=1; tot+=len(q) if seen[h]>1 else 0
    T[f]=(len(b),len(J.get('images',[])),'dup bytes',tot)
print(T)
print('CLASH',[(k,v) for k,v in D.items() if len({x[0] for x in v.values()})>1])
print('SAME IN TWO',[(k,list(v),list(v.values())[0][1]) for k,v in D.items() if len(v)>1 and len({x[0] for x in v.values()})==1])
if len(sys.argv)>1:
    c=[]
    for (n,f),q in P.items():
        if not n.startswith('lit_') or n.startswith(('lit_shop','lit_sf')): continue
        a=cv2.imdecode(np.frombuffer(q,np.uint8),1); s=min(300/a.shape[1],230/a.shape[0]); a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); t=np.zeros((255,306,3),np.uint8); t[22:22+a.shape[0],:a.shape[1]]=a; cv2.putText(t,f'{n} {f}',(2,15),0,.45,(0,255,255),1); c.append(t)
    print(len(c),'building pictures'); W=6; c+=[np.zeros((255,306,3),np.uint8)]*(-len(c)%W); rows=[np.hstack(c[i:i+W]) for i in range(0,len(c),W)]; k=(len(rows)+1)//2; cv2.imwrite(sys.argv[1]+'/lit1.png',np.vstack(rows[:k])); cv2.imwrite(sys.argv[1]+'/lit2.png',np.vstack(rows[k:]))
