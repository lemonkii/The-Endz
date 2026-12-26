"""dev helper: python bbox.py estate/estate [filter] -> size of every part, Blender axes"""
import json, struct, sys, re
b = open('../../assets/' + sys.argv[1] + '.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n])
for x in j['nodes']:
    if 'mesh' in x and re.search(sys.argv[2] if len(sys.argv) > 2 else '.', x['name']): A = [j['accessors'][p['attributes']['POSITION']] for p in j['meshes'][x['mesh']]['primitives']]; t = x.get('translation', [0, 0, 0]); lo = [min(a['min'][i] for a in A) + t[i] for i in range(3)]; hi = [max(a['max'][i] for a in A) + t[i] for i in range(3)]; print(f"{x['name']}: x {lo[0]:.1f}..{hi[0]:.1f} y {-hi[2]:.1f}..{-lo[2]:.1f} z {lo[1]:.1f}..{hi[1]:.1f}", end=' | ')
