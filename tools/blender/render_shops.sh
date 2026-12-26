# one fresh Blender per shop (the AMD driver runs out of memory otherwise); a shop with any render error is done again on the processor
cd "$(dirname "$0")"; BL="/c/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe"
for k in ${@:-grocer offy pound dots maureen chips kebab barber fone pub books cabs cash saffron tailor records}; do
  "$BL" -b -t ${TH:-4} --factory-startup --python render_shops.py -- $k > r_$k.log 2>&1
  if grep -qE "cycles.*ERROR|^Error: " r_$k.log || ! grep -q SHOP r_$k.log; then echo "retry $k: $(grep -m1 -E 'ERROR|Error' r_$k.log | cut -c1-110)"; NOGPU=1 "$BL" -b -t ${TH:-4} --factory-startup --python render_shops.py -- $k > r_$k.log 2>&1; fi
  grep -E "SHOP|Error|line " r_$k.log; rm -f r_$k.log
done; echo ALLDONE
