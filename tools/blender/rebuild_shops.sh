#!/bin/bash
# after a change to a shop: rebuild_shops.sh [shops to picture again]. Pictures, rooms, then city, places and shots side by side
cd "$(dirname "$0")"; BL="/c/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe"; [ -n "$1" ] && bash render_shops.sh $@ | grep -v "^ "
python textures_shops.py > ts.log 2>&1 & "$BL" -b --factory-startup --python build_rooms.py > br.log 2>&1 & wait; tail -1 ts.log; grep -E "OBJS|Error|Traceback" br.log | cut -c1-160
bash run_city.sh 290 > city.log 2>&1 & (bash rebuild_places.sh e s; python shots_kit.py 2>&1 | grep -E "Error|Trace") & "$BL" -b --factory-startup --python plans.py 2>&1 | grep PLANS; python plancheck.py | grep -E "FURN|OUTSIDE"; wait
grep -E "open shops|Error|Trace" city.log | cut -c1-300; grep -E "FRONTS|Error" shot_s.log; ls -la ../../assets/london/*.glb ../../assets/streets/*.glb ../../assets/estate/*.glb | awk '{print $5,$9}'; echo REBUILD FINISHED $(date +%H:%M:%S)
