#!/bin/bash
# new people: build to people_new.glb (or $OUTP)
cd "$(dirname "$0")"; export OUTP=${OUTP:-/../../assets/people/people_new.glb}; [ "$1" = t ] && { : > tc.log; for i in 0 1 2 3; do PART=$i/4 python textures_cast.py >> tc.log 2>&1 & done; wait; grep -A3 -E "Error|Traceback" tc.log; }
timeout 200 "/c/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b -t 12 --factory-startup --python cast.py > cast.log 2>&1; grep -E "Error|line [0-9]|GLB" cast.log | sed 's/File.*blender.//' | cut -c1-900
