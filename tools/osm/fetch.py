import urllib.request, urllib.parse, time, sys, json
S,W,N,E = 51.4965,-0.0930,51.5160,-0.0640
bb=f'{S},{W},{N},{E}'
q=f'''[out:json][timeout:240][maxsize:536870912];
(
 way["building"]({bb}); relation["building"]({bb});
 way["building:part"]({bb});
 way["highway"]({bb});
 way["railway"]({bb});
 way["leisure"~"park|garden|pitch|playground|common"]({bb});
 way["landuse"~"grass|recreation_ground|cemetery|village_green"]({bb});
 way["natural"~"water|scrub|wood"]({bb});
 way["amenity"~"parking"]({bb});
 node["natural"="tree"]({bb});
 node["highway"~"street_lamp|bus_stop|traffic_signals|crossing"]({bb});
 node["amenity"~"bench|post_box|telephone|waste_basket|pub|fast_food|restaurant|cafe|pharmacy"]({bb});
 node["shop"]({bb});
 node["place"]({bb});
);
out geom;
relation["natural"="water"]["water"="river"]({bb});
way(r)({bb});
out geom;
'''
t=time.time()
r=None
for attempt in range(4):
  for url in ['https://overpass.kumi.systems/api/interpreter','https://overpass-api.de/api/interpreter']:
    try:
      req=urllib.request.Request(url+'?'+urllib.parse.urlencode({'data':q}), headers={'User-Agent':'game-map-builder/1.0'})
      r=urllib.request.urlopen(req, timeout=300).read()
      if r[:1]==b'{': break
      print('non-json from',url,r[:200]); r=None
    except Exception as e: print('fail',url,e)
  if r: break
  time.sleep(10)
open('raw.json','wb').write(r)
d=json.loads(r); from collections import Counter
print(len(r), round(time.time()-t,1), len(d['elements']), Counter(e['type'] for e in d['elements']))
