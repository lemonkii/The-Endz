"""Plan of a sight from the map's own pieces: python planpic.py name out.png [cuts]"""
import json,sys
from PIL import Image,ImageDraw
G=json.load(open('../osm/sights_geo.json')); Z=json.load(open('../osm/sights_zone.json')); k=sys.argv[1]; g=G[k]; cx,cz=g['c']; im=Image.new('RGB',(1000,1000),(20,20,30)); d=ImageDraw.Draw(im); P=[q for _,p,_,_ in g['f'] for q in p]; x0,x1,y0,y1=min(q[0] for q in P),max(q[0] for q in P),min(q[1] for q in P),max(q[1] for q in P); s=940/max(x1-x0,y1-y0); f=lambda q:(30+(q[0]-x0)*s,970-(q[1]-y0)*s)
col={'port_ashlar':(255,230,180),'tb_stone':(255,230,180),'dome_lead':(120,150,255),'slates':(160,120,255)}; top=max(q[2] for q in P)
for mt,p,uv,_ in sorted(g['f'],key=lambda f:max(q[2] for q in f[1])):
    h=max(q[2] for q in p)
    if len(p)==4 and abs(p[0][0]-p[-1][0])<.01 and abs(p[0][1]-p[-1][1])<.01: d.line([f(p[0]),f(p[1])],fill=(255,120,60),width=2)
    else: d.polygon([f(q) for q in p],fill=tuple(int(v*(.2+.8*h/top)) for v in col.get(mt,(120,220,150))))
for so in Z[k]['solid']:
    try: d.line([f((x-cx,-(z-cz))) for x,z in so[0]],fill=(255,0,255),width=2)
    except Exception: pass
st=10 if x1-x0<130 else 20
for v in range(-200,201,st):
    if x0<=v<=x1: d.line([f((v,y0)),f((v,y1))],fill=(90,90,90)); d.text(f((v,y0+3)),str(v),fill='yellow')
    if y0<=v<=y1: d.line([f((x0,v)),f((x1,v))],fill=(90,90,90)); d.text(f((x0,v)),str(v),fill='yellow')
im.save(sys.argv[2])
