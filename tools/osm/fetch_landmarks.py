# Positions of landmarks outside the playable bbox, looked up by name (centre of their outline)
import urllib.request, urllib.parse, time, json, sys
sys.stdout.reconfigure(encoding='utf-8')
q='''[out:json][timeout:120];
(
 way["name"="Elizabeth Tower"](51.49,-0.14,51.51,-0.11);
 way["name"="Palace of Westminster"](51.49,-0.14,51.51,-0.11);
 relation["name"="Palace of Westminster"](51.49,-0.14,51.51,-0.11);
 way["name"="Victoria Tower"](51.49,-0.14,51.51,-0.11);
 way["name"="London Eye"](51.49,-0.14,51.51,-0.11);
 node["name"="London Eye"](51.49,-0.14,51.51,-0.11);
 way["name"="One Canada Square"](51.49,-0.04,51.52,0.0);
 way["name"="St Paul's Cathedral"](51.50,-0.11,51.52,-0.09);
 relation["name"="St Paul's Cathedral"](51.50,-0.11,51.52,-0.09);
 way["name"="8 Canada Square"](51.49,-0.04,51.52,0.0);
 way["name"="25 Canada Square"](51.49,-0.04,51.52,0.0);
);
out center tags;
'''
for attempt in range(8):
  try:
    req=urllib.request.Request('https://overpass-api.de/api/interpreter', data=urllib.parse.urlencode({'data':q}).encode(), headers={'User-Agent':'game-map-builder/1.0'})
    r=urllib.request.urlopen(req, timeout=150).read(); break
  except Exception as e: print('fail',e); time.sleep(8)
d=json.loads(r); out={}
for e in d['elements']:
  c=e.get('center') or {'lat':e.get('lat'),'lon':e.get('lon')}
  n=e['tags'].get('name'); out.setdefault(n, [c['lat'], c['lon']]); print(e['type'], n, c)
json.dump(out, open('landmarks.json','w'), indent=1)
