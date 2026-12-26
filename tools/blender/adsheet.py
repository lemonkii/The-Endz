"""every advert picture on one sheet: python adsheet.py"""
import glob,os,sys
from PIL import Image,ImageDraw
L=sorted(glob.glob('ads_raw/*.png')); L=[f for f in L if not sys.argv[1:] or any(a in f for a in sys.argv[1:])]; H=430; ims=[Image.open(f).convert('RGB') for f in L]; ims=[i.resize((round(i.width*H/i.height),H)) for i in ims]; rows=[[]]; x=0
for f,i in zip(L,ims):
    if x+i.width>2000: rows.append([]); x=0
    rows[-1].append((f,i,x)); x+=i.width+6
s=Image.new('RGB',(2000,len(rows)*(H+4))); d=ImageDraw.Draw(s)
for j,r in enumerate(rows):
    for f,i,x in r: s.paste(i,(x,j*(H+4))); d.text((x+6,j*(H+4)+4),os.path.basename(f),fill=(255,255,0))
s.save('cap/x_ads.png')
