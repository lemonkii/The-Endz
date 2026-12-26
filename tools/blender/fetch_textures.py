"""Download the CC0 source photos listed in dl.json (Poly Haven + ambientCG only) and write SOURCES.md.
Only colour/opacity maps are kept from ambientCG zips. Run from the-ends/tools/blender."""
import json, os, io, zipfile, urllib.request, re
OK = ('https://dl.polyhaven.org/', 'https://ambientcg.com/')
os.makedirs('src_textures', exist_ok=True)
L = json.load(open('dl.json')); rows = []
for x in L:
    if x['id'] in ('Moss002', 'Fence006'): continue
    assert x['url'].startswith(OK), x['url']
    page = f"https://polyhaven.com/a/{x['id']}" if x['src'] == 'polyhaven' else f"https://ambientcg.com/a/{x['id']}"
    have = [f for f in os.listdir('src_textures') if f.startswith(x['id'] + '.') or f.startswith(x['id'] + '_')]
    if not have:
        b = urllib.request.urlopen(urllib.request.Request(x['url'], headers={'User-Agent': 'texture-fetch/1.0'}), timeout=120).read()
        if x['src'] == 'polyhaven': open(f"src_textures/{x['id']}.jpg", 'wb').write(b); have = [x['id'] + '.jpg']
        else:
            z = zipfile.ZipFile(io.BytesIO(b))
            for n in z.namelist():
                m = re.search(r'_(Color|Opacity)\.(jpg|png)$', n)
                if m and '/' not in n and '\\' not in n:
                    f = f"{x['id']}_{m[1]}.{m[2]}"; open('src_textures/' + f, 'wb').write(z.read(n)); have.append(f)
    rows.append(f"| {', '.join(sorted(have))} | {page} | CC0 1.0 |"); print(x['id'], have)
open('SOURCES.md', 'w').write('# Texture sources\n\n| File | Page | Licence |\n|---|---|---|\n' + '\n'.join(rows) + '\n')
