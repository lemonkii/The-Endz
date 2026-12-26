"""What central London is built of, area by area, so that a plain 'building=yes' on the map becomes the right kind of building. (name, corners as lat lon, what stands there, usual height)"""
from shapely.geometry import Polygon, Point
from grid import P
Z = [ # first match wins
 ('Canary Wharf', [(51.5085, -.0290), (51.5085, -.0100), (51.4975, -.0100), (51.4975, -.0290)], dict(big='office', small='lowrise', h=34, hs=14)),
 ('City', [(51.5165, -.1120), (51.5215, -.1010), (51.5225, -.0800), (51.5170, -.0735), (51.5105, -.0740), (51.5080, -.0790), (51.5105, -.1120)], dict(big='office', small='stone', h=27, hs=19)),
 ('Westminster', [(51.5075, -.1330), (51.5075, -.1225), (51.4945, -.1235), (51.4945, -.1400), (51.5010, -.1400)], dict(big='stone', small='stone', h=23, hs=17)),
 ('West End', [(51.5185, -.1440), (51.5185, -.1150), (51.5085, -.1150), (51.5065, -.1330), (51.5060, -.1410)], dict(big='stone', small='geo', h=22, hs=16)),
 ('Mayfair', [(51.5145, -.1590), (51.5155, -.1440), (51.5060, -.1410), (51.5025, -.1530)], dict(big='stone', small='mans', h=21, hs=17)),
 ('Belgravia and Pimlico', [(51.5025, -.1600), (51.5025, -.1490), (51.4950, -.1400), (51.4850, -.1300), (51.4830, -.1480), (51.4900, -.1600)], dict(big='mans', small='stuc', h=18, hs=14.5)),
 ('Knightsbridge and Chelsea', [(51.5025, -.1850), (51.5025, -.1600), (51.4900, -.1600), (51.4830, -.1480), (51.4760, -.1800), (51.4830, -.1950)], dict(big='mans', small='stuc', h=19, hs=14)),
 ('Kensington and Notting Hill', [(51.5200, -.2150), (51.5200, -.1850), (51.4830, -.1850), (51.4830, -.2100)], dict(big='mans', small='stuc', h=17, hs=13.5)),
 ('Bayswater and Paddington', [(51.5230, -.2050), (51.5230, -.1620), (51.5100, -.1620), (51.5100, -.2050)], dict(big='mans', small='stuc', h=19, hs=14.5)),
 ('Marylebone', [(51.5250, -.1680), (51.5250, -.1430), (51.5150, -.1440), (51.5130, -.1620)], dict(big='mans', small='geo', h=19, hs=14.5)),
 ('Bloomsbury and Fitzrovia', [(51.5290, -.1440), (51.5290, -.1130), (51.5180, -.1130), (51.5180, -.1440)], dict(big='stone', small='geo', h=19, hs=14)),
 ('Clerkenwell and Shoreditch', [(51.5310, -.1130), (51.5310, -.0720), (51.5210, -.0720), (51.5210, -.1130)], dict(big='warehouse', small='geo', h=16, hs=12)),
 ('Nine Elms', [(51.4870, -.1480), (51.4870, -.1220), (51.4780, -.1300), (51.4780, -.1480)], dict(big='office', small='lowrise', h=36, hs=15)),
 ('South Bank', [(51.5095, -.1200), (51.5095, -.0930), (51.4990, -.0930), (51.4990, -.1200)], dict(big='office', small='warehouse', h=21, hs=12)),
 ('Islington', [(51.5520, -.1180), (51.5520, -.0850), (51.5300, -.0850), (51.5300, -.1180)], dict(big='lowrise', small='geo', h=14, hs=11.5)),
 ('Camden and Primrose Hill', [(51.5480, -.1660), (51.5480, -.1180), (51.5290, -.1180), (51.5290, -.1660)], dict(big='lowrise', small='stuc', h=14, hs=11.5)),
 ('St Johns Wood', [(51.5420, -.1900), (51.5420, -.1600), (51.5230, -.1600), (51.5230, -.1900)], dict(big='mans', small='stuc', h=17, hs=11)),
 ('Kennington', [(51.4990, -.1250), (51.4990, -.0950), (51.4800, -.0950), (51.4800, -.1250)], dict(big='lowrise', small='geo', h=14, hs=10.5)),
 ('Greenwich', [(51.4850, -.0180), (51.4850, .0050), (51.4740, .0050), (51.4740, -.0180)], dict(big='stone', small='geo', h=15, hs=10)),
]
POLY = [(n, Polygon([P(*c) for c in q]), v) for n, q, v in Z]; ELSE = ('', None, dict(big='lowrise', small='terrace', h=13, hs=8.6))
def of(x, z):
    p = Point(x, z)
    return next(((n, v) for n, q, v in POLY if q.contains(p)), (ELSE[0], ELSE[2]))
