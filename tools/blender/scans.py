"""scans.put(mesh, key, x, y, z, turn): stands a photo-scanned thing (made by scan.py) in a build. python scans.py makes their pictures"""
import json, os, math, glob, sys; HERE = os.path.dirname(os.path.abspath(__file__)); _c = {}
def get(key): _c[key] = _c.get(key) or json.load(open(f'{HERE}/scans/{key}.json')); return _c[key]
def put(m, mat, key, x=0, y=0, z=0, turn=0, k=1., tilt=None):
    from mathutils import Matrix, Vector
    M = m.M; m.M = M @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ (tilt or Matrix.Identity(4)) @ Matrix.Scale(k, 4)
    for t in get(key)['tris']: m.poly(mat, [p[:3] for p in t], [p[3:] for p in t])
    m.M = M
if __name__ == '__main__':
    from texlib import *
    for f in sorted(glob.glob(HERE + '/scans/*.src')):
        key = os.path.basename(f)[:-4]; q = json.load(open(f)); im = cv2.imread(q['img'])[:, :, ::-1].astype(np.float32) / 255; finish(np.clip(im * 1.06, 0, 1), 'ph_' + key, q['size'])
