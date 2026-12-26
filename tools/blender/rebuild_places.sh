BL="/c/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe"
for p in ${@:-e s}; do "$BL" -b --factory-startup --python shot_$p.py > shot_$p.log 2>&1; grep -E "Error|Traceback|GLB" shot_$p.log | cut -c1-20,230-; done; echo PLACES DONE
