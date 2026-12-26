# Tube, DLR and rail stations and their street entrances inside the map, plus the outline and parts of London Bridge station
import urllib.request, urllib.parse, time, json
bb='51.4940,-0.0990,51.5185,-0.0600'
q=f'''[out:json][timeout:120];(node["railway"~"^(station|subway_entrance|train_station_entrance)$"]({bb});way["railway"="station"]({bb});way["railway"="platform"]({bb});relation["building"="train_station"]({bb});way["building"="train_station"]({bb});way["railway"="subway"]({bb}););out geom;'''
r=None
for k in range(4):
  for u in ['https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter']:
    try:
      r=urllib.request.urlopen(urllib.request.Request(u,data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'game-map-builder/1.0'}),timeout=90).read(); json.loads(r); break
    except Exception as e: print('fail',u,e); r=None
  if r: break
  time.sleep(5)
open('tube.json','wb').write(r); d=json.loads(r)
import math
for e in d['elements']:
  t=e.get('tags',{})
  if e['type']=='node': print(t.get('railway'),t.get('name'),t.get('station'),t.get('network'),t.get('line'),t.get('ref'),t.get('entrance'),round((e['lon']+.0785)*111320*math.cos(math.radians(51.50625)),1),round((51.50625-e['lat'])*110574*1.0063,1))
