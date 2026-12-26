cd "$(dirname "$0")"; BL="/c/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe"
[ "$1" != skip ] && for h in a b; do "$BL" -b --factory-startup --python shop_goods.py -- $h 2>&1 | grep -E "Error|line |GPU|STRIP" | tail -3 & done; wait
python build_textures.py textures_k.py cut_goods_a cut_ shop_gingham 2>&1 | grep -E "goods|ging|failed"
"$BL" -b --factory-startup --python render_shops.py -- grocer offy pound dots maureen chips kebab barber 2>&1 | grep -E "Error|line |GPU|SHOP" & "$BL" -b --factory-startup --python render_shops.py -- fone pub books cabs cash saffron tailor records 2>&1 | grep -E "Error|line |SHOP" & wait; echo DONE
