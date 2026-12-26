"""Swap the pictures inside finished models for the ones now in tex/, by name. Shapes, light and picture positions stay as they are. python reskin.py kit:picture,picture ...  (no arguments: every kit that carries adverts)"""
import json, struct, sys, os
A = os.path.dirname(os.path.abspath(__file__)) + '/../../assets/'; T = os.path.dirname(os.path.abspath(__file__)) + '/tex/'
def swap(kit, names):
    b = open(A + kit, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; V = J['bufferViews']; new = {}
    for im in J['images']:
        if im['name'] in names: assert im['mimeType'] == 'image/png'; new[im['bufferView']] = open(T + im['name'] + '.png', 'rb').read(); names = [q for q in names if q != im['name']]
    assert not names, (kit, 'has no', names); out = bytearray()
    for i, v in enumerate(V): d = new.get(i) or B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]; out += b'\0' * (-len(out) % 4); v['byteOffset'] = len(out); v['byteLength'] = len(d); out += d
    out += b'\0' * (-len(out) % 4); J['buffers'][0]['byteLength'] = len(out); j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(A + kit, 'wb').write(struct.pack('<4sIII4s', b'glTF', 2, 28 + len(j) + len(out), len(j), b'JSON') + j + struct.pack('<I4s', len(out), b'BIN\0') + out); print(kit, len(new), 'swapped', len(b) // 1024, '->', (28 + len(j) + len(out)) // 1024, 'KB')
W = [a.split(':') for a in sys.argv[1:]] or [('london/tube.glb', 'tube_bits'), ('london/station.glb', 'tube_bits'), ('london/sights.glb', 'glow_picc'), ('london/club.glb', 'club_bits'), ('london/fuel.glb', 'fuel_bits'), ('estate/estate.glb', 'street_b'), ('vehicles/bus.glb', 'bus_bits,glow_busbits')]
for k, n in W: swap(k, n.split(','))
