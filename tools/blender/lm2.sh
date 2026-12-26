# rebuild the skyline landmarks only: bash lm2.sh
"/c/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup -t 4 --python shot_l2.py 2>&1 | grep -i "error\|Trace\|line \|GLB\|MOVED"
python shrink.py ../../assets/london/landmarks.glb
