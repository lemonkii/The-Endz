#!/bin/bash
# every block that has map data, from the raw data to the traffic network. bash allblocks.sh [how many at once]. Then netready.js in the game's page, then net.sh
cd "$(dirname "$0")"; L=$(ls ../osm/raw/b_*.json.gz | sed 's/.*b_\(-\?[0-9]*\)_\(-\?[0-9]*\).json.gz/\1,\2/' | tr '\n' ' ')
(cd ../osm && python blocks.py $L > ../blender/logs/blocks.log 2>&1 && python roads_all.py > ../blender/logs/roads.log 2>&1) || { tail -n 4 logs/blocks.log logs/roads.log; exit 1; }
bash blocks_run.sh "0,0 -2,0 -1,0 -2,-1 $L" ${1:-5} 420; python nets.py
