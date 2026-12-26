# after netready.js: put the answers where tiles.py looks for them, then pack the tiles. bash net.sh [blocks]
[ -f cap/t_net_ready.json ] && cp cap/t_net_ready.json ../osm/blocks/net_ready.json; python tiles.py "$@"
