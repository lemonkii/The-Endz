# usage: sh build_shot.sh f [texture names...] : rebuild textures (parallel), then model, bake and export the shot
s=$1; shift; time python build_textures.py textures_$s.py "$@" && "/c/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe" -b --factory-startup --python shot_$s.py 2>&1 | grep -E "Error|error|Traceback|line |GLB|LAMP"
