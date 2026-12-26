"""Every shop's floor plan as data: what blocks you, where the door is, who works there. blender -b --factory-startup --python plans.py -> plans.json"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bl, shopkit; bl.reset(); o = {}
K = shopkit.ALLK
for k in K: o[k] = shopkit.shop(k, 6.2).plan()
for k, w in (('fone', 7.5), ('grocer', 7.5), ('barber', 6.25), ('chips', 7.1), ('pound', 7.5), ('offy', 7.5)): o['e_' + k] = shopkit.shop(k, w).plan()
json.dump(o, open(shopkit.HERE + '/plans.json', 'w')); print('PLANS', len(o))
