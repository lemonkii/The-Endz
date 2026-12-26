"""Makes a landmark glb smaller without changing how it looks: pictures to WebP (see-through marks kept exactly), light colours and surface directions to one byte (assets.js uses the directions to close cracks), equal points shared.
python shrink.py file.glb"""
import sys, json, struct, io, os, numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
F = sys.argv[1]; b = open(F, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[20 + n + 8:]; bv = J['bufferViews']; out = bytearray(); NV, NA = [], []
if 'EXT_texture_webp' in J.get('extensionsUsed', []): print('already small'); sys.exit()
def view(d, target=None):
    while len(out) % 4: out.append(0)
    v = dict(buffer=0, byteOffset=len(out), byteLength=len(d)); target and v.update(target=target); out.extend(d); NV.append(v); return len(NV) - 1
CT = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def read(i): a = J['accessors'][i]; k = NC[a['type']]; o = bv[a['bufferView']].get('byteOffset', 0) + a.get('byteOffset', 0); return np.frombuffer(B, CT[a['componentType']], a['count'] * k, o).reshape(-1, k)
def acc(d, ct, ty, target, stride=0, **o): NA.append(dict(bufferView=view(d.tobytes(), target), componentType=ct, count=len(d), type=ty, **o)); stride and NV[-1].update(byteStride=stride); return len(NA) - 1
v0 = v1 = 0
for m in J['meshes']:
    for p in m['primitives']:
        A = p['attributes']; P, U, C, N = read(A['POSITION']), read(A['TEXCOORD_0']), read(A['COLOR_0']), read(A['NORMAL']); I = read(p['indices'])[:, 0]; C = (C.astype(np.float32) / (65535 if C.dtype.itemsize == 2 else 255 if C.dtype.itemsize == 1 else 1) * 255 + .5).clip(0, 255).astype(np.uint8)
        P = np.round(P, 3).astype('<f4'); U = np.round(U, 4).astype('<f4'); N = np.round(N * 127).astype(np.int8); key = np.concatenate([np.round(P * 1000).astype(np.int64), np.round(U * 1e4).astype(np.int64), C.astype(np.int64), N.astype(np.int64)], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
        v0 += len(P); v1 += len(first); P, U, C, N, I = P[first], U[first], C[first], N[first], inv[I]; wide = len(P) > 65535
        p['attributes'] = dict(POSITION=acc(P, 5126, 'VEC3', 34962, min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=acc(N, 5120, 'VEC3', 34962, normalized=True), TEXCOORD_0=acc(U, 5126, 'VEC2', 34962), COLOR_0=acc(C, 5121, 'VEC4', 34962, normalized=True)); p['indices'] = acc(I.astype('<u4' if wide else '<u2'), 5125 if wide else 5123, 'SCALAR', 34963)
def small(i):
    v = bv[i['bufferView']]; im = Image.open(io.BytesIO(B[v.get('byteOffset', 0):][:v['byteLength']])); im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'PA') or 'transparency' in im.info else 'RGB'); o = io.BytesIO(); im.save(o, 'WEBP', quality=88, method=5, exact=True, alpha_quality=100); return o.getvalue()
with ThreadPoolExecutor(6) as ex: W = list(ex.map(small, J['images']))
for i, w in zip(J['images'], W): i['bufferView'] = view(w); i['mimeType'] = 'image/webp'
for t in J['textures']: t['extensions'] = {'EXT_texture_webp': {'source': t.pop('source')}}
J['extensionsUsed'] = J['extensionsRequired'] = ['EXT_texture_webp']; J['bufferViews'], J['accessors'], J['buffers'] = NV, NA, [dict(byteLength=len(out))]
while len(out) % 4: out.append(0)
j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(F + '.new', 'wb').write(b'glTF' + struct.pack('<II', 2, 28 + len(j) + len(out)) + struct.pack('<I', len(j)) + b'JSON' + j + struct.pack('<I', len(out)) + b'BIN\0' + bytes(out)); os.replace(F + '.new', F); print('small', os.path.basename(F), len(b) // 1024, '->', os.path.getsize(F) // 1024, 'KB, points', v0, '->', v1)
