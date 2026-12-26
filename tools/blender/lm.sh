# rebuild the sights: bash lm.sh [texture names]
[ -n "$1" ] && python textures_sights2.py $@
"/c/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup -t 4 --python shot_x.py 2>&1 | grep -i "error\|Trace\|line \|GLB\|SIGHTS\|buttress\|dressed\|arch pieces\|west col"
python shrink.py ../../assets/london/sights.glb
