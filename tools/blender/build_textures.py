"""Build textures in parallel: python build_textures.py textures_f.py [name ...]   (no names = everything)
Each "# ---" section of the texture file runs in its own process with a fixed seed, so results don't depend on order."""
import sys, re, zlib, subprocess, os
f, names = sys.argv[1], sys.argv[2:]
src = open(f, encoding='utf8').read(); head, *secs = re.split(r'(?m)^(?=# ---)', src)
if names and names[0].startswith('@'):
    sec = secs[int(names[0][1:])]; exec(compile(head + '\nR = np.random.default_rng(%d)\n' % (int(names[0][1:]) + 5) + sec, f, 'exec')); sys.exit()
todo = [i for i, x in enumerate(secs) if not names or any("'" + n + "'" in x for n in names)]
ps = [(i, subprocess.Popen([sys.executable, __file__, f, f'@{i}'])) for i in todo]
bad = [i for i, p in ps if p.wait()]; print('sections', todo, 'failed', bad); sys.exit(bool(bad))
