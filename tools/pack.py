"""The big build files, squeezed.  python pack.py pack <tools folder to read> [i_j ...] (only those blocks)   |   python pack.py unpack   (once, before the first build)"""
import sys, os, glob, zlib, pickle
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); Z = H + '/packed/'
def groups(T):
    B = T + '/osm/blocks/'; G = {}
    for f in glob.glob(B + 'g_*.pkl'): G.setdefault(os.path.basename(f)[:-4], []).append(f)
    for f in glob.glob(B + 'frag/*.pkl'): G.setdefault('frag_' + os.path.basename(f)[:-4].split('__')[1], []).append(f)
    return G
def pack(a):
    n, F, T = a; o = zlib.compressobj(6); out = open(Z + n + '.z', 'wb')
    for f in sorted(F):
        d = open(f, 'rb').read(); out.write(o.compress(f'{os.path.relpath(f, T).replace(os.sep, "/")}\n{len(d)}\n'.encode())); out.write(o.compress(d))
    out.write(o.flush()); out.close()
def unpack(f):
    d = zlib.decompress(open(f, 'rb').read()); i = 0
    while i < len(d): j = d.index(b'\n', i); k = d.index(b'\n', j + 1); n = int(d[j + 1:k]); p = H + '/' + d[i:j].decode(); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(d[k + 1:k + 1 + n]); i = k + 1 + n
if __name__ == '__main__':
    os.makedirs(Z, exist_ok=True)
    with ThreadPoolExecutor(6) as X:
        if sys.argv[1] == 'pack': T = os.path.abspath(sys.argv[2]); list(X.map(pack, [(n, F, T) for n, F in groups(T).items() if len(sys.argv) < 4 or n.split('_', 1)[1] in sys.argv[3:]]))
        else: list(X.map(unpack, glob.glob(Z + '*.z')))
    F = glob.glob(Z + '*.z'); print(len(F), 'packs', round(sum(map(os.path.getsize, F)) / 1e6), 'MB, biggest', round(max(map(os.path.getsize, F)) / 1e6, 1))
