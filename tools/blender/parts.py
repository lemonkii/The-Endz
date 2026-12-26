"""dev helper: name, box (Blender X/Y/Z) and triangles of every piece in a kit"""
import json,struct,sys,numpy as np
def parts(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); A=J['accessors']; out={}
    def walk(i,o,root):
        N=J['nodes'][i]; t=np.array(N.get('translation',[0,0,0]),float)+o
        root=root or N['name']
        if 'mesh' in N:
            for p in J['meshes'][N['mesh']]['primitives']:
                a=A[p['attributes']['POSITION']]; lo=np.array(a['min'])+t; hi=np.array(a['max'])+t; r=out.setdefault(root,[lo,hi,0,set()]); r[0]=np.minimum(r[0],lo); r[1]=np.maximum(r[1],hi); r[2]+=A[p['indices']]['count']//3; r[3].add(J['materials'][p['material']]['name'])
        for c in N.get('children',[]): walk(c,t,root)
    for i in J['scenes'][0]['nodes']: walk(i,np.zeros(3),None)
    return out,J
if __name__=='__main__':
    P,J=parts(sys.argv[1])
    for k,(lo,hi,t,m) in P.items(): print(f'{k:20s} x {lo[0]:7.1f} {hi[0]:7.1f}  y {-hi[2]:7.1f} {-lo[2]:7.1f}  z {lo[1]:6.1f} {hi[1]:6.1f}  tri {t:6d}', '' if len(sys.argv)<3 else ' '.join(sorted(m))[:150])
    print(len(J.get('images',[])),'images')
