import json,struct,sys,math,numpy as np
b=open('../../assets/london/station.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]
P=json.load(open('station_plan.json')); A,E=P['hall']; HL=math.dist(A,E); ux,uz=(E[0]-A[0])/HL,(E[1]-A[1])/HL
def acc(i):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; t={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    o=v.get('byteOffset',0)+a.get('byteOffset',0); return np.frombuffer(B,t,a['count']*k,o).reshape(-1,k)
for nd in J['nodes']:
    if 'mesh' not in nd: continue
    for p in J['meshes'][nd['mesh']]['primitives']:
        m=J['materials'][p['material']]['name']
        if m!='tube_floor': continue
        v=acc(p['attributes']['POSITION']); c=[k for k in p['attributes'] if 'COLOR' in k]; col=acc(p['attributes'][c[0]]).astype(float); s=(v[:,0]-A[0])*ux+(v[:,2]-A[1])*uz; t=(v[:,0]-A[0])*uz-(v[:,2]-A[1])*ux
        print(nd['name'],nd.get('translation'),c,len(v),v[:,1].min(),v[:,1].max())
        for x in sorted(set(np.round(s,1))):
            q=np.abs(s-x)<.06
            if 76<x<112: print(x,q.sum(),'t',np.round(t[q].min(),1),np.round(t[q].max(),1),'y',np.round(np.unique(np.round(v[q,1],3)),3)[:4],'col min',col[q,:3].mean(1).min().round(1),'mean',col[q,:3].mean().round(1))
