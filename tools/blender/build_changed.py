"""Rebuilds only the blocks whose map data or roads changed since they were last built, and the new ones.
python build_changed.py [how many at once] [--mark: say that everything is up to date now] [--all: also blocks whose neighbours have not arrived yet]"""
import sys, os, glob, json, time, shutil, subprocess, shapely
H = os.path.dirname(os.path.abspath(__file__)); O = H + '/../osm'; sys.path.insert(0, O); from grid import cells; os.makedirs(O + '/built', exist_ok=True)
name = lambda b: f'{b[0]}_{b[1]}'; every = {tuple(c[:2]) for c in cells()}; have = {b for b in every if os.path.exists(f'{O}/raw/b_{name(b)}.json.gz')}; road = lambda d, b: f'{O}/{d}/road_{name(b)}.wkb'; dat = lambda d, b: f'{O}/{d}/D_{name(b)}.json'
def mark(b): shutil.copy(road('blocks', b), road('built', b)); shutil.copy(dat('blocks', b), dat('built', b))
def same(b):
    if not (os.path.exists(road('built', b)) and os.path.exists(dat('built', b))): return False
    if open(dat('blocks', b), 'rb').read() != open(dat('built', b), 'rb').read(): return False
    p, q = [shapely.from_wkb(open(road(d, b), 'rb').read()) for d in ('blocks', 'built')]; return p.symmetric_difference(q).area < 3
if __name__ == '__main__':
    if '--mark' in sys.argv: [mark(b) for b in have if os.path.exists(road('blocks', b))]; print('marked', len(have)); sys.exit()
    n = int(next((a for a in sys.argv[1:] if a.isdigit()), 3)); L = ' '.join(f'{i},{j}' for i, j in sorted(have)); t = time.time()
    for c, f in (([sys.executable, 'blocks.py', *L.split()], 'blocks'), ([sys.executable, 'roads_all.py'], 'roads')):
        if subprocess.run(c, cwd=O, stdout=open(f'{H}/logs/{f}.log', 'w'), stderr=subprocess.STDOUT).returncode: print(f, 'FAILED', open(f'{H}/logs/{f}.log').read()[-600:]); sys.exit(1)
    todo = [b for b in sorted(have, key=lambda b: abs(b[0] + 1) + abs(b[1])) if not same(b)]; whole = lambda b: all((b[0] + i, b[1] + j) in have or (b[0] + i, b[1] + j) not in every for i in (-1, 0, 1) for j in (-1, 0, 1)); now = todo if '--all' in sys.argv else [b for b in todo if whole(b)]
    print('data', len(have), 'of', len(every), '| changed', len(todo), '| building', len(now), now, round(time.time() - t), 's', flush=True); run = []
    while now or run:
        while now and len(run) < n:
            b = now.pop(0); mark(b); f = open(f'{H}/logs/c_{name(b)}.log', 'w'); run.append((b, time.time(), subprocess.Popen([sys.executable, '-u', '-X', 'faulthandler', 'city.py'], cwd=H, stdout=f, stderr=subprocess.STDOUT, env={**os.environ, 'BLOCK': f'{b[0]},{b[1]}'})))
        time.sleep(.5)
        for r in run[:]:
            b, t0, p = r
            if p.poll() is None and time.time() - t0 < 600: continue
            if p.poll() is None: p.kill()
            run.remove(r); x = [l for l in open(f'{H}/logs/c_{name(b)}.log', encoding='utf8', errors='replace').read().splitlines() if 'FILED' in l or 'Error' in l]; ok = p.returncode == 0; ok or os.path.exists(dat('built', b)) and os.remove(dat('built', b)); print(b, 'ok' if ok else 'FAILED', round(time.time() - t0), 's', (x or ['?'])[-1][:130], flush=True)
    print('DONE', flush=True)
