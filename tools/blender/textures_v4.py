"""Signs for the West End's own shops (the kinds ending in 4 in shopvar.py). Run: python textures_v4.py -> shop_signs4 (512 px sheet of five rows)"""
import os, re
_s = open(os.path.dirname(os.path.abspath(__file__)) + '/textures_v.py', encoding='utf8').read(); exec(_s[_s.index('from textures_e_head'):_s.index("CR = (232")])
CR = (232, 222, 188); W_ = 'weathered_planks'
V = [sign(61, (150, 22, 20), 'LUCKY FOR SOME', 'ariblk.ttf', 148, (240, 196, 84), 'ROAST DUCK   ·   NOODLES   ·   NUMBER 4 IS OFF', edge=(206, 158, 62)), sign(62, (30, 28, 28), 'short & strong', 'georgiab.ttf', 164, CR, 'espresso   ·   opinions', 'georgiai.ttf', 42, W_),
     sign(63, (196, 196, 190), 'LONDONISH', 'impact.ttf', 172, (176, 24, 30), 'HATS   ·   MUGS   ·   FLAGS   ·   MORE HATS', edge=(30, 48, 116), light=True), sign(64, (24, 46, 40), 'The Last Word', 'georgiab.ttf', 164, (226, 186, 92), 'ales   ·   arguments   ·   upstairs room', 'georgiai.ttf', 42, W_, edge=(150, 116, 52)), sign(65, (40, 42, 48), 'far too much', 'georgia.ttf', 158, (214, 212, 204), 'ONE JUMPER   ·   BY APPOINTMENT', sz2=30)]
c = np.zeros((8 * 256, 2048, 3), np.float32); [put(c, q, 0, i * 256) for i, q in enumerate(V)]; finish(c, 'shop_signs4', (1024, 1024), sharpen=.14)
# the Cantonese menu board: red paper strips with the dishes on them
from PIL import ImageFont
m = Image.new('RGB', (768, 512), (70, 14, 14)); d = ImageDraw.Draw(m); fj = ImageFont.truetype('C:/Windows/Fonts/msjhbd.ttc', 46); fe = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 20)
for i, (z, e, p) in enumerate((('燒鴨飯', 'duck rice', '5.80'), ('叉燒飯', 'pork rice', '5.50'), ('雲吞麵', 'wonton', '4.90'), ('炒牛河', 'ho fun', '5.60'), ('炒飯', 'fried rice', '4.20'), ('春卷', 'rolls', '2.40'), ('茶', 'tea', '0.80'))):
    x = 18 + i * 106; d.rectangle((x, 20 + i % 3 * 6, x + 94, 480 - i % 2 * 10), fill=(196, 34, 28) if i % 2 else (236, 196, 92)); c_ = (250, 214, 120) if i % 2 else (120, 16, 14); [d.text((x + 47, 72 + k * 76), ch, font=fj, fill=c_, anchor='mm') for k, ch in enumerate(z)]; d.text((x + 47, 400), e, font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 17), fill=c_, anchor='mm'); d.text((x + 47, 436), p, font=fe, fill=c_, anchor='mm')
finish(grime(arr(m), 77, .4, 160), 'shop_wokmenu', (384, 256))
